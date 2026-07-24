"""
Pure logic for Module 5 (Cross-Channel Escalation Coordination), separated
from agents/escalation_coordination_agents.py (which imports autogen) so
it can be unit-tested without any framework or network dependency.
"""


def extract_region(text: str, known_regions: list) -> str:
    """Simplified region extraction — a real build would use NER or a lookup table."""
    text_lower = text.lower()
    for region in known_regions:
        if region.lower() in text_lower:
            return region
    return "unknown"


def is_same_underlying_issue(complaints: list, known_regions: list) -> bool:
    """
    Deterministic proxy for the Validator's duplicate-detection judgement:
    true if at least two of the channel complaints reference the same
    region. A real build would have an LLM compare summaries directly;
    this keeps the core decision logic unit-testable without an API call.
    """
    regions = [extract_region(c["text"], known_regions) for c in complaints]
    regions = [r for r in regions if r != "unknown"]
    if not regions:
        return False
    most_common = max(set(regions), key=regions.count)
    return regions.count(most_common) >= 2


def check_escalation_threshold(affected_count: int, threshold: int = 100) -> dict:
    """The hard rule — the Escalation agent only acts on this, never decides the threshold itself."""
    escalate = affected_count > threshold
    return {"escalate": escalate, "reason": "large-impact" if escalate else "within_normal_handling"}
