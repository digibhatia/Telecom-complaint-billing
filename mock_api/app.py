"""
Consolidated mock API for the Telecom Billing & Complaint Resolution Platform
(Case Study 1). Covers all five modules so this repo is self-contained.
"""

from flask import Flask, request, jsonify

app = Flask(__name__)
VALID_TOKEN = "demo-token-12345"


def check_auth():
    return request.headers.get("Authorization", "") == f"Bearer {VALID_TOKEN}"


def unauthorized():
    return jsonify({"error": "unauthorized"}), 401


# ---------------------------------------------------------------------------
# Module 1 — Billing Calculation (invoices)
# ---------------------------------------------------------------------------
INVOICES = {
    "1042": {"customer_id": "1042", "base_charge": 999, "days_since_bill": 20, "roaming_charges": 210},
    "2087": {"customer_id": "2087", "base_charge": 499, "days_since_bill": 5, "roaming_charges": 0},
}


@app.route("/invoice/<customer_id>", methods=["GET"])
def get_invoice(customer_id):
    if not check_auth():
        return unauthorized()
    return jsonify(INVOICES.get(customer_id, {"error": "not found"}))


# ---------------------------------------------------------------------------
# Module 2/3/4 — Customer accounts (plan, prior escalations, region)
# ---------------------------------------------------------------------------
ACCOUNTS = {
    "1042": {"customer_id": "1042", "plan": "Unlimited Plus", "prior_escalations": 1, "region": "North-East-4"},
    "2087": {"customer_id": "2087", "plan": "Basic 20GB", "prior_escalations": 0, "region": "West-2"},
}


@app.route("/account/<customer_id>", methods=["GET"])
def get_account(customer_id):
    if not check_auth():
        return unauthorized()
    return jsonify(ACCOUNTS.get(customer_id, {"error": "not found"}))


# ---------------------------------------------------------------------------
# Module 3/4 — Case history + tickets + escalation
# ---------------------------------------------------------------------------
CASE_HISTORY = {
    "1042": {"customer_id": "1042", "prior_tickets": 2},
    "2087": {"customer_id": "2087", "prior_tickets": 0},
}

_next_ticket_id = 8000
_next_escalation_id = 4000


@app.route("/case-history/<customer_id>", methods=["GET"])
def get_case_history(customer_id):
    if not check_auth():
        return unauthorized()
    return jsonify(CASE_HISTORY.get(customer_id, {"error": "not found"}))


@app.route("/ticket", methods=["POST"])
def create_ticket():
    if not check_auth():
        return unauthorized()
    global _next_ticket_id
    _next_ticket_id += 1
    return jsonify({"ticket_id": f"TCK-{_next_ticket_id}", "status": "created", "details": request.json})


@app.route("/escalate", methods=["POST"])
def escalate():
    if not check_auth():
        return unauthorized()
    global _next_escalation_id
    _next_escalation_id += 1
    return jsonify({"escalation_id": f"ESC-{_next_escalation_id}",
                     "status": "queued_for_supervisor", "details": request.json})


# ---------------------------------------------------------------------------
# Module 5 — Per-channel complaints (chat, email, social) + unified case log
# ---------------------------------------------------------------------------
CHANNEL_COMPLAINTS = {
    "chat": [
        {"complaint_id": "CHAT-1", "customer_id": "1042", "text": "My internet has been down for an hour in North-East-4", "timestamp": "2026-07-24T09:01:00Z"},
    ],
    "email": [
        {"complaint_id": "EMAIL-1", "customer_id": "3050", "text": "No network signal in North-East-4 since this morning", "timestamp": "2026-07-24T09:03:00Z"},
    ],
    "social": [
        {"complaint_id": "SOC-1", "customer_id": "unknown", "text": "@TelecomCo down again in North-East-4, unacceptable", "timestamp": "2026-07-24T09:05:00Z"},
    ],
}

UNIFIED_CASES = []
_next_case_id = 3000


@app.route("/channel-complaints/<channel>", methods=["GET"])
def get_channel_complaints(channel):
    if not check_auth():
        return unauthorized()
    return jsonify(CHANNEL_COMPLAINTS.get(channel, []))


@app.route("/unified-case", methods=["POST"])
def create_unified_case():
    if not check_auth():
        return unauthorized()
    global _next_case_id
    _next_case_id += 1
    entry = {"case_id": f"CASE-{_next_case_id}", **request.json}
    UNIFIED_CASES.append(entry)
    return jsonify(entry)


@app.route("/unified-case-log", methods=["GET"])
def get_unified_case_log():
    if not check_auth():
        return unauthorized()
    return jsonify(UNIFIED_CASES)


if __name__ == "__main__":
    app.run(port=5000, debug=True)
