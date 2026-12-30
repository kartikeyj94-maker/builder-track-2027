# CRM Intelligence Assistant | Project 1 v1.0

**RevOps Automation Engine · Builder Track 2027**

[![CI](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml)

**Release candidate verified: December 30, 2026 (IST).** Portfolio-ready development prototype, not a production CRM platform. The project release and the individual FastAPI application's version are separate.

## Commercial problem

Revenue teams cannot reliably qualify leads, measure pipeline risk or automate CRM updates when their data contains duplicates, invalid scores, missing ownership, overdue follow-ups and conflicting enrichment. Automating an inaccurate process can make dangerous mistakes happen faster.

This project translates those problems into reusable, deterministic software components that validate data, preserve existing information, expose explainable results and support human review.

## What's included in v1.0

| Capability | Implementation |
|---|---|
| CRM data quality | CSV schema and score validation; missing company names; Unicode-aware deduplication; configurable first, highest-score or last-record selection |
| Lead qualification | Configurable priority and manual-review thresholds; invalid configuration rejected before processing |
| Domain normalisation | Normalised domain values and malformed-input handling |
| CRM health | Ownership coverage, follow-up coverage, required-field completeness and recommendations from a separate sample dataset |
| Summary API | Read-only FastAPI `GET /crm/summary`, Pydantic response schema, OpenAPI and safe error responses |
| Salesforce | Authenticated read-only REST/SOQL extraction to SQLite; normalisation and transactional upserts |
| SQL analytics | Open pipeline, overdue opportunities and revenue concentration using CTEs, CASE and a fixed reporting date |
| HubSpot | Separate least-privilege contact GET using a synthetic test contact |
| Contact-update safeguards | Dry-run PATCH preview; protected fields, conflicts, exact approval and mock endpoint read-back |

These components are separately testable. The CSV/API and CRM health demonstrations use separate sample datasets. Salesforce extraction is a development-org integration; mock updates do not execute live CRM writes.

## Architecture

```mermaid
flowchart LR
    A[Lead CSV] --> B[Validate and deduplicate]
    B --> C[Configure and classify]
    C --> D[Clean export]
    C --> E[Read-only CRM Summary API]
    F[Separate CRM sample CSV] --> G[Health KPI and action report]
    H[Salesforce Developer Edition] --> I[Read-only REST and SOQL]
    I --> J[SQLite normalisation and upsert]
    J --> K[Pipeline analytics]
    L[Existing and incoming contact fields] --> M[Dry-run update preview]
    M --> N[Human approval and exact payload check]
    N --> O[Mock PATCH and read-back]
```

This diagram shows separately demonstrated paths, not one continuous production pipeline.

## Quickstart — reproduce the v1.0 demonstration

Requirements: Python 3.13 and Git. The local demo uses bundled synthetic CSV data, runs without live CRM tokens and does not require paid API or enrichment credits. Dependency installation requires connectivity.

From the repository root:

```bash
git clone https://github.com/kartikeyj94-maker/builder-track-2027.git
cd builder-track-2027
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r customer-onboarding-engine/requirements.txt
python -m pip install -r learning/api-fundamentals/requirements.txt
```

Run the combined demonstration:

```bash
python - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

root = Path.cwd()
sys.path.insert(0, str(root / "learning"))
sys.path.insert(0, str(root / "customer-onboarding-engine"))

import csv_lead_reader
import crm_health_dashboard
from crm_summary_api import app
from fastapi.testclient import TestClient

with TemporaryDirectory() as tmp:
    print("=== CRM LEAD VALIDATION ===")
    csv_lead_reader.main(
        root / "learning/leads.csv",
        Path(tmp) / "clean_leads.csv",
    )
    print("\n=== CRM HEALTH DASHBOARD ===")
    crm_health_dashboard.main(
        root / "customer-onboarding-engine/crm_leads.csv"
    )

print("\n=== CRM SUMMARY API ===")
client = TestClient(app)
response = client.get("/crm/summary")
print("Valid request:", response.status_code)
print(response.json())
assert response.status_code == 200

response = client.get(
    "/crm/summary",
    params={"priority_threshold": 50, "review_threshold": 80},
)
print("Invalid thresholds:", response.status_code)
assert response.status_code == 422
print("Release demonstration passed.")
PY
```

The cleaned CSV is exported into a temporary directory, which is automatically removed. The input fixtures and tracked files remain unchanged.

### Verified demonstration output — December 30, 2026

| Lead qualification dataset | Observed value |
|---|---:|
| Input records | 7 |
| Validated unique leads | 4 |
| Priority | 3 |
| Manual review | 1 |
| Disqualified | 0 |
| Invalid scores | 1 |
| Duplicate records | 1 |
| Missing company names | 1 |
| Overall qualification rate | 42.9% |
| Clean-lead qualification rate | 75.0% |

| Separate CRM health dataset | Observed value |
|---|---:|
| Sample records | 5 |
| Assigned SQLs | 3 |
| Ownership coverage | 60% |
| SQLs with follow-ups | 3 |
| Follow-up coverage | 60% |
| Complete records | 2 |
| Required-field completeness | 40% |

Examples of recommendations include assigning an owner, scheduling a follow-up and collecting a missing email address. The rates represent sample-data behaviour, not a measured revenue or customer improvement.

![Earlier reproduced CRM health CLI output on synthetic records](docs/evidence/crm-health-dashboard.webp)

## API contract and failure handling

Start the local API:

```bash
python -m uvicorn crm_summary_api:app --app-dir learning --port 8001
```

Interactive documentation: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs).

