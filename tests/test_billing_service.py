import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.billing_service import calculate_bill


def test_calculate_bill_with_late_fee():
    invoice = {"customer_id": "1042", "base_charge": 999, "days_since_bill": 20, "roaming_charges": 210}
    result = calculate_bill(invoice)
    assert result["tax"] == 179.82
    assert result["late_fee"] == 50
    assert result["total"] == 999 + 179.82 + 50 + 210


def test_calculate_bill_no_late_fee_within_grace_period():
    invoice = {"customer_id": "2087", "base_charge": 499, "days_since_bill": 5, "roaming_charges": 0}
    result = calculate_bill(invoice)
    assert result["late_fee"] == 0
    assert result["total"] == 499 + 89.82
