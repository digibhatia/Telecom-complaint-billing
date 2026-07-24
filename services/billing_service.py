"""
Module 1 — Billing Calculation Engine (BMAD Decision: No-AI).

Deterministic, auditable, financial. Per Case Study 1's BMAD analysis:
no AI belongs here, permanently — this is not a temporary boundary to be
revisited as models improve.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

LATE_FEE_FLAT = 50
TAX_RATE = 0.18
API_BASE = os.environ.get("MOCK_API_BASE", "http://localhost:5000")
HEADERS = {"Authorization": f"Bearer {os.environ.get('MOCK_API_TOKEN', 'demo-token-12345')}"}


def calculate_tax(invoice):
    return round(invoice["base_charge"] * TAX_RATE, 2)


def calculate_late_fee(invoice):
    return LATE_FEE_FLAT if invoice["days_since_bill"] > 15 else 0


def calculate_bill(invoice):
    """Pure function — no network call — so this is trivially unit-testable."""
    tax = calculate_tax(invoice)
    late_fee = calculate_late_fee(invoice)
    total = invoice["base_charge"] + tax + late_fee + invoice["roaming_charges"]
    return {
        "customer_id": invoice["customer_id"],
        "base_charge": invoice["base_charge"],
        "tax": tax,
        "late_fee": late_fee,
        "roaming_charges": invoice["roaming_charges"],
        "total": total,
    }


def get_bill_for_customer(customer_id):
    """Fetches the real invoice, then applies the pure deterministic calculation."""
    r = requests.get(f"{API_BASE}/invoice/{customer_id}", headers=HEADERS)
    invoice = r.json()
    if "error" in invoice:
        return None
    return calculate_bill(invoice)


if __name__ == "__main__":
    for customer_id in ("1042", "2087"):
        print(customer_id, "->", get_bill_for_customer(customer_id))
