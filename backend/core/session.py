"""
SentinelGrid — Farmer Session Management
Tracks conversation state per farmer using in-memory TTLCache.
"""

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from cachetools import TTLCache


class FarmerState(str, Enum):
    """Conversation states for the farmer session."""
    IDLE = "idle"
    AWAITING_IMAGE = "awaiting_image"
    AWAITING_LOCATION = "awaiting_location"
    AWAITING_LANGUAGE = "awaiting_language"


@dataclass
class FarmerSession:
    """Session data for a single farmer interaction."""
    phone: str
    state: FarmerState = FarmerState.IDLE
    language: str = "en"
    location: tuple[float, float] | None = None  # (lat, lon)
    last_active: datetime = field(default_factory=datetime.now)
    diagnosis_count: int = 0
    last_disease: str | None = None

    def touch(self):
        """Update last active timestamp."""
        self.last_active = datetime.now()


class SessionManager:
    """
    In-memory session store using TTLCache.
    Sessions expire after 1 hour of inactivity.

    For production: replace with Redis.
    """

    def __init__(self, maxsize: int = 1000, ttl: int = 3600):
        self._cache: TTLCache = TTLCache(maxsize=maxsize, ttl=ttl)

    def get_or_create(self, phone: str) -> FarmerSession:
        """Get existing session or create a new one."""
        if phone not in self._cache:
            self._cache[phone] = FarmerSession(phone=phone)
        session = self._cache[phone]
        session.touch()
        return session

    def update_state(self, phone: str, state: FarmerState):
        """Update session state for a farmer."""
        session = self.get_or_create(phone)
        session.state = state

    def set_language(self, phone: str, language: str):
        """Set preferred language for a farmer."""
        session = self.get_or_create(phone)
        session.language = language

    def set_location(self, phone: str, lat: float, lon: float):
        """Set farmer location coordinates."""
        session = self.get_or_create(phone)
        session.location = (lat, lon)

    def record_diagnosis(self, phone: str, disease_name: str):
        """Record a diagnosis event."""
        session = self.get_or_create(phone)
        session.diagnosis_count += 1
        session.last_disease = disease_name

    def get(self, phone: str) -> FarmerSession | None:
        """Get session without creating."""
        return self._cache.get(phone)

    @property
    def active_count(self) -> int:
        """Number of active sessions."""
        return len(self._cache)


# ─── Module-level singleton ───
session_manager = SessionManager()
