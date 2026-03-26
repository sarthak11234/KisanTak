"""
SentinelGrid — Translation Module
Primary: Bhashini API (free, Indic-optimized)
Fallback: googletrans library
"""

import httpx
from backend.config import BHASHINI_API_KEY, BHASHINI_USER_ID


# ─── Language Mappings ───
PHONE_PREFIX_TO_LANGUAGE = {
    # Indian state-based rough mapping from phone prefixes
    # In production, use a proper geo-lookup or ask the user
    "default": "hi",  # Default to Hindi for Indian numbers
}

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "bn": "Bengali",
    "gu": "Gujarati",
    "pa": "Punjabi",
}

# Bhashini language codes
BHASHINI_LANG_CODES = {
    "en": "en",
    "hi": "hi",
    "mr": "mr",
    "ta": "ta",
    "te": "te",
    "kn": "kn",
    "bn": "bn",
    "gu": "gu",
    "pa": "pa",
}


async def translate_bhashini(
    text: str,
    source_lang: str = "en",
    target_lang: str = "hi",
) -> str | None:
    """
    Translate text using Bhashini API (Govt of India).
    Free for all Indian languages.

    Returns None on failure (caller should use fallback).
    """
    if not BHASHINI_API_KEY:
        return None

    try:
        url = "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/compute"
        payload = {
            "pipelineTasks": [
                {
                    "taskType": "translation",
                    "config": {
                        "language": {
                            "sourceLanguage": BHASHINI_LANG_CODES.get(source_lang, "en"),
                            "targetLanguage": BHASHINI_LANG_CODES.get(target_lang, "hi"),
                        }
                    },
                }
            ],
            "inputData": {
                "input": [{"source": text}]
            },
        }
        headers = {
            "Content-Type": "application/json",
            "userID": BHASHINI_USER_ID,
            "ulcaApiKey": BHASHINI_API_KEY,
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            if response.status_code == 200:
                data = response.json()
                return data["pipelineResponse"][0]["output"][0]["target"]
    except Exception:
        pass

    return None


async def translate_google(
    text: str,
    target_lang: str = "hi",
) -> str | None:
    """
    Fallback translation using googletrans library.
    Free, no API key, but rate-limited.
    """
    try:
        from googletrans import Translator
        translator = Translator()
        result = translator.translate(text, dest=target_lang)
        return result.text
    except Exception:
        return None


async def translate(
    text: str,
    source_lang: str = "en",
    target_lang: str = "hi",
) -> str:
    """
    Translate text with automatic fallback.
    Priority: Bhashini → Google Translate → Return original text.

    Args:
        text: Text to translate
        source_lang: Source language code
        target_lang: Target language code

    Returns:
        Translated text (or original text if all services fail)
    """
    # Skip if already in target language
    if source_lang == target_lang:
        return text

    # Try Bhashini first (best for Indic languages)
    result = await translate_bhashini(text, source_lang, target_lang)
    if result:
        return result

    # Fallback to Google Translate
    result = await translate_google(text, target_lang)
    if result:
        return result

    # Last resort: return original
    return text


def detect_language_from_phone(phone: str) -> str:
    """
    Guess farmer's preferred language from phone number.
    Very rough heuristic — should be replaced by asking the user.

    Args:
        phone: Phone number string (e.g., "+919876543210")

    Returns:
        ISO 639-1 language code (default: 'hi')
    """
    # For now, default to Hindi for all Indian numbers
    if phone.startswith("+91"):
        return "hi"
    return "en"
