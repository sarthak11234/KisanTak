import asyncio
import os
import io
from PIL import Image
from backend.ml.inference import diagnose
from backend.core.remedy_engine import get_remedy_engine
from backend.ml.image_pipeline import image_to_bytes

async def test_disease_detection():
    print("🧪 Testing SentinelGrid Disease Detection Flow...")
    
    # 1. Load dummy image
    image_path = "dummy_leaf.png"
    if not os.path.exists(image_path):
        from backend.create_dummy_image import create_dummy_image
        create_dummy_image(image_path)
    
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    
    print(f"📸 Loaded image: {image_path} ({len(image_bytes)} bytes)")
    
    # 2. Run Diagnosis (Demo Mode)
    print("🔬 Running AI Diagnosis (AGRIFOLD)...")
    result = diagnose(image_bytes)
    
    print(f"✅ Prediction: {result.disease_name}")
    print(f"📊 Confidence: {result.confidence * 100:.1f}%")
    print(f"🔥 Heatmap generated: {result.heatmap_image.size}")
    
    # 3. Get Remedy and Format Message
    engine = get_remedy_engine()
    
    languages = ["en", "hi", "mr"]
    for lang in languages:
        print(f"\n--- [Language: {lang}] ---")
        message = engine.format_message(
            disease_name=result.disease_name,
            confidence=result.confidence,
            language=lang
        )
        print(message)
    
    # 4. Save heatmap for visual inspection
    heatmap_path = "test_heatmap_output.png"
    result.heatmap_image.save(heatmap_path)
    print(f"\n📂 Heatmap saved to {heatmap_path}")

if __name__ == "__main__":
    asyncio.run(test_disease_detection())
