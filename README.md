# Builder Track 2027 | GTM Engineering, RevOps & Applied AI

[![CI](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_APIs-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Persistence-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/Pytest-605_learning_tests-brightgreen)

**Building reliable commercial systems at the intersection of revenue operations, API integrations and applied AI.**

I'm Kartikey Jain, a commercial operator who builds. I have over six years of experience in B2B partnerships, sales, customer success and revenue operations, complemented by an MBA from TIAS School for Business and Society in the Netherlands.

At Orange Health Labs, I managed enterprise partnerships and worked with engineering teams to scale API-enabled diagnostic operations. That experience made me curious about the systems behind commercial processes: how data moves, how decisions are made, and how automation handles failure.

Builder Track 2027 is a structured, 450-hour development programme that translates those business problems into working, testable software prototypes. I build with AI assistance and use independent practice, debugging, automated tests and product discovery to develop demonstrable technical competence.

[LinkedIn](https://www.linkedin.com/in/kartikeyjain94/) · [GitHub profile](https://github.com/kartikeyj94-maker)

---

## Portfolio at a glance

**Evidence checkpoint: December 30, 2026 (IST).** The repository is a development portfolio, not a production SaaS platform.

| Evidence | Verified result |
|---|---|
| Learning regression suite | 605 passing tests |
| Original ICP scoring engine | 20 separately executed passing tests |
| Customer onboarding service | 10 REST endpoints; 201 service tests at documented baseline |
| Live development integrations | HubSpot, Clay, n8n and Salesforce Developer Edition |
| Salesforce synchronisation | 71 records persisted; repeated synchronisation maintained record counts |
| HubSpot practical sprint | 16/16 guided labs; final portfolio video polish pending |
| Latest verified CI | [PR #45 post-merge workflow](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/52783875882) |

The 605 and 20 test counts were reproduced locally in separate commands on December 30. Earlier component counts and standalone repository counts are not added again. The latest learning suite reported two existing third-party deprecation warnings. CI runs selected Python and JavaScript suites, not necessarily every local learning test.

## Flagship projects

| Project | Commercial problem | Current maturity | Explore |
|---|---|---|---|
| **P1 — RevOps Automation Engine** | Inconsistent CRM data, qualification and pipeline visibility | CRM Intelligence Assistant v1.0 release candidate; working local components and controlled integrations | [Project documentation](./learning/CRM_INTELLIGENCE_README.md) |
| **P2 — AI Lead Qualification & Routing Agent** | Disconnected prospect data, uncertain fit and unsafe automated routing | Deterministic qualification and live development webhook/review pipeline; LLM agent layer planned | [Integration engine](./learning/crm-integrations/README.md) · [Video demo](https://youtu.be/d0H2qNCnqWk) |
| **P3 — Enterprise CRM Onboarding & AI Transformation** | Fragmented handovers, opaque onboarding risk and weak CRM governance | Working customer onboarding service plus CRM transformation and governance design | [Onboarding engine](https://github.com/kartikeyj94-maker/customer-onboarding-engine) · [Video demo](https://youtu.be/JEsjmXLZdqk) |

The three flagships share reusable components. The supporting experiments below are not additional fully deployed products.

---

## P1 — RevOps Automation Engine

### CRM Intelligence Assistant · v1.0

**Python · FastAPI · Pydantic · SQL · SQLite · Salesforce REST · CRM data quality**

Revenue teams need trustworthy inputs before they can automate qualification, reporting or customer engagement. This project implements a set of reusable components for identifying CRM data problems and making qualification and pipeline decisions explainable.

### Implemented capabilities

- CSV schema and score validation, including invalid input and missing company names.
- Unicode-aware, case-insensitive company deduplication with first, last and highest-score strategies.
- Configurable priority and manual-review thresholds.
- Domain normalisation and malformed-input handling.
- CRM health reporting: ownership, follow-up coverage, required-field completeness and corrective actions.
- Read-only `GET /crm/summary` API, Pydantic response contract, interactive OpenAPI documentation and safe error responses.
- Salesforce Developer Edition OAuth/REST extraction of Accounts, Leads and Opportunities into SQLite, using field normalisation, transactional upserts and repeatable synchronisation.
- SQL analytics for open pipeline, overdue opportunities and concentration risk, with controlled reporting dates.
- Safe CRM contact-update previews, conflict detection, explicit approval and mock PATCH verification. The separate HubSpot reader uses least-privilege contact-read access.

### Architecture

```mermaid
flowchart LR
    A[Sample CSV] --> B[Validate and deduplicate]
    B --> C[Configurable lead classification]
    C --> D[Read-only CRM Summary API]
    E[Separate CRM sample CSV] --> F[CRM Health CLI]
    G[Salesforce Developer Edition] --> H[Read-only REST extraction]
    H --> I[SQLite upsert and normalisation]
    I --> J[SQL pipeline analytics]
    K[Incoming contact evidence] --> L[Dry-run update preview]
    L --> M[Review and exact approval]
    M --> N[Mock PATCH and read-back]
```

This map shows separate demonstrated components, not a single continuously deployed CRM pipeline. No real contact writes are performed by the PATCH preview.

### Reproduced demonstration — December 30, 2026

| Lead validation example | Result |
|---|---:|
| Input records | 7 |
| Validated unique leads | 4 |
| Priority | 3 |
| Manual review | 1 |
| Disqualified | 0 |
| Invalid scores / duplicate / missing name | 1 / 1 / 1 |
| Qualification rate, all input records | 42.9% |
| Qualification rate, validated unique leads | 75.0% |

| Separate CRM health example | Result |
|---|---:|
| Sample records | 5 |
| Ownership coverage | 60% |
| Follow-up coverage | 60% |
| Required-field completeness | 40% |
| Valid summary API request | HTTP 200 |
| Reversed qualification thresholds | HTTP 422 |

These are synthetic demonstrations, not customer performance metrics. The Salesforce development-org synchronisation is a separate observed integration result.

### Engineering and business decisions

- Missing evidence is not the same as poor fit: qualification rules and review routing are kept explicit.
- Default CRM lead classification is priority at 80+, manual review at 50–79, and disqualified below 50. The distinct ICP scoring utility uses High/Medium/Low labels.
- Email is not a writable field in safe contact previews. Comparison-only normalisation prevents equivalent email values from falsely blocking safe updates; truly different values remain blocked.
- A human approval refers to an exact record and payload. A production write would additionally require reliable stale-state/concurrency protection.

**Reproduce and inspect:** [Project quickstart](./learning/CRM_INTELLIGENCE_README.md) · [Summary API](./learning/crm_summary_api.py) · [SQL analytics](./learning/advanced_crm_analytics.sql) · [Salesforce integration](./learning/crm-integrations/README.md) · [Regression fix PR #45](https://github.com/kartikeyj94-maker/builder-track-2027/pull/45)

**Scope:** v1.0 is a portfolio prototype milestone, not production readiness. The API itself has its own version. Production deployment, deletion reconciliation, multi-org sync, currency-aware aggregation and historical snapshots remain outside the demonstrated scope.

---

## P2 — AI Lead Qualification & Routing Agent

**Python · FastAPI · HubSpot · Clay · n8n · SQLite · REST · Postman**

Commercial teams work across disconnected CRM, research and enrichment tools. This project explores an evidence-driven route from external lead data to a qualified, reviewable decision, without assuming that every high-fit lead is ready for outreach.

### Working components today

- HubSpot authenticated company retrieval and a separate read-only contact retrieval.
- Clay CLI/OAuth and REST authentication; live company discovery and reusable data mappers.
- Configurable, deterministic ICP scoring, including employee-count range handling.
- Withholding final scores when critical verified evidence is absent.
- Explicit review and eligibility rules; controlled dry-run CRM payloads.
- Authenticated Clay → n8n → FastAPI webhook intake with strict validation and a SQLite review queue.
- Canonical JSON snapshots, SHA-256-based duplicate prevention and persistence across repeat submissions and restarts.
- Controlled HubSpot test-contact creation and read-back in separate experiments; no automated production write path.
- Mocked HTTP/CLI failure handling, timeout checks, malformed responses and regression coverage.

### Event-driven review pipeline

```mermaid
flowchart LR
    A[Clay synthetic contact] --> B[n8n webhook]
    B --> C[Temporary HTTPS tunnel]
    C --> D[Authenticated FastAPI intake]
    D --> E[Validation and CRM preview]
    E --> F[Qualification and eligibility checks]
    F --> G[SQLite review queue]
    G --> H[Human review]
```

The transport path was tested end-to-end on December 27 using a temporary Cloudflare tunnel and synthetic contacts. Repeated submissions and restarts retained a single queue record. No CRM writes were made in this webhook demonstration.

- [Watch the narrated pipeline demo (2:38)](https://youtu.be/d0H2qNCnqWk)
- [Webhook and review queue documentation](./learning/crm-integrations/README.md#event-driven-gtm-review-pipeline)
- [Engineering evidence — PR #34](https://github.com/kartikeyj94-maker/builder-track-2027/pull/34)
- [Redacted Postman collection evidence](./learning/crm-integrations/postman/README.md)

The earlier Postman run passed seven requests and 17 assertions. The webhook and queue component baseline contained 26 and six passing tests respectively; those figures are historical and included within wider regression coverage.

### Qualification logic

| Criterion in original ICP prototype | Weight |
|---|---:|
| Company size: 50–500 employees | 30 |
| Industry: B2B SaaS | 30 |
| Geography: United States | 20 |
| Buying signal: hiring support staff | 20 |

The original [ICP scoring engine](./icp-scoring-engine/) uses configurable weighted rules. The qualification adapter reuses those rules and adds missing-evidence handling instead of interpreting unknown fields as proven mismatches.

An adapted standalone [B2B ICP & Lead Qualification Engine](https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer) is available as [v0.2.0 beta](https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer/releases/tag/v0.2.0-beta), with a documented 25-test baseline and [passing CI](https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer/actions/runs/47164175436). Its five-dimension scoring model is a separate implementation and is not included in this repository's 20-test baseline.

### Clay signal-led outbound experiments

| Experiment | Observed result |
|---|---|
| Public-company account research | 20 accounts; structural signal QA on all 20; 1 high, 1 medium, 8 manual review, 10 disqualified |
| Conditional decision-maker discovery | 2 contacts manually checked; 2 ready for human review |
| Earlier workspace balance changes | 9.4 data credits and 16 actions, not individually attributed costs |
| Synthetic outbound orchestration | 8 routing/readiness scenarios verified |
| Signal-led campaign lab | 5 fictional prospects: 1 ready, 1 held for approval, 1 duplicate suppressed, 1 DNC suppressed, 1 stale-signal nurture |

The latest five-prospect lab combined ICP fit, signal freshness, verified-primary/verified-fallback selection, suppression and evidence-grounded draft text. Only two eligible records produced synthetic drafts; no emails were sent. The waterfall used simulated provider outputs rather than live paid enrichment. A readiness label or approval checkbox is not proof of actual permission to send.

[Signal scoring prototype](./signal-gtm-engine/README.md) · [JavaScript tests](./signal-gtm-engine/scoring_logic.test.js)

[Signal-Led Outbound Campaign Case Study](./learning/CLAY_SIGNAL_LED_CASE_STUDY.md)

[Signal-Led Campaign Case Study](./learning/CLAY_SIGNAL_LED_CASE_STUDY.md)

**What's next for P2:** LLM-assisted qualification, schema-constrained outputs, tool calling, labelled evaluation datasets, retrieval, model/fallback selection and measurable accuracy, cost and latency. Current live integration and qualification foundations use deterministic logic; a production autonomous LLM agent is not claimed.

---

## P3 — Enterprise CRM Onboarding & AI Transformation

**FastAPI · Pydantic · HMAC · HubSpot · Product discovery · CRM governance**

This flagship connects technical delivery with enterprise implementation and change management. It includes a working onboarding service and a separate evidence-led CRM process redesign.

### Customer Onboarding & Health Engine

A local REST service that converts simulated closed-won deal events into consistent onboarding plans and identifies customers requiring attention.

- 10 REST endpoints with Swagger/OpenAPI documentation.
- Six-task, 14-day onboarding plans.
- Explainable health scores and prioritised next actions.
- Portfolio-level health and contract-value reporting.
- HMAC-SHA256 webhook authentication, idempotent deal processing, input validation, thread-safe operations and atomic JSON persistence.
- Documented baseline of 201 FastAPI service tests.

```mermaid
flowchart LR
    A[Simulated closed-won event] --> B[Authenticate and deduplicate]
    B --> C[Create customer and onboarding plan]
    C --> D[Track tasks and score health]
    D --> E[Prioritised actions and portfolio reporting]
```

| Fictional demo portfolio | Observed result |
|---|---:|
| Customers | 3 |
| Total contract value | $144,000 |
| At-risk contract value | $36,000 |
| Average health score | 76.67 |
| Overdue tasks | 5 |
| Blocked tasks | 1 |

These are demonstration outputs, not actual ARR or customer outcomes.

[Standalone repository](https://github.com/kartikeyj94-maker/customer-onboarding-engine) · [Product demo](https://youtu.be/JEsjmXLZdqk) · [Retrospective PRD](./customer-onboarding-engine/PRD.md) · [Demo instructions](./customer-onboarding-engine/DEMO.md)

### CRM discovery and governance design

Two reported professional discovery conversations highlighted incomplete qualification fields, manual post-call administration, forecast-sensitive CRM updates and low trust in autonomous writes. They also raised the competitive risk of CRM-native AI functionality.

The proposed product prioritises deterministic completeness checks and reminders before adding evidence-backed suggestions and approval controls for consequential fields. Pending, expired, rejected or stale proposals must not silently change the forecast.

```mermaid
flowchart TD
    A[New qualification evidence] --> B[Validate and check completeness]
    B --> C{Field sensitivity}
    C -->|Low risk| D[Policy and permission checks]
    C -->|High risk| E[Evidence-backed suggestion]
    E --> F{Human approval}
    F -->|Pending or rejected| G[Hold without writing]
    F -->|Approved| H[Revalidate record and exact payload]
    D --> I[Proposed controlled write]
    H --> I
    I --> J[Read-back and audit]
```

This is a **proposed architecture**, not a fully implemented production workflow. Atomic stale-state protection, durable audit and field-level policy enforcement require further work. Pilot measures would include actual baseline completeness, manual administration time, approval turnaround, error rate and zero unauthorised writes; commercial willingness to pay remains unvalidated.

[Discovery and governance design](./learning/crm-process-redesign.md) · [Merged design PR #44](https://github.com/kartikeyj94-maker/builder-track-2027/pull/44)

### HubSpot transformation sprint

Sixteen guided labs covered lifecycle/property governance, CRM hygiene, ownership, prospect qualification, workflow routing, adoption coaching and a fictional 30-day transformation proposal.

A native draft company workflow produced the expected results in four manually tested scenarios: priority review, research task, no follow-up, and missing-data investigation. Automatic enrolment, enforced approval and production operation were not validated. The final edited portfolio walkthrough remains pending.

[HubSpot case study](./learning/hubspot-ai/30-day-crm-audit-rebuild.md) · [Workflow test log](./learning/hubspot-ai/approval-workflow-lab.md) · [Adoption scorecard](./customer-onboarding-engine/hubspot_adoption_scorecard.md)

---

## Reproduce the portfolio locally

### Setup

Python 3.13, Git and Node.js 22 for the JavaScript test suite. The offline paths and mocked integration tests do not require live CRM credentials or external enrichment credits.

```bash
git clone https://github.com/kartikeyj94-maker/builder-track-2027.git
cd builder-track-2027
python3.13 -m venv .venv
source .venv/bin/activate

python -m pip install -r customer-onboarding-engine/requirements.txt
python -m pip install -r learning/api-fundamentals/requirements.txt
```

### Test the current learning baseline

```bash
python -m pytest learning/ -q
python -m pytest icp-scoring-engine/ -q
(cd signal-gtm-engine && node scoring_logic.test.js)
```

The December 30 Python results were 605 and 20 passing tests respectively. JavaScript assertions are verified separately by CI. To test the customer onboarding backend, use the [project setup instructions](./customer-onboarding-engine/README.md) and its separate suite.

### Run representative demonstrations

**P1 — CRM sample validation, reporting and read-only API:** follow the [reproducible project quickstart](./learning/CRM_INTELLIGENCE_README.md) to run the sample CSVs without modifying tracked data. Start the local API:

```bash
python -m uvicorn crm_summary_api:app --app-dir learning --port 8001
```

In another Terminal:

```bash
curl http://127.0.0.1:8001/crm/summary
curl -i 'http://127.0.0.1:8001/crm/summary?priority_threshold=50&review_threshold=80'
```

Expected: HTTP 200 with the sample summary, and HTTP 422 for reversed thresholds. OpenAPI: [localhost:8001/docs](http://127.0.0.1:8001/docs).

**P2 — offline qualification and preview:**

```bash
python learning/crm-integrations/pipeline.py
python learning/crm-integrations/contact_update_preview.py
```

**P3 — customer onboarding service:** follow the [isolated demo instructions](./customer-onboarding-engine/DEMO.md) and configuration requirements before starting the service. Live CRM integrations require explicit test-account authorisation and least-privilege credentials. Never commit tokens, secrets or unredacted customer records.

---

## Engineering approach

| Area | Practices and tools |
|---|---|
| Backend and data | Python, FastAPI, Pydantic, JavaScript, SQL, SQLite, CSV, JSON |
| API engineering | REST, Postman, curl, Swagger, OAuth, bearer tokens, webhooks |
| CRM and GTM | HubSpot, Salesforce, Clay, n8n, signal research and workflow design |
| Quality and reliability | Pytest, mocks, fixtures, parameterisation, regression tests, idempotency, transactional upserts |
| Security and governance | Least privilege, credential isolation, HMAC, dry-run previews, missing-evidence checks, explicit approval |
| Product and delivery | PRDs, design notes, discovery, process maps, acceptance criteria, pilot metrics |
| Development workflow | Git, pull requests, automated review, GitHub Actions, Cursor, Claude Code and ChatGPT |

GitHub Actions runs three jobs: Python component/integration tests, customer onboarding tests, and JavaScript signal-scoring assertions. Automated review findings are handled through reproductions, regression tests and review. A resolved GitHub conversation does not imply a fresh external reviewer scan.

| Selected engineering milestone | Evidence |
|---|---|
| Configurable CRM classification and threshold validation | [PR #14](https://github.com/kartikeyj94-maker/builder-track-2027/pull/14) · [PR #15](https://github.com/kartikeyj94-maker/builder-track-2027/pull/15) |
| Domain normalisation and modular CRM dashboard | [PR #16](https://github.com/kartikeyj94-maker/builder-track-2027/pull/16) |
| HubSpot and Clay integration | [PR #18](https://github.com/kartikeyj94-maker/builder-track-2027/pull/18) · [PR #19](https://github.com/kartikeyj94-maker/builder-track-2027/pull/19) |
| Event-driven GTM review, SQLite queue and duplicate prevention | [PR #34](https://github.com/kartikeyj94-maker/builder-track-2027/pull/34) |
| Salesforce and SQLite integration | [PR #38](https://github.com/kartikeyj94-maker/builder-track-2027/pull/38) |
| Read-only CRM summary API and HubSpot contact reader | [PR #40](https://github.com/kartikeyj94-maker/builder-track-2027/pull/40) · [PR #41](https://github.com/kartikeyj94-maker/builder-track-2027/pull/41) |
| Safe update preview and advanced SQL analytics | [PR #42](https://github.com/kartikeyj94-maker/builder-track-2027/pull/42) · [PR #43](https://github.com/kartikeyj94-maker/builder-track-2027/pull/43) |
| Customer discovery, governance and independent configuration reassessment | [PR #44](https://github.com/kartikeyj94-maker/builder-track-2027/pull/44) |
| Email comparison regression fix and duplicate-function cleanup | [PR #45](https://github.com/kartikeyj94-maker/builder-track-2027/pull/45) |

[CI workflow](./.github/workflows/python-tests.yml) · [Latest verified CI](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/52783875882)

## Roadmap — what I am building towards

The approved 450-hour curriculum is organised around commercial automation, applied AI engineering and enterprise implementation. Through Session 62, eight due learning-proficiency milestones have been demonstrated through practice assessments. Independent authorship is self-attested and the assessments are not proctored.

| Next focus | Planned deliverables |
|---|---|
| P1: reliable commercial automation | Customer-specific configuration and validated policy changes, approved-update staging, conflict detection, repeatable data quality reporting |
| P2: applied LLM systems | Structured outputs, tool calling, grounded retrieval, routing agents, labelled evaluation cases and model/fallback selection |
| P2: engineering maturity | Cost and latency measurement, observability, review lifecycle, migrations, Docker and cloud deployment |
| P3: enterprise adoption and product delivery | Customer discovery, rollout planning, permissions and approval policies, pilot scorecards, ROI sensitivity and change management |
| Portfolio | Reproducible demos, case studies, release evidence and documented trade-offs |

These are planned capabilities unless specifically verified in the project sections above.

## Scope and professional integrity

I use AI coding assistants as collaborators. I distinguish between guided implementation, personally operated demonstrations, automated evidence, independent learning assessments and planned capabilities.

- The onboarding service, CRM reports and most campaign demonstrations use fictional or synthetic data. Selected account research uses real public-company data; full factual provenance and itemised enrichment cost verification are incomplete.
- Controlled test-portal contact creations and read-only Salesforce/HubSpot connectivity are not production CRM automation.
- No live outbound campaign, permanent cloud deployment, paying customer validation or measured customer ROI is claimed for these projects.
- Qualification and health scoring are currently deterministic. LLM agents, RAG and systematic model evaluation are future work, not existing product capabilities.
- Approval previews and manual workflow handoffs are not equivalent to an audited, technically enforced production approval system.

My goal is to combine commercial ownership with increasingly strong technical execution: understand the customer problem, design the right solution, build and test it responsibly, and help bring it into operation.

---

## Connect

I'm interested in GTM Engineering, Revenue Operations, AI Solutions and Deployment, technical consulting, enterprise implementations and B2B product development.

[LinkedIn](https://www.linkedin.com/in/kartikeyjain94/) · [GitHub](https://github.com/kartikeyj94-maker) · [Learning log](./LEARNING_LOG.md)

**Commercial operator. Technical builder. Continuous learner.**
