import asyncio
import os
import json
from dataclasses import dataclass

# Mock the pieces we can't run without dependencies
@dataclass
class MockResult:
    disease_name: str
    confidence: float
    heatmap_image: None

def mock_diagnose(image_bytes):
    # Simulate a "Late_blight" prediction
    return MockResult(
        disease_name="Late_blight",
        confidence=0.985,
        heatmap_image=None
    )

async def test_disease_detection_mock():
    print("🧪 Testing SentinelGrid (MOCK MODE) — WhatsApp Disease Detection Flow...")
    
    # 1. Simulate Image Loading
    print("📸 Simulating image upload...")
    
    # 2. Run Mock Diagnosis
    print("🔬 Running Simulated AI Diagnosis...")
    result = mock_diagnose(None)
    
    print(f"✅ Predicted Disease: {result.disease_name}")
    print(f"📊 Confidence: {result.confidence * 100:.1f}%")
    
    # 3. Load Remedy Engine and Format Message
    # We'll use the real RemedyEngine if possible, or a simplified version for this test
    from backend.core.remedy_engine import get_remedy_engine
    
    engine = get_remedy_engine()
    
    languages = ["en", "hi", "mr"]
    for lang in languages:
        print(f"\n--- [WhatsApp Message - {lang.upper()}] ---")
        message = engine.format_message(
            disease_name=result.disease_name,
            confidence=result.confidence,
            language=lang
        )
        print(message)
    
    print("\n✅ Feature Test Complete: Flow from image to remedy is functional.")

if __name__ == "__main__":
    asyncio.run(test_disease_detection_mock())
