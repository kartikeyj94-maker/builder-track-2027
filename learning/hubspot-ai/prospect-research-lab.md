# HubSpot AI Lab 2 — Prospect Research and Outreach

**Date:** December 8, 2026  
**Tool:** HubSpot Breeze Assistant  
**Environment:** Synthetic data, guided exercise

## Objective

Evaluate AI-assisted B2B prospect research, ICP qualification, personalised outreach and human approval controls.

## ICP scoring framework

| Criterion | Weight |
|---|---:|
| B2B SaaS industry | 15 |
| Employee count | 20 |
| Geography | 10 |
| Dedicated CS or RevOps team | 15 |
| Complex customer onboarding | 25 |
| Existing CRM infrastructure | 15 |
| Total | 100 |

## Results

| Synthetic prospect | Score | Recommended action |
|---|---:|---|
| Merivanta Systems | 100 | Priority outreach draft |
| Kelvora Workspace | 75 | Manual qualification |
| Tivrenza Booking | 25 | Suppress outreach |

All three scores were manually checked and mathematically correct.

## Prompt summary

1. Generate three fictional companies representing strong, moderate and poor ICP fit.
2. Provide qualification scores, decision-makers, hypothetical buying signals and commercial rationale.
3. Generate personalised email and LinkedIn drafts for suitable prospects.
4. Identify claims requiring verification and suppress unsuitable prospects.

## Human review checklist

- Verify company and decision-maker information.
- Confirm buying signals through reliable sources.
- Validate product capabilities and commercial claims.
- Assess ICP fit separately from buying intent.
- Check message relevance and personalisation.
- Obtain approval before outreach or CRM updates.

## Evaluation

- Prospect research: 58/60.
- Outreach quality and governance: 74/80.

Scores represent qualitative mentor assessments of synthetic outputs, not production benchmarks.

## Proposed architecture

Prospect data → AI research → ICP scoring → Conditional routing → Human approval → Approved action.

## Limitations

- All prospects and buying signals were fictional.
- No real-world research accuracy was measured.
- No emails were sent or CRM records modified.
- Automated workflow execution was not tested.
- HubSpot trial entitlements remain unverified.
- Full original prompts and outputs can be retained separately for reproducibility.

## Key takeaway

AI can accelerate prospect research and draft generation, while deterministic scoring, source verification and human approval remain essential for reliable GTM automation.