In a second terminal:

```bash
curl http://127.0.0.1:8001/crm/summary
curl 'http://127.0.0.1:8001/crm/summary?priority_threshold=90&review_threshold=60'
curl -i 'http://127.0.0.1:8001/crm/summary?priority_threshold=50&review_threshold=80'
```

Default response:

```json
{
  "total_records": 7,
  "unique_leads": 4,
  "priority": 3,
  "manual_review": 1,
  "disqualified": 0,
  "invalid_scores": 1,
  "duplicates": 1,
  "missing_company_names": 1
}
```

| Response | Meaning |
|---|---|
| 200 | Valid request and readable data; summary matches current threshold configuration |
| 422 | Thresholds outside the allowed bounds, wrong query types or review threshold not below priority |
| 503 | Missing, unreadable or invalid data source; generic client-facing error |

The API has a nonnegative integer response contract and explicit cross-threshold validation. Tests cover empty input, invalid schema, missing files, invalid thresholds and OpenAPI. The December 30 demonstration reproduced HTTP 200 and 422; the 503 path is covered by tests.

## Configuration and qualification

| Default score band | Decision |
|---|---|
| 80–100 | Priority |
| 50–79 | Manual review |
| 0–49 | Disqualified |

The Python classification utility supports finite numeric thresholds within 0–100 with review strictly below priority; the FastAPI query interface accepts integers in those bounds. Invalid configuration is rejected even for empty datasets. This is distinct from the original ICP scorer's High/Medium/Low classifications.

Thresholds are commercial policy, not universal truths. A senior enterprise sales team may choose tighter thresholds than a startup testing a new market. Configuration should remain validated, reviewable and eventually auditable; business outcomes should determine whether changes help.

## Salesforce and SQL integration

The December 28 development milestone exercised Salesforce OAuth via CLI, read-only REST/SOQL for Accounts, Leads and Opportunities and SQLite normalisation with transactional upserts.

