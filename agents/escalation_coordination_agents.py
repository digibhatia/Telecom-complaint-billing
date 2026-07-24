"""
Module 5 — Cross-Channel Escalation Coordination (BMAD Decision: Multi-Agent).

Five roles genuinely earning their place: Planner directs three parallel
Retrievers (one per channel), Validator decides whether the channel
complaints describe the same underlying issue, Escalation applies a hard,
code-enforced impact threshold, and Reporting creates the unified case
record. The escalation threshold is enforced by
agents.coordination_logic.check_escalation_threshold, not by any agent's
own judgement.
"""

import os
import requests
import autogen
from dotenv import load_dotenv

from agents.coordination_logic import is_same_underlying_issue, check_escalation_threshold

load_dotenv()

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
API_BASE = os.environ.get("MOCK_API_BASE", "http://localhost:5000")
API_TOKEN = os.environ.get("MOCK_API_TOKEN", "demo-token-12345")
HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}
KNOWN_REGIONS = ["North-East-4", "West-2"]

llm_config = {"config_list": [{"model": "gpt-4o", "api_key": OPENAI_API_KEY}]}


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------
def get_chat_complaints() -> list:
    """Fetch recent complaints from the chat channel."""
    return requests.get(f"{API_BASE}/channel-complaints/chat", headers=HEADERS).json()


def get_email_complaints() -> list:
    """Fetch recent complaints from the email channel."""
    return requests.get(f"{API_BASE}/channel-complaints/email", headers=HEADERS).json()


def get_social_complaints() -> list:
    """Fetch recent complaints from the social media channel."""
    return requests.get(f"{API_BASE}/channel-complaints/social", headers=HEADERS).json()


def check_same_issue(all_complaints: list) -> dict:
    """Decide whether the gathered channel complaints describe the same underlying issue."""
    return {"same_issue": is_same_underlying_issue(all_complaints, KNOWN_REGIONS)}


def check_escalation(affected_count: int) -> dict:
    """Hard-coded impact threshold — the Escalation agent only acts on this result."""
    return check_escalation_threshold(affected_count)


def create_unified_case(region: str, source_complaint_ids: list) -> dict:
    """Log the unified case record covering all merged channel complaints."""
    return requests.post(f"{API_BASE}/unified-case", headers=HEADERS,
                          json={"region": region, "source_complaints": source_complaint_ids}).json()


# ---------------------------------------------------------------------------
# Agents
# ---------------------------------------------------------------------------
planner = autogen.AssistantAgent(
    name="Planner",
    system_message="You are the Planner. Direct the three Retriever calls (chat, email, social), then hand "
                    "off to the Validator. Do not draft or decide anything yourself.",
    llm_config=llm_config,
)

retriever = autogen.AssistantAgent(
    name="Retriever",
    system_message="You are the Retriever. Call get_chat_complaints, get_email_complaints, and "
                    "get_social_complaints. Never state a complaint that did not come from a tool call.",
    llm_config=llm_config,
)

validator = autogen.AssistantAgent(
    name="Validator",
    system_message="You are the Validator. Call check_same_issue with all gathered complaints. Report "
                    "clearly whether they describe the same underlying issue, with your reasoning.",
    llm_config=llm_config,
)

escalation_agent = autogen.AssistantAgent(
    name="EscalationAgent",
    system_message="You are the Escalation agent. If the Validator confirms a shared issue, call "
                    "check_escalation with the real affected customer count. If it returns escalate=True, "
                    "report that this has been flagged for a human NOC supervisor. You do not decide the "
                    "threshold yourself.",
    llm_config=llm_config,
)

reporting_agent = autogen.AssistantAgent(
    name="ReportingAgent",
    system_message="You are the Reporting agent. Once the Validator and Escalation steps are complete, "
                    "call create_unified_case with the region and the source complaint IDs, then summarize "
                    "the outcome in one sentence.",
    llm_config=llm_config,
)

tool_executor = autogen.UserProxyAgent(
    name="ToolExecutor", human_input_mode="NEVER", code_execution_config=False
)


def _register_tools():
    for fn, owner in [
        (get_chat_complaints, retriever), (get_email_complaints, retriever), (get_social_complaints, retriever),
        (check_same_issue, validator),
        (check_escalation, escalation_agent),
        (create_unified_case, reporting_agent),
    ]:
        autogen.register_function(fn, caller=owner, executor=tool_executor, description=fn.__doc__ or fn.__name__)


def run_escalation_coordination():
    _register_tools()
    groupchat = autogen.GroupChat(
        agents=[planner, retriever, validator, escalation_agent, reporting_agent, tool_executor],
        messages=[], max_round=16,
    )
    manager = autogen.GroupChatManager(groupchat=groupchat, llm_config=llm_config)
    tool_executor.initiate_chat(
        manager,
        message="Check chat, email, and social channels for related complaints, determine if they "
                 "describe the same underlying issue, check whether the impact justifies escalation, "
                 "and log a unified case."
    )


if __name__ == "__main__":
    run_escalation_coordination()
