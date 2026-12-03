# HubSpot CRM adoption review — Week 4 Lab 4

**Date:** 2026-12-03 | **Scope:** fictional sales team, offline simulation | **Authoring:** AI-assisted; learner review pending.

## Evidence and baseline

The existing CRM health report screenshot (commit 7c000ed) shows five synthetic leads, three needing attention (60%), two overdue follow-ups and two stale open deals. Counts may overlap; do not sum them as unique affected records. These are historical mock CLI outputs, not live HubSpot analytics or observed employee behavior. The stale-deal script uses a strict >14-day inactivity rule.

## Adoption scorecard

Targets below are proposed coaching targets, not measured outcomes. N/A means no verified denominator or baseline.

| Risk / recurring mistake to investigate | Metric | Mock baseline | Target | Owner | Review |
|---|---|---|---|---|---|
| Missing accountable owner | SQLs with owner / all SQLs | N/A | 100% | Sales manager | Daily |
| Missing next activity | Qualified leads with dated next action / all qualified leads | N/A | 100% | Rep | Daily |
| Overdue incomplete follow-ups | Count of incomplete tasks past due | 2 synthetic follow-ups | 0 | Rep / manager | Daily |
| Stale open deals | Open deals with >14 days inactivity | 2 synthetic deals | 0 unresolved exceptions | AE | Weekly |
| Incomplete or unsupported qualification | Audited stage changes supported by required fields and evidence / audited changes | N/A | 100% | RevOps | Weekly |

Composite attention baseline: 3/5 = 60%; proposed target <=10% after 30 days. Track counts and denominators separately; an empty cohort is N/A, not 100%.

## Coaching actions

1. Ownership: demonstrate owner assignment, review unassigned SQL queue, escalate unresolved assignments to sales manager.
2. Next steps: practise creating dated follow-up tasks after qualification, using the next-business-day SOP.
3. Overdue activities: review morning task queue; complete only actual work, reschedule with reason or escalate. Never fabricate activity.
4. Stale deals: review last verified activity, agree next action or close/reclassify with evidence; never refresh dates merely to improve reporting.
5. Qualification hygiene: replay the NovaCloud, Apex Analytics and DataFlow AI cases; check lifecycle evidence, company/domain and duplicate risks before changes.

## Simulated 30-day coaching plan

- Day 1: RevOps shares mock scorecard, reviews definitions with manager and establishes real denominators in a permitted test portal.
- Days 2–7: manager coaches reps using the existing 15-minute exercise and reviews queues daily.
- Days 8–14: sample five records per rep where available; log issue type, owner, due date and corrective action. If fewer records exist, disclose sample size.
- Days 15–30: compare like-for-like weekly cohorts; investigate repeated exceptions; escalate configuration or permission problems to RevOps.
- Day 30: reassess targets, document actual findings separately and agree the next coaching cycle.

## Completion and limits

Offline lab deliverable prepared; no live team interview, rep training, CRM changes or actual adoption improvement performed. Five mistakes are plausible coaching hypotheses, not five independently observed recurring defects. Learner should explain each metric and demonstrate one coaching scenario before claiming independent proficiency.

Related: [Governance SOP](hubspot_crm_governance_sop.md), [Rep onboarding](hubspot_sales_rep_onboarding.md), [Mock report](crm-health-report.png).
