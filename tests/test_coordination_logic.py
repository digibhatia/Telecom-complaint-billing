import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents.coordination_logic import extract_region, is_same_underlying_issue, check_escalation_threshold

REGIONS = ["North-East-4", "West-2"]


def test_extract_region_finds_known_region():
    assert extract_region("Internet down in North-East-4", REGIONS) == "North-East-4"


def test_extract_region_returns_unknown_for_no_match():
    assert extract_region("My bill seems high this month", REGIONS) == "unknown"


def test_is_same_issue_true_when_two_channels_agree_on_region():
    complaints = [
        {"text": "Internet down in North-East-4"},
        {"text": "No signal in North-East-4 since morning"},
        {"text": "billing question, nothing regional"},
    ]
    assert is_same_underlying_issue(complaints, REGIONS) is True


def test_is_same_issue_false_when_regions_disagree():
    complaints = [
        {"text": "Internet down in North-East-4"},
        {"text": "Slow speeds in West-2"},
    ]
    assert is_same_underlying_issue(complaints, REGIONS) is False


def test_escalation_threshold_triggers_above_limit():
    result = check_escalation_threshold(150, threshold=100)
    assert result["escalate"] is True
    assert result["reason"] == "large-impact"


def test_escalation_threshold_does_not_trigger_below_limit():
    result = check_escalation_threshold(50, threshold=100)
    assert result["escalate"] is False
