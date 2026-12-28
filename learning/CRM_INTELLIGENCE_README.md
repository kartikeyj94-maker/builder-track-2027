
# CRM Intelligence Assistant

A Python-based RevOps toolkit for improving CRM data quality,
lead qualification and operational visibility.

Part of the Builder Track 2027 RevOps Automation Engine.

## Business problem

Revenue teams frequently operate with incomplete CRM records,
duplicate companies, inconsistent qualification criteria and
unclear follow-up ownership.

This prototype demonstrates how reusable software components
can identify and address these operational problems.

## Implemented capabilities

| Capability | Implementation |
|---|---|
| CSV validation | Required columns and score validation |
| Lead deduplication | First, highest-score and last-record strategies |
| Lead classification | Configurable qualification thresholds |
| Domain normalisation | Standardised company domains |
| CRM health | Ownership, follow-up and data completeness KPIs |
| Corrective actions | Missing ownership, email and follow-up identification |
| API foundations | HTTP requests, JSON parsing and error handling |

## Architecture

The repository contains separate, reusable components:

- `csv_lead_reader.py`: validation, deduplication and classification.
- `domain_normalizer.py`: domain normalisation utility.
- `api-fundamentals/`: HTTP requests and API error handling.
- `../customer-onboarding-engine/crm_health_dashboard.py`:
  CSV loading, KPI calculations and reporting.

These components are independently testable. They are not yet
connected into a single automated production pipeline.

## Lead qualification rules

Default configurable thresholds:

| Score | Classification |
|---|---|
| 80–100 | Priority |
| 50–79 | Manual review |
| 0–49 | Disqualified |

Invalid scores and invalid threshold configurations are rejected.

## Verified sample results

### Lead validation

- Input records: 7
- Validated unique leads: 4
- Priority leads: 3
- Manual review: 1
- Invalid scores: 1
- Duplicate records: 1
- Missing company names: 1

### CRM health dashboard

- Sample CRM records: 5
- Ownership coverage: 60%
- Follow-up coverage: 60%
- Data completeness: 40%

These are synthetic demonstration results, not customer outcomes.

## Reproducible quickstart

Requirements: Python 3.13. The two demonstration modules below use only the Python standard library. No API key, CRM account, or network request is needed after cloning.

From the repository root:

```bash
git clone https://github.com/kartikeyj94-maker/builder-track-2027.git
cd builder-track-2027
python3 -m venv .venv
source .venv/bin/activate

python - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

root = Path.cwd()
sys.path.insert(0, str(root / "learning"))
import csv_lead_reader

sys.path.insert(0, str(root / "customer-onboarding-engine"))
import crm_health_dashboard

with TemporaryDirectory() as tmp:
    print("=== LEAD VALIDATION ENGINE ===")
    csv_lead_reader.main(
        root / "learning/leads.csv",
        Path(tmp) / "clean_leads.csv"
    )
    print("\n=== CRM HEALTH REPORT ===")
    crm_health_dashboard.main(
        root / "customer-onboarding-engine/crm_leads.csv"
    )
PY
```

The demonstration explicitly selects the bundled sample CSVs and exports the cleaned leads into a temporary directory, avoiding changes to tracked files. The temporary output is removed automatically when the script ends.

### Reproduced output — December 27, 2026

The following results were reproduced locally from the bundled demonstration data:

```text
=== LEAD VALIDATION ENGINE ===
Total priority leads: 3
Total leads checked: 7
Invalid scores: 1
Missing company names: 1
Duplicate records: 1
Validated unique leads: 4
Overall qualification rate: 42.9%
Clean-lead qualification rate: 75.0%

=== CRM HEALTH REPORT ===
Total SQLs: 5
Assigned SQLs: 3
Ownership coverage: 60.0%
SQLs with follow-ups: 3
Follow-up coverage: 60.0%
Complete records: 2
Data completeness: 40.0%
```

The dashboard also identifies specific synthetic records needing owner assignment, follow-up scheduling or missing-email remediation. The qualification rates illustrate why revenue teams should measure lead quality after cleaning, while the dashboard makes incomplete CRM processes visible. These are demonstration metrics, not measured customer or revenue outcomes.

