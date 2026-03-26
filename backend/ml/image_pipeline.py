"""
SentinelGrid — Image Preprocessing & Heatmap Generation Pipeline
Handles image download, preprocessing for AGRIFOLD (224×224, /255 normalization),
and ECA-based heatmap overlay generation.
"""

import io
import numpy as np
import cv2
import torch
import httpx
from PIL import Image

from backend.ml.model_loader import VGG16WithECA, DEVICE


# ─── AGRIFOLD Preprocessing Constants ───
TARGET_SIZE = (224, 224)  # AGRIFOLD input resolution


async def download_image(url: str, api_key: str = "") -> bytes:
    """
    Download an image from a URL (WAHA media endpoint or any public URL).

    Args:
        url: The image URL (e.g., WAHA's /api/files/{filename})
        api_key: Optional API key for authenticated endpoints

    Returns:
        Raw image bytes
    """
    headers = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.content


def preprocess(image_bytes: bytes) -> tuple[torch.Tensor, np.ndarray]:
    """
    Preprocess an image for AGRIFOLD inference.

    AGRIFOLD preprocessing (from Scripts/FL/heatmaps.py):
    - Resize to 224×224
    - Normalize pixel values to [0, 1] (simple /255, NOT ImageNet normalization)
    - Permute from (H, W, C) to (C, H, W) for PyTorch

    Args:
        image_bytes: Raw image bytes (JPEG, PNG, etc.)

    Returns:
        Tuple of:
        - input_tensor: (1, 3, 224, 224) float32 tensor on DEVICE
        - original_array: (224, 224, 3) uint8 numpy array for heatmap overlay
    """
    # Open and ensure RGB
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # Resize to AGRIFOLD's expected input size
    image = image.resize(TARGET_SIZE, Image.Resampling.LANCZOS)

    # Convert to numpy array
    img_array = np.array(image, dtype=np.uint8)  # (H, W, C), range [0, 255]

    # Normalize to [0, 1] — AGRIFOLD uses simple /255, NOT ImageNet mean/std
    normalized = img_array.astype(np.float32) / 255.0

    # Convert to tensor: (H, W, C) → (1, C, H, W)
    input_tensor = torch.tensor(normalized, dtype=torch.float32)
    input_tensor = input_tensor.unsqueeze(0).permute(0, 3, 1, 2)  # NHWC → NCHW
    input_tensor = input_tensor.to(DEVICE)

    return input_tensor, img_array


def generate_heatmap(
    original_image: np.ndarray,
    model: VGG16WithECA,
    alpha: float = 0.4,
) -> Image.Image:
    """
    Generate an ECA attention heatmap overlay on the original image.

    Pipeline (from AGRIFOLD's Scripts/FL/heatmaps.py):
    1. Get last ECA module's feature maps (stored during forward pass)
    2. Mean across channels → single-channel attention map
    3. Normalize to [0, 1]
    4. Resize to original image dimensions
    5. Apply JET colormap
    6. Blend with original image at given alpha

    Args:
        original_image: (H, W, C) uint8 numpy array
        model: The VGG16WithECA model (must have run a forward pass first)
        alpha: Blending alpha for the heatmap overlay (default 0.4)

    Returns:
        PIL Image with JET heatmap overlay
    """
    # Step 1: Get ECA feature maps from last attention block
    feature_maps = model.get_last_eca_feature_maps()
    if feature_maps is None:
        raise RuntimeError("No ECA feature maps available. Run a forward pass first.")

    # Step 2: Average across channels → (H_feat, W_feat)
    heatmap = torch.mean(feature_maps, dim=1).squeeze()
    heatmap = heatmap.cpu().detach().numpy()

    # Step 3: Clamp negatives and normalize to [0, 1]
    heatmap = np.maximum(heatmap, 0)
    if heatmap.max() > 0:
        heatmap = heatmap / heatmap.max()

    # Step 4: Resize to original image dimensions
    h, w = original_image.shape[:2]
    heatmap_resized = cv2.resize(heatmap, (w, h))

    # Step 5: Apply JET colormap
    heatmap_uint8 = np.uint8(255 * heatmap_resized)
    heatmap_colored = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)

    # Step 6: Blend with original image
    # OpenCV uses BGR, original_image is RGB — convert for blending
    original_bgr = cv2.cvtColor(original_image, cv2.COLOR_RGB2BGR)
    superimposed = np.uint8(heatmap_colored * alpha + original_bgr * (1 - alpha))

    # Convert back to RGB PIL Image
    superimposed_rgb = cv2.cvtColor(superimposed, cv2.COLOR_BGR2RGB)
    return Image.fromarray(superimposed_rgb)


def image_to_bytes(image: Image.Image, format: str = "JPEG", quality: int = 90) -> bytes:
    """Convert a PIL Image to bytes for sending via WhatsApp."""
    buffer = io.BytesIO()
    image.save(buffer, format=format, quality=quality)
    buffer.seek(0)
    return buffer.getvalue()
