# Product Requirements Document: Customer Onboarding & Health Engine

> **Retrospective PRD.** This document was **reconstructed after the sprint** from the delivered code, tests, pull requests and demo. It was not written before development started. It records the requirements the product actually implements, maps each one to its endpoint and tests, and separates them from proposed future work.
>
> No customer interviews, market validation, production usage or commercial outcomes exist for this product, and none are implied. Personas and workflows are based on the author's GTM and RevOps experience and are labelled as assumptions. All companies and people named are fictional.

| | |
|---|---|
| **Product** | Customer Onboarding & Health Engine (prototype) |
| **Version documented** | `main` at merge commit `6ee9817` (2026-12-07) |
| **Status** | MVP delivered and frozen; see [section 18](#18-delivered-versus-planned-functionality) |
| **Owner** | Kartikey Jain (built with AI assistance; see [PDR section 16](PDR.md#16-ai-assisted-development-disclosure)) |
| **Related documents** | [README.md](README.md) (setup and API reference) · [PDR.md](PDR.md) (development report and evidence) · [DEMO.md](DEMO.md) (five-minute demo) |

**How to read the status labels used throughout:**

| Label | Meaning |
|---|---|
| ✅ **Implemented and verified** | In the code on `main`, covered by named automated tests that pass in CI |
| 🔲 **Proposed** | A future requirement. Not built, not tested |
| 📏 **Measured** | A technical result actually observed (test counts, CI runs, demo output) |
| 💭 **Hypothetical** | A business metric the product could be judged on. **Not measured**; no baseline exists |

---

## Contents

1. [Product vision and executive summary](#1-product-vision-and-executive-summary)
2. [Problem statement](#2-problem-statement)
3. [Target users and personas](#3-target-users-and-personas)
4. [Jobs to be done](#4-jobs-to-be-done)
5. [Existing customer onboarding workflow and pain points](#5-existing-customer-onboarding-workflow-and-pain-points)
6. [Proposed solution](#6-proposed-solution)
7. [Product objectives and non-goals](#7-product-objectives-and-non-goals)
8. [Functional requirements](#8-functional-requirements)
9. [Non-functional requirements](#9-non-functional-requirements)
10. [User stories and acceptance criteria](#10-user-stories-and-acceptance-criteria)
11. [Customer onboarding journey](#11-customer-onboarding-journey)
12. [Feature prioritisation (MoSCoW)](#12-feature-prioritisation-moscow)
13. [Proposed product success metrics](#13-proposed-product-success-metrics)
14. [Security and data requirements](#14-security-and-data-requirements)
15. [Technical constraints and dependencies](#15-technical-constraints-and-dependencies)
16. [MVP scope](#16-mvp-scope)
17. [Requirements traceability matrix](#17-requirements-traceability-matrix)
18. [Delivered versus planned functionality](#18-delivered-versus-planned-functionality)
19. [Future product roadmap](#19-future-product-roadmap)
20. [Assumptions, risks and open questions](#20-assumptions-risks-and-open-questions)

---

## 1. Product vision and executive summary

**Vision.** Every closed deal starts a consistent, tracked onboarding, and every CSM and CS leader can see, with reasons, which customers need attention first.

**Summary.** The Customer Onboarding & Health Engine is a REST API that:

1. receives a signed "deal closed" event from a (simulated) CRM and creates the customer with a 14-day, 6-task onboarding plan, exactly once per deal;
2. tracks task progress;
3. scores onboarding health from 0 to 100 with an explanation for every deduction;
4. recommends prioritised actions to the customer's owner;
5. summarises the whole portfolio, including contract value at risk.

The MVP is delivered: 10 endpoints, 201 service tests, passing CI and a personally run end-to-end demo (📏 see [PDR section 1](PDR.md#1-executive-summary)). It is a local prototype on fictional data, with no live CRM and no deployment.

## 2. Problem statement

When a B2B deal closes, onboarding depends on someone noticing and setting it up by hand. Tasks slip without anyone seeing them, CSMs have no ranked view of what to do first, and leaders can't see how much contract value is at risk without a manual roll-up. The result is a slow, inconsistent start for new customers and late intervention when onboarding goes wrong.

*This problem statement is the author's hypothesis from professional experience. It has not been validated with users for this project.*

## 3. Target users and personas

Personas are **illustrative composites**, not interviewed individuals.

| Persona | Role | Goals | Frustrations (assumed) |
|---|---|---|---|
| **Priya, CSM** | Owns onboarding for a book of mid-market accounts | Start every onboarding on time; know which account needs her today | Learns about new deals late; checks every task by hand to find slippage |
| **Marcus, Head of Customer Success** | Leads the CS team, reports to the revenue leader | See risk across the portfolio; intervene before go-lives are missed | Risk reports are manual spreadsheets, out of date when read |
| **Alex, RevOps / GTM engineer** | Owns CRM workflows and integrations | Let CRM events drive post-sales work reliably and securely | Webhooks that can be forged or that create duplicates on retry |

## 4. Jobs to be done

| ID | When… | I want to… | So that… | Persona |
|---|---|---|---|---|
| JTBD-1 | a deal closes in the CRM | have the customer and onboarding plan created automatically | every customer starts the same way, without manual setup | Priya, Alex |
| JTBD-2 | I review my accounts | see a health score with the reasons behind it | I understand *why* a customer is at risk, not just *that* it is | Priya |
| JTBD-3 | I start my day | get a ranked list of actions per customer | I do the most important thing first | Priya |
| JTBD-4 | I report on the business | see at-risk contract value, stuck work and missed go-lives in one place | I can intervene early and report accurately | Marcus |
| JTBD-5 | the CRM retries or someone forges an event | be sure the system rejects forgeries and never duplicates customers | the data stays trustworthy | Alex |

## 5. Existing customer onboarding workflow and pain points

**Assumed current workflow** (a typical manual process, from the author's experience; not observed research):

```mermaid
flowchart LR
    A["Deal marked<br/>closed-won in CRM"] --> B["Sales emails or<br/>messages CS"]
    B --> C["CS lead assigns<br/>a CSM by hand"]
    C --> D["CSM copies a plan<br/>template into a tracker"]
    D --> E["Tasks tracked in<br/>spreadsheet or PM tool"]
    E --> F["Risk noticed when<br/>a deadline is missed<br/>or customer complains"]
    F --> G["Leader builds a<br/>manual risk report"]
```

| Step | Pain point | Engine response |
|---|---|---|
| Handover | Depends on someone remembering to tell CS; delays and gaps | Signed webhook creates the customer and plan immediately (FR-14) |
| Plan setup | Inconsistent plans; copy-paste errors | One standard 6-task, 14-day template (FR-05) |
| Tracking | Slippage invisible until late | Overdue, blocked and missed go-live detected on each check (FR-08) |
| Prioritisation | CSM scans every task in every account | Ranked actions per customer (FR-11, FR-12) |
| Reporting | Manual, stale roll-ups | Portfolio summary on demand (FR-19, FR-20) |
| CRM retries | Duplicate records | Idempotency by deal ID (FR-15) |

## 6. Proposed solution

A small REST service with four rule-based modules behind ten endpoints (architecture in [README section 4](README.md#4-architecture) and [PDR section 6](PDR.md#6-system-architecture)):

| Module | Responsibility |
|---|---|
| **Onboarding** | Generate the plan from a start date; recalculate progress |
| **Health** | Score 0–100 with reasons; classify status |
| **Actions** | Turn health findings into prioritised, owner-assigned actions |
| **Portfolio** | Aggregate health, value at risk and operational risk |
| **Webhook authentication** | Verify signature and timestamp before any parsing |
| **Storage** | Atomic JSON persistence, save-then-publish |

Deterministic rules were chosen over machine learning because every score must be explainable and no outcome data exists to train or calibrate on.

## 7. Product objectives and non-goals

**Objectives (MVP)**

| ID | Objective | Status |
|---|---|---|
| OBJ-1 | Automate onboarding creation from a CRM event, safely and exactly once per deal | ✅ |
| OBJ-2 | Make onboarding risk visible and explainable per customer | ✅ |
| OBJ-3 | Tell the CSM what to do first | ✅ |
| OBJ-4 | Give leaders a portfolio view of risk and value | ✅ |
| OBJ-5 | Prove behaviour with automated tests, CI and a repeatable demo | ✅ |

**Non-goals (explicitly out of scope for this release)**

- A live CRM integration (HubSpot, Salesforce or other). The CRM is simulated.
- AI, LLM or machine-learning scoring.
- A user interface beyond Swagger UI.
- User accounts, login, roles or multi-tenancy.
- Production deployment, hosting, monitoring or scaling.
- Notifications (email, Slack) or task assignment workflows.
- Historical trends or reporting over time.

## 8. Functional requirements

All FR-01 to FR-21 are ✅ **implemented and verified**. Tests for each are listed in [section 17](#17-requirements-traceability-matrix).

### Customer management

| ID | Requirement |
|---|---|
| FR-01 | The system shall create a customer from `company`, `owner` and `contract_value_usd`, assign a unique ID and return 201. Names are trimmed of surrounding whitespace. |
| FR-02 | The system shall reject a blank company or owner, a negative contract value and a non-finite contract value (`NaN`, `Infinity`) with 422, and store nothing. |
| FR-03 | The system shall list all customers. |
| FR-04 | The system shall return one customer with its onboarding plan, or 404 if unknown. |

### Onboarding plans and progress

| ID | Requirement |
|---|---|
| FR-05 | The system shall generate a 14-day plan of 6 tasks (kickoff, connect CRM, import data, configure workflows, train team, go-live and handover) from a start date. It returns 409 if a plan already exists and 422 for a start date so late that the plan would overflow the calendar. |
| FR-06 | The system shall update a task's status to `pending`, `in_progress`, `completed` or `blocked`; unknown customers, plans or tasks return 404, and invalid statuses return 422. |
| FR-07 | The system shall recalculate onboarding progress as the rounded percentage of completed tasks after each update. |

### Explainable health scoring

| ID | Requirement |
|---|---|
| FR-08 | The system shall score each customer with a plan from 100, deducting 10 per overdue incomplete task, 20 per blocked task and 25 for a missed go-live, with a floor of 0. A task due today is not overdue. |
| FR-09 | The system shall classify status as `on_track` (≥ 80), `needs_attention` (50–79), `at_risk` (< 50) or `not_assessed` (no plan). |
| FR-10 | The system shall return a plain-language reason for every deduction. A go-live is "missed" only if the target date has passed **and** the go-live task is not completed. Plans without a go-live task fall back to "any task incomplete". |

### Prioritised CSM recommendations

| ID | Requirement |
|---|---|
| FR-11 | The system shall recommend: `critical` escalate go-live (missed go-live); `high` create onboarding (no plan) and resolve blocker (per blocked task); `medium` follow up (per overdue, non-blocked task); `low` handover (all done) or monitor (nothing else applies). |
| FR-12 | The system shall sort actions by priority and assign each to the customer's owner. |
| FR-13 | The system shall not duplicate actions: a task that is blocked and overdue produces only `resolve_blocker`, and completing the go-live task clears the escalation. |

### Simulated CRM webhook

| ID | Requirement |
|---|---|
| FR-14 | On a valid `deal-closed` event, the system shall create the customer and onboarding plan in one step and return 201 with `created=true`. |
| FR-15 | The system shall be idempotent by `deal_id`: a repeat returns 200 with `created=false` and the stored customer unchanged, including progress made since, even under concurrent duplicate deliveries. |
| FR-16 | The system shall authenticate each event with an HMAC-SHA256 signature over `timestamp.body`, returning 401 for missing, malformed, wrong-secret or tampered signatures and 503 if no secret is configured. |
| FR-17 | The system shall accept only timestamps within ±300 seconds, checked before and after the body is received. The body read is limited to the time left in the window, so a stalled upload gets 401 when the window closes. |
| FR-18 | The system shall authenticate before parsing: unsigned requests never receive validation details or reserve a deal ID. Signed but invalid bodies return 422. All responses (201, 200, 401, 422, 503) and the signature headers are documented in OpenAPI. |

### Portfolio intelligence and operations

| ID | Requirement |
|---|---|
| FR-19 | The system shall report total customers, total contract value, at-risk contract value, average health and average progress, excluding unassessed customers from the averages. Money is aggregated exactly (decimal). |
| FR-20 | The system shall report the health distribution and operational risk counts (overdue tasks, blocked tasks, missed go-lives, completed onboardings), not counting live customers as missed go-lives. |
| FR-21 | The system shall expose a liveness check (`GET /health`). |

## 9. Non-functional requirements

All NFR-01 to NFR-10 are ✅ **implemented and verified**.

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Data quality | Validate all input at the boundary; never silently coerce invalid data into a stored value or KPI. |
| NFR-02 | Robustness | Validation errors must themselves always serialise (non-finite values in errors are sanitised), so bad input gives 422, never 500. |
| NFR-03 | Concurrency | Concurrent creates, task updates and duplicate webhooks must not lose updates or create duplicates. |
| NFR-04 | Storage integrity | Writes are atomic (temporary file, then replace); a failed write leaves no partial or temporary file. |
| NFR-05 | Consistency | Save before publish: if a write fails, neither disk nor memory changes. |
| NFR-06 | Persistence | Customers survive a restart; a missing data file or folder is handled. |
| NFR-07 | Explainability and determinism | Same plan and same assessment date always give the same score, actions and reasons; services accept an `as_of` date. |
| NFR-08 | Resource bounds | A webhook body read is bounded by the freshness window and cancelled cleanly; a rejected stalled upload does not touch stored customers. |
| NFR-09 | Quality assurance | Every bug fix gets a regression test; all suites run in GitHub Actions on every push and pull request. |
| NFR-10 | Documentation and data | Interactive OpenAPI docs at `/docs`; README with a Limitations section; repeatable demo; fictional data only. |

## 10. User stories and acceptance criteria

| ID | Story | Acceptance criteria | Requirements | Status |
|---|---|---|---|---|
| US-01 | As **Alex (RevOps)**, I want a closed deal to create the customer and plan automatically, so onboarding starts without manual work. | **Given** a correctly signed, fresh `deal-closed` event for a new `deal_id`, **when** it is posted, **then** the response is 201 with `created=true`, and the customer has a 6-task plan starting on the event's `start_date`. | FR-14 | ✅ |
| US-02 | As **Alex**, I want CRM retries to be safe, so a customer is never duplicated. | **Given** a customer already created for `deal_id` D, **when** the same event is delivered again (or twice at once), **then** the response is 200 with `created=false`, there is exactly one customer for D, and its task progress is unchanged. | FR-15 | ✅ |
| US-03 | As **Alex**, I want forged or stale events rejected, so only the real CRM can create customers. | **Given** a missing, malformed, wrong-secret or tampered signature, or a timestamp more than 300 s from server time, **when** it is posted, **then** the response is 401 and no customer is read or written. **Given** no configured secret, **then** 503. | FR-16, FR-17, FR-18 | ✅ |
| US-04 | As **Priya (CSM)**, I want to update task status, so the plan reflects reality. | **Given** a customer with a plan, **when** I set a task to `completed`, **then** progress is recalculated (e.g. 1 of 6 = 17%). **When** the status is invalid, **then** 422. | FR-06, FR-07 | ✅ |
| US-05 | As **Priya**, I want a health score with reasons, so I know why a customer is at risk. | **Given** a plan started 30 days ago with no task completed, **when** I request health, **then** the score is 15 (`at_risk`), with 6 "Overdue task" reasons and "Go-live deadline missed". | FR-08, FR-09, FR-10 | ✅ |
| US-06 | As **Priya**, I want a ranked action list, so I do the most important thing first. | **Given** a missed go-live and overdue tasks, **when** I request actions, **then** `escalate_go_live` (critical) comes first, followed by one `follow_up_task` per overdue task, all assigned to the owner. | FR-11, FR-12 | ✅ |
| US-07 | As **Priya**, I want the escalation to stop once the customer is live, so I'm not chasing a solved problem. | **Given** a missed go-live, **when** the go-live task is completed, **then** the critical escalation disappears, but remaining overdue tasks still produce follow-ups. | FR-10, FR-13 | ✅ |
| US-08 | As **Marcus (CS leader)**, I want a portfolio view, so I can see value at risk. | **Given** customers worth $48k, $36k and $60k where only the $36k customer is `at_risk`, **when** I request the summary, **then** total value is $144,000, at-risk value is $36,000, and the distribution counts each status. | FR-19, FR-20 | ✅ |
| US-09 | As **Priya**, I want to see when a customer was entered by hand without a plan. | **Given** a customer with no plan, **then** health is `not_assessed`, and the only action is `create_onboarding` (high). | FR-09, FR-11 | ✅ |
| US-10 | As **Marcus**, I want to see trends over time. | Health history per customer and portfolio over time. | FR-F01 | 🔲 |
| US-11 | As **Priya**, I want a dashboard instead of an API. | A read-only web view of my customers, scores and actions. | FR-F05 | 🔲 |

## 11. Customer onboarding journey

```mermaid
sequenceDiagram
    participant Sales as Sales / CRM (simulated)
    participant Engine as Onboarding Engine
    participant CSM as CSM (Priya)
    participant Lead as CS leader (Marcus)

    Sales->>Engine: Deal closed (signed webhook)
    Engine->>Engine: Create customer + 14-day plan (once per deal)
    CSM->>Engine: Check health and actions
    Engine-->>CSM: Score, reasons, ranked actions
    CSM->>Engine: Update task status (completed / blocked)
    Engine->>Engine: Recalculate progress and risk
    Lead->>Engine: Portfolio summary
    Engine-->>Lead: Value at risk, distribution, stuck work
    CSM->>Engine: Complete go-live task
    Engine-->>CSM: Escalation cleared, handover once all tasks are done
```

| Day (from start) | Milestone | What the engine does |
|---|---|---|
| 0 | Deal closed | Customer and plan created; all tasks `pending`; status `on_track` |
| 2 | Kickoff meeting | Overdue from day 3 if not completed (−10) |
| 5 | Connect CRM | As above |
| 7 | Import customer data | As above |
| 10 | Configure workflows | As above |
| 12 | Train customer success team | As above |
| 14 | Go-live and handover | After day 14, if not completed: missed go-live (−25) and critical escalation |
| any | Task blocked | −20 and a high-priority "resolve blocker" action |
| end | All tasks completed | Low-priority handover and value-review action |

## 12. Feature prioritisation (MoSCoW)

*Retrospective classification: how the delivered and proposed scope ranks for this MVP.*

| Priority | Features | Status |
|---|---|---|
| **Must have** | Customer create/list/get with validation (FR-01–04) · onboarding plan and task updates (FR-05–07) · explainable health scoring (FR-08–10) · authenticated, idempotent deal webhook (FR-14–17) · atomic, concurrency-safe storage (NFR-03–05) · automated tests in CI (NFR-09) | ✅ Delivered |
| **Should have** | Prioritised actions (FR-11–13) · portfolio intelligence (FR-19–20) · authenticate-before-parse and full OpenAPI contract (FR-18) · stalled-upload bound (NFR-08) · repeatable demo (NFR-10) | ✅ Delivered |
| **Could have** | Task completion timestamps (FR-F01) · read-only dashboard (FR-F05) · "live but unfinished" signal (FR-F06) · configurable weights (FR-F07) | 🔲 Proposed |
| **Won't have (this release)** | Live CRM integration (FR-F08) · user authentication (FR-F03) · database (FR-F02) · ML scoring · notifications · production deployment | 🔲 Deferred |

## 13. Proposed product success metrics

### 📏 Measured technical results (verified)

| Metric | Result | Evidence |
|---|---|---|
| Endpoints delivered | 10 of 10 planned | `app/main.py`; demo exercises all 10 |
| FastAPI service tests | 201 passing | `python -m pytest tests -q` |
| Onboarding project tests | 211 passing | `python -m pytest -q` |
| Repository-wide Python tests | 236 passing | [PDR section 10](PDR.md#10-testing-and-quality-assurance) |
| JavaScript tests | passing | `node scoring_logic.test.js` |
| CI on `main` | 3 of 3 jobs passing | [Run 47914623370](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370) |
| Automated review threads resolved | 14 of 14 (13 explicitly confirmed fixed) | [PDR section 11](PDR.md#11-proofline-review-remediation) |
| Demo scenes completed personally | 6 of 6, results matched script | [PDR section 12](PDR.md#12-verified-personal-demonstration-outcomes) |

### 💭 Hypothetical business metrics (not measured)

These are the metrics a pilot **could** use to judge the product. **None has been measured, and no baseline exists.**

| Metric | Definition | How it would be measured | Linked objective |
|---|---|---|---|
| Time to onboarding start | Time from deal closed-won to plan created | CRM close timestamp vs plan creation | OBJ-1 |
| On-time go-live rate | % of onboardings whose go-live task is completed by the target date | Requires completion timestamps (FR-F01) | OBJ-2 |
| Early risk detection | Days between a customer turning `at_risk` and its target go-live | Requires health history (FR-F01) | OBJ-2 |
| Action follow-through | % of critical/high actions resolved within N days | Requires action tracking (not designed) | OBJ-3 |
| CSM admin time saved | Hours per week spent on manual plan setup and status checks | Before/after time study with real CSMs | OBJ-1, OBJ-3 |
| Contract value at risk, trend | At-risk value over time | Requires portfolio history (FR-F01) | OBJ-4 |
| Duplicate customer records | Duplicates created by CRM retries | Should be zero by design (FR-15); verify in a pilot | OBJ-1 |

## 14. Security and data requirements

| ID | Requirement | Status |
|---|---|---|
| SEC-01 | Webhook events authenticated with HMAC-SHA256 over timestamp and raw body; constant-time comparison | ✅ (FR-16) |
| SEC-02 | Timestamp freshness ±300 s, checked before and after upload; stalled uploads bounded | ✅ (FR-17, NFR-08) |
| SEC-03 | Fail closed: no secret configured → 503 | ✅ (FR-16) |
| SEC-04 | Authenticate before parsing; unsigned callers get no validation detail and cannot reserve a deal ID | ✅ (FR-18) |
| SEC-05 | Secrets supplied through the environment (`WEBHOOK_SECRET`), never committed | ✅ |
| DATA-01 | Fictional data only in code, tests, docs and demo | ✅ |
| DATA-02 | Customer data file is git-ignored; the demo runs from an isolated temporary copy and never touches it | ✅ |
| DATA-03 | Atomic writes; no partial files | ✅ (NFR-04) |
| SEC-F1 | Authentication and authorisation for the nine CSM-facing endpoints | 🔲 (FR-F03) |
| SEC-F2 | Secret rotation, replay nonce store, rate limiting, request-size cap, TLS and reverse-proxy body timeouts | 🔲 (FR-F04) |
| DATA-F1 | Data retention, backup and personal-data handling policy before any real customer data is used | 🔲 |

## 15. Technical constraints and dependencies

| Type | Item |
|---|---|
| Runtime | Python 3.13 (CI); Node 22 for the repository's JavaScript tests |
| Pinned dependencies | FastAPI 0.165.1, Starlette 1.10.0, pydantic 2.14.4, uvicorn 0.55.0, httpx 0.29.0, pytest 9.2.0 ([requirements.txt](requirements.txt)) |
| Storage | One JSON file, one process, in-process lock; no database |
| Configuration | `WEBHOOK_SECRET` environment variable required for the webhook |
| Time | Health, actions and portfolio use the server's current local date |
| External systems | None. The CRM is simulated with signed curl requests |
| Reuse | `calculate_progress` from the earlier [portfolio_engine.py](portfolio_engine.py) prototype |
| CI | GitHub Actions workflow [python-tests.yml](../.github/workflows/python-tests.yml) |

## 16. MVP scope

**In scope (delivered):** FR-01 to FR-21, NFR-01 to NFR-10, SEC-01 to SEC-05 and DATA-01 to DATA-03, delivered through [PR #9](https://github.com/kartikeyj94-maker/builder-track-2027/pull/9) (endpoints 1–6) and [PR #10](https://github.com/kartikeyj94-maker/builder-track-2027/pull/10) (endpoints 7–10, webhook security, review fixes, documentation).

**Out of scope:** everything under [non-goals](#7-product-objectives-and-non-goals) and all 🔲 items.

**MVP exit criteria (all met 📏):** all 10 endpoints implemented · every FR covered by at least one passing test · CI green on `main` · all automated review threads resolved · end-to-end demo run personally with results matching the script.

## 17. Requirements traceability matrix

Tests are in [tests/](tests/): `test_api.py` (API level), `test_health.py`, `test_actions.py`, `test_portfolio_summary.py` and `test_storage.py` (service level). All listed tests pass on `main` at `6ee9817`.

| Req | Endpoint(s) | Verifying tests | Status |
|---|---|---|---|
| FR-01 | `POST /customers` | `test_api`: `test_create_customer`, `test_customer_names_are_trimmed` | ✅ |
| FR-02 | `POST /customers` | `test_api`: `test_invalid_customer`, `test_nonfinite_numeric_request` | ✅ |
| FR-03 | `GET /customers` | `test_api`: `test_list_customers`, `test_empty_customer_list` | ✅ |
| FR-04 | `GET /customers/{customer_id}` | `test_api`: `test_retrieve_customer`, `test_customer_not_found` | ✅ |
| FR-05 | `POST /customers/{customer_id}/onboarding` | `test_api`: `test_create_onboarding_plan`, `test_duplicate_onboarding_plan`, `test_onboarding_customer_not_found`, `test_onboarding_date_overflow`, `test_maximum_valid_onboarding_start_date` | ✅ |
| FR-06 | `PATCH /customers/{customer_id}/tasks/{task_id}` | `test_api`: `test_update_task_progress`, `test_update_nonexistent_task`, `test_invalid_task_status` | ✅ |
| FR-07 | `PATCH /customers/{customer_id}/tasks/{task_id}` | `test_api`: `test_update_task_progress`, `test_complete_onboarding` | ✅ |
| FR-08 | `GET /customers/{customer_id}/health` | `test_health`: `test_healthy_customer`, `test_overdue_task_penalty`, `test_blocked_task_penalty`, `test_overdue_and_blocked_task`, `test_missed_go_live_penalty`, `test_health_score_cannot_be_negative`, `test_task_due_today_is_not_overdue` · `test_api`: `test_customer_health_on_track`, `test_customer_health_after_blocked_task` | ✅ |
| FR-09 | `GET /customers/{customer_id}/health` | `test_health`: `test_health_classification_boundaries`, `test_customer_without_onboarding` · `test_api`: `test_customer_health_without_onboarding`, `test_customer_health_not_found` | ✅ |
| FR-10 | `GET /customers/{customer_id}/health` | `test_health`: `test_health_reasons_are_explainable`, `test_completed_go_live_prevents_missed_go_live_penalty`, `test_incomplete_go_live_after_target_is_missed`, `test_go_live_due_today_is_not_missed`, `test_legacy_plan_without_go_live_task_uses_fallback`, `test_go_live_title_matches_onboarding_template` | ✅ |
| FR-11 | `GET /customers/{customer_id}/actions` | `test_actions`: `test_action_without_onboarding`, `test_blocked_task_action`, `test_overdue_task_action`, `test_missed_go_live_action`, `test_completed_onboarding_action`, `test_healthy_customer_action` · `test_api`: `test_customer_actions_blocked_task` | ✅ |
| FR-12 | `GET /customers/{customer_id}/actions` | `test_actions`: `test_actions_sorted_by_priority`, `test_actions_assigned_to_customer_owner` | ✅ |
| FR-13 | `GET /customers/{customer_id}/actions` | `test_actions`: `test_blocked_and_overdue_no_duplicate_actions`, `test_completed_go_live_does_not_escalate`, `test_completed_go_live_still_resolves_blocker` · `test_api`: `test_completing_go_live_clears_escalation_across_api` | ✅ |
| FR-14 | `POST /webhooks/deal-closed` | `test_api`: `test_webhook_creates_customer_and_onboarding`, `test_webhook_persists_customer_and_plan` | ✅ |
| FR-15 | `POST /webhooks/deal-closed` | `test_api`: `test_webhook_duplicate_event`, `test_webhook_different_deals`, `test_webhook_replay_preserves_progress`, `test_webhook_concurrent_duplicate_events`, `test_webhook_replay_response_matches_documented_contract` | ✅ |
| FR-16 | `POST /webhooks/deal-closed` | `test_api`: `test_webhook_rejects_unsigned_event`, `test_webhook_rejects_missing_auth_header`, `test_webhook_rejects_signature_from_wrong_secret`, `test_webhook_rejects_malformed_signature`, `test_webhook_rejects_tampered_body`, `test_webhook_fails_closed_without_secret` | ✅ |
| FR-17 | `POST /webhooks/deal-closed` | `test_api`: `test_webhook_rejects_timestamp_outside_tolerance`, `test_webhook_accepts_timestamp_within_tolerance`, `test_webhook_rejects_malformed_timestamp`, `test_webhook_rejects_signature_moved_to_new_timestamp`, `test_webhook_rejects_signature_that_expires_during_upload`, `test_webhook_timestamp_boundaries_with_upload_delay`, `test_webhook_rejects_upload_that_stalls_past_the_deadline` | ✅ |
| FR-18 | `POST /webhooks/deal-closed` | `test_api`: `test_webhook_unsigned_invalid_payload_gets_401_not_422`, `test_webhook_unsigned_duplicate_does_not_reveal_customer`, `test_webhook_unsigned_event_cannot_reserve_deal_id`, `test_webhook_signed_but_invalid_body_is_422`, `test_webhook_rejects_blank_deal_id`, `test_webhook_rejects_negative_contract`, `test_webhook_openapi_documents_signed_request`, `test_webhook_openapi_documents_replay_response` | ✅ |
| FR-19 | `GET /portfolio/summary` | `test_portfolio_summary`: `test_empty_portfolio`, `test_total_contract_value`, `test_at_risk_contract_value`, `test_average_health_score`, `test_average_onboarding_progress`, `test_unassessed_customers_excluded_from_averages`, `test_decimal_contract_aggregation` · `test_api`: `test_portfolio_summary_after_deal_closed` | ✅ |
| FR-20 | `GET /portfolio/summary` | `test_portfolio_summary`: `test_health_distribution`, `test_portfolio_operational_risks`, `test_portfolio_excludes_live_customers_from_missed_go_live` · `test_api`: `test_portfolio_summary_reflects_task_updates`, `test_portfolio_summary_customer_without_plan` | ✅ |
| FR-21 | `GET /health` | `test_api`: `test_health` | ✅ |
| NFR-01 | all write endpoints | `test_api`: `test_invalid_customer`, `test_nonfinite_numeric_request`, `test_invalid_task_status`, `test_webhook_rejects_negative_contract` | ✅ |
| NFR-02 | all endpoints | `test_api`: `test_nested_nonfinite_validation`, `test_nonfinite_numeric_request` | ✅ |
| NFR-03 | write endpoints, webhook | `test_api`: `test_concurrent_customer_creation`, `test_concurrent_duplicate_onboarding`, `test_concurrent_task_updates`, `test_webhook_concurrent_duplicate_events` · `test_storage`: `test_concurrent_storage_saves` | ✅ |
| NFR-04 | storage | `test_storage`: `test_failed_save_removes_temporary_file`, `test_successful_save_removes_temporary_file`, `test_invalid_numbers_preserve_existing_data` | ✅ |
| NFR-05 | webhook, write endpoints | `test_api`: `test_webhook_failed_storage_does_not_publish` | ✅ |
| NFR-06 | storage | `test_storage`: `test_save_and_load_customers`, `test_update_customer_storage`, `test_load_missing_file`, `test_create_missing_directory` | ✅ |
| NFR-07 | health, actions, portfolio | `test_portfolio_summary`: `test_portfolio_assessment_date` · fixed `as_of` dates throughout `test_health` and `test_actions` | ✅ |
| NFR-08 | `POST /webhooks/deal-closed` | `test_api`: `test_remaining_freshness_window`, `test_webhook_body_read_is_bounded_by_remaining_window`, `test_webhook_stall_timer_fires_for_a_positive_deadline`, `test_webhook_stall_rejection_leaves_existing_customer_untouched`, `test_read_body_within_cancels_its_read_when_cancelled_from_outside`, `test_webhook_expired_timestamp_rejected_before_body_is_read` | ✅ |
| NFR-09 | — | [CI run 47914623370](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370): `onboarding-tests`, `python-tests`, `signal-tests` | ✅ |
| NFR-10 | `/docs` | `test_api`: `test_webhook_openapi_documents_signed_request`; [README](README.md), [DEMO](DEMO.md) | ✅ |
| FR-F01 to FR-F08 | — | none (not built) | 🔲 |

## 18. Delivered versus planned functionality

| Capability | MVP plan | Delivered | Notes |
|---|---|---|---|
| Customer CRUD (create, list, get) | ✅ | ✅ | Update and delete were never in scope |
| Onboarding plan generation | ✅ | ✅ | Fixed 6-task template; not configurable |
| Task status updates and progress | ✅ | ✅ | Completion dates not stored |
| Explainable health scoring | ✅ | ✅ | Go-live rule corrected after review (PR #10) |
| Prioritised CSM actions | ✅ | ✅ | |
| Simulated CRM webhook | ✅ | ✅ | Hardened beyond the original plan: HMAC, freshness rechecks, stalled-upload bound, documented OpenAPI contract |
| Portfolio intelligence | ✅ | ✅ | |
| Repeatable demo | ✅ | ✅ | Runs from an isolated copy after review finding 5 |
| User authentication (CSM endpoints) | — | ❌ | Proposed: FR-F03 |
| Live CRM integration | — | ❌ | Non-goal; proposed: FR-F08 |
| Dashboard UI | — | ❌ | Proposed: FR-F05 |
| Trends and history | — | ❌ | Proposed: FR-F01 |

## 19. Future product roadmap

All 🔲 **proposed**. No work has started; development is frozen.

| ID | Requirement | Horizon | Depends on |
|---|---|---|---|
| FR-F01 | Store task completion timestamps; keep health and portfolio history for trends | Next | — |
| FR-F02 | Replace the JSON file with SQLite/PostgreSQL and migrations | Next | — |
| FR-F03 | Authentication and role-based authorisation for the nine CSM-facing endpoints | Next | FR-F02 |
| FR-F04 | Webhook hardening: secret rotation, replay nonce store, rate limiting, request-size cap, reverse proxy with body timeouts | Next | FR-F02 |
| FR-F05 | Read-only CSM dashboard on top of the API | Later | FR-F03 |
| FR-F06 | "Live but onboarding unfinished" signal and action | Later | FR-F01 |
| FR-F07 | Configurable scoring weights, calibrated against real outcome data | Later | FR-F01, pilot data |
| FR-F08 | Live CRM integration with a HubSpot or Salesforce sandbox | Exploratory | FR-F03, FR-F04 |

## 20. Assumptions, risks and open questions

### Assumptions

| ID | Assumption | How it could be tested |
|---|---|---|
| A-1 | Manual Sales-to-CS handover is a common source of delay | Interviews with CS leaders (not done) |
| A-2 | One standard 14-day, 6-task plan is a useful default for mid-market onboarding | Compare with real onboarding templates (not done) |
| A-3 | CSMs will trust rule-based scores more than opaque ones | User testing with CSMs (not done) |
| A-4 | Penalty weights −10 / −20 / −25 and thresholds 80 / 50 are reasonable starting points | Calibrate against outcome data (none available) |
| A-5 | A CRM can send signed webhooks in this custom format, or a small adapter can translate | Sandbox integration (FR-F08) |

### Risks

| ID | Risk | Impact | Mitigation |
|---|---|---|---|
| R-1 | Scoring weights don't reflect real risk | Misleading priorities | Explainable reasons; configurable, calibrated weights (FR-F07) |
| R-2 | Nine endpoints have no authentication | Unauthorised access if exposed | Local prototype only; FR-F03 before any exposure |
| R-3 | JSON storage under real load or several processes | Lost or inconsistent data | Single process documented; FR-F02 |
| R-4 | Slow-connection resource exhaustion | Server tied up | Body read bounded by the window; reverse proxy in FR-F04 |
| R-5 | AI-assisted code the author cannot yet maintain alone | Slower debugging and change | Paused proficiency assessment to resume ([PDR section 17](PDR.md#17-learning-outcomes-and-deferred-proficiency-assessment)) |
| R-6 | Overstating a prototype as a product | Credibility | This PRD's status labels; Limitations in every document |

### Open questions

1. Which CRM would a first pilot use, and can it sign webhooks, or is an adapter needed?
2. Should plan templates vary by segment or product, and who owns them?
3. Who should see which customers once user authentication exists (CSM, team lead, leadership)?
4. What outcome data (go-live dates, renewals, escalations) would be available to calibrate scoring?
5. Which hypothetical metric in [section 13](#13-proposed-product-success-metrics) would a CS leader actually use to judge a pilot?
