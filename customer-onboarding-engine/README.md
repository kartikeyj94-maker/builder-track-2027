# Customer Onboarding & Health Engine

A FastAPI prototype that turns a closed sales deal into a tracked customer onboarding plan, scores each customer's onboarding health with explainable rules, recommends prioritised actions for Customer Success Managers (CSMs), and rolls everything up into a portfolio view.

Independent (unaffiliated), fictional-data GTM engineering portfolio project. **Not affiliated with any organization named in earlier project drafts.** All company names, people and deal IDs in this repository and its demo are fictional.

> **What this is and is not**
>
> | | This project | Not this |
> |---|---|---|
> | **Intelligence** | Deterministic, rule-based scoring and recommendations. The same input always gives the same output, and every score comes with its reasons. | No LLM, machine learning or statistical model is used anywhere. |
> | **CRM integration** | A **simulated** CRM: you send signed `deal-closed` events yourself (curl or the demo helpers). | No live HubSpot, Salesforce or other CRM connection. The webhook signature format is a custom protocol, not a vendor's. |
> | **Maturity** | A local prototype with atomic JSON-file storage and automated tests. | Not production-ready: single process, no user authentication on most endpoints, no deployment. |
> | **Authorship** | Code written with **AI assistance** (Claude Code) under the author's direction, including the review remediation in PR #10. | Not a claim of independent proficiency. See [Development approach](#development-approach). |
> | **Status** | Merged to `main` through [PR #9](https://github.com/kartikeyj94-maker/builder-track-2027/pull/9) and [PR #10](https://github.com/kartikeyj94-maker/builder-track-2027/pull/10); [main CI passing](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370); end-to-end [demo](DEMO.md) run personally by the author. | Not deployed anywhere and not used by real customers. |

**Product documents:** [Product Requirements Document (PRD)](PRD.md) · [Product Development Report (PDR)](PDR.md) · [Five-minute demo (DEMO)](DEMO.md)

---

## Contents

1. [Business problem and target users](#1-business-problem-and-target-users)
2. [Capabilities and value proposition](#2-capabilities-and-value-proposition)
3. [REST API (10 endpoints)](#3-rest-api-10-endpoints)
4. [Architecture](#4-architecture)
5. [Customer onboarding lifecycle](#5-customer-onboarding-lifecycle)
6. [Explainable health scoring](#6-explainable-health-scoring)
7. [Prioritised CSM recommendations](#7-prioritised-csm-recommendations)
8. [Simulated CRM webhook: authentication and idempotency](#8-simulated-crm-webhook-authentication-and-idempotency)
9. [Portfolio intelligence](#9-portfolio-intelligence)
10. [Local installation and setup](#10-local-installation-and-setup)
11. [Swagger API demonstration](#11-swagger-api-demonstration)
12. [Automated testing and CI](#12-automated-testing-and-ci)
13. [Verified test counts](#13-verified-test-counts)
14. [Known limitations and future improvements](#14-known-limitations-and-future-improvements)
- [Five-minute product demo](#five-minute-product-demo)
- [Development approach](#development-approach)
- [Earlier prototypes in this folder](#earlier-prototypes-in-this-folder)

---

## 1. Business problem and target users

**The problem.** The handover from Sales to Customer Success is where many B2B customers first get a bad experience. A deal closes in the CRM, but:

- onboarding starts late or inconsistently because someone has to set it up by hand;
- slipping tasks are noticed only when the customer complains;
- CSMs juggle many accounts without a clear "what should I do first?";
- leaders cannot see which contract value is at risk across the portfolio.

**Target users.**

| User | What they need |
|---|---|
| **CSM / onboarding manager** | A plan created automatically when a deal closes, and a ranked list of what to do next for each customer. |
| **CS / RevOps leader** | A portfolio view: health distribution, at-risk contract value, overdue and blocked work, missed go-lives. |
| **RevOps / GTM engineer** | A small, testable service that shows how CRM events can drive post-sales workflows. |

## 2. Capabilities and value proposition

| Capability | What it does | Value |
|---|---|---|
| **Event-driven onboarding** | A signed `deal-closed` event creates the customer and a 6-task, 14-day onboarding plan. | No manual setup; every new customer starts the same way. |
| **Explainable health scoring** | A 0–100 score with a status and a plain-language reason for every point deducted. | CSMs can see *why* a customer is at risk, not just that it is. |
| **Prioritised recommendations** | Ranked actions (critical → low) tied to specific tasks and the customer owner. | A clear "do this first" list per account. |
| **Portfolio intelligence** | Totals, health distribution, at-risk contract value, risk counts. | Leadership visibility in one call. |
| **Safe event intake** | HMAC-signed webhooks, idempotent by deal ID, thread-safe, atomic writes. | Forged events are rejected and CRM retries don't create duplicates. |

## 3. REST API (10 endpoints)

| # | Method | Path | Description |
|---|---|---|---|
| 1 | `GET` | `/health` | Service liveness check. Returns `{"status": "healthy"}`. (Not customer health.) |
| 2 | `POST` | `/customers` | Create a customer (`company`, `owner`, `contract_value_usd`). Returns `201`. |
| 3 | `GET` | `/customers` | List all customers. |
| 4 | `GET` | `/customers/{customer_id}` | Get one customer, including its onboarding plan. `404` if unknown. |
| 5 | `POST` | `/customers/{customer_id}/onboarding` | Generate the onboarding plan from a `start_date`. `409` if a plan already exists. |
| 6 | `PATCH` | `/customers/{customer_id}/tasks/{task_id}` | Update a task status: `pending`, `in_progress`, `completed` or `blocked`. Progress is recalculated. |
| 7 | `GET` | `/customers/{customer_id}/health` | Explainable health score, status, risk counts and reasons, assessed on the server's current date (returned as `assessed_on`). |
| 8 | `GET` | `/customers/{customer_id}/actions` | Prioritised recommended actions for the customer's owner. |
| 9 | `POST` | `/webhooks/deal-closed` | **Simulated CRM** webhook. Requires an HMAC signature. `201` creates the customer and plan; `200` returns the existing customer for a repeated `deal_id` (idempotent replay). |
| 10 | `GET` | `/portfolio/summary` | Portfolio totals, health distribution, at-risk value and operational risk counts. |

Input is validated at the boundary with pydantic: blank names, negative or non-finite contract values (`NaN`, `Infinity`) and out-of-range dates are rejected with `422` and never silently stored. Interactive documentation: `http://127.0.0.1:8000/docs` (see [section 11](#11-swagger-api-demonstration)).

## 4. Architecture

```mermaid
flowchart LR
    CRM["Simulated CRM<br/>(curl / demo helpers)"]
    CSM["CSM or reviewer<br/>(Swagger UI / curl)"]

    subgraph API["FastAPI app · app/main.py"]
        AUTH["webhook_auth.py<br/>HMAC + timestamp check"]
        ROUTES["10 REST endpoints<br/>pydantic validation · models.py"]
        LOCK["In-memory customer store<br/>guarded by a threading.Lock"]
    end

    subgraph SERVICES["Rule-based services · app/services/"]
        ONB["onboarding.py<br/>6-task plan · progress"]
        HEALTH["health.py<br/>score · status · reasons"]
        ACTIONS["actions.py<br/>prioritised actions"]
        PORT["portfolio.py<br/>portfolio roll-up"]
    end

    STORE[("storage.py<br/>data/customer_records.json<br/>atomic write: temp file + replace")]

    CRM -- "POST /webhooks/deal-closed<br/>signed" --> AUTH
    AUTH -- "verified raw body" --> ROUTES
    CSM -- "customers · tasks · health ·<br/>actions · portfolio" --> ROUTES
    ROUTES --> LOCK
    ROUTES --> ONB
    ROUTES --> HEALTH
    ROUTES --> ACTIONS
    ROUTES --> PORT
    ACTIONS --> HEALTH
    PORT --> HEALTH
    LOCK -- "save before publish" --> STORE
```

**Key design choices**

- **One source of truth for risk.** `actions.py` and `portfolio.py` both call `health.py`, so a rule fixed in one place is fixed in all three outputs.
- **Save, then publish.** Each write builds an updated copy, saves it atomically to disk, and only then updates the in-memory store. A failed save leaves both disk and memory unchanged.
- **One lock for every read-modify-write.** Concurrent duplicate webhooks or task updates can't interleave.
- **Authenticate before parsing.** The webhook body is verified as raw bytes before any JSON parsing or customer lookup.

## 5. Customer onboarding lifecycle

```mermaid
flowchart TD
    A["Deal closed in CRM"] -->|signed webhook| B["Customer created<br/>(or existing one returned, same deal_id)"]
    M["POST /customers<br/>(manual entry)"] --> N["Customer without plan<br/>health: not_assessed"]
    N -->|"POST /customers/{id}/onboarding"| C
    B --> C["14-day plan generated<br/>6 tasks, all pending"]
    C --> D["Tasks progress<br/>PATCH task status"]
    D --> E{"Health check"}
    E -->|on track| D
    E -->|overdue / blocked| F["Follow-up or unblock actions"]
    F --> D
    E -->|"target passed and<br/>go-live not completed"| G["Critical: escalate go-live"]
    G --> D
    D -->|"go-live task completed"| H["Customer live"]
    H -->|all tasks completed| I["Low: schedule handover<br/>and value review"]
```

The plan template ([app/services/onboarding.py](app/services/onboarding.py)), counted in days from `start_date`:

| Day | Task |
|---|---|
| 2 | Kickoff meeting |
| 5 | Connect CRM |
| 7 | Import customer data |
| 10 | Configure workflows |
| 12 | Train customer success team |
| 14 | **Go-live and handover** (the go-live milestone, `GO_LIVE_TASK_TITLE`) |

Progress is the percentage of completed tasks, rounded to a whole number.

## 6. Explainable health scoring

Rule-based, in [app/services/health.py](app/services/health.py).

**Inputs.** The score is a function of two inputs: the customer's onboarding plan (task statuses, due dates, target go-live) **and an assessment date**. Whether a task is "overdue" or a go-live is "missed" depends entirely on that date. The service functions `calculate_customer_health`, `generate_recommended_actions` and `generate_portfolio_summary` take it as an `as_of` argument (tests pass fixed dates). The API endpoints pass the **server's current local date** (`date.today()`) and return it as `assessed_on`, so the same unchanged customer can score differently tomorrow.

Every customer with a plan starts at **100**, and each rule that fires deducts points and adds a reason:

| Rule | Penalty | Reason text |
|---|---|---|
| Each incomplete task past its due date | −10 | `Overdue task: <title>` |
| Each blocked task | −20 | `Blocked task: <title>` |
| Missed go-live (see below) | −25 | `Go-live deadline missed` |

The score never goes below 0. **Status:** `on_track` ≥ 80 · `needs_attention` 50–79 · `at_risk` < 50 · `not_assessed` when there is no onboarding plan yet. A task due *today* is not overdue. A task that is blocked *and* overdue receives both penalties.

### Missed go-live rule

A **missed go-live** is flagged only when the target go-live date has passed **and** the `"Go-live and handover"` task (`GO_LIVE_TASK_TITLE` in [app/models.py](app/models.py)) is not completed.

- A completed go-live task means the customer is live, even if other onboarding tasks are still open.
- Open tasks are still penalised on their own: −10 per overdue task, −20 per blocked task, with a follow-up or unblock action for each.
- **Legacy fallback:** a plan with no go-live task keeps the original rule: missed if the target date has passed and *any* task is incomplete.

This rule was corrected in PR #10 after review: previously, one late internal task could trigger a critical escalation for a customer who was already live.

**Example (from the demo):** a customer whose plan started 30 days ago with nothing completed scores 100 − 6×10 − 25 = **15 (`at_risk`)**. Once the go-live task is completed, it scores 100 − 5×10 = **50 (`needs_attention`)**. The escalation disappears, but the five overdue tasks stay visible.

## 7. Prioritised CSM recommendations

Rule-based, in [app/services/actions.py](app/services/actions.py). Every action is assigned to the customer's `owner` and sorted by priority:

| Priority | Action type | When |
|---|---|---|
| `critical` | `escalate_go_live` | Missed go-live (section 6). |
| `high` | `create_onboarding` | The customer has no onboarding plan. |
| `high` | `resolve_blocker` | A task is blocked (one per task). |
| `medium` | `follow_up_task` | A task is overdue and not blocked (one per task). |
| `low` | `customer_handover` | Every task is completed. |
| `low` | `monitor_progress` | Nothing else applies. |

A blocked task that is also overdue produces only the `resolve_blocker` action, so the CSM doesn't see the same task twice.

## 8. Simulated CRM webhook: authentication and idempotency

`POST /webhooks/deal-closed` (in [app/main.py](app/main.py)) only accepts events signed with a shared secret. Verification lives in [app/webhook_auth.py](app/webhook_auth.py).

This is a **custom protocol for a simulated CRM**. It is not HubSpot's (or any vendor's) real webhook format, and there is no live CRM integration.

| Header | Value |
|---|---|
| `X-Webhook-Timestamp` | Unix time in whole seconds, ASCII digits only |
| `X-Webhook-Signature` | `v1=` + lowercase hex `HMAC-SHA256(key=WEBHOOK_SECRET, message=timestamp + "." + raw_body)` |

**Authentication**

- The signature covers the **exact raw request bytes**. The server parses the JSON only after the signature has been verified.
- The timestamp must be within **300 seconds** of server time, in either direction. Freshness is checked **twice**: before the body is read (a stale request is refused without reading its body) and again after the body has been received and its signature verified, so a slow upload can't finish outside the window. The body read itself is limited to the time left in the window (up to 600 s for a timestamp dated up to 300 s in the future), so an upload that stalls is rejected with `401` when the window closes instead of staying pending.
- Signatures are compared in constant time (`hmac.compare_digest`).
- Responses: `201` new deal (`created: true`); `200` existing deal, an idempotent replay (`created: false`); `401` for a missing, malformed, expired or invalid signature; `503` if `WEBHOOK_SECRET` is unset or blank (fails closed); `422` if the signature is valid but the payload is invalid. All of these are documented in `/openapi.json`.
- An unauthenticated request never reads, creates, returns or reserves a customer record.

**Idempotency.** CRMs retry webhooks. If an event's `deal_id` already exists, the endpoint returns the existing customer with `200` and `"created": false`, and its progress is untouched. A new `deal_id` returns `201` with `"created": true`. Concurrent duplicate deliveries are serialised by the lock and produce exactly one customer (covered by a test).

**Signing a request yourself** (this is what the demo helper does):

```bash
BODY='{"deal_id":"DEAL-9001","company":"Bluepeak Logistics","owner":"Priya Raman","contract_value_usd":48000,"start_date":"2026-12-07"}'
TS=$(date +%s)
SIG="v1=$(printf '%s.%s' "$TS" "$BODY" | openssl dgst -sha256 -hmac "$WEBHOOK_SECRET" | awk '{print $NF}')"
curl -s -X POST http://127.0.0.1:8000/webhooks/deal-closed \
  -H "Content-Type: application/json" -H "X-Webhook-Timestamp: $TS" -H "X-Webhook-Signature: $SIG" \
  -d "$BODY"
```

## 9. Portfolio intelligence

`GET /portfolio/summary` ([app/services/portfolio.py](app/services/portfolio.py)) recalculates health for every customer using one shared assessment date (the server's current date, returned as `assessed_on`):

| Field | Meaning |
|---|---|
| `total_customers`, `customers_with_onboarding`, `assessed_customers` | Portfolio size and coverage. |
| `total_contract_value_usd`, `at_risk_contract_value_usd` | Contract value, summed as `Decimal` to avoid floating-point drift. At-risk means health status `at_risk`. |
| `average_health_score`, `average_onboarding_progress` | Averages over customers with a plan (`null` if none). |
| `completed_onboardings` | Customers at 100% progress. |
| `overdue_tasks`, `blocked_tasks`, `missed_go_live` | Operational risk counts across the portfolio. |
| `health_distribution` | Count per status: `on_track`, `needs_attention`, `at_risk`, `not_assessed`. |

## 10. Local installation and setup

Requires **Python 3.13**. Run every command from this folder (`customer-onboarding-engine/`), because the app imports `portfolio_engine.py` from here.

```bash
cd customer-onboarding-engine
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt        # pinned versions

# Required for the webhook (fails closed with 503 without it).
# The app does not read .env files, so export it in this shell. See .env.example.
export WEBHOOK_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"

python -m uvicorn app.main:app --reload           # http://127.0.0.1:8000
```

**Data.** Customers are stored in `data/customer_records.json`, which is git-ignored and created on first write. The location is fixed relative to the code (no setting changes it). Don't rename or move this file to get an empty portfolio for a demo: an interrupted or repeated run can then overwrite your backup with demo records. Instead, run the server from a throwaway copy of the app, as described in [DEMO.md](DEMO.md#before-the-demo-2-minutes-not-timed). The copy starts empty and never touches this file.

## 11. Swagger API demonstration

With the server running, open **http://127.0.0.1:8000/docs**. Steps 2, 4 and 6 create and change records. To keep them out of your own data, start the server from the throwaway demo copy in [DEMO.md](DEMO.md#before-the-demo-2-minutes-not-timed) rather than with the command in section 10.

1. **`GET /health`** → *Try it out* → *Execute*: `{"status": "healthy"}`.
2. **`POST /customers`**: create `{"company": "Lumen Ridge Health", "owner": "Sam Okafor", "contract_value_usd": 60000}` and copy the returned `id`.
3. **`GET /customers/{customer_id}/actions`**: shows `create_onboarding`, because there is no plan yet.
4. **`POST /customers/{customer_id}/onboarding`** with `{"start_date": "<a date about 30 days ago>"}`: every task is now overdue.
5. **`GET /customers/{customer_id}/health`** and **`/actions`**: an `at_risk` score with reasons, and a critical go-live escalation.
6. **`PATCH /customers/{customer_id}/tasks/{task_id}`** for the "Go-live and handover" task with `{"status": "completed"}`, then re-check health: the escalation is gone and the overdue tasks remain.
7. **`GET /portfolio/summary`**: the roll-up.
8. **`POST /webhooks/deal-closed`**: Swagger documents the required signature headers, but a browser can't compute an HMAC. Sending it without valid headers demonstrates the `401`. To create a customer through the webhook, use the signed terminal command in [section 8](#8-simulated-crm-webhook-authentication-and-idempotency) or the demo helpers.

To try validation, `POST /customers` with `"contract_value_usd": -1` or a blank `company` returns `422`.

## 12. Automated testing and CI

```bash
cd customer-onboarding-engine
python -m pip install -r requirements.txt   # FastAPI/pydantic tests fail to import without this
python -m pytest -q                          # everything in this folder
python -m pytest tests -q                    # FastAPI service tests only
python -m pytest tests/test_api.py -k webhook -q
```

Tests save to temporary files and use a test-only webhook secret, so they never write to `data/customer_records.json`. Importing the app does *read* that file at startup; the API tests then clear the in-memory store before each test.

**CI.** [`.github/workflows/python-tests.yml`](../.github/workflows/python-tests.yml) runs on every push and pull request (Python 3.13, Node 22):

| Job | What it runs |
|---|---|
| `onboarding-tests` | `pip install -r requirements.txt`, then `python -m pytest -q` in this folder |
| `python-tests` | ICP scoring, CSV validation, lead classification, domain normalisation and API client tests |
| `signal-tests` | JavaScript signal-scoring tests |


## 13. Verified test counts

Verified locally on December 10, 2026, following the merge
of PR #16 (commit `ba849d6`).

| Scope | Tests |
|---|---:|
| FastAPI service tests | 201 |
| CRM Health Dashboard tests | 11 |
| Earlier portfolio and practice tests | 10 |
| Total onboarding project tests | 222 |
| ICP scoring engine | 20 |
| CSV validation and classification | 37 |
| Domain normalisation | 33 |
| API client | 4 |
| **Repository-wide verified Python tests** | **316** |

All three GitHub Actions jobs passed.

[Verified CI run](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/48435033404)

Two non-blocking third-party dependency deprecation warnings
remain.

## 14. Known limitations and future improvements

**Limitations**

- **Rule-based only.** The weights (−10 / −20 / −25) and thresholds (80 / 50) are illustrative and not calibrated against real outcomes. There is no LLM or ML.
- **Simulated CRM.** No live CRM connection. The webhook protocol is custom.
- **Slow or stalled uploads:** the app rejects a stalled webhook upload when its freshness window closes, but until then (up to 300 s, or 600 s for a future-dated timestamp) the connection stays open. Uvicorn has no per-request body-read timeout, and there is no reverse proxy (for example nginx `client_body_timeout`) in front of it, so many deliberately slow connections could still tie up the server. A production deployment would add a proxy with body timeouts and size limits.
- **Webhook security scope:** one shared secret with no rotation; valid requests are replayable within the 5-minute window (idempotency returns the existing record rather than duplicating it); no nonce store, rate limiting, IP allowlisting, TLS or request-size cap (there is no body size limit, so a validly timed sender can still upload a very large body within the window); `Content-Type` is not enforced (the signed body must still be valid UTF-8 JSON).
- **Only the webhook is authenticated.** The other nine endpoints have no user authentication or authorisation.
- **Go-live:** completion dates are not stored, so a late go-live looks the same as an on-time one once completed. The milestone is matched by exact title (a test keeps the template and constant in sync); other titles fall back to the legacy rule.
- **The API always assesses on the server's current local date.** Results change from day to day, there's no history or trend, and a caller can't request a different `as_of` date through the API (the service functions accept one).
- **Storage:** a single-process JSON file with an in-process lock. Not safe for multiple server processes, and there are no migrations.
- Two non-blocking dependency deprecation warnings appear in test output.

**Future improvements**

- Store task completion timestamps, to distinguish late from on-time go-live and to support trends.
- A database (e.g. SQLite/PostgreSQL) with migrations instead of a JSON file.
- Authentication for CSM-facing endpoints, and webhook secret rotation.
- A "live but onboarding unfinished" signal and action.
- Configurable scoring weights, calibrated against real outcome data.
- A read-only CSM dashboard on top of the API.

---

## Five-minute product demo

A scripted, end-to-end demo with fictional customers is in **[DEMO.md](DEMO.md)**. Every command and output in it was rehearsed from a fresh clone of commit `5c68284`, re-run after the Proofline findings 3–4 fixes, and re-run from the isolated demo copy after finding 5.

**Personally demonstrated.** The author ran all six scenes themselves in Terminal and Swagger, from the isolated demo copy, and the results matched the script: 3 customers, $144,000 total contract value, $36,000 at risk, average health 76.67, 5 overdue tasks, 1 blocked task, and the Swagger page loading (HTTP 200).

## Development approach

Kept deliberately separate, per the author's working rules:

| | Status |
|---|---|
| **AI-assisted development** | All of the FastAPI service in `app/` and `tests/`, all review remediation in PR #9 and PR #10, and this documentation were written with Claude Code under the author's direction and review. |
| **External automated review** | Proofline (an automated code-review bot) raised 14 review threads: 8 on PR #9 and 6 on PR #10. Code findings were fixed with regression tests; the demo-safety finding (a documentation fix) was checked with scripted rerun and interruption scenarios. All 14 threads are resolved. Proofline explicitly confirmed 13 of the 14 fixes (all 8 on PR #9, 5 of 6 on PR #10); the demo-safety fix (PR #10 finding 5) is supported by scripted verification and its resolved thread. |
| **Personally demonstrated application operation** | The author ran the complete [five-minute demo](DEMO.md) end to end (see [above](#five-minute-product-demo)). This shows the author can operate and present the product. It is not evidence of coding proficiency. |
| **Independent coding proficiency** | **Still under development.** An independent assessment started (webhook request flow, atomic storage); the answers so far were AI-assisted, and the assessment is paused. Explaining the webhook authentication order and atomic persistence without help are skills still to practise. |

**Evidence:** [PR #9](https://github.com/kartikeyj94-maker/builder-track-2027/pull/9) (merged 2026-12-06) · [PR #10](https://github.com/kartikeyj94-maker/builder-track-2027/pull/10) (merged 2026-12-07) · [main CI run 47914623370](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370) · [DEMO.md](DEMO.md) · [PRD.md](PRD.md) · [PDR.md](PDR.md)

## Earlier prototypes in this folder

These predate the FastAPI service and are kept as learning history.

### Customer onboarding and portfolio health (CLI)

[portfolio_engine.py](portfolio_engine.py) processes customer onboarding tasks, calculates progress and classifies portfolio health. [test_portfolio.py](test_portfolio.py) contains **7 automated test functions**. The FastAPI service reuses its `calculate_progress` function.

```bash
python3 portfolio_engine.py      # note: writes onboarding_report.json
python3 -m pytest test_portfolio.py -q
```


### CSV-powered CRM Health Dashboard

[crm_health_dashboard.py](crm_health_dashboard.py)
analyses synthetic CRM records and generates operational
health metrics and corrective-action recommendations.

#### Implemented capabilities

- Reusable CSV loading and validation.
- Ownership coverage calculation.
- Follow-up coverage calculation.
- Mandatory-field completeness checks.
- Corrective-action reporting.
- Separation of data loading, business logic and presentation.
- Safe module imports without automatic report execution.

#### Modular architecture

| Function | Responsibility |
|---|---|
| `load_crm_data()` | Load and validate CRM records |
| `calculate_kpis()` | Calculate operational metrics |
| `generate_report()` | Present metrics and corrective actions |
| `main()` | Coordinate execution |

#### Run the dashboard

```bash
python3 crm_health_dashboard.py
```

The dashboard accepts an explicit CSV path through `main(path)`.
Without an explicit path, it prefers `crm_leads.csv` in the
working directory and falls back to the bundled sample.

#### Verified demonstration

| Metric | Synthetic result |
|---|---:|
| CRM records | 5 |
| Ownership coverage | 60% |
| Follow-up coverage | 60% |
| Data completeness | 40% |

#### Automated testing

11 regression tests cover CSV loading, KPI calculations,
empty datasets, invalid input, reporting and CSV path
precedence.

```bash
python -m pytest test_crm_health_dashboard.py -q
```

[PR #16](https://github.com/kartikeyj94-maker/builder-track-2027/pull/16)
introduced the modular architecture and addressed an automated
code-review finding concerning CSV input selection.

The correction passed regression tests and the GitHub review
thread was resolved. A fresh Proofline confirmation has not
been independently verified.

#### Limitations

- Offline command-line prototype.
- Synthetic CRM data.
- No live HubSpot or Salesforce connection.
- All input records are currently counted as SQLs.
- Lifecycle-stage validation, dated follow-up checks and
  stale-opportunity detection remain future improvements.

See the
[CRM Intelligence Assistant](../learning/CRM_INTELLIGENCE_README.md)
for the wider CRM intelligence toolkit.

### Additional learning artifacts

The folder contains synthetic input files, CRM governance documentation, regex/error-handling practice and onboarding exercises. Some documents were initially drafted for a fictional 'Quivly' exercise; those references describe a mock scenario and **do not imply a relationship with any real company**.
