# AI-Powered Signal-Based GTM Engine

Independent portfolio project, November 2026 — built in response to Proofline's GTM internship challenge. Not work commissioned by or completed as an employee of Proofline.

## Problem

Explore whether publicly observable engineering signals can improve account qualification and outreach relevance for an infrastructure-aware code review product.

## Workflow

Company sourcing → firmographic enrichment → Claygent research → structured JSON extraction → deterministic scoring → priority classification → decision-maker research/extraction → AI-generated outreach drafts.

Tools: Clay, Claygent, JSON schemas, JavaScript formulas, GitHub, Python, pytest and Proofline.

## Prototype results

| Company | Employee estimate | Score | Priority |
|---|---:|---:|---|
| Aha! | 150 | 100 | High |
| innRoad | 102 | 100 | High |
| CloudEagle.ai | 89 | 15 | Low |
| Abacus.AI | 289 | 20 | Disqualified |
| testRigor | 346 | 20 | Disqualified |

Five accounts researched, two high-priority accounts, four potential decision-makers and two personalised email drafts. These are observed Clay prototype outputs, not independently verified technical claims or commercial results.

## Reproduce the scoring

The actual workflow runs in Clay. The standalone JavaScript port reproduces its scoring and classification rules without API calls. Run with Node.js:

```sh
node scoring_logic.test.js
```

| File | Purpose |
|---|---|
| [scoring_logic.js](scoring_logic.js) | Portable scoring and priority logic |
| [scoring_logic.test.js](scoring_logic.test.js) | Five sample outcomes and boundary assertions |
| [qualification_schema.json](qualification_schema.json) | Saved Clay research output schema |
| [claygent_prompt.md](claygent_prompt.md) | Research prompt with portable input names |
| [outreach_prompt.md](outreach_prompt.md) | Outreach prompt and output rules |
| [growth_experiment.md](growth_experiment.md) | Proposed pilot and measurement plan |
| [screenshots](screenshots/README.md) | Evidence inventory and publication notes |

**Local validation (30 November 2026):** All JavaScript scoring and priority assertions passed. A separate Python portfolio suite was also locally tested at that time; see the current GitHub Actions workflow for automated coverage. These were local executions, not a claim of JavaScript CI coverage.

## Product testing

[Pull request #7](https://github.com/kartikeyj94-maker/builder-track-2027/pull/7) adds employee-count validation and five regression tests to the separate Python ICP scorer. Twenty pytest tests passed in that project. A Proofline-related code review reported no findings; cloud infrastructure was not connected, so this was not evidence of production deployment safety.

## Limitations

No live campaign, CRM integration, or conversion outcomes are claimed. Verify sources and contact identities before outreach. Public repositories alone do not establish internal GitHub workflows. The prototype's conditional execution did not skip every unqualified row; one row had missing inputs. A future version should gate execution and prioritise AWS and dedicated infrastructure ownership. Scores are relevance hypotheses, not buying intent.

## December 2026 — Signal-Led Outbound Campaign Lab

Extended the original prototype with ICP qualification,
signal freshness, simulated waterfall enrichment,
duplicate and DNC suppression, evidence-grounded drafts,
and human approval routing.

Five synthetic prospects produced:

- 1 ready for outbound.
- 1 pending approval.
- 1 duplicate suppressed.
- 1 DNC suppressed.
- 1 stale-signal nurture.

Two synthetic drafts were generated. No live emails were sent
or paid enrichment calls executed in this lab.

[Full campaign case study](../learning/CLAY_SIGNAL_LED_CASE_STUDY.md)
