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
