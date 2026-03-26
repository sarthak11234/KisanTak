"""
SentinelGrid — Remedy Engine
Maps AGRIFOLD disease predictions to localized treatment recommendations.
Loads pre-translated remedies from data/remedies.json.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from backend.config import REMEDIES_PATH


@dataclass
class RemedyData:
    """Structured treatment recommendation for a diagnosed disease."""
    disease_name: str
    organic_treatment: str
    chemical_treatment: str
    preventive_measures: str
    severity_level: str
    reference_urls: list[str]


class RemedyEngine:
    """
    Lookup engine for disease → treatment mapping.
    Loads multilingual remedy data from a static JSON file.

    Supported languages: 'en' (English), 'hi' (Hindi), 'mr' (Marathi)
    """

    SUPPORTED_LANGUAGES = {"en", "hi", "mr"}
    DEFAULT_LANGUAGE = "en"

    def __init__(self, remedies_path: str | None = None):
        path = Path(remedies_path or REMEDIES_PATH)
        if not path.exists():
            raise FileNotFoundError(f"Remedies database not found at {path}")

        with open(path, "r", encoding="utf-8") as f:
            self._db: dict = json.load(f)

    def get_remedy(
        self,
        disease_name: str,
        language: str = "en",
    ) -> RemedyData | None:
        """
        Look up treatment for a given disease in the specified language.

        Args:
            disease_name: One of the 10 AGRIFOLD class labels
            language: ISO 639-1 language code ('en', 'hi', 'mr')

        Returns:
            RemedyData or None if disease not found
        """
        if disease_name not in self._db:
            return None

        entry = self._db[disease_name]
        lang = language if language in self.SUPPORTED_LANGUAGES else self.DEFAULT_LANGUAGE
        lang_data = entry.get(lang, entry.get(self.DEFAULT_LANGUAGE, {}))

        return RemedyData(
            disease_name=disease_name,
            organic_treatment=lang_data.get("organic_treatment", ""),
            chemical_treatment=lang_data.get("chemical_treatment", ""),
            preventive_measures=lang_data.get("preventive_measures", ""),
            severity_level=lang_data.get("severity_level", "unknown"),
            reference_urls=entry.get("reference_urls", []),
        )

    def format_message(
        self,
        disease_name: str,
        confidence: float,
        language: str = "en",
    ) -> str:
        """
        Format a complete WhatsApp-friendly diagnosis message.

        Args:
            disease_name: Detected disease name
            confidence: Model confidence score (0-1)
            language: Target language for the message

        Returns:
            Formatted text message ready to send to the farmer
        """
        remedy = self.get_remedy(disease_name, language)
        if not remedy:
            return f"⚠️ Unknown disease: {disease_name}. Please consult a local agricultural expert."

        confidence_pct = round(confidence * 100, 1)

        # Language-specific headers
        headers = {
            "en": {
                "title": "🌿 SentinelGrid Diagnosis Report",
                "disease": "Disease Detected",
                "confidence": "Confidence",
                "severity": "Severity",
                "organic": "🌱 Organic Treatment",
                "chemical": "🧪 Chemical Treatment",
                "prevention": "🛡️ Prevention",
                "healthy_title": "✅ Your Plant is Healthy!",
            },
            "hi": {
                "title": "🌿 सेंटिनलग्रिड निदान रिपोर्ट",
                "disease": "रोग पहचाना गया",
                "confidence": "विश्वसनीयता",
                "severity": "गंभीरता",
                "organic": "🌱 जैविक उपचार",
                "chemical": "🧪 रासायनिक उपचार",
                "prevention": "🛡️ रोकथाम",
                "healthy_title": "✅ आपका पौधा स्वस्थ है!",
            },
            "mr": {
                "title": "🌿 सेंटिनलग्रीड निदान अहवाल",
                "disease": "रोग ओळखला",
                "confidence": "विश्वासार्हता",
                "severity": "तीव्रता",
                "organic": "🌱 सेंद्रिय उपचार",
                "chemical": "🧪 रासायनिक उपचार",
                "prevention": "🛡️ प्रतिबंध",
                "healthy_title": "✅ तुमचे झाड निरोगी आहे!",
            },
        }

        h = headers.get(language, headers["en"])

        if disease_name == "Healthy":
            return (
                f"{h['healthy_title']}\n"
                f"📊 {h['confidence']}: {confidence_pct}%\n\n"
                f"{remedy.preventive_measures}"
            )

        severity_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢", "none": "✅"}
        sev_icon = severity_emoji.get(remedy.severity_level, "⚪")

        return (
            f"{h['title']}\n"
            f"{'━' * 28}\n"
            f"🔬 {h['disease']}: *{disease_name.replace('_', ' ')}*\n"
            f"📊 {h['confidence']}: {confidence_pct}%\n"
            f"{sev_icon} {h['severity']}: {remedy.severity_level.upper()}\n\n"
            f"{h['organic']}\n{remedy.organic_treatment}\n\n"
            f"{h['chemical']}\n{remedy.chemical_treatment}\n\n"
            f"{h['prevention']}\n{remedy.preventive_measures}"
        )

    @property
    def available_diseases(self) -> list[str]:
        """Return list of all diseases in the remedy database."""
        return list(self._db.keys())


# ─── Module-level singleton ───
_engine: RemedyEngine | None = None


def get_remedy_engine() -> RemedyEngine:
    """Get or create the singleton RemedyEngine instance."""
    global _engine
    if _engine is None:
        _engine = RemedyEngine()
    return _engine
