
# GTM Intelligence & CRM Integration Engine

A Python-based GTM engineering prototype connecting HubSpot CRM,
Clay company intelligence and a configuration-driven ICP scoring
engine to support evidence-based lead qualification and
human-reviewed CRM automation.

## Business Problem

Revenue teams often work across disconnected prospecting,
enrichment and CRM platforms. Incomplete company data can lead
to inaccurate qualification, poor prioritisation and unreliable
CRM records.

This project demonstrates how external company intelligence can
be normalised, evaluated and converted into proposed CRM updates
without sacrificing data quality or human oversight.

## Architecture

```mermaid
flowchart TD
    A[HubSpot REST API] --> C[Python Integration Clients]
    B[Clay CLI and OAuth] --> C
    C --> D[Data Normalisation]
    D --> E[ICP Qualification Adapter]
    F[ICP Configuration] --> E
    E --> G{Evidence Complete?}
    G -->|Yes| H[High, Medium or Low Priority]
    G -->|No| I[Manual Review]
    H --> J[CRM Update Preview]
    I --> J
    J --> K[Human Approval Required]
```

## Core Capabilities

- Authenticated HubSpot REST API connectivity.
- Clay CLI connectivity using browser-based OAuth.
- Live company discovery through Clay's native dataset.
- Reusable Python integration clients.
- External response normalisation.
- Configuration-driven ICP qualification.
- Employee-count and employee-range validation.
- Missing evidence detection.
- Human-review routing.
- Read-only CRM update previews.
- Exception handling and bounded search requests.
- Automated regression testing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application logic |
| Requests | HubSpot REST API communication |
| REST APIs | CRM data retrieval |
| Clay CLI | Company discovery |
| OAuth | Clay authentication |
| macOS Keychain | Local HubSpot credential storage |
| JSON | Configuration and data exchange |
| Pytest | Automated regression testing |
| GitHub Actions | Continuous integration |
| Git | Version control |

## Project Structure

```text
crm-integrations/
├── hubspot_client.py
├── clay_client.py
├── data_mapper.py
├── qualification_adapter.py
├── crm_preview.py
├── pipeline.py
├── test_hubspot_client.py
├── test_clay_client.py
├── test_data_mapper.py
├── test_qualification_adapter.py
├── test_crm_preview.py
├── test_pipeline.py
└── README.md
```

The qualification adapter reuses the existing ICP scoring
engine located in `../../icp-scoring-engine/`.

## ICP Scoring Model

| Qualification Criterion | Maximum Points |
|---|---:|
| Company size: 50–500 employees | 30 |
| Industry: B2B SaaS | 30 |
| Geography: United States | 20 |
| Buying signal: Hiring support staff | 20 |
| Total | 100 |

Classification thresholds:

| Score | Priority |
|---|---|
| 80–100 | High |
| 50–79 | Medium |
| 0–49 | Low |
| Incomplete evidence | Manual Review |

Scoring weights are maintained in the existing
`icp_config.json` configuration file.

The adapter does not fabricate exact employee counts from
ranges or treat missing buying signals as negative evidence.

## Installation

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate

python -m pip install -r learning/api-fundamentals/requirements.txt
python -m pip install pytest
```

## Run the Offline Demonstration

```bash
python learning/crm-integrations/pipeline.py
```

Expected summary:

```text
Alpha SaaS Demo | Score: 100 | Priority: High
Beta SaaS Demo | Score: None | Priority: Manual Review
Gamma Manufacturing Demo | Score: 0 | Priority: Low