### Execution evidence

![CRM health dashboard — locally reproduced on December 27, 2026 using synthetic sample records](docs/evidence/crm-health-dashboard.webp)

## Automated testing

From the repository root, install the test dependencies and execute:

```bash
python -m pip install pytest
python -m pip install -r customer-onboarding-engine/requirements.txt
python -m pip install -r learning/api-fundamentals/requirements.txt
python -m pytest learning/test_csv_lead_reader.py \
  learning/test_domain_normalizer.py \
  customer-onboarding-engine/test_crm_health_dashboard.py \
  learning/api-fundamentals/test_first_api_call.py -q
```

Verified on December 10, 2026:

| Test suite | Passing tests |
|---|---:|
| CSV validation and classification | 37 |
| Domain normalisation | 33 |
| CRM health dashboard | 11 |
| API client | 4 |
| Total | 85 |

Across the wider repository, 316 Python tests passed,
alongside the JavaScript scoring assertions at that earlier checkpoint.

On December 27, 2026, the same four-suite command above was run again locally: **92 passed in 0.14 seconds**. This supersedes the historical total of 85 for this regression check; individual suite counts were not measured separately in the new run.

## Complementary GTM experiments

Separate experiments explore:

- Clay-based account research and signal qualification.
- Conditional decision-maker discovery.
- HubSpot prospect qualification and human-review workflows.
- A synthetic 30-day CRM audit and rebuild proposal.

See the [HubSpot case study](hubspot-ai/30-day-crm-audit-rebuild.md).

These experiments are separate from the standalone CLI toolkit. Subsequent [CRM integration work](crm-integrations/README.md) includes authenticated API integrations and an event-driven dry-run review pipeline; see [PR #34](https://github.com/kartikeyj94-maker/builder-track-2027/pull/34).

## Engineering evidence

- [PR #12 — CSV validation and API foundations](https://github.com/kartikeyj94-maker/builder-track-2027/pull/12)
- [PR #13 — CRM deduplication](https://github.com/kartikeyj94-maker/builder-track-2027/pull/13)
- [PR #14 — Configurable classification](https://github.com/kartikeyj94-maker/builder-track-2027/pull/14)
- [PR #15 — Threshold validation correction](https://github.com/kartikeyj94-maker/builder-track-2027/pull/15)
- [PR #16 — Domain normalisation and dashboard refactoring](https://github.com/kartikeyj94-maker/builder-track-2027/pull/16)
- [Successful CI run](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/48435033404)

## Current limitations

- Python demonstrations use synthetic CRM data.
- Classification is deterministic, not LLM-powered.
- This standalone demonstration does not call a live CRM API or run as a production deployment. Separate integration experiments are documented above.
- Domain normalisation does not verify DNS or domain ownership.
- The dashboard is command-line based.
- Development is mentor-guided and AI-assisted.
- Independent coding proficiency remains under assessment.

## Roadmap

- Implement the planned read-only CRM summary API.
- Introduce structured API response validation.
- Extend the separate CRM integration and workflow automation experiments.
- Introduce LLM-powered qualification with human review.
- Expand evaluation, monitoring and deployment capabilities.

See the [CRM Summary API design](crm-summary-api-design.md).


## Project 1 v0.2 — Salesforce and SQLite Integration

December 28, 2026

### Implemented

- Authenticated Salesforce REST API extraction.
- SOQL queries for Accounts, Leads and Opportunities.
- Persistent SQLite storage and field normalisation.
- Upsert-based duplicate prevention and transactional synchronisation.
- Deterministic pipeline-risk and data-quality analytics.
- Reporting-date-controlled overdue opportunity detection.

### Validation

- 71 Salesforce Developer Edition records synchronised.
- Record counts unchanged across consecutive synchronisations.
- 19 new Salesforce integration and analytics tests.
- 50 passing focused regression tests.
- PR #38 merged after successful CI checks.

### Limitations

Read-only, single-org development prototype.
No production deployment, automated Salesforce writes,
historical snapshots, deletion reconciliation or
currency-aware revenue aggregation.

Integration documentation: [Salesforce and CRM Integrations](./crm-integrations/README.md)