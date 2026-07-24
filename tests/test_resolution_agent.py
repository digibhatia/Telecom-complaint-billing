import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.resolution_logic import classify_complaint, decide_escalation


def test_classify_network_outage_high_severity():
    assert classify_complaint("My internet has been down for 3 days")["severity"] == "high"


def test_decide_resolve_first_time_low_severity():
    c = {"severity": "medium", "confidence_score": 0.9}
    assert decide_escalation(c, prior_escalations=0) == "resolve"


def test_decide_escalation_overrides_severity_when_prior_escalations_exist():
    """The hard rule must win even when severity alone would say 'resolve'."""
    c = {"severity": "medium", "confidence_score": 0.9}
    assert decide_escalation(c, prior_escalations=1) == "escalate"


def test_decide_escalation_on_invalid_classification():
    c = {"severity": "medium", "confidence_score": 0.9}
    assert decide_escalation(c, prior_escalations=0, valid=False) == "escalate"
