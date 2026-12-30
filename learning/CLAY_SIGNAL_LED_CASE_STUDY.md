# Signal-Led Outbound Campaign Lab | Clay GTM Case Study

**Builder Track 2027 · GTM Intelligence & CRM Integration Engine**

Evidence checkpoint: December 30, 2026 (IST). Development and learning exercise, not a live customer campaign.

## Executive summary

A sales team should not pay to enrich accounts it cannot contact, mistake a high ICP score for fresh buying intent, or send an AI-generated message without sufficient evidence and approval.

This case study presents a small, signal-led campaign workflow built in Clay. It uses configurable eligibility, a simulated enrichment waterfall, duplicate and do-not-contact suppression, evidence-grounded draft text and human-review routing. Five fictional prospects demonstrate how the same workflow makes different commercial decisions.

The objective is **safe, relevant campaign preparation**, not maximum outbound volume or automatic email sending.

## 1. Business problem and design goals

| Commercial risk | Design response |
|---|---|
| Unqualified or stale accounts enter outreach | Require ICP fit, a nonblank buying signal and a recent signal |
| Enrichment credits are wasted | Suppress ineligible records; prefer a verified primary result; use fallback only when needed |
| Duplicate or DNC contacts are contacted | Suppression overrides campaign eligibility and approval |
| Personalisation invents company facts | Use the exact supplied company name and buying signal; do not infer purchase intent |
| Drafts are mistaken for approved outreach | Distinguish campaign-ready from approval-pending; label every draft synthetic |
| Missing values become confident decisions | Route incomplete inputs to manual review; no invented email or score |

## 2. Architecture

```mermaid
flowchart TD
    A[Account record and buying signal] --> B{Duplicate or DNC}
    B -->|Yes| C[Suppress: no selected email or draft]
    B -->|No| D{Valid fit and recent signal}
    D -->|Stale| E[Nurture: no draft]
    D -->|Missing or invalid| F[Manual review]
    D -->|Eligible| G{Primary email verified}
    G -->|Yes| H[Select primary]
    G -->|No| I{Fallback email verified}
    I -->|Yes| J[Select fallback]
    I -->|No| F
    H --> K{Human approval}
    J --> K
    K -->|Pending| L[Hold and prepare review draft]
    K -->|Approved| M[Ready for outbound label]
    L --> N[Synthetic draft only]
    M --> N
```

This map describes the decision logic of the lab. Provider results were populated synthetic inputs, not live paid waterfall calls. Duplicate/DNC flags and approval were manual Boolean inputs; this is not an audited permission or automatic deduplication system. The ready label never triggered a send.

## 3. Table structure

| Input field | Purpose |
|---|---|
| Company Name | Account identity for the demonstration |
| ICP Score | Deterministic fit score, valid range 0–100 |
| Buying Signal | Supplied evidence, e.g. hiring or funding |
| Signal Age Days | Age of the evidence |
| Primary Email / Primary Verified | Preferred provider's simulated email and verification |
| Fallback Email / Fallback Verified | Alternative simulated result and verification |
| Duplicate | Suppress a record already identified as duplicate |
| Do Not Contact | Suppress records without permission |
| Human Approved | Demonstration review status |

| Derived field | Decision |
|---|---|
| Signal Eligible | Valid score of at least 80, nonblank signal and signal age between 0 and 30 days inclusive |
| Selected Email | Verified primary when eligible and unsuppressed; verified fallback only if primary is unusable; otherwise blank |
| Enrichment Source | Primary Provider, Fallback Provider or Not Selected |
| Campaign Routing | Ready, approval pending, duplicate suppression, DNC suppression, nurture or manual review |
| Email Draft | Synthetic draft only for ready or approval-pending records with supplied evidence |

Policy boundaries: a missing or invalid score/age cannot qualify; a 90-day-old signal is stale even for a high-fit account. Duplicate and DNC checks prevent draft generation regardless of approval. A verified result in this case study means a simulated verification flag, not real mailbox deliverability.

## 4. Five-prospect acceptance test

All names, addresses and signals below are fictional. The inputs and routing outcomes were observed in the completed December 30 lab.

| Record | ICP | Buying signal | Age (days) | Provider / review conditions | Observed route |
|---|---:|---|---:|---|---|
| Alpha SaaS | 92 | Hiring 3 SDRs | 5 | Primary verified; approved | Ready for Outbound |
| Beta Cloud | 85 | Raised Series A | 12 | Primary missing; fallback verified; approval pending | Hold – Approval Pending |
| Alpha SaaS (duplicate) | 92 | Hiring 3 SDRs | 5 | Primary verified; duplicate; approved | Suppress – Duplicate |
| Delta Tech | 95 | Expanding sales team | 3 | Primary verified; DNC; approved | Suppress – DNC |
| Omega AI | 88 | Raised Series A | 90 | Primary verified; approved; stale signal | Nurture – Stale Signal |

Only the first two rows selected an email and produced draft text. The duplicate, DNC and stale rows produced no selected email and no draft. Additional blank rows were classified for data review and are excluded from the five-account results.

### Observed sample metrics

| Metric | Result |
|---|---:|
| Populated synthetic records | 5 |
| Signal-eligible by fit and freshness before suppression | 4 |
| Ready for outbound label | 1 (20%) |
| Held for human approval | 1 |
| Suppressed duplicates | 1 |
| Suppressed DNC | 1 |
| Stale-signal nurture | 1 |
| Primary selected / fallback selected | 1 / 1 |
| Synthetic drafts generated | 2 (40%) |
| Live emails sent | 0 |
| Live paid enrichment calls in this five-record lab | 0 |

