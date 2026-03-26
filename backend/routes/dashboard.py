"""
SentinelGrid — Dashboard REST API Routes
Provides endpoints for the React dashboard to fetch diagnostics data.
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/diagnostics")
async def get_diagnostics():
    """
    Get recent diagnostic records for the dashboard grid.
    TODO: Integrate with Supabase in Phase 3.
    """
    return {
        "data": [],
        "total": 0,
        "message": "Diagnostics endpoint ready. Awaiting Phase 3 Supabase integration.",
    }


@router.get("/stats")
async def get_stats():
    """
    Get aggregate statistics for the dashboard top bar.
    TODO: Integrate with Supabase in Phase 3.
    """
    from backend.core.session import session_manager

    return {
        "total_scans": 0,
        "active_outbreaks": 0,
        "diseases_today": 0,
        "approval_rate": 0.0,
        "active_sessions": session_manager.active_count,
    }


@router.get("/outbreaks")
async def get_outbreaks():
    """
    Get outbreak cluster data for the map component.
    TODO: Integrate with PostGIS queries in Phase 3.
    """
    return {
        "clusters": [],
        "total": 0,
    }
