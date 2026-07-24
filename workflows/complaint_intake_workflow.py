"""
Module 3 — Complaint Intake-to-Ticket Workflow (BMAD Decision: Fixed AI Workflow).

Every complaint goes through the exact same sequence, in the exact same
order: classify (the one AI-assisted step) -> validate -> fetch account
history (deterministic) -> apply routing rule (deterministic) -> create
ticket. No step is optional or reordered by the model — this is what
separates a "Workflow" from an "Agent" (Module 4).
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

from workflows.intake_logic import classify_complaint, is_valid_classification, route_ticket

API_BASE = os.environ.get("MOCK_API_BASE", "http://localhost:5000")
HEADERS = {"Authorization": f"Bearer {os.environ.get('MOCK_API_TOKEN', 'demo-token-12345')}"}


def fetch_case_history(customer_id):
    r = requests.get(f"{API_BASE}/case-history/{customer_id}", headers=HEADERS)
    return r.json()


def create_ticket(customer_id, description, queue):
    r = requests.post(f"{API_BASE}/ticket", headers=HEADERS,
                       json={"customer_id": customer_id, "description": description, "queue": queue})
    return r.json()


def process_complaint_intake(customer_id, description):
    """The fixed sequence — no step is skipped or reordered."""
    classification = classify_complaint(description)                    # Step 1: AI-assisted classification
    if not is_valid_classification(classification):                     # Step 2: schema validation
        raise ValueError(f"Invalid classification output: {classification}")

    history = fetch_case_history(customer_id)                           # Step 3: deterministic API call
    queue = route_ticket(classification, history.get("prior_tickets", 0))  # Step 4: deterministic routing rule
    ticket = create_ticket(customer_id, description, queue)             # Step 5: deterministic ticket creation

    return {"classification": classification, "queue": queue, "ticket": ticket}


if __name__ == "__main__":
    result = process_complaint_intake("1042", "My internet has been down for 3 days")
    print(result)
