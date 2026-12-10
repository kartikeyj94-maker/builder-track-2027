
# Builder Track 2027 | GTM, RevOps & AI Engineering

[![Python and JavaScript Tests](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-478_locally_verified_tests-success)
![HubSpot](https://img.shields.io/badge/HubSpot-REST_API-FF7A59?logo=hubspot&logoColor=white)
![Clay](https://img.shields.io/badge/Clay-CLI_and_OAuth-7655D6)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI-2088FF?logo=githubactions&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)

## About me

I'm Kartikey Jain — a commercial operator who builds.

My background spans B2B technology, strategic partnerships,
revenue operations, customer success and business transformation
across healthcare, hospitality, flexible workspaces and
professional services, complemented by an MBA from TIAS School
for Business and Society in the Netherlands.

Having managed enterprise partnerships, coordinated API
integrations and automated commercial operations, I became
increasingly interested in building the systems behind those
processes myself.

Builder Track 2027 documents that transition: from operating
commercial systems to designing, integrating, testing and
building them.

My work sits at the intersection of three disciplines:

- **GTM and Revenue Engineering:** commercial intelligence,
  CRM automation, lead qualification and revenue infrastructure.
- **Enterprise AI and Technical Delivery:** API integrations,
  customer deployment, AI-assisted workflows and implementation.
- **B2B Product Development:** translating customer problems
  into requirements, prototypes and testable solutions.

I build AI-assisted software prototypes inspired by real
commercial problems, with an emphasis on reliability,
explainability and responsible automation.

---

## Portfolio at a glance

| Metric | Verified evidence |
|---|---:|
| Cumulative locally verified Python tests | 478 |
| CRM integration regression tests | 162 |
| FastAPI service tests | 201 |
| Implemented REST endpoints | 10 |
| CRM intelligence component tests | 85 |
| Live external platform connections | 2 |
| Clay account research experiment | 20 companies |
| Live Clay company search | 3 results |
| HubSpot practical labs completed | 15/16 |
| Previously verified CI jobs passing | 3/3 |

The 478-test total combines previously verified repository
suites and the latest 162-test CRM integration suite.

The new integration suite was verified locally on December 11,
2026 (IST). Post-merge CI passed all three jobs.

[Previously verified CI run](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/48641438226)

---

## Selected projects

| Project | Primary capability | Evidence |
|---|---|---|
| [GTM Intelligence & CRM Integration Engine](./learning/crm-integrations/) | Live platform integration and qualification | 162 tests |
| [Customer Onboarding & Health Engine](./customer-onboarding-engine/) | Customer deployment and post-sales automation | 10 REST endpoints |
| [CRM Intelligence Assistant](./learning/CRM_INTELLIGENCE_README.md) | CRM data quality and operational intelligence | 85 component tests |
| [B2B ICP Scoring Engine](./icp-scoring-engine/) | Configurable lead qualification | 20 tests |
| [Signal-Based GTM Intelligence](./signal-gtm-engine/) | Account research and buying signals | 20-company experiment |
| [HubSpot CRM Transformation](./learning/hubspot-ai/) | CRM governance and workflow design | 4 manual workflow scenarios |

These projects and supporting prototypes contribute to the
three flagship projects defined in the Builder Track roadmap.

---

## 01. GTM Intelligence & CRM Integration Engine

**Python · HubSpot REST API · Clay CLI · OAuth · Pytest**

A GTM engineering prototype that connects external company
intelligence and CRM data with configurable qualification
logic and human-reviewed CRM update previews.

### Business problem

Revenue teams frequently operate across disconnected CRM,
prospecting and enrichment platforms.

Incomplete company information, inconsistent data formats
and unverified buying signals can lead to unreliable lead
scores and inappropriate automated actions.

This prototype explores how those systems can be connected
through a reusable Python integration layer while preserving
data quality and human oversight.

### Architecture

```mermaid
flowchart TD
    A[HubSpot REST API] --> B[Python HubSpot Client]
    C[Clay CLI and OAuth] --> D[Python Clay Client]
    B --> E[Data Normalisation]
    D --> E
    E --> F[Qualification Adapter]
    G[ICP Configuration] --> F
    F --> H{Evidence Complete?}
    H -->|Yes| I[High, Medium or Low Priority]
    H -->|No| J[Manual Review]
    I --> K[CRM Update Preview]
    J --> K
    K --> L[Human Approval Required]
```

The diagram represents the intended integration architecture.
Live platform connectivity has been verified separately from
the offline end-to-end qualification demonstration.

### Implemented capabilities

- Authenticated HubSpot REST API company retrieval.
- Clay CLI authentication using browser-based OAuth.
- Python-based Clay workspace and workbook retrieval.
- Live company discovery through Clay's native dataset.
- Reusable Python integration clients.
- External response normalisation.
- Configuration-driven ICP scoring.
- Exact employee-count and employee-range validation.
- Missing evidence detection.
- Manual-review routing.
- Dry-run CRM update previews.
- Exception handling and bounded search requests.
- Mocked API and CLI regression tests.

### Qualification model

| Criterion | Maximum points |
|---|---:|
| Company size: 50–500 employees | 30 |
| Industry: B2B SaaS | 30 |
| Geography: United States | 20 |
| Buying signal: Hiring support staff | 20 |
| **Total** | **100** |

The qualification adapter reuses the existing ICP engine
rather than duplicating its business rules.

Employee-size ranges are evaluated without inventing
exact headcounts. Unknown buying signals and unverified
industry classifications prevent a final score.

### Live integration evidence

| Integration | Verified capability |
|---|---|
| HubSpot | Authenticated REST API company retrieval |
| HubSpot credentials | macOS Keychain storage |
| Clay | Browser-based OAuth authentication |
| Clay Python client | Workspace and workbook retrieval |
| Clay company search | Three live company results |
| Clay quota monitoring | Three results consumed; 97 remaining at observation |
| CRM write operations | None performed |

The HubSpot API credential is restricted to company-read access.

Clay table-level access was restricted by workspace
entitlements. Direct Clay REST authentication was not
successfully established, so the prototype uses the
authenticated CLI instead.

### Offline demonstration

| Company | ICP score | Priority |
|---|---:|---|
| Alpha SaaS Demo | 100 | High |
| Beta SaaS Demo | Pending evidence | Manual Review |
| Gamma Manufacturing Demo | 0 | Low |

All three fictional company scenarios produced their
expected outcomes.

A separate qualification demonstration using previously
retrieved Clay data for CloudEagle.ai correctly identified
missing industry verification and buying-signal evidence.

The system withheld the final ICP score and generated a
manual-review CRM preview.

No live CRM records were modified.

### Engineering evidence

| Component | Passing tests |
|---|---:|
| HubSpot client | 10 |
| Clay client | 23 |
| Data mappers | 38 |
| Qualification adapter | 52 |
| CRM preview | 28 |
| End-to-end pipeline | 11 |
| **Total** | **162** |

The regression suite covers API failures, authentication
errors, invalid JSON, timeouts, malformed employee counts,
ambiguous company-size ranges, missing evidence and
dry-run safeguards.

### Run the demonstration

```bash
python learning/crm-integrations/pipeline.py
```

### Run the tests

```bash
(cd learning/crm-integrations && python -m pytest -q)
```

[Source code and documentation](./learning/crm-integrations/README.md)

---

## 02. Customer Onboarding & Health Engine

**FastAPI · Python · Pydantic · REST APIs · Webhooks · Pytest**

An event-driven customer onboarding and post-sales
automation prototype that converts a simulated closed
deal into an actionable customer onboarding plan.

### Business problem

Sales-to-Customer-Success handovers are often fragmented.

Onboarding tasks are created manually, customer risks are
identified late, and revenue leaders lack portfolio-level
visibility into operational blockers.

This prototype models how customer onboarding and health
monitoring can be supported through structured workflows
and an API-driven backend.

### Implemented capabilities

- 10 REST API endpoints with interactive Swagger documentation.
- Automated six-task, 14-day customer onboarding plans.
- Explainable customer health scoring on a 0–100 scale.
- Prioritised recommendations for Customer Success Managers.
- Portfolio-level health and contract-value reporting.
- HMAC-SHA256 authenticated simulated CRM webhooks.
- Idempotent deal processing.
- Pydantic input validation.
- Thread-safe operations and atomic JSON persistence.
- Automated regression tests.

### Architecture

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

### Engineering evidence

- 201 automated FastAPI service tests.
- Personally operated demonstrations using Terminal
  and Swagger.
- Regression tests covering input validation, concurrency,
  webhook authentication and data integrity.
- Automated code review and pull-request remediation.
- Previously verified passing GitHub Actions CI.

### Demonstration results

| Metric | Fictional portfolio |
|---|---:|
| Customers | 3 |
| Total contract value | $144,000 |
| At-risk contract value | $36,000 |
| Average health score | 76.67 |
| Overdue tasks | 5 |
| Blocked tasks | 1 |

These figures demonstrate application behaviour using
fictional data and are not real customer outcomes.

[Source code](./customer-onboarding-engine/) |
[Product README](./customer-onboarding-engine/README.md) |
[PRD](./customer-onboarding-engine/PRD.md) |
[PDR](./customer-onboarding-engine/PDR.md) |
[Product demo](./customer-onboarding-engine/DEMO.md)

---

## 03. CRM Intelligence Assistant

**Python · CSV · Data Quality · Business Logic · Pytest**

A collection of reusable CRM intelligence components
designed to improve data quality, lead qualification
and operational visibility.

### Implemented capabilities

- CSV schema and lead-score validation.
- Case-insensitive company deduplication.
- First-record, highest-score and last-record strategies.
- Configurable lead classification thresholds.
- Domain normalisation and malformed-domain handling.
- CRM ownership and follow-up coverage calculations.
- Mandatory-field completeness reporting.
- Corrective-action recommendations.
- Modular CSV loading, KPI calculation and reporting.
- HTTP requests, JSON parsing and API failure handling.

### Default classification logic

| Lead score | Classification |
|---|---|
| 80–100 | Priority |
| 50–79 | Manual Review |
| 0–49 | Disqualified |

This CRM classification utility uses different labels from
the standalone ICP scoring engine.

### Demonstration results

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

### Automated testing

| Component | Passing tests |
|---|---:|
| CRM validation and classification | 37 |
| Domain normalisation | 33 |
| CRM health dashboard | 11 |
| API client | 4 |
| **Total** | **85** |

A future read-only `/crm/summary` API has been designed
but is not yet implemented.

The original CRM intelligence components remain independently
testable. The newer GTM integration engine connects external
company data to qualification logic through a separate adapter.

[Project documentation](./learning/CRM_INTELLIGENCE_README.md) |
[CSV processing](./learning/csv_lead_reader.py) |
[Domain normalisation](./learning/domain_normalizer.py) |
[CRM dashboard](./customer-onboarding-engine/crm_health_dashboard.py) |
[Future API design](./learning/crm-summary-api-design.md)

---

## 04. B2B ICP Scoring Engine

**Python · GTM Engineering · Lead Qualification · CSV**

A deterministic lead-scoring prototype that translates
an Ideal Customer Profile into reusable qualification logic.

### Implemented capabilities

- Configuration-driven scoring on a 0–100 scale.
- Weighted qualification criteria.
- High, Medium and Low priority classification.
- Structured CSV processing and export.
- Automated regression testing.
- Reuse through the GTM integration qualification adapter.

### Engineering design

Scoring rules are maintained separately in a JSON
configuration file, allowing commercial qualification
criteria to evolve without rewriting the core scoring logic.

**Repository evidence:** 20 passing Python tests.

A separate open-source version extends the project with
additional validation and automated testing.

[Source code](./icp-scoring-engine/) |
[Open-source ICP scoring project](https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer)

---

## 05. Signal-Based GTM Intelligence

**Clay · Claygent · JavaScript · Structured Research**

A research-driven GTM prototype exploring how company
intelligence, buying signals and decision-maker research
can support account prioritisation.

### Workflow

```mermaid
flowchart LR
    A[Account Discovery] --> B[Company Research]
    B --> C[Buying Signals]
    C --> D[Deterministic Scoring]
    D --> E[Contact Discovery]
    E --> F[Human Review]
```

### Capabilities explored

- ICP definition and firmographic segmentation.
- AI-assisted company research.
- Structured buying-signal extraction.
- Deterministic scoring and prioritisation.
- Conditional decision-maker discovery.
- Contact enrichment and manual verification.
- Missing-data handling and research QA.
- Clay credit and action management.

### Clay research experiment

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

Observed workspace consumption during the experiment:
9.4 data credits and 16 actions.

These figures represent aggregate balance changes rather
than individually attributed enrichment costs.

Structural QA does not establish the factual accuracy
of every research claim. Full source verification and
the missing-contact fallback test remain outstanding.

No live outbound campaign was executed.

[Prototype documentation](./signal-gtm-engine/README.md) |
[JavaScript scoring tests](./signal-gtm-engine/scoring_logic.test.js)

---

## 06. HubSpot CRM Transformation & Automation

**HubSpot · RevOps · CRM Governance · Human-in-the-loop**

A practical CRM transformation learning sprint focused on
responsible automation, customer lifecycle management and
commercial operations.

### Areas explored

- CRM architecture and lifecycle governance.
- Lead qualification and prioritisation.
- AI-assisted prospect research.
- Data quality and ownership management.
- Human-review workflow design.
- Exception handling and escalation.
- CRM adoption and operational reporting.
- Enterprise CRM audit and transformation planning.

### Workflow demonstration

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

### Consulting case study

A fictional 30-day CRM audit and rebuild proposal covering:

- CRM architecture and governance.
- Automation opportunities.
- Adoption and enablement.
- Operational priorities.
- Success metrics.

[30-day CRM audit and rebuild](./learning/hubspot-ai/30-day-crm-audit-rebuild.md) |
[CRM adoption scorecard](./customer-onboarding-engine/hubspot_adoption_scorecard.md)

---

## Engineering toolkit

| Area | Technologies and practices |
|---|---|
| Programming | Python, JavaScript |
| Backend development | FastAPI, Pydantic |
| API engineering | REST, HTTP, JSON, webhooks |
| API tooling | Postman, requests, Swagger, curl |
| External integrations | HubSpot REST API, Clay CLI |
| Authentication | OAuth, bearer tokens, macOS Keychain |
| Data engineering foundations | CSV, JSON, validation, normalisation, deduplication |
| Business logic | Configurable scoring, classification, evidence validation |
| Testing | Pytest, unittest.mock, parameterisation, regression tests |
| Reliability | Exception handling, timeouts, idempotency, atomic persistence |
| Security foundations | HMAC authentication, input validation, credential isolation |
| Version control | Git, GitHub, feature branches, pull requests |
| Continuous integration | GitHub Actions |
| CRM and GTM | HubSpot, Clay, Claygent |
| Responsible automation | Dry-run previews, missing-evidence detection, human review |
| AI-assisted development | Claude Code, Cursor, ChatGPT |
| Product development | PRDs, technical design, business requirements, roadmaps |

---

## Automated testing and continuous integration

Automated testing is a core part of this development track.

The portfolio includes unit tests, mocked external integration
tests, validation tests, regression tests and component-level
pipeline tests.

### Python test inventory

| Test suite | Passing tests |
|---|---:|
| Customer onboarding and CRM dashboard | 222 |
| CSV validation and classification | 37 |
| Domain normalisation | 33 |
| ICP scoring engine | 20 |
| API client foundations | 4 |
| GTM intelligence and CRM integration | 162 |
| **Cumulative locally verified Python tests** | **478** |

JavaScript signal-scoring assertions have also passed
previously.

The customer onboarding suite includes:

- 201 FastAPI service tests.
- 11 CRM dashboard tests.
- 10 earlier learning-script tests.

The CRM intelligence component count of 85 includes tests
already represented in this inventory. It is not added
again to the cumulative total.

### Test coverage areas

- Invalid and malformed inputs.
- Classification boundaries.
- Configurable scoring thresholds.
- Duplicate records.
- Missing CRM fields.
- HTTP authentication and permission failures.
- API timeouts and network errors.
- Malformed JSON responses.
- CLI execution failures.
- Search-limit validation.
- Employee-count and range validation.
- Missing qualification evidence.
- Dry-run CRM safeguards.
- Webhook authentication.
- Idempotent event processing.
- Concurrent operations.
- Storage failures.
- Business-logic regressions.

### Continuous integration

GitHub Actions is configured to run three jobs:

1. Python component and CRM integration regression tests.
2. Customer onboarding backend tests.
3. JavaScript signal-scoring tests.

The external integration regression tests mock API and CLI
calls, allowing them to run without live credentials,
macOS Keychain access or Clay search quota.

The previous main-branch CI run passed all three jobs.
Post-merge CI verification passed for the corrective integration changes.

[CI workflow](./.github/workflows/python-tests.yml) |
[Previously verified CI run](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/48641438226)

Two previously observed non-blocking third-party dependency
deprecation warnings remain in the onboarding test output.

---

## Engineering development history

Development is organised around feature branches,
pull requests, automated testing and documented reviews.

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
| [PR #17](https://github.com/kartikeyj94-maker/builder-track-2027/pull/17) | Portfolio consolidation and learning documentation |
| [PR #18](https://github.com/kartikeyj94-maker/builder-track-2027/pull/18) | HubSpot and Clay integration |
| [PR #19](https://github.com/kartikeyj94-maker/builder-track-2027/pull/19) | Integration reliability and review remediation |

Automated Proofline reviews have informed multiple
regression fixes, including threshold validation,
webhook reliability and CSV path precedence.

Review findings are addressed through code inspection,
automated tests and documented remediation.

A resolved GitHub review thread does not necessarily
represent a fresh automated reviewer confirmation.

---

## Repository structure

```text
builder-track-2027/
├── .github/
│   └── workflows/
├── customer-onboarding-engine/
├── icp-scoring-engine/
├── signal-gtm-engine/
├── learning/
│   ├── api-fundamentals/
│   ├── crm-integrations/
│   ├── hubspot-ai/
│   ├── csv_lead_reader.py
│   ├── domain_normalizer.py
│   └── CRM_INTELLIGENCE_README.md
├── LEARNING_LOG.md
├── PORTFOLIO_AUDIT_W04.md
└── README.md
```

---

## Getting started

### Requirements

- Python 3.13
- Node.js 22
- Git

Live integration demonstrations additionally require
the relevant platform credentials and, for Clay,
an installed and authenticated CLI.

Offline demonstrations and mocked regression tests
do not require live platform credentials.

### Clone and install

```bash
git clone https://github.com/kartikeyj94-maker/builder-track-2027.git

cd builder-track-2027

python3.13 -m venv .venv
source .venv/bin/activate

python -m pip install -r customer-onboarding-engine/requirements.txt

python -m pip install -r learning/api-fundamentals/requirements.txt

python -m pip install pytest
```

### Run the GTM integration demonstration

```bash
python learning/crm-integrations/pipeline.py
```

### Run CRM intelligence demonstrations

```bash
python learning/csv_lead_reader.py

python customer-onboarding-engine/crm_health_dashboard.py
```

### Run the automated tests

```bash
(cd learning/crm-integrations && python -m pytest -q)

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

### Configure live integrations

See the
[GTM integration documentation](./learning/crm-integrations/README.md)
for authentication, permission requirements and connectivity
testing.

Never commit API credentials, OAuth configuration files
or other secrets to source control.

---

## Builder Track 2027 roadmap

A structured 450-hour development programme spanning
November 2026 to April 2027.

The curriculum is organised around three flagship projects.

| Flagship | Focus | Status |
|---|---|---|
| P1 — RevOps Automation Engine | CRM intelligence, automation, onboarding and data quality | In development |
| P2 — AI Lead Qualification & Routing Agent | LLM APIs, structured outputs, tool calling, routing and evaluation | Foundations established |
| P3 — Enterprise CRM Onboarding & AI Transformation | Deployment strategy, CRM governance, implementation and adoption | In development |

Supporting prototypes, integrations and learning exercises
contribute to these three flagship projects.

### Development foundations established

- Python programming and modular application development.
- REST API integration and authentication.
- CRM data processing and normalisation.
- Configuration-driven qualification logic.
- External company intelligence retrieval.
- FastAPI backend development.
- Simulated CRM webhook processing.
- Human-review routing and dry-run previews.
- Automated testing and continuous integration.
- Technical documentation and product requirements.

### Upcoming capabilities

- Read-only CRM summary APIs.
- Deeper live CRM integrations and record matching.
- LLM-powered qualification and structured outputs.
- AI agents and tool calling.
- Technically enforced human-approval workflows.
- Model evaluation and observability.
- Cost and latency monitoring.
- Database-backed persistence.
- Docker and cloud deployment.
- Retrieval and knowledge-grounded AI workflows.

These are roadmap objectives, not claims of currently
implemented capabilities.

[Learning log](./LEARNING_LOG.md) |
[Week 4 portfolio audit](./PORTFOLIO_AUDIT_W04.md)

---

## Development approach and project integrity

I use AI coding assistants as development collaborators
while progressively strengthening my ability to understand,
modify, test and debug software independently.

My development workflow emphasises:

1. Understand the underlying commercial problem.
2. Define the system requirements.
3. Build a small, testable implementation.
4. Validate normal and failure scenarios.
5. Review reliability, security and maintainability.
6. Document limitations and operating instructions.
7. Iterate through version-controlled improvements.

This portfolio distinguishes between:

- AI-assisted and mentor-guided implementation.
- Personally operated demonstrations.
- Automated test and CI evidence.
- Independently assessed technical proficiency.

Independent coding proficiency remains under development.

### Scope and limitations

- Customer onboarding and CRM demonstrations primarily use
  fictional or synthetic data.
- Some Clay experiments and company searches use real-company
  data retrieved from external datasets.
- HubSpot REST API and Clay CLI connectivity have been
  independently exercised through live requests.
- Direct Clay REST authentication remains unresolved.
- Clay table access depends on workspace entitlements.
- The integrated qualification demonstration runs offline.
- Automatic matching of Clay companies to HubSpot records
  is not implemented.
- Industry and buying-signal verification require additional
  evidence or manual input.
- CRM previews cannot execute live updates.
- The onboarding webhook is simulated.
- Current qualification and health-scoring systems use
  deterministic business logic, not trained ML models
  or autonomous LLM agents.
- Production-grade authorisation, monitoring and deployment
  remain future development objectives.
- No live outreach campaigns, production deployments,
  customer outcomes or commercial impact are claimed.
- Real company and product names do not imply affiliation,
  employment or endorsement.

---

## Professional interests

I'm particularly interested in early-stage and scaling
technology companies where commercial understanding,
customer empathy and technical execution intersect.

Areas of interest include:

- GTM Engineering
- Revenue Operations and Automation
- AI Engineering
- Forward Deployed Engineering
- Deployment Strategy
- AI Solutions and Technical Consulting
- Enterprise Implementation
- B2B Product Development

My objective is to combine commercial ownership with
increasingly strong technical execution: understanding
the customer problem, designing the right solution and
helping bring it into operation.

## Connect

[LinkedIn](https://www.linkedin.com/in/kartikeyjain94/) |
[GitHub](https://github.com/kartikeyj94-maker)

**Commercial operator. Technical builder. Continuous learner.**
