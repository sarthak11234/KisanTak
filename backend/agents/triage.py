"""
SentinelGrid — Triage Agent (LangGraph Node)
Analyzes confidence scores and routes diagnoses for
automatic approval or expert review.
"""

from backend.db.database import insert_diagnosis

# ─── Confidence Thresholds ───
HIGH_CONFIDENCE_THRESHOLD = 0.70  # Auto-approve above this
LOW_CONFIDENCE_THRESHOLD = 0.40   # Flag as uncertain below this


async def triage_node(state: dict) -> dict:
    """
    LangGraph node: Triage Agent.

    Analyzes the confidence score and decides:
    - HIGH (≥0.70): Auto-approve → send remedy to farmer
    - MEDIUM (0.40-0.70): Send remedy but flag for expert review
    - LOW (<0.40): Do NOT send remedy, flag for expert review only

    Args:
        state: LangGraph state dict with keys:
            - farmer_id: str
            - disease_name: str
            - confidence: float
            - remedy_text: str
            - image_url: str | None
            - heatmap_url: str | None
            - location: tuple | None

    Returns:
        Updated state with triage decision
    """
    confidence = state.get("confidence", 0.0)
    disease_name = state.get("disease_name", "unknown")
    farmer_id = state.get("farmer_id", "")

    # ─── Decision Logic ───
    if confidence >= HIGH_CONFIDENCE_THRESHOLD:
        decision = "auto_approved"
        requires_review = False
        send_to_farmer = True
    elif confidence >= LOW_CONFIDENCE_THRESHOLD:
        decision = "needs_review"
        requires_review = True
        send_to_farmer = True  # Send preliminary result but flag
    else:
        decision = "low_confidence"
        requires_review = True
        send_to_farmer = False  # Don't send unreliable results

    # ─── Log to Database ───
    await insert_diagnosis(
        farmer_id=farmer_id,
        disease_prediction=disease_name,
        confidence_score=confidence,
        remedy_text=state.get("remedy_text", ""),
        image_url=state.get("image_url"),
        heatmap_url=state.get("heatmap_url"),
        location=state.get("location"),
        requires_review=requires_review,
        metadata={
            "triage_decision": decision,
            "top_predictions": state.get("top_predictions", []),
        },
    )

    # ─── Update State ───
    state["triage_decision"] = decision
    state["requires_review"] = requires_review
    state["send_to_farmer"] = send_to_farmer

    print(
        f"[Triage] {farmer_id} → {disease_name} "
        f"({confidence:.1%}) → {decision}"
    )

    return state
