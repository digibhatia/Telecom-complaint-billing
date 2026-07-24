"""
Pure logic for Module 3 (Complaint Intake-to-Ticket Workflow), separated
from the workflow wiring so it can be unit-tested with nothing installed
but Python itself.
"""


def classify_complaint(description: str) -> dict:
    text = description.lower()
    if "fraud" in text or "unauthorized" in text:
        severity = "critical"
    elif "down" in text or "not working" in text or "outage" in text:
        severity = "high"
    else:
        severity = "medium"
    return {
        "type": "network" if "down" in text else "billing_or_service",
        "severity": severity,
        "confidence_score": 0.86,
    }


def is_valid_classification(classification: dict) -> bool:
    return (
        classification is not None
        and classification.get("severity") in ("low", "medium", "high", "critical")
        and 0.0 <= classification.get("confidence_score", -1) <= 1.0
    )


def route_ticket(classification: dict, prior_tickets: int) -> str:
    """The deterministic routing rule — always the same order, no reasoning loop."""
    if classification["severity"] in ("high", "critical"):
        return "priority_queue"
    if prior_tickets > 1:
        return "senior_agent_queue"
    return "standard_queue"
