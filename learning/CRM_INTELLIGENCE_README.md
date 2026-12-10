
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

## Installation and execution

Requirements: Python 3.13.

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r customer-onboarding-engine/requirements.txt
python -m pip install -r learning/api-fundamentals/requirements.txt

python learning/csv_lead_reader.py
python customer-onboarding-engine/crm_health_dashboard.py
```

The CRM dashboard prefers a CSV in the working directory when
available and otherwise uses its bundled sample.

## Automated testing

From the repository root:

```bash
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
alongside the JavaScript scoring assertions.

## Complementary GTM experiments

Separate experiments explore:

- Clay-based account research and signal qualification.
- Conditional decision-maker discovery.
- HubSpot prospect qualification and human-review workflows.
- A synthetic 30-day CRM audit and rebuild proposal.

See the [HubSpot case study](hubspot-ai/30-day-crm-audit-rebuild.md).

These experiments are not connected to the Python toolkit.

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
- No live CRM API integration or production deployment.
- Domain normalisation does not verify DNS or domain ownership.
- The dashboard is command-line based.
- Development is mentor-guided and AI-assisted.
- Independent coding proficiency remains under assessment.

## Roadmap

- Implement the planned read-only CRM summary API.
- Introduce structured API response validation.
- Develop CRM integration and workflow automation.
- Introduce LLM-powered qualification with human review.
- Expand evaluation, monitoring and deployment capabilities.

See the [CRM Summary API design](crm-summary-api-design.md).
