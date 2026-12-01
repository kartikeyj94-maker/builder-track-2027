# Customer Onboarding & CRM Health Engine

Independent, fictional-data Python and RevOps portfolio project. **Not affiliated with any organization named in earlier project drafts.**

## Two working prototypes

### Customer onboarding and portfolio health

[portfolio_engine.py](portfolio_engine.py) processes customer onboarding tasks, calculates progress and classifies portfolio health. [test_portfolio.py](test_portfolio.py) contains **7 automated test functions**.

Run locally from this folder:

```bash
python3 portfolio_engine.py
python3 -m pytest test_portfolio.py -q
```

### CSV-powered CRM Health Dashboard v1.0

[crm_health_dashboard.py](crm_health_dashboard.py) reads [five fictional records](crm_leads.csv), measures ownership and follow-up coverage, checks mandatory fields, and prints corrective actions.

```bash
python3 crm_health_dashboard.py
```

**Verified mock-data output:** 5 records; **60%** owner coverage, **60%** follow-up coverage and **40%** complete required fields. An invalid follow-up value such as `unknown` raises `ValueError` rather than silently affecting KPIs.

**Limitations:** This is CLI output, not a web dashboard or live HubSpot integration. All records are currently counted as SQLs. It does not yet calculate overdue follow-ups or stale opportunities, or have dedicated dashboard unit tests.

## Additional learning artifacts

The folder contains synthetic input files, CRM governance documentation, regex/error-handling practice and onboarding exercises. Some documents were initially drafted for a fictional 'Quivly' exercise; those references describe a mock scenario and **do not imply a relationship with any real company**.

## Planned

Better modularity, lifecycle-stage validation, dated follow-up and stale-deal checks, unit tests and a portfolio-ready visual.
