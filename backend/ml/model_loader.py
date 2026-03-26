"""
SentinelGrid — AGRIFOLD Model Loader
Ports the VGG16WithECA architecture from MODAL-UNINA/AGRIFOLD.
Provides singleton model loading for the FastAPI application.
"""

import functools
import torch
import torch.nn as nn
from torchvision import models


# ─── 10 AGRIFOLD Disease Classes ───
CLASS_LABELS = [
    "Healthy",
    "Late_blight",
    "Early_blight",
    "Bacterial_spot",
    "Powdery_mildew",
    "Black_rot",
    "Rust",
    "Brown_spot",
    "Yellow",
    "Mosaic",
]
NUM_CLASSES = len(CLASS_LABELS)


class ECAModule(nn.Module):
    """
    Efficient Channel Attention (ECA) module.

    Ported directly from AGRIFOLD's `Net` class in Scripts/FL/heatmaps.py.
    Performs adaptive channel-wise feature recalibration via 1D convolution
    on globally pooled features.

    Args:
        k_size: Kernel size for the 1D convolution (adaptive selection).
                AGRIFOLD uses k_size=3 for all ECA blocks.
    """

    def __init__(self, k_size: int = 3):
        super().__init__()
        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.conv = nn.Conv1d(
            1, 1,
            kernel_size=k_size,
            padding=(k_size - 1) // 2,
            bias=False,
        )
        self.sigmoid = nn.Sigmoid()
        self.feature_maps: torch.Tensor | None = None

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Global average pool → (B, C, 1, 1)
        y = self.avg_pool(x)

        # Reshape for 1D conv: (B, C, 1, 1) → (B, 1, C)
        y = y.squeeze(-1).transpose(-1, -2)

        # Cross-channel interaction via 1D conv
        y = self.conv(y)

        # Reshape back: (B, 1, C) → (B, C, 1, 1)
        y = y.transpose(-1, -2).unsqueeze(-1)

        # Sigmoid gating
        y = self.sigmoid(y)

        # Channel-wise rescaling & store feature maps for heatmap
        self.feature_maps = x * y.expand_as(x)
        return self.feature_maps


class VGG16WithECA(nn.Module):
    """
    VGG16 backbone with 5 ECA attention blocks inserted after each
    convolutional group. Ported from AGRIFOLD's `VGG16WithECA` class.

    Architecture:
        Conv1-Conv2 (VGG[:5])   → ECA
        Conv3-Conv4 (VGG[5:10]) → ECA
        Conv5-Conv7 (VGG[10:17])→ ECA
        Conv8-Conv10(VGG[17:24])→ ECA
        Conv11-Conv13(VGG[24:]) → ECA
        → Flatten → VGG Classifier (4096→4096→num_classes)

    Args:
        num_classes: Number of output classes. Default 10 (AGRIFOLD).
        kernel_size: ECA kernel size. Default 3.
        pretrained: Whether to load ImageNet pretrained VGG16 weights.
    """

    def __init__(
        self,
        num_classes: int = NUM_CLASSES,
        kernel_size: int = 3,
        pretrained: bool = False,
    ):
        super().__init__()

        vgg = models.vgg16(weights=models.VGG16_Weights.DEFAULT if pretrained else None)

        # Unfreeze all feature parameters for fine-tuning
        for param in vgg.features.parameters():
            param.requires_grad = True

        # Insert ECA blocks after each VGG convolutional group
        self.features = nn.Sequential(
            *vgg.features[:5],      # Conv1 (64) + Conv2 (64) + MaxPool
            ECAModule(kernel_size),

            *vgg.features[5:10],    # Conv3 (128) + Conv4 (128) + MaxPool
            ECAModule(kernel_size),

            *vgg.features[10:17],   # Conv5-7 (256) + MaxPool
            ECAModule(kernel_size),

            *vgg.features[17:24],   # Conv8-10 (512) + MaxPool
            ECAModule(kernel_size),

            *vgg.features[24:],     # Conv11-13 (512) + MaxPool
            ECAModule(kernel_size),
        )

        # Classifier: reuse VGG16 classifier, swap final layer
        self.classifier = vgg.classifier
        self.classifier[-1] = nn.Linear(4096, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.features(x)
        x = torch.flatten(x, 1)
        x = self.classifier(x)
        return x

    def get_last_eca_feature_maps(self) -> torch.Tensor | None:
        """
        Returns the feature maps from the LAST ECA module
        (after Conv11-13). Used for heatmap generation.
        """
        last_eca: ECAModule = self.features[-1]  # type: ignore
        return last_eca.feature_maps


# ─── Device Detection ───
def _get_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda:0")
    return torch.device("cpu")


DEVICE = _get_device()


@functools.lru_cache(maxsize=1)
def load_model(weights_path: str | None = None) -> VGG16WithECA:
    """
    Load the AGRIFOLD VGG16WithECA model (singleton).

    Args:
        weights_path: Path to the .pth weights file.
                      If None, returns a randomly initialized model
                      (useful for testing without weights).

    Returns:
        The model in eval mode on the appropriate device.
    """
    model = VGG16WithECA(num_classes=NUM_CLASSES, kernel_size=3, pretrained=False)

    if weights_path:
        state_dict = torch.load(weights_path, map_location=DEVICE, weights_only=True)
        model.load_state_dict(state_dict)
        print(f"[SentinelGrid] Loaded AGRIFOLD weights from {weights_path}")
    else:
        print("[SentinelGrid] No weights provided — using random initialization (demo mode)")

    model = model.to(DEVICE)
    model.eval()
    return model
