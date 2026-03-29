"""
SentinelGrid — WAHA Webhook Callback Route
Handles incoming WhatsApp messages (text + images) from WAHA.
"""

from fastapi import APIRouter, Request, BackgroundTasks
from backend.core.session import session_manager, FarmerState
from backend.core.messaging import get_messaging_provider
from backend.core.remedy_engine import get_remedy_engine
from backend.core.translation import detect_language_from_phone
from backend.ml.inference import diagnose
from backend.ml.image_pipeline import download_image, image_to_bytes
from backend.config import WAHA_API_URL, WAHA_API_KEY, MODEL_WEIGHTS_PATH
from pathlib import Path

router = APIRouter()
messenger = get_messaging_provider()


async def _handle_image_message(phone: str, media_url: str, language: str):
    """Process an incoming leaf image and send back diagnosis."""
    print(f"[CALLBACK] 🔥 Received image from {phone}... URL: {media_url}", flush=True)
    try:
        # 1. Download image from WAHA
        print("[CALLBACK] Downloading image...", flush=True)
        image_bytes = await download_image(media_url, api_key=WAHA_API_KEY)
        print("[CALLBACK] Image downloaded successfully.", flush=True)

        # 2. Run AGRIFOLD inference
        print("[CALLBACK] Running ML inference...", flush=True)
        weights_path = MODEL_WEIGHTS_PATH if Path(MODEL_WEIGHTS_PATH).exists() else None
        result = diagnose(image_bytes, weights_path=weights_path)
        print(f"[CALLBACK] Inference complete: {result.disease_name}", flush=True)

        # 3. Get remedy and format message
        engine = get_remedy_engine()
        message = engine.format_message(
            disease_name=result.disease_name,
            confidence=result.confidence,
            language=language,
        )

        # 4. Send text diagnosis
        await messenger.send_text(phone, message)

        # 5. Send heatmap image
        print("[CALLBACK] Generating heatmap...", flush=True)
        heatmap_bytes = image_to_bytes(result.heatmap_image)
        
        # Save to static directory to bypass WAHA Plus restrictions on Base64 uploads
        import uuid
        filename = f"{uuid.uuid4().hex}.jpg"
        static_path = Path(__file__).parent.parent / "static" / filename
        static_path.write_bytes(heatmap_bytes)
        
        # Use host.docker.internal so the WAHA container can reach the FastAPI server
        heatmap_url = f"http://host.docker.internal:8000/static/{filename}"
        
        caption_map = {
            "en": f"🔍 AI Heatmap — {result.disease_name.replace('_', ' ')} ({round(result.confidence * 100, 1)}%)",
            "hi": f"🔍 AI हीटमैप — {result.disease_name.replace('_', ' ')} ({round(result.confidence * 100, 1)}%)",
            "mr": f"🔍 AI हीटमॅप — {result.disease_name.replace('_', ' ')} ({round(result.confidence * 100, 1)}%)",
        }
        caption = caption_map.get(language, caption_map["en"])
        
        print(f"[CALLBACK] Sending heatmap URL to WAHA: {heatmap_url}", flush=True)
        await messenger.send_image(phone, heatmap_url, caption=caption)

        # 6. Update session
        session_manager.record_diagnosis(phone, result.disease_name)
        session_manager.update_state(phone, FarmerState.IDLE)

    except Exception as e:
        import traceback
        print(f"[CALLBACK] ❌ ERROR in image processing: {e}", flush=True)
        
        error_messages = {
            "en": f"⚠️ Sorry, I couldn't analyze your image. Please try again with a clear photo of the leaf.\nError: {str(e)[:100]}",
            "hi": f"⚠️ क्षमा करें, मैं आपकी तस्वीर का विश्लेषण नहीं कर सका। कृपया पत्ती की स्पष्ट तस्वीर के साथ पुनः प्रयास करें।",
            "mr": f"⚠️ माफ करा, मी तुमच्या प्रतिमेचे विश्लेषण करू शकलो नाही. कृपया पानाच्या स्पष्ट फोटोसह पुन्हा प्रयत्न करा.",
        }
        await messenger.send_text(phone, error_messages.get(language, error_messages["en"]))


