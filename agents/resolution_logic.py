"""
Pure logic for Module 4 (Complaint Resolution Assistant), separated from
agents/complaint_resolution_agent.py (which imports LangGraph) so it can
be unit-tested without any framework dependency.
"""


def classify_complaint(description: str) -> dict:
    text = description.lower()
    if "fraud" in text or "unauthorized" in text:
        severity = "critical"
    elif "down" in text or "not working" in text or "outage" in text:
        severity = "high"
    else:
        severity = "medium"
    return {"severity": severity, "confidence_score": 0.86}


def decide_escalation(classification: dict, prior_escalations: int, valid: bool = True) -> str:
    """The hard escalation rule — the agent only acts on this, never decides it itself."""
    if not valid:
        return "escalate"
    if classification["severity"] in ("high", "critical") or prior_escalations > 0:
        return "escalate"
    return "resolve"
