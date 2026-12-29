# FinCouncil

A multi-agent AI committee that reviews investment and procurement proposals and
produces a structured decision memo.

## Overview

Reviewing a purchase proposal takes several kinds of expertise: policy compliance,
financial analysis and market research. FinCouncil gives each one to a specialist
agent, coordinated by a supervisor. Financial calculations and sign-off rules run
in plain Python, not in the language model.

## Architecture

```mermaid
flowchart TD
    P[Proposal] --> S[Supervisor: council_chair]
    S <--> C[compliance_auditor]
    S <--> Q[quant_analyst]
    S <--> M[market_researcher]
    C --> T1[check_policy<br/>policies.json]
    Q --> T2[calculate_financials<br/>core/rules.py]
    M --> T3[search_web<br/>DuckDuckGo]
    S --> R[Structured memo draft]
    R --> G[Deterministic rules:<br/>DoA tier and sign-off]
    G --> D[DecisionMemo + agent trace]
```

## Agents

| Agent | Role | Tool |
|---|---|---|
| `council_chair` | Delegates to the specialists and writes the summary | handoffs |
| `compliance_auditor` | Checks the proposal against policies and regulations | `check_policy` |
| `quant_analyst` | Computes ROI, NPV and payback period | `calculate_financials` |
| `market_researcher` | Searches the web for vendor information | `search_web` |

## Workflow

1. A case is loaded from `data/sample_cases.json` and validated as `ProposalInput`.
2. The supervisor hands off to each specialist.
3. If a specialist has not reported, the supervisor is asked again. A warning is
   printed if a report is still missing.
4. The committee summary is converted into a `DecisionMemo`.
5. Python rules set the approval tier and whether human sign-off is required.
6. The agent trace and the memo are printed. LangSmith tracing is optional.

## Business rules

| Amount (USD) | Approval tier |
|---|---|
| Up to 25,000 | Tier 1: Department Manager |
| Up to 100,000 | Tier 2: Chief Financial Officer |
| Above 100,000 | Tier 3: CEO and Investment Committee |

Human sign-off is required when the amount exceeds 100,000, the risk level is HIGH,
or the decision is REJECT or ESCALATE. NPV uses a 10% discount rate.

## Project structure

```
.
├── agents/
│   ├── supervisor.py    # Supervisor graph and run_council()
│   ├── workers.py       # Three specialist agents
│   └── tools.py         # Policy search, financials, web search
├── core/
│   ├── models.py        # Pydantic data models
│   └── rules.py         # Deterministic business rules
├── infra/
│   ├── config.py        # Settings from .env
│   └── llm.py           # Groq client and LangSmith setup
├── data/
│   ├── policies.json
│   └── sample_cases.json
├── main.py              # Command-line entry point
├── pyproject.toml
├── Dockerfile
└── docker-compose.yml
```

## Tech stack

Python, LangChain, LangGraph (Supervisor), Groq, Pydantic, DuckDuckGo search,
LangSmith, Docker.

## Setup

Copy `.env.example` to `.env` and set your values, including `GROQ_API_KEY`.
Write each line as `NAME=value`, with no spaces or quotes.

### Run locally (Windows PowerShell)

```powershell
python -m venv air
air\Scripts\activate
python -m pip install .
python main.py --case 0
```

### Run with Docker

```powershell
docker build -t fincouncil:v1 .
docker run --rm --env-file .env fincouncil:v1 --case 0
```

Or with Docker Compose:

```powershell
docker compose up --build
```

## Sample cases

| `--case` | Proposal | Amount (USD) |
|---|---|---|
| 0 | CSRD & IFRS S2 Compliance Automation Platform | 120,000 |
| 1 | Team BI & Variance Dashboard Add-on | 18,000 |
| 2 | Unverified AI Trading Signal Vendor | 65,000 |

## Example result (case 0)

| Field | Value |
|---|---|
| Decision | APPROVE_WITH_CONDITIONS |
| Risk level | MEDIUM |
| Approval tier | Tier 3 |
| ROI | 112.5% |
| NPV | $91,382 |
| Payback | about 17 months |
| Human review | Required |

The wording of the output can differ between runs.

## Limitations

- Market findings can contain unsupported or mixed-up claims, such as details from
  similarly named companies. Verify them against the source links.
- Policies and cases are sample data for demonstration, not legal or financial advice.
- The output supports a human decision and does not replace it.
