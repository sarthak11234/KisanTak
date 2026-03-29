import httpx
import asyncio

async def test_webhook_with_image():
    print("🚀 Simulating WhatsApp photo message (Leaf Image) to SentinelGrid...")
    
    # Mock WAHA webhook payload for an image message
    payload = {
        "event": "message",
        "session": "default",
        "payload": {
            "id": "false_1234567890@c.us_AB12CD34EF",
            "from": "1234567890@c.us",
            "to": "0987654321@c.us",
            "hasMedia": True,
            # WAHA stores the downloaded media here, but since this is a simulation,
            # we will just provide a dummy public image URL of a tomato leaf for the backend to process
            "body": "Here is my crop photo",
            "mediaUrl": "https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/color/Tomato___Bacterial_spot/00a7c269-3476-4d25-b744-44d6353cd921___GCREC_Bact.Sp_5807.JPG",
            "timestamp": 1711382400
        }
    }
    
    try:
        async with httpx.AsyncClient() as client:
            print("Sending POST request to FastAPI backend (localhost:8000)...")
            response = await client.post("http://localhost:8000/callback", json=payload, timeout=30.0)
            
            print(f"✅ Webhook received. Status: {response.status_code}")
            print(f"Response: {response.json()}")
            print("\nCheck your React Dashboard—this diagnosis should now appear in the Live Grid!")
    except Exception as e:
        print(f"❌ Failed to reach backend: {e}")
        print("Make sure your FastAPI server is running with: python main.py")

if __name__ == "__main__":
    asyncio.run(test_webhook_with_image())
