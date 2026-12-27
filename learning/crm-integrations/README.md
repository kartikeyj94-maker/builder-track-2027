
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
Company enrichment, complete ICP scoring from verified evidence,
review resolution, replay protection and production deployment
remain future enhancements.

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