Companies processed: 3
CRM writes executed: 0
```

The demonstration uses fictional companies and simulated
qualification evidence. It requires no API credentials.

## Live HubSpot Connectivity

The HubSpot client retrieves company information using an
authenticated REST API request.

The local credential is stored in macOS Keychain rather
than in source code.

Required permission:

```text
crm.objects.companies.read
```

After configuring a valid credential and selecting an
authorised test company, connectivity can be verified
using `hubspot_client.py`.

Live testing successfully retrieved a synthetic HubSpot
company record containing its name, domain and employee count.

The integration does not perform CRM writes.

## Live Clay Connectivity

The Clay integration uses the Clay CLI and browser-based OAuth.

With the Clay CLI installed:

```bash
clay login
clay whoami
```

Verify Python connectivity:

```bash
python learning/crm-integrations/clay_client.py
```

Live verification successfully demonstrated:

- OAuth authentication.
- Workspace identification.
- Workbook retrieval through Python.
- Native company search creation.
- Retrieval of three company records.
- Search quota monitoring.

The company search consumed three results from the reported
100-result free-plan allowance.

Company search requests are bounded to reduce accidental
quota consumption. Automatic retries are not implemented.

Direct Clay REST API authentication was successfully
validated on December 26, 2026.

Both Clay and HubSpot were accessed through Python,
Postman and Terminal/cURL.

Table-level access was restricted by workspace entitlements.

## Data Quality and Safety

The integration distinguishes incomplete evidence from
confirmed negative evidence.

Examples:

- Unknown funding is preserved as null rather than zero.
- Employee-size ranges are preserved.
- Boolean and fractional employee counts are rejected.
- Ambiguous size ranges require further evidence.
- Incomplete qualification suppresses the proposed ICP score.
- All CRM previews require human approval.
- No CRM write functionality is implemented.

## Automated Testing

Run the integration regression suite:

```bash
cd learning/crm-integrations
python -m pytest -q
```

Local test results:

| Component | Passing Tests |
|---|---:|
| HubSpot client | 10 |
| Clay client | 23 |
| Data mappers | 38 |
| Qualification adapter | 52 |
| CRM preview | 28 |
| End-to-end pipeline | 11 |
| Total | 162 |

External API and CLI calls are mocked in the regression suite.
Tests do not require live credentials or consume search quota.

## Current Limitations

This is a learning and portfolio prototype, not a production
CRM integration.

- Live platform connectivity has been verified separately.
- The executable end-to-end demonstration uses offline data.
- Industry and buying-signal verification require external
  evidence or manual input.
- Automatic matching of Clay companies to HubSpot records
  is not implemented.
- CRM property schemas have not been independently validated.
- CRM previews cannot execute updates.
- Clay access depends on workspace entitlements.
- The local HubSpot authentication method is macOS-specific.
- Production-grade authorisation, monitoring and retry
  policies are not implemented.

## Learning Outcomes

This project demonstrates practical experience in:

- API authentication and integration.
- External data normalisation.
- CLI-based system interoperability.
- Configuration-driven business logic.
- Defensive programming and exception handling.
- Data quality and evidence-based qualification.
- Human-in-the-loop automation design.
- Automated testing and continuous integration.

Developed as part of Builder Track 2027, combining commercial
GTM and Revenue Operations experience with hands-on software
engineering.

## Live GTM API Validation — December 26, 2026

### Verified capabilities

- Live HubSpot company retrieval.
- Live Clay REST API authentication.
- Clay credit-balance retrieval.
- Bounded company search and data retrieval.
- Python-based data normalisation and ICP qualification.
- Missing evidence routed to manual review.
- CRM domain mismatch protection.
- Secure credential storage via Keychain and Postman Vault.
- Human approval gates and dry-run CRM previews.

### Testing

- 8 new automated tests passed.
- 435 total learning-suite tests passed.
- Zero live CRM writes executed.

### Limitations

Live CRM creation and updates remain disabled.
The integration operates in dry-run mode.

## Live HubSpot Contact Creation — December 27, 2026

### Verified capabilities

- Dedicated HubSpot developer test account.
- Scoped Service Key authentication.
- Live contact creation through Postman and Python.
- Email-based duplicate detection.
- Dry-run previews by default.
- Explicit human approval before Python writes.
- Automatic post-creation record verification.
- Repeat-execution duplicate prevention.
- Secure credential isolation using macOS Keychain
  and Postman Vault.

### Validation results

- 2 synthetic contacts successfully created and verified.
- Duplicate creation blocked on repeat execution.
- Invalid approval rejected.
- 13 new automated tests passed.
- 448 total learning-suite tests passed.

### Safety and limitations

Live writes are restricted to the separate contact-writer
module, designated test portal and approved synthetic emails.

The existing GTM qualification pipeline remains read-only.
No production CRM records were intentionally modified.
General-purpose synchronisation is not yet implemented.

## Clay-to-HubSpot Contact Synchronisation — December 27, 2026

### Verified capabilities

- Clay CSV extraction and Python ingestion.
- CSV schema validation and strict Boolean conversion.
- Bounded processing of up to 50 input records.
- Contact field mapping and validation.
- Within-batch duplicate protection.
- Live HubSpot email-based duplicate detection.
- Synthetic test-contact allowlisting.
- Explicit human approval before CRM creation.
- Post-creation verification of five contact properties.
- Uncertain write detection without automatic retries.

### Live validation results

| Metric | Result |
|---|---|
| Clay records processed | 3 |
| New contacts created | 1 |
| Existing duplicates blocked | 1 |
| Unverified contacts blocked | 1 |
| Additional writes on repeat execution | 0 |
| New automated tests | 22 |
| Total learning regression tests | 470 |

### Run the dry-run preview

    python learning/crm-integrations/clay_hubspot_sync.py --csv PATH_TO_CSV --check-hubspot

### Failure reconciliation

If a write outcome is unknown, stop automatic execution.
Repeat only the read-only duplicate check and inspect the
contact in HubSpot. Compare all submitted properties.
If the outcome remains uncertain, require human review
before considering a fresh write.

### Current limitations

- Clay table API access is restricted by workspace entitlements.
- Contact ingestion uses manually exported CSV data.
- Email verification is simulated using synthetic test data.
- Live writes are limited to one designated synthetic contact.
- Company association and automatic owner assignment are not
  implemented.
- ICP qualification is not yet connected to the contact write path.
- Automated reconciliation, general-purpose upserts, durable
  audit logs and unattended production synchronisation remain
  future work.


---

## Event-Driven GTM Review Pipeline

**Completed:** December 27, 2026
**Environment:** Development / dry run

[Watch the narrated GTM pipeline demo (2:38)](https://youtu.be/d0H2qNCnqWk) — Clay → n8n → FastAPI → SQLite, with qualification safeguards, duplicate prevention and zero CRM writes in this synthetic-data development demonstration.

### Architecture

Clay → n8n → Cloudflare Tunnel → FastAPI
→ Contact Validation → ICP Qualification
→ SQLite Review Queue

### Capabilities

- Authenticated webhook ingestion using FastAPI.
- Separate authentication credentials for Clay and n8n.
- Strict Pydantic payload validation.
- Explicit null-to-false checkbox normalisation in n8n.
- CRM contact payload previews.
- Evidence-based qualification and manual review routing.
- Persistent SQLite review queue.
- SHA-256 snapshot-based duplicate protection.
- Recovery of persisted records after application restart.

### API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Service health check |
| POST | /webhooks/clay | Authenticated contact ingestion |

### Live Validation

| Scenario | Result |
|---|---|
| Verified and approved contact | approved_preview |
| Unverified contact | blocked_unverified_email |
| Missing human approval | pending_review |
| Missing company evidence | pending_company_evidence |
| Identical repeated submission | No duplicate record |
| Application restart | Existing record preserved |

### Security and Governance

- Webhook secrets are stored outside source control.
- Backend authentication uses the X-GTM-Token header.
- Review persistence is disabled by default.
- Persistence is restricted to synthetic test contacts.
- The SQLite database is stored outside the repository.
- CRM writes remain disabled.
- Missing qualification evidence is never fabricated.

### Test Coverage

- 26 webhook API tests passed.
- 6 review queue tests passed.
- 502 total learning regression tests passed.
- 2 dependency deprecation warnings.
- Zero CRM writes during the integration demonstration.

### Limitations

This is a development prototype, not a production deployment.

The Cloudflare Quick Tunnel provides temporary connectivity.
At the time of this December 27 demonstration, company enrichment, complete ICP scoring from verified evidence, review resolution, replay protection and production deployment remained future enhancements. See the December 28 review-governance section below for the subsequent review-resolution implementation.

Duplicate protection applies to identical snapshots rather
than arbitrary event identifiers. Changed snapshots can
produce new review records.

n8n's immediate webhook acknowledgement confirms receipt,
not successful completion of downstream processing.

---

## REST API verification — Postman

The local development API was exercised through the Postman desktop collection runner on December 27, 2026, using synthetic test contacts. All seven requests and all 17 assertions passed; no failures, skipped assertions or runner errors were reported. CRM writes remained disabled and review queue persistence was disabled for this run.

- [API contract and reproduction guide](postman/README.md)
- [Importable Postman collection](postman/gtm-engine.postman_collection.json)

![Postman collection runner: seven successful test scenarios, 17 assertions and zero errors](postman/evidence/collection-run.webp)

This is local functional testing, not a production availability or performance benchmark.

---

## Human-in-the-Loop Review and Governance

**Completed:** December 28, 2026  
**Scope:** Guided development prototype using synthetic data; review decisions are preview-only.

### Why human review matters

Automated qualification can prioritise records, but incomplete enrichment or unverified contacts must not silently enter a CRM write path. The human review service separates the decision from execution, prevents ineligible approvals and records the reason for each accepted state transition.

### Decision workflow

```mermaid
flowchart TD
    A["Qualified contact snapshot in SQLite"] --> B["POST /reviews/{queue_id}/decision"]
    B --> C{"Reviewer authenticated and request valid?"}
    C -->|No| X["Reject request; no decision recorded"]
    C -->|Yes| D{"Open review record and contact not blocked?"}
    D -->|No| X
    D -->|Yes| E{"Reviewer decision"}
    E -->|Hold| H["held"]
    E -->|Reject| R["rejected"]
    E -->|Approve| F{"Contact approved and company evidence complete?"}
    F -->|No| X
    F -->|Yes| P["approved_for_preview"]
    H --> S["Atomic queue update and audit event"]
    R --> S
    P --> S
    S --> Z["Zero CRM writes"]
    H -. "Review again" .-> B
