# HubSpot AI Lab 3 — Human Review and Conditional Automation

**Date:** December 9, 2026

## Objective

Build and test a native HubSpot lead-routing automation with human review, conditional branching, defensive error handling and execution logging.

## Environment

- HubSpot Free.
- Trial allocation of 10,000 HubSpot Credits.
- Synthetic CRM company.
- On-demand draft execution.
- Mentor-guided implementation.

## Workflow architecture

Company trigger → ICP score evaluation → Conditional routing → Human review task or termination.

## Routing rules

| ICP score | Branch | Action |
|---|---|---|
| 80–100 | Priority | High-priority approval task |
| 50 to below 80 | Manual Review | Research task |
| 0 to below 50 | Disqualified | No action |
| Missing or outside range | Error | High-priority investigation task |

## Runtime test results

| Input | Observed result | Status |
|---|---|---|
| 100 | Approval task created | Passed |
| 75 | Research task created | Passed |
| 25 | No additional task created | Passed |
| Empty | Investigation task created | Passed |

All four expected task outcomes were verified. Three created tasks were independently inspected through the connected HubSpot integration.

## Safety controls

- Exact synthetic company enrolment criteria.
- Repeat enrolment disabled in trigger configuration.
- Merge-triggered execution disabled.
- Explicit numerical score boundaries.
- Fallback for missing or invalid values.
- Human review before commercial actions.
- No automated outreach actions configured.
- Workflow kept unpublished.

## Limitations

- Task creation is a manual approval handoff, not an enforced automated approval gate.
- Automatic enrolment was not tested.
- Out-of-range numerical scores were not tested at runtime.
- Company-task associations were not independently verified.
- Exact credit consumption remains unverified.
- CRM changes were made through the ChatGPT HubSpot integration, not a custom Python API integration.
- Full execution logs were inspected for the priority and disqualified scenarios; task outputs were verified for all applicable branches.

## Business relevance

Demonstrates CRM automation, explainable lead routing, human-in-the-loop operations, negative testing, defensive workflow design and operational monitoring.

## Next steps

Integrate the existing Python validation and deduplication engine with authorised CRM APIs during the scheduled integration phase of the Builder Track.