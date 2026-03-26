"""
SentinelGrid — Outbreak Detection Agent (LangGraph Node)
Scans the diagnostics database for geographic disease clusters.
Triggers alerts when ≥ threshold cases of the same disease appear
within a given radius.
"""

import math
from backend.db.database import get_supabase, insert_outbreak_alert
from backend.core.messaging import get_messaging_provider

# ─── Outbreak Thresholds ───
MIN_CASES_FOR_OUTBREAK = 10      # Minimum cases to trigger alert
CLUSTER_RADIUS_KM = 5.0          # Scanning radius in kilometers
SCAN_WINDOW_DAYS = 7             # Look back N days


def _haversine_distance(
    lat1: float, lon1: float,
    lat2: float, lon2: float,
) -> float:
    """Calculate distance between two points in kilometers."""
    R = 6371.0  # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


async def _scan_for_clusters() -> list[dict]:
    """
    Scan the diagnostics table for disease clusters.

    Uses Python-based Haversine clustering as a fallback for when
    PostGIS ST_ClusterDBSCAN is unavailable on Supabase free tier.

    Returns:
        List of cluster dicts with disease, center, count, radius
    """
    try:
        client = get_supabase()

        # Get recent diagnostics with location data
        result = (
            client.table("diagnostics")
            .select("disease_prediction, location_coord, created_at")
            .not_.is_("location_coord", "null")
            .gte(
                "created_at",
                f"now() - interval '{SCAN_WINDOW_DAYS} days'"
            )
            .execute()
        )

        rows = result.data or []
        if len(rows) < MIN_CASES_FOR_OUTBREAK:
            return []

        # Group by disease
        disease_groups: dict[str, list[tuple[float, float]]] = {}
        for row in rows:
            disease = row.get("disease_prediction", "")
            coord = row.get("location_coord")
            if disease and disease != "Healthy" and coord:
                # Parse POINT(lon lat) format
                try:
                    parts = coord.replace("POINT(", "").replace(")", "").split()
                    lon, lat = float(parts[0]), float(parts[1])
                    disease_groups.setdefault(disease, []).append((lat, lon))
                except (ValueError, IndexError):
                    continue

        # Simple density-based clustering per disease
        clusters = []
        for disease, points in disease_groups.items():
            if len(points) < MIN_CASES_FOR_OUTBREAK:
                continue

            # Check if enough points are within radius of each other
            for i, (lat1, lon1) in enumerate(points):
                nearby = 0
                for j, (lat2, lon2) in enumerate(points):
                    if i != j:
                        dist = _haversine_distance(lat1, lon1, lat2, lon2)
                        if dist <= CLUSTER_RADIUS_KM:
                            nearby += 1

                if nearby >= MIN_CASES_FOR_OUTBREAK - 1:
                    clusters.append({
                        "disease": disease,
                        "center": (lat1, lon1),
                        "count": nearby + 1,
                        "radius_km": CLUSTER_RADIUS_KM,
                    })
                    break  # One cluster per disease for now

        return clusters

    except Exception as e:
        print(f"[Outbreak] Scan failed: {e}")
        return []


async def outbreak_scan_node(state: dict) -> dict:
    """
    LangGraph node: Outbreak Scanner.

    Periodically scans for geographic disease clusters
    and triggers alerts when thresholds are met.

    Args:
        state: LangGraph state dict

    Returns:
        Updated state with outbreak info
    """
    clusters = await _scan_for_clusters()

    if not clusters:
        state["outbreak_detected"] = False
        state["outbreak_clusters"] = []
        return state

    state["outbreak_detected"] = True
    state["outbreak_clusters"] = clusters

    # Trigger alerts for each cluster
    for cluster in clusters:
        await insert_outbreak_alert(
            disease_name=cluster["disease"],
            cluster_center=cluster["center"],
            case_count=cluster["count"],
            radius_meters=cluster["radius_km"] * 1000,
        )

        print(
            f"[Outbreak] 🚨 ALERT: {cluster['count']} cases of "
            f"{cluster['disease']} within {cluster['radius_km']}km "
            f"at {cluster['center']}"
        )

    return state


async def outbreak_alert_node(state: dict) -> dict:
    """
    LangGraph node: Outbreak Alert Sender.

    Notifies agricultural officers about detected outbreaks.

    Args:
        state: LangGraph state dict with outbreak_clusters

    Returns:
        Updated state with notification status
    """
    clusters = state.get("outbreak_clusters", [])
    messenger = get_messaging_provider()

    for cluster in clusters:
        alert_msg = (
            f"🚨 *OUTBREAK ALERT — SentinelGrid*\n"
            f"{'━' * 30}\n"
            f"🦠 Disease: *{cluster['disease'].replace('_', ' ')}*\n"
            f"📍 Cases: {cluster['count']} in {cluster['radius_km']}km radius\n"
            f"📊 Location: {cluster['center'][0]:.4f}, {cluster['center'][1]:.4f}\n\n"
            f"⚡ Action Required: Review the SentinelGrid Dashboard for details.\n"
            f"🔗 Dashboard: http://localhost:5173/outbreaks"
        )

        # In production, this would send to registered agricultural officers
        # For now, log the alert
        print(f"[Outbreak] Alert message: {alert_msg}")

    state["alerts_sent"] = len(clusters)
    return state
