import httpx
import asyncio
import json

async def test_live_webhook():
    print("🚀 Triggering SentinelGrid Live Feature Test...")
    
    # Mock WAHA webhook payload for an image message
    payload = {
        "event": "message",
        "session": "default",
        "payload": {
            "id": "false_1234567890@c.us_AB12CD34EF",
            "from": "919876543210@c.us",
            "hasMedia": True,
            "mediaUrl": "https://raw.githubusercontent.com/sarthak11234/KisanTak/main/dashboard/src/assets/hero.png",
            "timestamp": 1711382400
        }
    }
    
    url = "http://127.0.0.1:8000/callback"
    
    try:
        async with httpx.AsyncClient() as client:
            print(f"📡 Sending mock image webhook to {url}...")
            response = await client.post(url, json=payload, timeout=10.0)
            
            if response.status_code == 200:
                print(f"✅ Webhook accepted: {response.json()}")
                print("\n💡 SentinalGrid is now processing the image in the background.")
                print("Once finished, it would send the diagnosis and cure back to WhatsApp.")
            else:
                print(f"❌ Server returned error: {response.status_code}")
                print(response.text)
                
    except Exception as e:
        print(f"❌ Failed to reach backend: {e}")

if __name__ == "__main__":
    asyncio.run(test_live_webhook())
