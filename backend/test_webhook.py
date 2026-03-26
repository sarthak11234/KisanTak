import httpx
import asyncio
import json

async def test_webhook():
    print("🚀 Simulating incoming WhatsApp message to SentinelGrid...")
    
    # Mock WAHA webhook payload for a text message
    payload = {
        "event": "message",
        "session": "default",
        "payload": {
            "id": "false_1234567890@c.us_AB12CD34EF",
            "from": "1234567890@c.us",
            "to": "0987654321@c.us",
            "body": "Hello! I need help with my crops.",
            "hasMedia": False,
            "timestamp": 1711382400
        }
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post("http://localhost:8000/callback", json=payload, timeout=10.0)
            print(f"✅ Webhook received. Status: {response.status_code}")
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ Failed to reach backend: {e}")

if __name__ == "__main__":
    asyncio.run(test_webhook())
