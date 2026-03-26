"""
SentinelGrid — FastAPI Application Entry Point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.config import APP_HOST, APP_PORT, DEBUG, MODEL_WEIGHTS_PATH
from backend.ml.model_loader import load_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML model on startup, cleanup on shutdown."""
    # ── Startup ──
    weights_path = MODEL_WEIGHTS_PATH if Path(MODEL_WEIGHTS_PATH).exists() else None
    load_model(weights_path)
    print("[SentinelGrid] ✅ AGRIFOLD model loaded and ready")
    print(f"[SentinelGrid] 🚀 Server running at http://{APP_HOST}:{APP_PORT}")

    yield

    # ── Shutdown ──
    print("[SentinelGrid] 👋 Shutting down...")


# ─── App Instance ───
app = FastAPI(
    title="SentinelGrid API",
    description="AI-powered crop disease detection via WhatsApp",
    version="1.0.0",
    lifespan=lifespan,
)

# ─── CORS (for dashboard frontend) ───
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Static Files (for serving heatmap images) ───
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# ─── Routes ───
from backend.routes.callback import router as callback_router
from backend.routes.dashboard import router as dashboard_router

app.include_router(callback_router, tags=["WhatsApp"])
app.include_router(dashboard_router, prefix="/api", tags=["Dashboard"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "SentinelGrid"}


# ─── Run with Uvicorn ───
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=APP_HOST,
        port=APP_PORT,
        reload=DEBUG,
    )
