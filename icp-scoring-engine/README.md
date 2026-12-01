# Configurable ICP Scoring Engine

A standalone **Python proof of concept** for scoring fictional B2B SaaS accounts against a configurable ideal-customer-profile (ICP) model.

## Capabilities

- Reads scoring weights and target criteria from [icp_config.json](icp_config.json).
- Calculates company size, industry, geography and buying-signal scores (0–100).
- Classifies leads as **High**, **Medium** or **Low** priority.
- Validates employee-count inputs, rejecting negative, missing, string, Boolean and decimal values.
- Exports three fictional scored leads in a HubSpot-compatible CSV format.

## Run and test

```bash
python3 -m pip install pytest
python3 -m pytest test_icp_scorer.py -q
python3 icp_scorer.py
python3 export_icp_scores.py
```

There are **20 pytest test functions** in [test_icp_scorer.py](test_icp_scorer.py), covering boundaries, rules and invalid input. GitHub Actions runs this suite after pushes and pull requests.

## Important limitations

Scores are deterministic fit heuristics, not calibrated predictive lead scoring or validated buying intent. Input companies are fictitious. CRM transfer currently uses CSV, not direct HubSpot API writes. Review output before making outreach decisions.

[Return to portfolio](../README.md).