These are observed routing outcomes on a deliberately chosen test set, not production conversion, cost-saving or deliverability metrics.

## 5. Evidence-grounded draft

Example from the Beta Cloud approval-pending row:

> [SYNTHETIC DRAFT - DO NOT SEND] Beta Cloud — Raised Series A. Is improving CRM data quality and outbound workflows a current priority?

The draft uses the exact supplied company and signal, asks a question rather than asserting that the account intends to buy, and remains held for review. No contact claims, customer outcomes or company achievements were fabricated.

This lab's draft is deterministic/formula-generated. A previous separate AI-personalisation lab exercised conditional generation and manual rejection; it does not establish factual accuracy or real outbound effectiveness.

## 6. Broader Clay sprint evidence

The signal-led lab builds on several previous exercises:

| Earlier activity | Observed evidence |
|---|---|
| Account research on 20 public-company records | Structural signal QA on 20; later classification 1 high, 1 medium, 8 manual review, 10 disqualified |
| Conditional decision-maker discovery | Two contacts manually checked; two ready for human review |
| Workspace balance observation | 9.4 data credits and 16 actions consumed across an earlier observed window; not provider-itemised |
| Conditional AI-personalisation experiment | 5 synthetic inputs, 3 drafts, 1 manual review, 1 skip |
| Simulated enrichment waterfall | Selected primary/fallback output, missing-data handling and source attribution |
| Outbound orchestration exercise | Eight fictional routing/readiness scenarios checked; one ready |

The previous projected 40% reduction in eligible AI calls was a scenario estimate (3 rather than 5 calls), not measured monetary savings. The five-prospect lab generated two candidate drafts from five records; it did not run paid providers.

## 7. Integration path — separately verified, not this campaign's execution

The existing GTM integration engine demonstrates how reviewed synthetic contacts could move into a separate review system.

```mermaid
flowchart LR
    A[Clay contact request] --> B[n8n webhook]
    B --> C[Temporary HTTPS tunnel]
    C --> D[Authenticated FastAPI intake]
    D --> E[Validate and preview]
    E --> F[SQLite review queue]
    F --> G[Human review]
```

On December 27, the separate development integration tested the live transport path, verification/approval inputs, missing-company-evidence review handling, snapshot duplicate prevention and restart persistence. The webhook demonstration made zero CRM writes and did not send outreach. The five-prospect campaign table was not demonstrated as automatically sending these rows through the live webhook.

- [GTM integration documentation](crm-integrations/README.md#event-driven-gtm-review-pipeline)
- [Existing narrated 2:38 webhook demonstration](https://youtu.be/d0H2qNCnqWk)
- [PR #34 — integration and review queue](https://github.com/kartikeyj94-maker/builder-track-2027/pull/34)
- [Signal scoring logic](../signal-gtm-engine/README.md)

## 8. Validation and commercial interpretation

The five acceptance cases verify the intended branches. Boundary checks should establish that a score of 80 and ages of 0/30 are eligible, an age of 31 or negative/blank is not, and suppression and approval withdrawal always recompute the downstream route. Some extra checks were learner-reported in the lab; this is not an independently repeated or exhaustive test suite.

Data hygiene, relevance and approval matter before optimising volume. In a real campaign, the next step is to measure enrichment cost per eligible lead, verification quality, reviewer acceptance, consent/suppression accuracy, replies and qualified meetings. These metrics require actual approved operations and a meaningful baseline. They cannot be inferred from five synthetic outcomes.

## 9. Production gaps and next steps

- Replace manual duplicate and DNC inputs with authoritative sources and exact identity matching.
- Enforce provider execution conditions and log itemised costs and provenance before paid enrichment.
- Validate source truth, freshness and conflicting provider evidence across real accounts.
- Replace a Boolean approval with an auditable approval event tied to exact message, identity and current eligibility.
- Recheck suppression and consent before any live send; enforce permissions, rate limits, delivery-stop rules and opt-outs.
- Evaluate genuine commercial impact through approved pilots and outcome measurement.

No live outreach, production deployment, independently verified commercial conversion improvement or automatic production CRM write is claimed.

## 10. Five-minute portfolio walkthrough plan

The following is a recommended recording sequence. The new Clay case study recording is pending until recorded and linked; the separate webhook video above already exists.

| Time | Screen and demonstration |
|---|---|
| 0:00–0:35 | Introduce the commercial problem and five fictional inputs; explain that this is a sandbox lab |
| 0:35–1:20 | Show ICP scores, signal age, primary and fallback fields |
| 1:20–2:10 | Compare Alpha SaaS primary selection with Beta Cloud fallback and approval hold |
| 2:10–3:00 | Show duplicate and DNC suppression; demonstrate Omega's stale-signal nurture |
| 3:00–3:40 | Open the two draft outputs, show the synthetic label and explain why no message is sent |
| 3:40–4:25 | Walk through the separate Clay/n8n/FastAPI/SQLite integration architecture; label what was independently demonstrated |
| 4:25–5:00 | Summarise five-record metrics, limitations, planned production safeguards and business value |

Suggested opening: "This is a signal-led outbound campaign lab I built to demonstrate how a commercial team can make better targeting decisions before spending enrichment credits or sending a message."

Suggested closing: "The workflow selected two of five synthetic emails but classified only one row as ready. No message was sent. The goal was controlled decision-making; the next step is a validated, consent-aware pilot, not an automated campaign launch."

[Back to portfolio](../README.md) · [Project 1 CRM Intelligence Assistant](CRM_INTELLIGENCE_README.md)
