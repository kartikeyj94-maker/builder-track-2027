# CRM Lead Deduplication Engine

**Date:** December 9, 2026

## Objective

Build a reusable, configurable CRM deduplication function while preserving input validation and accurate business reporting.

## Features

- Case-insensitive company matching.
- Whitespace normalisation.
- Three configurable retention strategies.
- Score validation between 0 and 100.
- Deterministic tie-breaking.
- Recalculation of priority and duplicate counts.
- Invalid records excluded before deduplication.

## Retention strategies

| Strategy | Behaviour |
|---|---|
| first | Retain the first valid record |
| highest | Retain the highest-scoring valid record |
| last | Retain the last valid record |

The default strategy is first. Equal scores under the highest strategy retain the first record.

## Verification

- Six existing regression tests passed.
- Six additional automated tests passed.
- All three retention strategies manually executed.
- Expected and observed results matched.

Total: 12 passing automated tests.

## Business relevance

Supports CRM data cleaning, lead qualification, reliable pipeline reporting and configurable data governance.

## Limitations

- Uses normalised company names rather than unique CRM identifiers.
- Highest score does not necessarily indicate the most reliable record.
- Last record means input order, not verified chronological recency.
- Domain matching and source reliability are not implemented.
- No live CRM integration.
- Completed with mentor-guided AI assistance.

## Next steps

Introduce domain normalisation and integrate validated records with authorised CRM APIs within the existing Builder Track roadmap.