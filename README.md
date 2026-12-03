# Builder Track 2027 — GTM & RevOps Engineering Portfolio

[![Python and JavaScript Tests](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml)

I'm a commercial and revenue-operations professional learning to build reliable Python, API and AI-assisted GTM systems. This public repository includes **guided and AI-assisted learning prototypes and synthetic datasets** alongside a structured learning log. It is not a client-delivery or production-deployment portfolio.

## Start here — existing prototype evidence

| Project | What it solves | Evidence |
| --- | --- | --- |
| **[ICP Scoring Engine](./icp-scoring-engine/)** | Configurable 0–100 lead scoring, priority classification, CSV export | [Python code](./icp-scoring-engine/icp_scorer.py) · [20 pytest test functions](./icp-scoring-engine/test_icp_scorer.py) |
| **[Customer Onboarding & CRM Health](./customer-onboarding-engine/)** | Tracks onboarding milestones; audits CRM ownership, follow-ups and mandatory fields | [Portfolio engine](./customer-onboarding-engine/portfolio_engine.py) · [CRM dashboard](./customer-onboarding-engine/crm_health_dashboard.py) · [7 portfolio tests](./customer-onboarding-engine/test_portfolio.py) |
| **[Signal-Based GTM Prototype](./signal-gtm-engine/)** | Claygent research → structured qualification → deterministic JS scoring → draft outreach | [Prototype evidence](./signal-gtm-engine/README.md) · [scoring tests](./signal-gtm-engine/scoring_logic.test.js) |

**Run the Python tests:**

```bash
python3 -m pip install pytest
(cd icp-scoring-engine && python3 -m pytest -q)
(cd customer-onboarding-engine && python3 -m pytest test_portfolio.py -q)
```

**Run the standalone signal scoring test:**

```bash
(cd signal-gtm-engine && node scoring_logic.test.js)
```

## V13 flagship roadmap

- **P1 — RevOps Automation Engine:** existing ICP, CSV, CRM health and signal scoring evidence; ongoing refactoring.
- **P2 — AI Lead Qualification & Routing Agent:** planned; verified Git baseline and API integration pending.
- **P3 — Enterprise CRM Onboarding & AI Transformation:** fictional governance and training groundwork; full consulting case study planned.

See the [Week 4 portfolio audit](PORTFOLIO_AUDIT_W04.md) and [mock adoption scorecard](customer-onboarding-engine/hubspot_adoption_scorecard.md). Independent proficiency is not yet established for these guided artifacts.

Run CSV regression tests: `(cd learning && python3 -m pytest test_csv_lead_reader.py -q)`.

## Learning journey

The [learning/](./learning/) folder contains beginner Python exercises, CSV-cleaning practice and sample data. [LEARNING_LOG.md](./LEARNING_LOG.md) records lessons and progress.

## Scope and integrity

- All customer/company data used in Python demonstrations is **fictional or synthetic** unless specifically noted otherwise.
- CRM dashboards are offline command-line prototypes, not live HubSpot reports.
- The signal-based GTM research is a small Clay proof of concept. **No live campaign, CRM connection or conversion results** are claimed.
- Names of real products or organizations in research documents do not imply endorsement, employment or affiliation.
- These projects are learning artifacts; API integrations, authentication and production hardening remain future work.

## Next improvements

Refactor modules, expand input checks, add five independent CRM health tests, document reproducible demos, and publish a visual dashboard. Planned future standalone repositories are not yet created.

[GitHub profile](https://github.com/kartikeyj94-maker) · [LinkedIn](https://www.linkedin.com/in/kartikeyjain94/)
