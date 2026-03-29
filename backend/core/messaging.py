"""
SentinelGrid — WhatsApp Messaging Provider
Abstraction layer for WhatsApp API providers.
Primary: WAHA (self-hosted, free)
Fallback: Twilio (paid, official)
"""

import abc
import httpx
from backend.config import WAHA_API_URL, WAHA_API_KEY, WAHA_SESSION


class WhatsAppProvider(abc.ABC):
    """Abstract interface for WhatsApp message sending."""

    @abc.abstractmethod
    async def send_text(self, phone: str, message: str) -> bool:
        """Send a text message. Returns True on success."""
        ...

    @abc.abstractmethod
    async def send_image(
        self, phone: str, image_url: str, caption: str = ""
    ) -> bool:
        """Send an image with optional caption. Returns True on success."""
        ...

    @abc.abstractmethod
    async def send_image_bytes(
        self, phone: str, image_bytes: bytes, caption: str = "", mimetype: str = "image/jpeg"
    ) -> bool:
        """Send image from bytes. Returns True on success."""
        ...


class WAHAProvider(WhatsAppProvider):
    """
    WAHA (WhatsApp HTTP API) provider.
    Self-hosted Docker container.
    Docs: https://waha.devlike.pro/docs/overview/introduction/

    API Endpoints:
    - POST /api/sendText       — Send text message
    - POST /api/sendImage      — Send image from URL
    - POST /api/sendFile       — Send file/image from base64
    """

    def __init__(
        self,
        base_url: str = WAHA_API_URL,
        api_key: str = WAHA_API_KEY,
        session: str = WAHA_SESSION,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = session

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-Api-Key"] = self.api_key
        return headers

    def _normalize_phone(self, phone: str) -> str:
        """Normalize phone to WAHA format (e.g., '919876543210@c.us')."""
        # Strip +, spaces, dashes
        cleaned = phone.replace("+", "").replace(" ", "").replace("-", "")
        # Don't append @c.us if it already contains @ (like @g.us or @lid)
        if "@" not in cleaned:
            cleaned = f"{cleaned}@c.us"
        return cleaned

    async def send_text(self, phone: str, message: str) -> bool:
        """Send text message via WAHA."""
        chat_id = self._normalize_phone(phone)
        payload = {
            "chatId": chat_id,
            "text": message,
            "session": self.session,
        }
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/sendText",
                    json=payload,
                    headers=self._headers(),
                )
                return response.status_code in (200, 201)
        except Exception as e:
            print(f"[WAHA] Failed to send text: {e}")
            return False

    async def send_image(
        self, phone: str, image_url: str, caption: str = ""
    ) -> bool:
        """Send image from URL via WAHA."""
        chat_id = self._normalize_phone(phone)
        payload = {
            "chatId": chat_id,
            "file": {"url": image_url},
            "caption": caption,
            "session": self.session,
        }
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/sendImage",
                    json=payload,
                    headers=self._headers(),
                )
                return response.status_code in (200, 201)
        except Exception as e:
            print(f"[WAHA] Failed to send image: {e}")
            return False

    async def send_image_bytes(
        self, phone: str, image_bytes: bytes, caption: str = "", mimetype: str = "image/jpeg"
    ) -> bool:
        """Send image from bytes (base64 encoded) via WAHA."""
        import base64
        chat_id = self._normalize_phone(phone)
        b64_data = base64.b64encode(image_bytes).decode("utf-8")
        payload = {
            "chatId": chat_id,
            "file": {
                "mimetype": mimetype,
                "data": f"data:{mimetype};base64,{b64_data}",
            },
            "caption": caption,
            "session": self.session,
        }
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/sendImage",
                    json=payload,
                    headers=self._headers(),
                )
                return response.status_code in (200, 201)
        except Exception as e:
            print(f"[WAHA] Failed to send image bytes: {e}")
            return False


# ─── Factory ───
def get_messaging_provider() -> WhatsAppProvider:
    """
    Get the configured WhatsApp messaging provider.
    Currently returns WAHA. To switch to Twilio, implement TwilioProvider
    and swap here.
    """
    return WAHAProvider()