- 71 Salesforce Developer Edition records persisted.
- Record counts stayed unchanged across two consecutive synchronisations.
- 19 new integration/analytics tests and 50 focused regression tests at that checkpoint.
- [PR #38](https://github.com/kartikeyj94-maker/builder-track-2027/pull/38) merged; later [PR #39](https://github.com/kartikeyj94-maker/builder-track-2027/pull/39) documented the v0.2 milestone.

For a credential-free SQL exercise using the bundled schema:

```bash
sqlite3 -bail -header -column :memory: \
  ".read learning/crm_sql_schema.sql" \
  ".read learning/advanced_crm_analytics.sql"
```

Observed concentration example using fictional opportunity data:

| Account | Open pipeline | Share | Concentration risk |
|---|---:|---:|---|
| Delta Finance | 85,000 | 65.38% | High |
| Gamma Cloud | 30,000 | 23.08% | Low |
| Alpha SaaS | 15,000 | 11.54% | Low |

Total pipeline: 130,000 in unspecified sample currency units. The example considers Proposal/Negotiation stages only and labels risk using synthetic thresholds. The January 20, 2027 reporting date is a fixed scenario, not the current date.

[Salesforce development setup and limitations](crm-integrations/README.md#salesforce-rest-api-and-sqlite-integration).

## Safe contact updates

A synthetic record may contain a valid existing company, a missing job title and an incoming conflicting email. The preview preserves existing data, adds the missing permitted property to the payload and flags the changed email. Approval blocks unresolved conflicts, requires explicit Boolean consent and checks exact record ID and payload.

```bash
python learning/crm-integrations/contact_update_preview.py
python -m pytest learning/crm-integrations/test_contact_update_preview.py -q
```

December 30 remediation: equivalent email values differing only by case or surrounding whitespace no longer falsely block otherwise safe updates, matching this prototype's existing email-normalisation policy. Email remains excluded from the writable fields. A different email is still blocked. The duplicate approval function was removed.

This is mock execution only; live production approvals, atomic stale-state protection, persistence and audit require further work.

## Test and CI evidence

```bash
python -m pytest learning/ -q
python -m pytest icp-scoring-engine/ -q
```

| Baseline | Passing tests |
|---|---:|
| Learning regression suite, December 30 | 605 |
| Original ICP engine, separate December 30 execution | 20 |
| Safe contact-update focused suite, included in learning | 16 |
| Earlier four-suite Project 1 component run, December 27 | 92 |

Do not add overlapping counts. Two existing dependency deprecation warnings were observed in the learning suite. The [latest verified post-merge CI run](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/52783875882) succeeded on December 30. The GitHub workflow runs selected Python suites, onboarding tests and JavaScript assertions.

| Evidence | Pull request |
|---|---|
| CSV validation, deduplication, configurable classification and regression correction | [#12](https://github.com/kartikeyj94-maker/builder-track-2027/pull/12), [#13](https://github.com/kartikeyj94-maker/builder-track-2027/pull/13), [#14](https://github.com/kartikeyj94-maker/builder-track-2027/pull/14), [#15](https://github.com/kartikeyj94-maker/builder-track-2027/pull/15) |
| Domain normalisation and modular dashboard | [#16](https://github.com/kartikeyj94-maker/builder-track-2027/pull/16) |
| Salesforce and SQLite | [#38](https://github.com/kartikeyj94-maker/builder-track-2027/pull/38), [#39](https://github.com/kartikeyj94-maker/builder-track-2027/pull/39) |
| Summary API, contact reader, mock approvals, SQL | [#40](https://github.com/kartikeyj94-maker/builder-track-2027/pull/40), [#41](https://github.com/kartikeyj94-maker/builder-track-2027/pull/41), [#42](https://github.com/kartikeyj94-maker/builder-track-2027/pull/42), [#43](https://github.com/kartikeyj94-maker/builder-track-2027/pull/43) |
| Discovery design and independent configuration reassessment | [#44](https://github.com/kartikeyj94-maker/builder-track-2027/pull/44) |
| Email comparison and duplicate-function remediation | [#45](https://github.com/kartikeyj94-maker/builder-track-2027/pull/45) |

## Roadmap and trade-offs

1. **Deterministic data hygiene:** deploy validated, customer-specific qualification policies and establish baseline completeness, error rates and rule ownership.
2. **Controlled updates:** stage evidence-backed suggestions; revalidate approved record state; develop durable approval/audit lifecycle and stronger concurrency safeguards.
3. **Applied AI:** introduce schema-constrained LLM extraction and qualification only once input validation and evidence requirements are clear.
4. **Operational maturity:** evaluate accuracy, failures, cost and latency; add monitoring, authentication/authorisation controls, database migrations and deployment safeguards.

The prioritisation decision is informed by two reported professional discussions about CRM completeness and trust in automated updates. This is preliminary problem evidence, not validated willingness to pay. See the [CRM governance design](crm-process-redesign.md) and [Clay campaign case study](CLAY_SIGNAL_LED_CASE_STUDY.md) for related experiments.

## Limitations and integrity

- Deterministic classification and health checks, not trained models or a complete autonomous AI agent.
- Sample demonstration statistics are not customer results. Salesforce was tested in a single development org; no production deployment, deletion reconciliation, historical snapshots or currency-aware aggregation.
- No automated production contact update or outbound send. Controlled read-only integration and simulated approval paths have distinct scopes.
- Domain normalisation does not establish DNS validity or ownership.
- Development is AI-assisted and mentor-guided, with separate independently assessed learning exercises. Test evidence establishes observed software behaviour, not universal correctness.

[Back to the Builder Track portfolio](../README.md)
