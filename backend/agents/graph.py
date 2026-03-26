"""
SentinelGrid — LangGraph State Machine
Orchestrates the diagnostic pipeline:
  image_received → diagnose → triage → send_remedy → outbreak_scan
"""

from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END

from backend.agents.triage import triage_node
from backend.agents.outbreak import outbreak_scan_node, outbreak_alert_node


# ─── State Schema ───
class DiagnosisState(TypedDict, total=False):
    """State passed through the LangGraph pipeline."""
    # Input
    farmer_id: str
    image_bytes: bytes
    language: str

    # Diagnosis results
    disease_name: str
    confidence: float
    heatmap_image: object  # PIL Image
    top_predictions: list
    is_healthy: bool

    # Remedy
    remedy_text: str

    # Location
    location: tuple  # (lat, lon) or None
    image_url: str
    heatmap_url: str

    # Triage
    triage_decision: str  # auto_approved, needs_review, low_confidence
    requires_review: bool
    send_to_farmer: bool

    # Outbreak
    outbreak_detected: bool
    outbreak_clusters: list
    alerts_sent: int


# ─── Node Wrappers ───
async def diagnose_node(state: DiagnosisState) -> DiagnosisState:
    """
    Node: Run AGRIFOLD inference on the image.
    This is typically called BEFORE entering the graph,
    but included here for completeness.
    """
    from backend.ml.inference import diagnose as run_diagnosis
    from backend.core.remedy_engine import get_remedy_engine

    image_bytes = state.get("image_bytes", b"")
    if not image_bytes:
        return state

    result = run_diagnosis(image_bytes)
    engine = get_remedy_engine()
    language = state.get("language", "en")
    remedy_text = engine.format_message(
        result.disease_name, result.confidence, language
    )

    state["disease_name"] = result.disease_name
    state["confidence"] = result.confidence
    state["heatmap_image"] = result.heatmap_image
    state["top_predictions"] = [
        {"name": p.disease_name, "confidence": p.confidence}
        for p in result.top_predictions
    ]
    state["is_healthy"] = result.is_healthy
    state["remedy_text"] = remedy_text

    return state


async def send_remedy_node(state: DiagnosisState) -> DiagnosisState:
    """
    Node: Send remedy + heatmap to farmer via WhatsApp.
    Only sends if triage approved it.
    """
    from backend.core.messaging import get_messaging_provider
    from backend.ml.image_pipeline import image_to_bytes

    if not state.get("send_to_farmer", True):
        # Low confidence — don't send unreliable results
        messenger = get_messaging_provider()
        low_conf_msg = {
            "en": "🔬 Our AI is analyzing your image with extra care. An expert will review it shortly.",
            "hi": "🔬 हमारा AI आपकी तस्वीर का अतिरिक्त ध्यान से विश्लेषण कर रहा है। एक विशेषज्ञ जल्द ही इसकी समीक्षा करेगा।",
            "mr": "🔬 आमचा AI तुमच्या प्रतिमेचे अतिरिक्त काळजीपूर्वक विश्लेषण करत आहे. एक तज्ञ लवकरच त्याचे पुनरावलोकन करेल.",
        }
        language = state.get("language", "en")
        await messenger.send_text(
            state["farmer_id"],
            low_conf_msg.get(language, low_conf_msg["en"]),
        )
        return state

    messenger = get_messaging_provider()
    farmer_id = state.get("farmer_id", "")

    # Send text remedy
    if state.get("remedy_text"):
        await messenger.send_text(farmer_id, state["remedy_text"])

    # Send heatmap
    heatmap = state.get("heatmap_image")
    if heatmap:
        heatmap_bytes = image_to_bytes(heatmap)
        language = state.get("language", "en")
        caption_map = {
            "en": f"🔍 AI Heatmap — {state.get('disease_name', '').replace('_', ' ')}",
            "hi": f"🔍 AI हीटमैप — {state.get('disease_name', '').replace('_', ' ')}",
            "mr": f"🔍 AI हीटमॅप — {state.get('disease_name', '').replace('_', ' ')}",
        }
        await messenger.send_image_bytes(
            farmer_id,
            heatmap_bytes,
            caption=caption_map.get(language, caption_map["en"]),
        )

    return state


# ─── Routing Logic ───
def should_scan_outbreak(state: DiagnosisState) -> str:
    """Route: Check if we should scan for outbreaks."""
    # Only scan if the disease is not healthy and location is available
    if state.get("is_healthy", True):
        return "end"
    if state.get("location"):
        return "outbreak_scan"
    return "end"


def should_send_alert(state: DiagnosisState) -> str:
    """Route: Check if outbreak alert should be sent."""
    if state.get("outbreak_detected", False):
        return "outbreak_alert"
    return "end"


# ─── Build Graph ───
def build_diagnosis_graph() -> StateGraph:
    """
    Build the LangGraph StateGraph for the diagnosis pipeline.

    Flow:
        START → diagnose → triage → send_remedy
                                       ↓
                              (has location?) → outbreak_scan
                                                    ↓
                                             (cluster found?) → outbreak_alert → END
                                                    ↓ (no cluster)
                                                   END
    """
    graph = StateGraph(DiagnosisState)

    # Add nodes
    graph.add_node("diagnose", diagnose_node)
    graph.add_node("triage", triage_node)
    graph.add_node("send_remedy", send_remedy_node)
    graph.add_node("outbreak_scan", outbreak_scan_node)
    graph.add_node("outbreak_alert", outbreak_alert_node)

    # Define edges
    graph.set_entry_point("diagnose")
    graph.add_edge("diagnose", "triage")
    graph.add_edge("triage", "send_remedy")

    # Conditional: outbreak scan only if disease detected + location available
    graph.add_conditional_edges(
        "send_remedy",
        should_scan_outbreak,
        {
            "outbreak_scan": "outbreak_scan",
            "end": END,
        },
    )

    # Conditional: send alert only if outbreak detected
    graph.add_conditional_edges(
        "outbreak_scan",
        should_send_alert,
        {
            "outbreak_alert": "outbreak_alert",
            "end": END,
        },
    )

    graph.add_edge("outbreak_alert", END)

    return graph


# ─── Compiled Graph (singleton) ───
_compiled_graph = None


def get_diagnosis_graph():
    """Get the compiled diagnosis graph (singleton)."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_diagnosis_graph().compile()
    return _compiled_graph