async def _handle_text_message(phone: str, text: str, language: str):
    """Handle text commands from the farmer."""
    text_lower = text.strip().lower()

    # Language selection
    if text_lower in ("english", "en"):
        session_manager.set_language(phone, "en")
        await messenger.send_text(phone, "✅ Language set to English. Send a leaf photo to get diagnosed!")
        return

    if text_lower in ("hindi", "hi", "हिंदी"):
        session_manager.set_language(phone, "hi")
        await messenger.send_text(phone, "✅ भाषा हिंदी में सेट की गई। निदान के लिए पत्ती की तस्वीर भेजें!")
        return

    if text_lower in ("marathi", "mr", "मराठी"):
        session_manager.set_language(phone, "mr")
        await messenger.send_text(phone, "✅ भाषा मराठी मध्ये सेट केली. निदानासाठी पानाचा फोटो पाठवा!")
        return

    # Help command
    if text_lower in ("help", "start", "hi", "hello", "मदद"):
        welcome = {
            "en": (
                "🌿 *Welcome to SentinelGrid!*\n\n"
                "I'm your AI crop doctor. Here's how to use me:\n\n"
                "📸 *Send a photo* of a diseased leaf → Get instant diagnosis + treatment\n"
                "🌐 *Change language:* Type `hindi`, `english`, or `marathi`\n"
                "📍 *Share location* → Help us track disease outbreaks\n\n"
                "Let's protect your crops! 🌾"
            ),
            "hi": (
                "🌿 *सेंटिनलग्रिड में आपका स्वागत है!*\n\n"
                "मैं आपका AI फसल डॉक्टर हूं। इसे कैसे इस्तेमाल करें:\n\n"
                "📸 *रोगग्रस्त पत्ती की तस्वीर भेजें* → तुरंत निदान + उपचार पाएं\n"
                "🌐 *भाषा बदलें:* `hindi`, `english`, या `marathi` टाइप करें\n"
                "📍 *स्थान साझा करें* → रोग प्रकोप ट्रैक करने में मदद करें\n\n"
                "आइए आपकी फसलों की रक्षा करें! 🌾"
            ),
            "mr": (
                "🌿 *सेंटिनलग्रीडमध्ये आपले स्वागत!*\n\n"
                "मी तुमचा AI पीक डॉक्टर आहे. कसे वापरायचे:\n\n"
                "📸 *रोगग्रस्त पानाचा फोटो पाठवा* → तात्काळ निदान + उपचार मिळवा\n"
                "🌐 *भाषा बदला:* `hindi`, `english`, किंवा `marathi` टाइप करा\n"
                "📍 *स्थान शेअर करा* → रोग उद्रेक ट्रॅक करण्यात मदत करा\n\n"
                "चला तुमच्या पिकांचे रक्षण करूया! 🌾"
            ),
        }
        await messenger.send_text(phone, welcome.get(language, welcome["en"]))
        return

    # Default: prompt for image
    prompts = {
        "en": "📸 Please send a clear photo of the affected leaf for diagnosis.",
        "hi": "📸 कृपया निदान के लिए प्रभावित पत्ती की स्पष्ट तस्वीर भेजें।",
        "mr": "📸 कृपया निदानासाठी प्रभावित पानाचा स्पष्ट फोटो पाठवा.",
    }
    await messenger.send_text(phone, prompts.get(language, prompts["en"]))


@router.post("/callback")
async def waha_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    WAHA webhook endpoint.
    Receives incoming WhatsApp messages and processes them.

    WAHA webhook payload structure:
    {
        "event": "message",
        "session": "default",
        "payload": {
            "from": "919876543210@c.us",
            "body": "Hello",
            "hasMedia": false,
            "mediaUrl": "http://localhost:3000/api/files/...",
            ...
        }
    }
    """
    try:
        data = await request.json()
    except Exception:
        return {"status": "error", "message": "Invalid JSON"}

    event = data.get("event", "")
    if event not in ("message", "message.any"):
        return {"status": "ignored", "reason": f"Event type: {event}"}

    payload = data.get("payload", {})

    # Extract sender info
    from_field = payload.get("from", "")
    phone = from_field.replace("@c.us", "").replace("@s.whatsapp.net", "")
    if not phone:
        return {"status": "error", "message": "No sender phone"}

    # Skip messages from self
    if payload.get("fromMe", False):
        return {"status": "ignored", "reason": "Self message"}

    # Get or create session
    session = session_manager.get_or_create(phone)
    language = session.language or detect_language_from_phone(phone)

    # Check for media (image)
    has_media = payload.get("hasMedia", False)
    
    # WAHA puts url inside a "media" dictionary
    media_dict = payload.get("media", {})
    media_url = media_dict.get("url", "") if isinstance(media_dict, dict) else ""
    
    # Fallback to older WAHA format if it exists
    if not media_url:
        media_url = payload.get("mediaUrl", "")

    if has_media and media_url:
        print(f"[CALLBACK] 🔥 Proceeding to process image from {phone}", flush=True)
        # Process image in background to respond to webhook quickly
        background_tasks.add_task(_handle_image_message, phone, media_url, language)
        return {"status": "processing", "type": "image"}

    # Handle text message
    body = payload.get("body", "").strip()
    if body:
        background_tasks.add_task(_handle_text_message, phone, body, language)
        return {"status": "processing", "type": "text"}

    return {"status": "ignored", "reason": "Empty message"}
