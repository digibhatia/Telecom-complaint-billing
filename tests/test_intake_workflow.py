import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from workflows.intake_logic import classify_complaint, is_valid_classification, route_ticket


def test_classify_network_outage_high_severity():
    assert classify_complaint("My internet has been down for 3 days")["severity"] == "high"


def test_is_valid_classification_true_for_well_formed():
    c = {"severity": "medium", "confidence_score": 0.9}
    assert is_valid_classification(c) is True


def test_is_valid_classification_false_for_bad_confidence():
    c = {"severity": "medium", "confidence_score": 1.5}
    assert is_valid_classification(c) is False


def test_route_high_severity_to_priority_queue():
    c = {"severity": "high", "confidence_score": 0.9}
    assert route_ticket(c, prior_tickets=0) == "priority_queue"


def test_route_repeat_customer_to_senior_agent_queue():
    """Even a medium-severity complaint routes to senior agents if the customer has multiple prior tickets."""
    c = {"severity": "medium", "confidence_score": 0.9}
    assert route_ticket(c, prior_tickets=2) == "senior_agent_queue"


def test_route_first_time_low_severity_to_standard_queue():
    c = {"severity": "medium", "confidence_score": 0.9}
    assert route_ticket(c, prior_tickets=0) == "standard_queue"
