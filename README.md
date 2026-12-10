
# Builder Track 2027 | GTM, RevOps & AI Engineering

[![Python and JavaScript Tests](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-316_passing_tests-success)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI-2088FF?logo=githubactions&logoColor=white)
![HubSpot](https://img.shields.io/badge/HubSpot-CRM-FF7A59?logo=hubspot&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)

## About me

I'm Kartikey Jain — a commercial operator who builds.

My background spans B2B technology, strategic partnerships,
revenue operations, customer success and business transformatio across healthcare,hospitality,co-working, professional services,
complemented by an MBA from TIAS School for Business and Society
in the Netherlands.

Having worked on enterprise integrations, customer onboarding,
commercial automation and revenue growth, I became increasingly
interested in building the systems behind those processes.

This repository documents my transition towards GTM Engineering,
AI Engineering and technical customer deployment — combining
commercial problem-solving with hands-on software development.

I build, test, operate and document AI-assisted prototypes inspired
by real business problems.

---

## Portfolio at a glance

| Metric | Verified evidence |
|---|---:|
| Passing Python tests | 316 |
| FastAPI service tests | 201 |
| Implemented REST endpoints | 10 |
| CRM intelligence targeted tests | 85 |
| GitHub CI jobs passing | 3/3 |
| Clay companies researched | 20 |
| HubSpot practical labs completed | 15/16 |

Python test counts verified locally on December 10, 2026.

[Latest verified CI run](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/48435033404)

---

## Selected projects

### 01. Customer Onboarding & Health Engine

**FastAPI · Python · Pydantic · REST APIs · Webhooks · Pytest**

An event-driven customer onboarding and post-sales automation
prototype that converts a simulated closed deal into an
actionable customer onboarding plan.

#### Business problem

Sales-to-Customer-Success handovers are often fragmented.
Onboarding tasks are created manually, customer risks are
identified late, and revenue leaders lack portfolio-level
visibility into operational blockers.

#### Implemented capabilities

- 10 REST API endpoints with interactive Swagger documentation.
- Automated six-task, 14-day customer onboarding plans.
- Explainable customer health scoring on a 0–100 scale.
- Prioritised recommendations for Customer Success Managers.
- Portfolio-level health and contract-value reporting.
- HMAC-SHA256 authenticated simulated CRM webhooks.
- Idempotent deal processing to prevent duplicate customers.
- Input validation using Pydantic.
- Thread-safe operations and atomic JSON persistence.
- Automated regression tests and continuous integration.

#### Architecture

```mermaid
flowchart TD
    A[Simulated CRM Event] --> B[Webhook Authentication]
    B --> C[FastAPI Service]
    C --> D[Customer Onboarding]
    D --> E[Health Scoring]
    E --> F[Recommended Actions]
    E --> G[Portfolio Intelligence]
    C --> H[JSON Persistence]
```

#### Engineering evidence

- 201 automated FastAPI service tests.
- Personally operated end-to-end demonstration in Terminal
  and Swagger.
- Automated code review and regression remediation.
- Passing GitHub Actions CI.

#### Demonstration results

| Metric | Fictional portfolio |
|---|---:|
| Customers | 3 |
| Total contract value | $144,000 |
| At-risk contract value | $36,000 |
| Average health score | 76.67 |
| Overdue tasks | 5 |
| Blocked tasks | 1 |

These figures demonstrate application behaviour using fictional
data; they do not represent real customer outcomes.

[Source code](./customer-onboarding-engine/) |
[Product README](./customer-onboarding-engine/README.md) |
[PRD](./customer-onboarding-engine/PRD.md) |
[PDR](./customer-onboarding-engine/PDR.md) |
[Product demo](./customer-onboarding-engine/DEMO.md)

---

### 02. CRM Intelligence Assistant

**Python · CSV · Data Quality · Business Logic · Pytest**

A collection of reusable CRM intelligence components designed
to improve data quality, lead qualification and operational
visibility.

#### Implemented capabilities

- CSV schema and lead-score validation.
- Case-insensitive company deduplication.
- First-record, highest-score and last-record strategies.
- Configurable lead qualification thresholds.
- Domain normalisation and malformed-domain handling.
- CRM ownership and follow-up coverage calculations.
- Mandatory-field completeness reporting.
- Corrective-action recommendations.
- Modular CSV loading, KPI calculation and reporting.
- HTTP request, JSON parsing and API failure-handling exercises.

#### Default qualification logic

| Lead score | Classification |
|---|---|
| 80–100 | Priority |
| 50–79 | Manual review |
| 0–49 | Disqualified |

#### Verified demonstration results

| CRM validation metric | Result |
|---|---:|
| Input records | 7 |
| Validated unique leads | 4 |
| Priority leads | 3 |
| Manual review | 1 |
| Invalid scores | 1 |
| Duplicate records | 1 |
| Missing company names | 1 |

| CRM health metric | Result |
|---|---:|
| Sample CRM records | 5 |
| Ownership coverage | 60% |
| Follow-up coverage | 60% |
| Data completeness | 40% |

The validation and dashboard demonstrations use separate
synthetic datasets.

#### Automated testing

| Component | Passing tests |
|---|---:|
| CRM validation and classification | 37 |
| Domain normalisation | 33 |
| CRM health dashboard | 11 |
| API client | 4 |
| Total | 85 |

A future read-only `/crm/summary` API has been designed.
The endpoint has not yet been implemented.

The current components are independently testable but are
not yet connected into a single automated pipeline.

[Project documentation](./learning/CRM_INTELLIGENCE_README.md) |
[CSV processing](./learning/csv_lead_reader.py) |
[Domain normalisation](./learning/domain_normalizer.py) |
[CRM dashboard](./customer-onboarding-engine/crm_health_dashboard.py) |
[Future API design](./learning/crm-summary-api-design.md)

---

### 03. B2B ICP Scoring Engine

**Python · Lead Qualification · GTM Engineering · CSV**

A deterministic lead scoring prototype that translates an
Ideal Customer Profile into reusable qualification logic.

#### Implemented capabilities

- Configurable 0–100 lead scoring.
- Weighted qualification criteria.
- Priority classification.
- Structured CSV processing and export.
- Automated testing.

**Repository evidence:** 20 passing Python tests.

A separate open-source version extends the project with
additional validation and testing.

[Source code](./icp-scoring-engine/) |
[Open-source ICP scoring project](https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer)

---

### 04. Signal-Based GTM Intelligence

**Clay · Claygent · JavaScript · Structured Research**

A research-driven GTM prototype exploring how account
intelligence can support prospect qualification and
prioritisation.

#### Implemented workflow

```mermaid
flowchart LR
    A[Account Discovery] --> B[Company Research]
    B --> C[Buying Signals]
    C --> D[Deterministic Scoring]
    D --> E[Contact Discovery]
    E --> F[Human Review]
```

#### Capabilities explored

- ICP definition and firmographic segmentation.
- AI-assisted company research.
- Structured buying-signal extraction.
- Deterministic scoring and prioritisation.
- Conditional decision-maker discovery.
- Contact enrichment and manual verification.
- Missing-data handling and research QA.
- Clay credit and action management.

#### Latest Clay experiment

| Metric | Result |
|---|---:|
| Accounts processed | 20 |
| Structural signal QA | 20/20 |
| High-priority accounts | 1 |
| Medium-priority accounts | 1 |
| Accounts requiring manual review | 8 |
| Disqualified accounts | 10 |
| Decision-makers manually verified | 2 |
| Contacts ready for human review | 2 |

Workspace consumption during the observed experiment window:
9.4 data credits and 16 actions. These are aggregate balance
changes, not individually attributed enrichment costs.

This is a research prototype, not a live outbound campaign.

Structural QA does not establish the factual accuracy of
every research claim. Full source verification and the
missing-contact fallback test remain outstanding.

[Prototype documentation](./signal-gtm-engine/README.md) |
[JavaScript scoring tests](./signal-gtm-engine/scoring_logic.test.js)

---

### 05. HubSpot CRM Transformation & Automation

**HubSpot · RevOps · CRM Governance · Human-in-the-loop**

A practical CRM transformation learning sprint focused on
responsible automation, customer lifecycle management
and commercial operations.

#### Areas explored

- CRM architecture and lifecycle governance.
- Lead qualification and prioritisation.
- AI-assisted prospect research.
- Data quality and ownership management.
- Human-review workflow design.
- Exception handling and escalation.
- CRM adoption and operational reporting.
- Enterprise CRM audit and transformation planning.

#### Workflow demonstration

A draft HubSpot workflow was tested on a synthetic company
using four qualification scenarios.

| Input | Expected outcome |
|---|---|
| Score 100 | Priority review task |
| Score 75 | Research and qualification task |
| Score 25 | No follow-up task |
| Missing score | Investigation task |

All four manual workflow scenarios produced their expected
outcomes.

The workflow remains unpublished. Automatic enrolment and
a technically enforced approval gate have not been validated.

#### Consulting case study

A fictional 30-day CRM audit and rebuild proposal covering
governance, automation, adoption, operational priorities
and success metrics.

[30-day CRM audit and rebuild](./learning/hubspot-ai/30-day-crm-audit-rebuild.md) |
[CRM adoption scorecard](./customer-onboarding-engine/hubspot_adoption_scorecard.md)

---

## Engineering toolkit

| Area | Technologies and practices |
|---|---|
| Programming | Python, JavaScript |
| API development | FastAPI, REST, JSON, HTTP, Pydantic |
| API tooling | Postman, requests, Swagger, curl |
| Data processing | CSV, validation, deduplication, normalisation |
| Testing | Pytest, regression tests, mocked requests, parameterisation |
| Version control | Git, GitHub, feature branches, pull requests |
| CI | GitHub Actions |
| CRM and GTM | HubSpot, Clay, Claygent |
| Security foundations | HMAC authentication, input validation, idempotency |
| AI-assisted development | Claude Code, Cursor, ChatGPT |
| Product development | PRDs, technical design, business requirements, roadmaps |

---

## Automated testing and continuous integration

Verified locally on December 10, 2026.

| Test suite | Passing tests |
|---|---:|
| Customer onboarding and CRM dashboard | 222 |
| CSV validation and classification | 37 |
| Domain normalisation | 33 |
| ICP scoring engine | 20 |
| API client | 4 |
| **Total Python tests** | **316** |

JavaScript signal-scoring assertions also pass.

The Customer Onboarding and CRM Dashboard suite includes
201 FastAPI service tests, 11 CRM dashboard tests and
10 earlier learning-script tests.

Tests cover:

- Invalid and malformed input.
- Classification boundaries.
- Configurable thresholds.
- Duplicate records.
- Missing CRM fields.
- API timeouts and malformed JSON.
- Webhook authentication.
- Idempotent event processing.
- Concurrent operations.
- Storage failure.
- CSV path precedence.
- Business-logic regressions.

GitHub Actions runs three jobs:

1. Python component tests.
2. Customer onboarding backend tests.
3. JavaScript signal-scoring tests.

[CI workflow](./.github/workflows/python-tests.yml) |
[Verified CI run](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/48435033404)

Two non-blocking third-party dependency deprecation
warnings remain in the onboarding test output.

---

## Engineering development history

| Pull request | Development focus |
|---|---|
| [PR #9](https://github.com/kartikeyj94-maker/builder-track-2027/pull/9) | Customer onboarding API development |
| [PR #10](https://github.com/kartikeyj94-maker/builder-track-2027/pull/10) | Code review and reliability improvements |
| [PR #11](https://github.com/kartikeyj94-maker/builder-track-2027/pull/11) | API portfolio evidence and repository hygiene |
| [PR #12](https://github.com/kartikeyj94-maker/builder-track-2027/pull/12) | CSV validation and API foundations |
| [PR #13](https://github.com/kartikeyj94-maker/builder-track-2027/pull/13) | CRM deduplication |
| [PR #14](https://github.com/kartikeyj94-maker/builder-track-2027/pull/14) | Configurable classification and CRM summary design |
| [PR #15](https://github.com/kartikeyj94-maker/builder-track-2027/pull/15) | Threshold validation regression fix |
| [PR #16](https://github.com/kartikeyj94-maker/builder-track-2027/pull/16) | Domain normalisation and dashboard modularisation |

Automated Proofline reviews have informed multiple
regression fixes, including threshold validation,
webhook reliability and CSV path precedence.

Review findings are addressed through code inspection,
automated tests and documented pull-request remediation.
A resolved GitHub review thread does not necessarily
represent a new automated reviewer confirmation.

---

## Getting started

### Requirements

- Python 3.13
- Node.js 22
- Git

### Clone and install

```bash
git clone https://github.com/kartikeyj94-maker/builder-track-2027.git
cd builder-track-2027

python3.13 -m venv .venv
source .venv/bin/activate

python -m pip install -r customer-onboarding-engine/requirements.txt
python -m pip install -r learning/api-fundamentals/requirements.txt
```

### Run CRM intelligence demonstrations

```bash
python learning/csv_lead_reader.py
python customer-onboarding-engine/crm_health_dashboard.py
```

### Run the automated tests

```bash
(cd customer-onboarding-engine && python -m pytest -q)

(cd icp-scoring-engine && python -m pytest test_icp_scorer.py -q)

(cd learning && python -m pytest test_csv_lead_reader.py test_domain_normalizer.py -q)

python -m pytest learning/api-fundamentals/test_first_api_call.py -q

(cd signal-gtm-engine && node scoring_logic.test.js)
```

### Run the onboarding API

```bash
cd customer-onboarding-engine

python -m uvicorn app.main:app --reload
```

Interactive API documentation:

http://127.0.0.1:8000/docs

Follow the [product setup instructions](./customer-onboarding-engine/README.md#10-local-installation-and-setup)
for webhook-secret configuration and the
[isolated demo instructions](./customer-onboarding-engine/DEMO.md)
for a clean demonstration environment.

---

## Builder Track 2027 roadmap

A structured 450-hour development programme spanning
November 2026 to April 2027.

The curriculum is organised around three flagship projects.

| Flagship | Focus | Status |
|---|---|---|
| P1 — RevOps Automation Engine | CRM intelligence, automation, onboarding and data quality | In development |
| P2 — AI Lead Qualification & Routing Agent | LLM APIs, structured outputs, tool calling, routing, evaluation | Foundations established |
| P3 — Enterprise CRM Onboarding & AI Transformation | Deployment strategy, CRM governance, implementation and adoption | In development |

Supporting prototypes and learning exercises contribute
to these three flagship projects.

### Upcoming capabilities

- Read-only CRM summary APIs.
- Live CRM API integrations.
- LLM-powered qualification and structured outputs.
- AI agents and tool calling.
- Human-in-the-loop approval systems.
- Model evaluation, cost and latency monitoring.
- Database-backed persistence.
- Docker and cloud deployment.
- Retrieval and knowledge-grounded AI workflows.

These are roadmap objectives, not claims of currently
implemented capabilities.

[Learning log](./LEARNING_LOG.md) |
[Week 4 portfolio audit](./PORTFOLIO_AUDIT_W04.md)

---

## Development approach and project integrity

I use AI coding assistants as development collaborators,
while progressively strengthening my ability to understand,
modify, test and debug software independently.

This portfolio distinguishes between:

- AI-assisted and mentor-guided implementation.
- Personally operated demonstrations.
- Automated test and CI evidence.
- Independently assessed technical proficiency.

Independent coding proficiency remains under development.

### Scope and limitations

- Python CRM and onboarding demonstrations use synthetic
  or fictional data.
- Some Clay research uses publicly available real-company data.
- The onboarding API uses deterministic business logic,
  not machine learning or LLM-powered scoring.
- The CRM webhook is simulated and is not a live vendor
  integration.
- The Python, HubSpot and Clay prototypes are not yet
  connected into one production system.
- No live outreach campaigns, production deployments,
  customer outcomes or commercial impact are claimed.
- Real company and product names do not imply affiliation,
  employment or endorsement.

---

## Professional interests

- GTM Engineering
- Revenue Operations and Automation
- AI Engineering
- Forward Deployed Engineering
- Technical Customer Deployment
- Enterprise Implementation
- B2B Product Development

I'm particularly interested in early-stage and scaling
technology companies where commercial understanding,
customer empathy and technical execution intersect.

## Connect

[LinkedIn](https://www.linkedin.com/in/kartikeyjain94/) |
[GitHub](https://github.com/kartikeyj94-maker)

**Commercial operator. Technical builder. Continuous learner.**
