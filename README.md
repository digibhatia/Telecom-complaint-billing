# telecom-billing-complaint-platform

Working implementation of Case Study 1 — a telecom customer-care platform
spanning five modules, each landing on a different BMAD Model Strategy
decision, built and committed one module at a time.

## Modules

| # | Module | BMAD Decision | Location |
|---|---|---|---|
| 1 | Billing Calculation Engine | No-AI | `services/billing_service.py` |
| 2 | Billing Dispute Knowledge Assistant | RAG | `services/billing_faq_service.py` |
| 3 | Complaint Intake-to-Ticket Workflow | Fixed AI Workflow | `workflows/complaint_intake_workflow.py` |
| 4 | Complaint Resolution Assistant | Agentic | `agents/complaint_resolution_agent.py` |
| 5 | Cross-Channel Escalation Coordination | Multi-Agent | `agents/escalation_coordination_agents.py` |

## Setup

```
python -m venv venv
venv\Scripts\activate        (Windows)   |   source venv/bin/activate  (Mac/Linux)
pip install -r requirements.txt
cp .env.example .env          # then fill in your real OPENAI_API_KEY
python knowledge/build_index.py
```

## Running

Terminal 1:
```
python mock_api/app.py
```

Terminal 2 (pick any module):
```
python -m services.billing_service                     # Module 1 demo
python -m services.billing_faq_service                  # Module 2 demo
python -m workflows.complaint_intake_workflow            # Module 3 demo
python -m agents.complaint_resolution_agent              # Module 4 demo
python -m agents.escalation_coordination_agents          # Module 5 demo
```

## Tests (no API key or network needed)

```
pytest tests/ -v
```
18 tests across all 5 modules — the pure decision logic (billing math,
classification, routing rules, escalation rules, duplicate detection) is
separated from any LangGraph/AutoGen/ChromaDB/OpenAI dependency, so this
suite runs with nothing installed but Python and pytest itself.

## Why Each Module Landed on Its BMAD Decision

| Module | Decision | Why |
|---|---|---|
| 1. Billing Calculation | No-AI | Deterministic, audited, financial — no ambiguity to resolve |
| 2. Billing Dispute Assistant | RAG | Natural-language Q&A grounded in stable policy documents + Module 1's exact figures |
| 3. Complaint Intake | AI Workflow | One AI step (classification) inside an otherwise fixed sequence |
| 4. Complaint Resolution | Agentic | Genuine case-to-case reasoning a fixed workflow can't express |
| 5. Escalation Coordination | Multi-Agent | Genuinely separable roles needed during cross-channel spike events |

See `Case_Study_1_Telecom_Billing_Complaint_Platform.docx` for the full
BMAD walkthrough (prompts, pros/cons, tech stack and cloud comparisons)
this repo implements.