```

A held record may subsequently be reviewed. Rejected and approved-for-preview records are terminal; a repeated or unchanged decision is refused.

### API contract and decision examples

**POST** `/reviews/{queue_id}/decision` in [review_api.py](review_api.py)

- Supply a 64-character lowercase hexadecimal queue ID and the separate `X-Review-Token` header.
- Configure the reviewer identity and database path through environment variables; never put tokens in request bodies, logs or source control.
- The JSON body accepts exactly a decision (`approve`, `reject` or `hold`) and a non-blank reason of 1–500 characters.

Example request bodies (synthetic):

| Reviewer action | JSON body | Expected result |
|---|---|---|
| Approve after evidence verification | `{"decision":"approve","reason":"Evidence verified"}` | `approved_for_preview` if eligible |
| Reject because account is not suitable | `{"decision":"reject","reason":"Not suitable"}` | `rejected` |
| Hold for more investigation | `{"decision":"hold","reason":"Check details"}` | `held`, available for later review |

Reject and hold are covered by automated decision and persistence tests; the actual manual demonstration below exercised approval and blocked approvals.

### Explainable eligibility rules

| Guard | Behaviour |
|---|---|
| Reviewer authentication | Missing/invalid review token: HTTP 401; missing reviewer configuration: HTTP 503. Ingestion authentication does not grant review authority. |
| Open state | Only `pending_contact_approval`, `pending_company_evidence`, `pending_qualification_review` and `held` are open for review. |
| Contact blocked | Blocked contact previews cannot be approved, rejected or held through this review service. |
| Contact not approved | A pending contact may be held or rejected, but approval requires `approved_preview`. |
| Company evidence | Approval requires an empty missing-evidence list and an integer ICP score (not null, Boolean, string or float). The reviewer cannot override missing evidence. |
| Terminal or unchanged status | HTTP 409; no additional audit event. |
| Unknown record / unavailable database | HTTP 404 / 503 respectively. |

These are deterministic business rules, not LLM decisions or an automatic score-threshold approval. See [decision logic](review_decision.py), [decision tests](test_review_decision.py) and [API tests](test_review_api.py).

### Actual local end-to-end demonstration

On December 28, the development demo queued two synthetic company qualification snapshots: one with verified industry and hiring support (ICP score 100, no missing evidence), and one without company evidence (no score; missing industry and buying signal).

| Scenario | Observed HTTP status | Observed outcome |
|---|---:|---|
| Approve complete record | 200 | `pending_qualification_review` → `approved_for_preview`; audit event ID 1 |
| Approve incomplete record | 409 | `Complete company evidence is required` |
| Repeat approval on closed record | 409 | `Record is not open for review` |

The successful response reported `crm_write_allowed: false` and `crm_writes_executed: 0`.

### SQLite audit evidence

The local demo used a separate database outside the repository. Readback showed:

| Check | Observed result |
|---|---|
| `PRAGMA integrity_check` | `ok` |
| `review_queue` row count | 2 |
| `review_audit` row count | 1 |

A successful transition updates the queue and inserts an audit event in one SQLite transaction. Audit fields include the queue ID, previous and new status, decision, configured reviewer identity, reason and timestamp. The automated [store tests](test_review_store.py) cover hold-to-reject transitions, terminal-state protection and rollback when an audit insert fails.

### Reproduce the automated checks

From the repository root, using the existing Python learning environment:

```bash
python -m pytest learning/crm-integrations/test_review_decision.py learning/crm-integrations/test_review_store.py learning/crm-integrations/test_review_api.py -q
python -m pytest learning -q
```

- 38 new decision, persistence and API test cases passed.
- 540/540 learning-suite tests passed locally on merged main; two dependency deprecation warnings, zero test failures.
- [Implementation PR #35](https://github.com/kartikeyj94-maker/builder-track-2027/pull/35): merged; seven checks passed, including Proofline.
- [Passing GitHub Actions PR workflow](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/52178011403).
- [Merged implementation commit](https://github.com/kartikeyj94-maker/builder-track-2027/commit/e00fd7b918242423e44e80147daeecee9d41532b).

### Limitations

This is a local, AI-assisted development prototype. Approval authorises a preview only—it does not execute a CRM write, send outreach or deploy a production service. The configured reviewer identity uses shared-secret authentication, not individual identity federation or enterprise RBAC. The SQLite audit trail is transactional, not an immutable external audit system. Full production security, replay protection, deployment and independent proficiency assessment remain separate work.

---

## Salesforce REST API and SQLite Integration

A read-only Salesforce integration that extracts Accounts,
Leads and Opportunities through authenticated REST APIs,
normalises CRM records, persists them in SQLite and
generates data-quality and pipeline-risk analytics.

### Architecture

Salesforce OAuth → REST API → Python → SQLite → CRM Analytics

### Capabilities

- OAuth authentication using Salesforce CLI
- Secure access-token retrieval without hardcoded credentials
- SOQL queries and bounded pagination
- Salesforce field normalisation
- Persistent SQLite storage
- Duplicate prevention through upserts
- Transactional database synchronisation
- Reporting-date-driven overdue opportunity analysis
- Missing-field and enrichment reporting

### Development validation

- 15 accounts, 24 leads and 32 opportunities retrieved
- 71 records persisted across two consecutive synchronisations
- 19 new automated tests
- 50 passing focused regression tests

### Running locally

Requires Python, requests and an authenticated Salesforce CLI
organisation with the alias builder-salesforce.

```bash
python learning/crm-integrations/salesforce_sync.py
python learning/crm-integrations/salesforce_analytics.py --as-of 2026-12-28
```

### Scope and limitations

Validated against a Salesforce Developer Edition organisation.
Queries are limited to 100 records per object.
The integration is read-only and designed for a single organisation.
Deletion reconciliation, historical snapshots and currency-aware
revenue aggregation are not implemented.

The SQLite database is stored outside the repository.
No access tokens, raw CRM records or database files are committed.

