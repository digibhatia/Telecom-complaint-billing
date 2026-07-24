"""
Module 4 — Complaint Resolution Assistant (BMAD Decision: Agentic).

A bounded LangGraph graph, not a fully open-ended loop: Planner ->
Classifier -> Retriever -> Validator -> (hard-rule decision) ->
Escalate | Resolve -> Notify. The escalation threshold is enforced by
agents.resolution_logic.decide_escalation, not by any node's own
judgement.
"""

import os
from typing import TypedDict, Optional

import requests
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END

from agents.resolution_logic import classify_complaint, decide_escalation

load_dotenv()

API_BASE = os.environ.get("MOCK_API_BASE", "http://localhost:5000")
HEADERS = {"Authorization": f"Bearer {os.environ.get('MOCK_API_TOKEN', 'demo-token-12345')}"}


class ComplaintState(TypedDict):
    customer_id: str
    description: str
    account: Optional[dict]
    classification: Optional[dict]
    valid: bool
    escalate: bool
    response: Optional[str]


def planner_node(state: ComplaintState) -> ComplaintState:
    if not state.get("customer_id") or not state.get("description"):
        raise ValueError("Planner: missing customer_id or description")
    return state


def classifier_node(state: ComplaintState) -> ComplaintState:
    state["classification"] = classify_complaint(state["description"])
    return state


def retriever_node(state: ComplaintState) -> ComplaintState:
    r = requests.get(f"{API_BASE}/account/{state['customer_id']}", headers=HEADERS)
    state["account"] = r.json()
    return state


def validator_node(state: ComplaintState) -> ComplaintState:
    c = state["classification"]
    state["valid"] = c is not None and c.get("severity") in ("low", "medium", "high", "critical")
    return state


def decide_node(state: ComplaintState) -> str:
    prior = state["account"].get("prior_escalations", 0) if state["account"] else 0
    return decide_escalation(state["classification"], prior, state["valid"])


def escalate_node(state: ComplaintState) -> ComplaintState:
    r = requests.post(f"{API_BASE}/escalate", headers=HEADERS,
                       json={"customer_id": state["customer_id"], "reason": state["classification"]})
    state["escalate"] = True
    state["response"] = f"Escalated to a supervisor. Reference: {r.json()['escalation_id']}"
    return state


def resolve_node(state: ComplaintState) -> ComplaintState:
    r = requests.post(f"{API_BASE}/ticket", headers=HEADERS,
                       json={"customer_id": state["customer_id"], "description": state["description"]})
    state["escalate"] = False
    state["response"] = f"Logged as {r.json()['ticket_id']} — we'll follow up."
    return state


def build_graph():
    graph = StateGraph(ComplaintState)
    graph.add_node("planner", planner_node)
    graph.add_node("classifier", classifier_node)
    graph.add_node("retriever", retriever_node)
    graph.add_node("validator", validator_node)
    graph.add_node("escalate", escalate_node)
    graph.add_node("resolve", resolve_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "classifier")
    graph.add_edge("classifier", "retriever")
    graph.add_edge("retriever", "validator")
    graph.add_conditional_edges("validator", decide_node, {"escalate": "escalate", "resolve": "resolve"})
    graph.add_edge("escalate", END)
    graph.add_edge("resolve", END)
    return graph.compile()


if __name__ == "__main__":
    app_graph = build_graph()
    result = app_graph.invoke({
        "customer_id": "1042", "description": "My bill doubled and nobody explained why",
        "account": None, "classification": None, "valid": False, "escalate": False, "response": None,
    })
    print(result["response"])
