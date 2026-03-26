"""
SentinelGrid — Supabase Database Client
Manages the diagnostics table and provides CRUD operations.
"""

from datetime import datetime
from typing import Any
from supabase import create_client, Client

from backend.config import SUPABASE_URL, SUPABASE_KEY


# ─── Supabase Client (lazy init) ───
_client: Client | None = None


def get_supabase() -> Client:
    """Get or create the Supabase client singleton."""
    global _client
    if _client is None:
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise RuntimeError(
                "SUPABASE_URL and SUPABASE_KEY must be set in .env"
            )
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


# ─── SQL Migration (run once in Supabase SQL Editor) ───
MIGRATION_SQL = """
-- Enable PostGIS extension (may already be enabled)
CREATE EXTENSION IF NOT EXISTS postgis;

-- Diagnostics table
CREATE TABLE IF NOT EXISTS diagnostics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    farmer_id TEXT NOT NULL,
    image_url TEXT,
    heatmap_url TEXT,
    disease_prediction TEXT,
    confidence_score FLOAT,
    remedy_text TEXT,
    location_coord GEOGRAPHY(POINT, 4326),
    metadata JSONB DEFAULT '{}',
    expert_approved BOOLEAN DEFAULT FALSE,
    requires_review BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_diagnostics_disease
    ON diagnostics(disease_prediction);
CREATE INDEX IF NOT EXISTS idx_diagnostics_geo
    ON diagnostics USING GIST(location_coord);
CREATE INDEX IF NOT EXISTS idx_diagnostics_created
    ON diagnostics(created_at DESC);

-- Outbreak alerts table
CREATE TABLE IF NOT EXISTS outbreak_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    disease_name TEXT NOT NULL,
    cluster_center GEOGRAPHY(POINT, 4326),
    case_count INT NOT NULL,
    radius_meters FLOAT,
    alert_sent BOOLEAN DEFAULT FALSE,
    officer_notified TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable Realtime for the dashboard
ALTER PUBLICATION supabase_realtime ADD TABLE diagnostics;
ALTER PUBLICATION supabase_realtime ADD TABLE outbreak_alerts;
"""


async def insert_diagnosis(
    farmer_id: str,
    disease_prediction: str,
    confidence_score: float,
    remedy_text: str,
    image_url: str | None = None,
    heatmap_url: str | None = None,
    location: tuple[float, float] | None = None,
    requires_review: bool = False,
    metadata: dict | None = None,
) -> dict | None:
    """
    Insert a new diagnosis record into the database.

    Args:
        farmer_id: Phone number or unique farmer identifier
        disease_prediction: Predicted disease name
        confidence_score: Model confidence (0-1)
        remedy_text: Treatment text sent to farmer
        image_url: URL to original leaf image
        heatmap_url: URL to generated heatmap image
        location: (latitude, longitude) tuple
        requires_review: Whether expert review is needed
        metadata: Additional JSONB metadata

    Returns:
        Inserted row dict or None on failure
    """
    try:
        client = get_supabase()
        row: dict[str, Any] = {
            "farmer_id": farmer_id,
            "disease_prediction": disease_prediction,
            "confidence_score": confidence_score,
            "remedy_text": remedy_text,
            "requires_review": requires_review,
            "metadata": metadata or {},
        }

        if image_url:
            row["image_url"] = image_url
        if heatmap_url:
            row["heatmap_url"] = heatmap_url
        if location:
            lat, lon = location
            row["location_coord"] = f"POINT({lon} {lat})"

        result = client.table("diagnostics").insert(row).execute()
        return result.data[0] if result.data else None

    except Exception as e:
        print(f"[DB] Failed to insert diagnosis: {e}")
        return None


async def insert_outbreak_alert(
    disease_name: str,
    cluster_center: tuple[float, float],
    case_count: int,
    radius_meters: float,
) -> dict | None:
    """Insert an outbreak alert record."""
    try:
        client = get_supabase()
        lat, lon = cluster_center
        row = {
            "disease_name": disease_name,
            "cluster_center": f"POINT({lon} {lat})",
            "case_count": case_count,
            "radius_meters": radius_meters,
        }
        result = client.table("outbreak_alerts").insert(row).execute()
        return result.data[0] if result.data else None
    except Exception as e:
        print(f"[DB] Failed to insert outbreak alert: {e}")
        return None


async def get_recent_diagnostics(limit: int = 50) -> list[dict]:
    """Get recent diagnosis records for the dashboard."""
    try:
        client = get_supabase()
        result = (
            client.table("diagnostics")
            .select("*")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return result.data or []
    except Exception as e:
        print(f"[DB] Failed to fetch diagnostics: {e}")
        return []


async def get_pending_reviews() -> list[dict]:
    """Get diagnostics pending expert review."""
    try:
        client = get_supabase()
        result = (
            client.table("diagnostics")
            .select("*")
            .eq("requires_review", True)
            .eq("expert_approved", False)
            .order("created_at", desc=True)
            .execute()
        )
        return result.data or []
    except Exception as e:
        print(f"[DB] Failed to fetch pending reviews: {e}")
        return []


async def approve_diagnosis(diagnosis_id: str) -> bool:
    """Mark a diagnosis as expert-approved."""
    try:
        client = get_supabase()
        client.table("diagnostics").update(
            {"expert_approved": True}
        ).eq("id", diagnosis_id).execute()
        return True
    except Exception as e:
        print(f"[DB] Failed to approve diagnosis: {e}")
        return False
