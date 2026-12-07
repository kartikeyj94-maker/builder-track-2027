# Product Development Report: Customer Onboarding & Health Engine

| | |
|---|---|
| **Document type** | Product Development Report: a retrospective record of what was built, how and with what evidence |
| **Sprint** | Customer onboarding and post-sales automation sprint, 2026-12-04 to 2026-12-08 |
| **Status** | Development complete and frozen; merged to `main` at `6ee9817` |
| **Author** | Kartikey Jain, with AI assistance (Claude Code); see [section 16](#16-ai-assisted-development-disclosure) |
| **Data** | All companies, people and deal IDs are fictional |
| **Related documents** | [README.md](README.md) (setup and reference) · [PRD.md](PRD.md) (requirements and traceability) · [DEMO.md](DEMO.md) (five-minute demo script) |

---

## Contents

1. [Executive summary](#1-executive-summary)
2. [Business problem](#2-business-problem)
3. [Target users and jobs to be done](#3-target-users-and-jobs-to-be-done)
4. [Product requirements](#4-product-requirements)
5. [Delivered functionality](#5-delivered-functionality)
6. [System architecture](#6-system-architecture)
7. [Technical stack and design decisions](#7-technical-stack-and-design-decisions)
8. [Security, authentication and idempotency](#8-security-authentication-and-idempotency)
9. [Sprint implementation history](#9-sprint-implementation-history)
10. [Testing and quality assurance](#10-testing-and-quality-assurance)
11. [Proofline review remediation](#11-proofline-review-remediation)
12. [Verified personal demonstration outcomes](#12-verified-personal-demonstration-outcomes)
13. [Commercial value proposition](#13-commercial-value-proposition)
14. [Known limitations](#14-known-limitations)
15. [Future product roadmap](#15-future-product-roadmap)
16. [AI-assisted development disclosure](#16-ai-assisted-development-disclosure)
17. [Learning outcomes and deferred proficiency assessment](#17-learning-outcomes-and-deferred-proficiency-assessment)
18. [Links to supporting GitHub evidence](#18-links-to-supporting-github-evidence)

---

## 1. Executive summary

The Customer Onboarding & Health Engine is a FastAPI prototype that automates the Sales-to-Customer-Success handover. A signed "deal closed" event from a **simulated** CRM creates the customer and a 14-day onboarding plan. The engine then scores each customer's onboarding health with explainable rules, gives the Customer Success Manager (CSM) a prioritised list of actions, and rolls everything up into a portfolio view for leadership.

**What was delivered in this sprint** (two merged pull requests, 2026-12-05 to 2026-12-07):

| Measure | Before the sprint | After the sprint | Source |
|---|---|---|---|
| REST API endpoints | 0 | **10** | `app/main.py` |
| FastAPI service tests | 0 | **201** | `python -m pytest tests -q` |
| Onboarding project tests | 10 | **211** | `python -m pytest -q` |
| Repository-wide Python tests | 35 | **236** | project + ICP (20) + learning (5) |
| Automated review threads resolved | — | **14 of 14** (13 explicitly confirmed fixed) | PR #9 (8) and PR #10 (6) |
| `main` CI | passing | **passing, all 3 jobs** | [run 47914623370](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370) |

"Before" counts were measured by running each suite on the pre-sprint commit `fcdf121`; "after" counts on the merge commit `6ee9817`.

**What this is not.** It is a local prototype: no live CRM connection, no deployment, no real customers and no measured business outcomes. The intelligence is deterministic rules, not AI or machine learning. The code was written with AI assistance; the author personally ran the full demo, and their independent coding proficiency is still being developed.

## 2. Business problem

In B2B software, the handover from Sales to Customer Success is a common point of failure. When a deal closes in the CRM:

- **Onboarding starts late or inconsistently**, because someone has to set it up by hand.
- **Slipping work is noticed late.** Overdue and blocked tasks surface when the customer complains, not when they slip.
- **CSMs lack a clear "what do I do first?"** across many accounts.
- **Leaders cannot see contract value at risk** across the portfolio without manual roll-ups.

These are well-known patterns from the author's GTM and revenue-operations background. They were **not** validated with customer interviews or market research for this project. The project shows how a small, testable service could address them; it does not prove demand.

## 3. Target users and jobs to be done

| User | Job to be done | How the engine serves it |
|---|---|---|
| **CSM / onboarding manager** | "When a deal closes, I want onboarding to start without manual setup, so every customer gets the same, timely start." | Signed webhook creates the customer and a 6-task plan |
| | "When I open my book of business, I want to know which customer needs me first and why." | Explainable health score and ranked actions, assigned to the owner |
| **CS / RevOps leader** | "I want to see how much contract value is at risk and where work is stuck, without building a spreadsheet." | Portfolio summary: health distribution, at-risk value, overdue and blocked work, missed go-lives |
| **RevOps / GTM engineer** | "I want CRM events to drive post-sales workflows safely: forged events rejected, retries never duplicated." | HMAC authentication, timestamp freshness, idempotency by deal ID, atomic storage |

Personas and full user stories are in [PRD.md, sections 3–4 and 10](PRD.md#3-target-users-and-personas).

## 4. Product requirements

The requirements are documented in full, with unique IDs, acceptance criteria and a traceability matrix to endpoints and tests, in the **[retrospective PRD](PRD.md)**. In summary:

| Area | Requirement IDs | Status |
|---|---|---|
| Customer management | FR-01 to FR-04 | Implemented and verified |
| Onboarding plans and task progress | FR-05 to FR-07 | Implemented and verified |
| Explainable health scoring | FR-08 to FR-10 | Implemented and verified |
| Prioritised CSM recommendations | FR-11 to FR-13 | Implemented and verified |
| Simulated CRM webhook | FR-14 to FR-18 | Implemented and verified |
| Portfolio intelligence and liveness | FR-19 to FR-21 | Implemented and verified |
| Security and data | SEC-01 to SEC-05, DATA-01 to DATA-03 | Implemented and verified |
| Non-functional (validation, concurrency, storage, testing, documentation) | NFR-01 to NFR-10 | Implemented and verified |
| Future (completion dates, database, user authentication, dashboard, live CRM) | FR-F01 to FR-F08 | Proposed, not built |

## 5. Delivered functionality

| # | Method | Path | Capability | Delivered in |
|---|---|---|---|---|
| 1 | `GET` | `/health` | Service liveness check | PR #9 |
| 2 | `POST` | `/customers` | Create a customer, validated at the boundary | PR #9 |
| 3 | `GET` | `/customers` | List customers | PR #9 |
| 4 | `GET` | `/customers/{customer_id}` | Get one customer with its plan | PR #9 |
| 5 | `POST` | `/customers/{customer_id}/onboarding` | Generate the 6-task, 14-day plan | PR #9 |
| 6 | `PATCH` | `/customers/{customer_id}/tasks/{task_id}` | Update task status; progress recalculated | PR #9 |
| 7 | `GET` | `/customers/{customer_id}/health` | Explainable 0–100 health score with reasons | PR #10 |
| 8 | `GET` | `/customers/{customer_id}/actions` | Prioritised CSM actions | PR #10 |
| 9 | `POST` | `/webhooks/deal-closed` | Signed, idempotent simulated CRM webhook | PR #10 |
| 10 | `GET` | `/portfolio/summary` | Portfolio intelligence | PR #10 |

**Health scoring rules** (from [README section 6](README.md#6-explainable-health-scoring)): every customer with a plan starts at 100; −10 per overdue incomplete task, −20 per blocked task, −25 for a missed go-live; floor of 0. Status: `on_track` ≥ 80, `needs_attention` 50–79, `at_risk` < 50, `not_assessed` without a plan.

**Recommendation priorities** (from [README section 7](README.md#7-prioritised-csm-recommendations)): `critical` escalate go-live → `high` create onboarding / resolve blocker → `medium` follow up overdue task → `low` handover / monitor.

## 6. System architecture

### 6.1 Components

```mermaid
flowchart LR
    CRM["Simulated CRM<br/>(curl / demo helpers)"]
    CSM["CSM or reviewer<br/>(Swagger UI / curl)"]

    subgraph API["FastAPI app · app/main.py"]
        AUTH["webhook_auth.py<br/>HMAC + timestamp check"]
        ROUTES["10 REST endpoints<br/>pydantic validation"]
        LOCK["In-memory store<br/>guarded by one lock"]
    end

    subgraph SERVICES["Rule-based services · app/services/"]
        ONB["onboarding.py<br/>plan · progress"]
        HEALTH["health.py<br/>score · reasons"]
        ACTIONS["actions.py<br/>prioritised actions"]
        PORT["portfolio.py<br/>roll-up"]
    end

    STORE[("storage.py<br/>customer_records.json<br/>atomic write")]

    CRM -- "signed POST" --> AUTH
    AUTH -- "verified raw body" --> ROUTES
    CSM --> ROUTES
    ROUTES --> LOCK
    ROUTES --> ONB
    ROUTES --> HEALTH
    ROUTES --> ACTIONS
    ROUTES --> PORT
    ACTIONS --> HEALTH
    PORT --> HEALTH
    LOCK -- "save, then publish" --> STORE
```

`actions.py` and `portfolio.py` both reuse `health.py`, so a risk rule fixed once is fixed in all three outputs.

### 6.2 Deal-closed webhook request flow

```mermaid
sequenceDiagram
    autonumber
    participant CRM as Simulated CRM
    participant Auth as webhook_auth.py
    participant App as main.py handler
    participant Disk as storage.py

    CRM->>Auth: POST /webhooks/deal-closed (timestamp + signature headers)
    Auth->>Auth: Secret configured? (else 503)
    Auth->>Auth: Headers present and well-formed? (else 401)
    Auth->>Auth: Timestamp within ±300 s? (else 401, body not read)
    Auth->>Auth: Read body, limited to time left in window (else 401)
    Auth->>Auth: HMAC-SHA256 matches? constant-time compare (else 401)
    Auth->>Auth: Timestamp still fresh after upload? (else 401)
    Auth->>App: Verified raw body
    App->>App: Parse and validate JSON (else 422)
    App->>App: Take lock, look up deal_id
    alt deal_id already stored
        App-->>CRM: 200, created=false, existing customer unchanged
    else new deal
        App->>Disk: Atomic save (temp file, then replace)
        App->>App: Publish to in-memory store
        App-->>CRM: 201, created=true, customer + plan
    end
```

### 6.3 Customer onboarding lifecycle

```mermaid
flowchart TD
    A["Deal closed"] -->|signed webhook| C["14-day plan<br/>6 tasks pending"]
    M["Manual customer"] -->|create plan| C
    C --> D["Tasks progress"]
    D --> E{"Health check"}
    E -->|on track| D
    E -->|overdue or blocked| F["Follow-up or unblock"]
    F --> D
    E -->|go-live missed| G["Critical escalation"]
    G --> D
    D -->|go-live completed| H["Customer live"]
    H -->|all tasks done| I["Handover and value review"]
```

## 7. Technical stack and design decisions

| Layer | Choice | Version (pinned) |
|---|---|---|
| Language | Python | 3.13 |
| Web framework | FastAPI on Starlette | 0.165.1 / 1.10.0 |
| Validation | pydantic | 2.14.4 |
| Server | uvicorn | 0.55.0 |
| Tests | pytest, httpx (FastAPI TestClient) | 9.2.0 / 0.29.0 |
| Storage | JSON file with atomic replace | standard library |
| CI | GitHub Actions | Python 3.13, Node 22 |

| Decision | Why | Trade-off accepted |
|---|---|---|
| **Deterministic rules, not ML** | Every score must be explainable to a CSM; no outcome data exists to train on | Weights are illustrative, not calibrated |
| **Validate at the boundary with pydantic** | Bad data (blank names, `NaN`, out-of-range dates) is rejected with 422 instead of silently becoming a KPI | Stricter API for callers |
| **Save, then publish** | A failed disk write leaves both disk and memory unchanged | Builds a full copy of the store on each write |
| **Atomic write (temp file + `replace()`)** | A crash or failed write can never leave a half-written JSON file | Atomic but not durable: no `fsync` |
| **One lock around every read-modify-write** | Concurrent duplicate webhooks or task updates can't interleave or lose updates | Single process only; no horizontal scaling |
| **Authenticate before parsing** | Unsigned callers learn nothing (no 422 details, no deal-ID lookup) | Body is read manually instead of as a FastAPI parameter, so its OpenAPI schema is declared by hand |
| **Assessment date as an input** | Services take `as_of`, so tests use fixed dates and results are reproducible | The API uses the server's current date; no history |
| **JSON file, not a database** | Smallest thing that works for a local prototype | No migrations, no multi-process safety |

## 8. Security, authentication and idempotency

**Webhook authentication** (custom protocol for a simulated CRM, not any vendor's format):

- `X-Webhook-Signature: v1=<hex HMAC-SHA256>` over `timestamp + "." + raw body`, keyed by the `WEBHOOK_SECRET` environment variable.
- `X-Webhook-Timestamp` must be within **±300 seconds** of server time. It is checked **before** the body is read and **again after** it arrives, and the body read is limited to the time left in the window. A slow upload can't finish outside the window, and a stalled upload is rejected with 401 when the window closes.
- Signatures are compared in constant time (`hmac.compare_digest`).
- **Fails closed:** a missing secret returns 503 for every webhook request.
- Status codes: 201 created · 200 idempotent replay · 401 authentication failure · 422 signed but invalid body · 503 not configured. All five are documented in the OpenAPI contract (`/openapi.json`).

**Idempotency.** A repeated `deal_id` returns the stored customer with `created=false` and HTTP 200; task progress made since the first delivery is preserved. Duplicate check and creation happen under one lock, so concurrent duplicate deliveries create exactly one customer.

**Input validation.** Blank company or owner names, negative or non-finite contract values and dates that would overflow the plan are rejected with 422. Non-finite numbers inside validation errors are sanitised so the error response itself cannot fail.

**Out of scope (documented limitations):** user authentication on the other nine endpoints, secret rotation, a nonce store, rate limiting, TLS, request-size limits and a reverse proxy with body timeouts. See [section 14](#14-known-limitations).

## 9. Sprint implementation history

```mermaid
flowchart LR
    B["Baseline<br/>fcdf121 · 2026-12-04<br/>0 endpoints · 35 Python tests"]
    P9["PR #9 merged<br/>51f6e01 · 2026-12-06<br/>6 endpoints · 87 Python tests"]
    P10["PR #10 merged<br/>6ee9817 · 2026-12-07<br/>10 endpoints · 236 Python tests"]
    D["Demo + closeout<br/>2026-12-08<br/>feature freeze"]
    B --> P9 --> P10 --> D
```

Merge times are UTC; commit dates in git are the author's local time (UTC+5:30).

### PR #9: REST API and post-sales automation

[PR #9](https://github.com/kartikeyj94-maker/builder-track-2027/pull/9), branch `feature/onboarding-api`. Opened 2026-12-05, merged 2026-12-06 21:17 UTC as `51f6e01`. 6 commits, 11 files, +1,072 / −3 lines.

| Commit | Change |
|---|---|
| `717fcbf` | FastAPI customer management backend with validation and API tests |
| `68fec5b` | Reject non-finite contract values; strengthen API regression tests |
| `805cf1a` | Recursively sanitise nested validation errors |
| `cc7d811` | Persistent storage and automated onboarding workflows |
| `2d54021` | Serialise customer updates, validate onboarding dates, harden atomic storage |
| `725387a` | CI runs the complete onboarding backend test suite |

Result: 6 endpoints, 52 service tests, 62 project tests.

### PR #10: Customer intelligence and event-driven onboarding

[PR #10](https://github.com/kartikeyj94-maker/builder-track-2027/pull/10), branch `feature/customer-intelligence`. Opened 2026-12-06, merged 2026-12-07 20:43 UTC as `6ee9817`. 8 commits, 14 files, +3,848 / −18 lines.

| Commit | Change |
|---|---|
| `22da937` | Customer health, recommended actions, deal webhook and portfolio intelligence |
| `d8e3be3` | Authenticate the deal-closed webhook with HMAC-SHA256 signature and timestamp |
| `5c68284` | Stop go-live escalation once the go-live milestone is completed |
| `c214e04` | Full README and five-minute product demo |
| `6637c59` | Recheck webhook timestamp freshness after the request body is received |
| `1a22276` | Document the idempotent 200 replay response in the OpenAPI contract |
| `c5a6c01` | Run the demo from an isolated copy so reruns cannot overwrite customer data |
| `ef08dbe` | Reject stalled webhook uploads when the timestamp freshness window closes |

Result: 10 endpoints, 201 service tests, 211 project tests.

**CI at merge.** The final `pull_request` CI run for PR #10 hit a GitHub Actions infrastructure startup failure and could not be re-run. The `push` run on the feature branch head `ef08dbe` passed, the merged tree is identical to that tested commit, and the post-merge `main` CI run passed all three jobs.

## 10. Testing and quality assurance

**Approach.** Every bug fix started with a regression test that failed before the fix and passed after it. Tests cover edge cases as well as the happy path.

| Suite | Command (from its folder) | Tests |
|---|---|---|
| FastAPI service | `python -m pytest tests -q` | **201** |
| ↳ `test_api.py` | | 144 |
| ↳ `test_health.py` | | 23 |
| ↳ `test_actions.py` | | 13 |
| ↳ `test_portfolio_summary.py` | | 11 |
| ↳ `test_storage.py` | | 10 |
| Earlier learning scripts | `test_portfolio.py`, `test_practice.py` | 10 |
| **Onboarding project total** | `python -m pytest -q` | **211** |
| ICP scoring engine | `python -m pytest test_icp_scorer.py -q` | 20 |
| CSV cleaner | `python -m pytest test_csv_lead_reader.py -q` | 5 |
| **Repository-wide Python** | | **236** |
| Signal scoring (JavaScript) | `node scoring_logic.test.js` | passes |

**Edge cases covered** include: invalid and non-finite input, nested validation errors, date overflow, concurrent creates and task updates, concurrent duplicate webhooks, storage failure with no partial file left behind, 47 webhook authentication and hardening cases, 14 go-live regression cases, 14 timestamp-freshness cases using a fake clock (no real sleeps), 16 stalled-upload cases (including future-dated timestamps, the exact deadline and cancellation), and 2 OpenAPI replay-response cases.

**Beyond unit tests.** The stalled-upload fix was also checked against a real uvicorn server: a stalled request received 401 after about 3 seconds with the fix, but got no response after 12 seconds without it. The demo's data-safety fix was checked with scripted rerun, interruption and cleanup scenarios, and the real customer file was confirmed byte-for-byte unchanged.

**Continuous integration.** [`.github/workflows/python-tests.yml`](../.github/workflows/python-tests.yml) runs three jobs on every push and pull request: `onboarding-tests`, `python-tests` (ICP and CSV) and `signal-tests` (JavaScript). [Run 47914623370](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370) on `main` at `6ee9817` passed all three.

## 11. Proofline review remediation

Proofline, an automated code-review bot, reviewed both pull requests. It raised **14 threads (6 serious, 8 warnings)**. All 14 are resolved. Proofline explicitly confirmed 13 of the 14 fixes (all 8 on PR #9, 5 of 6 on PR #10); the demo-safety fix (PR #10 finding 5) is supported by scripted verification and its resolved thread.

### PR #9: 8 threads

| Severity | Finding | Fix |
|---|---|---|
| Serious | Overlapping requests can lose saved customer updates | One lock around every read-modify-write |
| Serious | Onboarding returns HTTP 500 for start dates too close to year 10000 | Start date validated so the plan can't overflow (422) |
| Serious | Concurrent customer saves can fail with `FileNotFoundError` | Unique temporary file per save |
| Warning | An infinite contract value makes customer requests return 500 | Non-finite numbers rejected at the boundary |
| Warning | Missing customer fields can turn a validation error into a 500 | Validation errors sanitised recursively |
| Warning | `POST /customers` accepts blank company and owner names | Names trimmed and required to be non-blank |
| Warning | Either customer validation rule can regress without failing the test | Test parametrised so each invalid field is checked on its own |
| Warning | Failed serialisation leaves a partial customer file on disk | Temporary file removed in `finally` |

### PR #10: 6 threads

| # | Severity | Finding | Fix | Commit |
|---|---|---|---|---|
| 1 | Serious | Deal webhook accepts events without authenticating the sender | HMAC-SHA256 signature plus timestamp; authenticate before parsing | `d8e3be3` |
| 2 | Warning | Completed go-live still triggers a critical escalation | Escalate only if the go-live task itself is incomplete | `5c68284` |
| 3 | Serious | Webhook signatures can expire while the body is still arriving | Recheck freshness after the body is received | `6637c59` |
| 4 | Warning | OpenAPI omits the webhook's HTTP 200 replay response | 200 response documented with its model | `1a22276` |
| 5 | Serious | Rerunning an interrupted demo can erase the original portfolio | Demo runs from a unique temporary copy; cleanup removes only that copy | `c5a6c01` |
| 6 | Warning | Stalled webhook uploads remain pending after timestamp expiry | Body read limited to the time left in the window; 401 on expiry | `ef08dbe` |

## 12. Verified personal demonstration outcomes

The author personally ran all six scenes of the [five-minute demo](DEMO.md) in Terminal and Swagger, against the isolated demo copy so that real data was never touched. These are **demonstration results on fictional data**, not customer outcomes.

| Scene | What was shown | Result observed |
|---|---|---|
| 1 | Liveness check and empty portfolio | Service healthy; 0 customers |
| 2 | Forged event, signed event, CRM retry | 401 rejected; 201 created; 200 replay with no duplicate |
| 3 | Slipped onboarding detected and explained | Harbor & Pine Foods: score 15, `at_risk`, missed go-live, ranked actions |
| 4 | CSM completes go-live; picture updates | Escalation cleared; overdue tasks remain visible |
| 5 | Manual customer, plan, leadership view | **3 customers · $144,000 total · $36,000 at risk · average health 76.67 · 5 overdue · 1 blocked** |
| 6 | Swagger UI and honest limits | `/docs` loaded (HTTP 200); 10 endpoints and webhook responses shown |

## 13. Commercial value proposition

What the prototype **demonstrates** (verified in tests and the demo):

- **Zero-touch onboarding start:** a closed deal becomes a structured plan in one event, with no duplicate on CRM retries.
- **Explainable risk:** each score comes with the reasons behind it, so a CSM can act and a leader can trust it.
- **Prioritised work:** one ranked list per customer instead of scanning every task.
- **Leadership visibility:** contract value at risk and stuck work in one call.

What it **suggests, but has not measured**: faster time-to-first-value, fewer missed go-lives, earlier intervention on at-risk accounts and less CSM admin time. These are hypotheses for a pilot; the proposed metrics are in [PRD section 13](PRD.md#13-proposed-product-success-metrics). **No customer outcomes, production usage or revenue impact are claimed.**

For the author, the project is evidence of being a commercial operator who can define a post-sales problem, specify it, direct an AI-assisted build to a tested, reviewed result, and demonstrate it end to end.

## 14. Known limitations

- **Prototype only:** local, single-process, not deployed; no real customers.
- **Simulated CRM:** no live HubSpot or Salesforce connection; the signature protocol is custom.
- **Rule-based scoring:** weights (−10 / −20 / −25) and thresholds (80 / 50) are illustrative and uncalibrated. No AI or ML.
- **Only the webhook is authenticated.** The other nine endpoints have no user authentication or authorisation.
- **Webhook scope:** one shared secret with no rotation; valid requests are replayable within the 5-minute window (idempotency returns the existing record); no nonce store, rate limiting, TLS or request-size cap. A stalled upload is rejected when its window closes, but until then (up to 300 s, or 600 s for a future-dated timestamp) the connection stays open; a production deployment would add a reverse proxy with body timeouts.
- **Storage:** a single JSON file with an in-process lock; atomic but not `fsync`-durable; no migrations; unsafe for several server processes.
- **No history:** task completion dates aren't stored, so a late go-live looks the same as an on-time one once completed; the API always assesses on the server's current date.

The full list is in [README section 14](README.md#14-known-limitations-and-future-improvements).

## 15. Future product roadmap

Proposed, not started. Development is frozen. See [PRD section 19](PRD.md#19-future-product-roadmap) for requirement IDs.

| Horizon | Item | Why |
|---|---|---|
| Next | Store task completion timestamps | Distinguish late from on-time go-live; enable trends |
| Next | SQLite/PostgreSQL with migrations | Durability and multi-process safety |
| Next | Authentication for CSM-facing endpoints; webhook secret rotation | Close the main security gap |
| Later | Read-only CSM dashboard | Make the API usable by non-technical users |
| Later | "Live but onboarding unfinished" signal | Catch customers who went live with open tasks |
| Later | Configurable, calibrated scoring weights | Requires real outcome data |
| Exploratory | Live CRM integration (HubSpot or Salesforce sandbox) | Replace the simulated CRM |

## 16. AI-assisted development disclosure

| | Status |
|---|---|
| **AI-assisted development** | All application code in `app/`, all tests in `tests/`, all review remediation and this documentation were written with **Claude Code** under the author's direction. The author set requirements and constraints, approved each commit and push, and checked AI verdicts against evidence. |
| **Automated review** | Proofline reviewed the pull requests; its findings drove the remediation in [section 11](#11-proofline-review-remediation). |
| **Personally demonstrated** | The author operated the complete product demo end to end ([section 12](#12-verified-personal-demonstration-outcomes)). |
| **Independent coding proficiency** | **Not yet established.** See [section 17](#17-learning-outcomes-and-deferred-proficiency-assessment). |

## 17. Learning outcomes and deferred proficiency assessment

Kept deliberately separate, per the author's working rules:

| Category | Items |
|---|---|
| **Built with AI assistance** | The whole FastAPI service and test suite; HMAC webhook authentication; atomic storage; the stalled-upload fix |
| **Can do personally (demonstrated)** | Run and present the full product demo; operate the API from Terminal and Swagger; explain the product's business purpose and its limits |
| **Started, AI-assisted so far** | Explaining the webhook request flow end to end; a line-by-line walkthrough of `save_customers` (both answered with AI help) |
| **Skills still to practise** | Explaining the webhook authentication order (secret → headers → early freshness → time-limited read → signature → final freshness) without help; explaining why atomic persistence prevents corruption; modifying and debugging the code unaided |

**Assessment status: paused.** An independent architecture assessment began. A guided lesson on atomic writes was given, with a live demonstration comparing in-place writing with temp file + `replace()`. Two questions remain open for when the assessment resumes:

- describe a concrete corruption scenario with `open(path, "w")`;
- describe what a reporting script sees if it reads the file during a save.

The assessment was paused to prioritise product delivery. No claim of independent proficiency is made until the author can explain, modify and debug the implementation without help.

## 18. Links to supporting GitHub evidence

| Evidence | Link |
|---|---|
| PR #9: REST API and post-sales automation (merged) | <https://github.com/kartikeyj94-maker/builder-track-2027/pull/9> |
| PR #10: customer intelligence and event-driven onboarding (merged) | <https://github.com/kartikeyj94-maker/builder-track-2027/pull/10> |
| `main` CI run 47914623370 (all 3 jobs passed) | <https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370> |
| CI workflow definition | [.github/workflows/python-tests.yml](../.github/workflows/python-tests.yml) |
| Merge commit `6ee9817` | <https://github.com/kartikeyj94-maker/builder-track-2027/commit/6ee9817> |
| Five-minute demo script | [DEMO.md](DEMO.md) |
| Requirements and traceability | [PRD.md](PRD.md) |
| Setup, API reference and limitations | [README.md](README.md) |
