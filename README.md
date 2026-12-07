# Builder Track 2027 — GTM & RevOps Engineering Portfolio

[![Python and JavaScript Tests](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/kartikeyj94-maker/builder-track-2027/actions/workflows/python-tests.yml)

I'm a **commercial operator who builds**. My background is GTM, revenue operations and business transformation, and I use software, with AI coding assistants, to turn the post-sales and RevOps problems I know into working, tested prototypes.

This public repository holds **AI-assisted prototypes built on fictional and synthetic data**, alongside a structured learning log. It is not a client-delivery or production-deployment portfolio.

## Flagship project: Customer Onboarding & Health Engine

**[customer-onboarding-engine/](./customer-onboarding-engine/)** — a FastAPI service that turns a closed deal into a tracked onboarding plan, scores each customer's onboarding health with explainable rules, tells Customer Success Managers what to do first, and rolls it all up into a portfolio view.

| What it does | Detail |
|---|---|
| **10 REST API endpoints** | Customers, onboarding plans, task updates, health, recommended actions, deal webhook, portfolio summary |
| **Secure, idempotent simulated CRM webhook** | HMAC-SHA256 signed `deal-closed` events with a ±300-second timestamp window; retries of the same deal ID never create duplicates |
| **Automated onboarding plans** | A closed deal creates the customer and a 6-task, 14-day plan automatically |
| **Explainable customer health scoring** | A 0–100 score with a status and a plain-language reason for every deduction (rule-based, no AI/ML) |
| **Prioritised CSM recommendations** | Ranked critical → low actions, assigned to the customer's owner |
| **Portfolio intelligence** | Health distribution, total and at-risk contract value, overdue and blocked work, missed go-lives |

**Evidence**

| | |
|---|---|
| Automated tests | **201** FastAPI service tests · **211** onboarding project tests · **236** repository-wide Python tests, all passing; JavaScript test suite passing |
| Continuous integration | GitHub Actions on `main` passing all three jobs ([run 47914623370](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/47914623370)) |
| Code review | Built through [PR #9](https://github.com/kartikeyj94-maker/builder-track-2027/pull/9) and [PR #10](https://github.com/kartikeyj94-maker/builder-track-2027/pull/10), both merged; all 14 automated (Proofline) review threads resolved, 13 explicitly confirmed fixed |
| Personal demonstration | I ran the complete [five-minute end-to-end demo](./customer-onboarding-engine/DEMO.md) myself, in Terminal and Swagger, and every result matched |
| Documentation | [Product README](./customer-onboarding-engine/README.md) · [Product Requirements (PRD)](./customer-onboarding-engine/PRD.md) · [Product Development Report (PDR)](./customer-onboarding-engine/PDR.md) · [Demo script](./customer-onboarding-engine/DEMO.md) |

The CRM is **simulated** (you send signed events yourself); there is no live HubSpot or Salesforce connection and no production deployment.

## Other projects

| Project | What it solves | Evidence |
| --- | --- | --- |
| **[ICP Scoring Engine](./icp-scoring-engine/)** | Configurable 0–100 lead scoring, priority classification, CSV export | [Python code](./icp-scoring-engine/icp_scorer.py) · [20 pytest test functions](./icp-scoring-engine/test_icp_scorer.py) |
| **[Signal-Based GTM Prototype](./signal-gtm-engine/)** | Claygent research → structured qualification → deterministic JS scoring → draft outreach | [Prototype evidence](./signal-gtm-engine/README.md) · [scoring tests](./signal-gtm-engine/scoring_logic.test.js) |
| **[Earlier onboarding & CRM health prototypes](./customer-onboarding-engine/README.md#earlier-prototypes-in-this-folder)** | Command-line onboarding milestone tracking; CRM ownership, follow-up and mandatory-field audit | [Portfolio engine](./customer-onboarding-engine/portfolio_engine.py) · [CRM dashboard](./customer-onboarding-engine/crm_health_dashboard.py) · [7 portfolio tests](./customer-onboarding-engine/test_portfolio.py) |

## Run the tests

Requires Python 3.13 and Node 22 (the versions CI uses).

```bash
# Flagship: install pinned dependencies, then run all 211 onboarding project tests
(cd customer-onboarding-engine && python3 -m pip install -r requirements.txt && python3 -m pytest -q)

# ICP scoring engine (20) and CSV cleaner regression tests (5)
(cd icp-scoring-engine && python3 -m pytest test_icp_scorer.py -q)
(cd learning && python3 -m pytest test_csv_lead_reader.py -q)

# Signal scoring (JavaScript)
(cd signal-gtm-engine && node scoring_logic.test.js)
```

To run the onboarding engine and its demo, follow [README section 10](./customer-onboarding-engine/README.md#10-local-installation-and-setup) and [DEMO.md](./customer-onboarding-engine/DEMO.md).

## Authorship

The code in this repository was written with AI assistance (Claude Code) under my direction and review, and I personally ran the flagship's end-to-end demo. My independent coding proficiency is still under development.

## V13 flagship roadmap

- **P1 — RevOps Automation Engine:** existing ICP, CSV, CRM health and signal scoring evidence, now joined by the Customer Onboarding & Health Engine as the first completed API-based project; ongoing refactoring.
- **P2 — AI Lead Qualification & Routing Agent:** planned; verified Git baseline and API integration pending.
- **P3 — Enterprise CRM Onboarding & AI Transformation:** fictional governance and training groundwork; full consulting case study planned.

See the [Week 4 portfolio audit](PORTFOLIO_AUDIT_W04.md) and [mock adoption scorecard](customer-onboarding-engine/hubspot_adoption_scorecard.md).

## Learning journey

The [learning/](./learning/) folder contains beginner Python exercises, CSV-cleaning practice and sample data. [LEARNING_LOG.md](./LEARNING_LOG.md) records lessons and progress.

## Scope and integrity

- All customer/company data used in Python demonstrations is **fictional or synthetic** unless specifically noted otherwise.
- The onboarding engine has a working REST API and an authenticated (HMAC-signed) **simulated** CRM webhook. Live CRM integrations, user authentication for its other endpoints, a database and production hardening remain future work.
- CRM dashboards are offline command-line prototypes, not live HubSpot reports.
- The signal-based GTM research is a small Clay proof of concept. **No live campaign, CRM connection or conversion results** are claimed.
- No customer outcomes, production usage or revenue impact are claimed for any project.
- Names of real products or organizations in research documents do not imply endorsement, employment or affiliation.

## Next improvements

Refactor modules, expand input checks, add five independent CRM health tests and publish a visual dashboard. For the onboarding engine: task completion dates, a database, authentication for the CSM-facing endpoints and a read-only dashboard (see its [roadmap](./customer-onboarding-engine/PRD.md#19-future-product-roadmap)). Planned future standalone repositories are not yet created.

[GitHub profile](https://github.com/kartikeyj94-maker) · [LinkedIn](https://www.linkedin.com/in/kartikeyjain94/)
