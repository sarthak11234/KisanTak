"""
SentinelGrid — Inference Engine
Runs AGRIFOLD forward pass, extracts predictions + confidence scores,
generates ECA heatmap overlays.
"""

from dataclasses import dataclass
from PIL import Image
import torch

from backend.ml.model_loader import (
    VGG16WithECA,
    load_model,
    CLASS_LABELS,
    DEVICE,
)
from backend.ml.image_pipeline import preprocess, generate_heatmap


@dataclass
class PredictionEntry:
    """A single class prediction with label and confidence."""
    disease_id: int
    disease_name: str
    confidence: float


@dataclass
class DiagnosisResult:
    """Complete diagnosis output from the AGRIFOLD pipeline."""
    disease_id: int
    disease_name: str
    confidence: float
    heatmap_image: Image.Image
    top_predictions: list[PredictionEntry]
    is_healthy: bool


def diagnose(
    image_bytes: bytes,
    weights_path: str | None = None,
    top_k: int = 3,
) -> DiagnosisResult:
    """
    Run full AGRIFOLD diagnosis on a leaf image.

    Pipeline:
    1. Load model (singleton)
    2. Preprocess image (resize 224×224, normalize /255)
    3. Forward pass → logits
    4. Softmax → confidence scores
    5. Extract ECA feature maps → generate heatmap overlay
    6. Return structured DiagnosisResult

    Args:
        image_bytes: Raw image bytes (JPEG/PNG from WhatsApp)
        weights_path: Path to model .pth file (cached after first call)
        top_k: Number of top predictions to return (default 3)

    Returns:
        DiagnosisResult with prediction, confidence, heatmap, and top-k
    """
    # Step 1: Load model (cached singleton)
    model: VGG16WithECA = load_model(weights_path)

    # Step 2: Preprocess
    input_tensor, original_array = preprocess(image_bytes)

    # Step 3: Forward pass — ECA feature maps are stored internally
    with torch.no_grad():
        outputs = model(input_tensor)

    # Step 4: Softmax for probabilities
    probabilities = torch.softmax(outputs, dim=1).squeeze()  # (num_classes,)

    # Top prediction
    top_confidence, top_index = torch.max(probabilities, dim=0)
    predicted_id = top_index.item()
    predicted_name = CLASS_LABELS[predicted_id]
    predicted_confidence = top_confidence.item()

    # Top-K predictions
    top_k_values, top_k_indices = torch.topk(probabilities, min(top_k, len(CLASS_LABELS)))
    top_predictions = [
        PredictionEntry(
            disease_id=idx.item(),
            disease_name=CLASS_LABELS[idx.item()],
            confidence=round(val.item(), 4),
        )
        for val, idx in zip(top_k_values, top_k_indices)
    ]

    # Step 5: Generate heatmap from last ECA attention block
    heatmap_image = generate_heatmap(original_array, model, alpha=0.4)

    # Step 6: Build result
    return DiagnosisResult(
        disease_id=predicted_id,
        disease_name=predicted_name,
        confidence=round(predicted_confidence, 4),
        heatmap_image=heatmap_image,
        top_predictions=top_predictions,
        is_healthy=(predicted_name == "Healthy"),
    )
