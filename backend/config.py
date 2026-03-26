"""
SentinelGrid — Application Configuration
Loads environment variables with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from backend directory
_backend_dir = Path(__file__).parent
load_dotenv(_backend_dir / ".env")

# ─── Paths ───
BASE_DIR = _backend_dir
MODEL_WEIGHTS_PATH = os.getenv("MODEL_WEIGHTS_PATH", str(BASE_DIR / "ml" / "models" / "agrifold.pth"))
REMEDIES_PATH = str(BASE_DIR.parent / "data" / "remedies.json")

# ─── WAHA (WhatsApp HTTP API) ───
WAHA_API_URL = os.getenv("WAHA_API_URL", "http://localhost:3000")
WAHA_API_KEY = os.getenv("WAHA_API_KEY", "")
WAHA_SESSION = os.getenv("WAHA_SESSION", "default")

# ─── Supabase ───
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")

# ─── Bhashini Translation ───
BHASHINI_API_KEY = os.getenv("BHASHINI_API_KEY", "")
BHASHINI_USER_ID = os.getenv("BHASHINI_USER_ID", "")

# ─── Gemini ───
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ─── App ───
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))
DEBUG = os.getenv("DEBUG", "true").lower() == "true"
