# CRM Summary API — Design Specification

**Date:** December 9, 2026

## Objective

Expose validated CRM intelligence through a future read-only FastAPI endpoint.

## Endpoint

- Method: GET
- Path: `/crm/summary`
- Data source: Synthetic CRM CSV
- Successful response: HTTP 200
- Response format: JSON

## Processing pipeline

1. Load CRM records using `load_leads()`.
2. Validate and deduplicate records using `validate_leads()`.
3. Calculate status distribution using `summarise_statuses()`.
4. Return structured summary data.

## Verified sample results

| Metric | Value |
|---|---:|
| Total records | 7 |
| Unique validated leads | 4 |
| Priority | 3 |
| Manual review | 1 |
| Disqualified | 0 |
| Invalid scores | 1 |
| Duplicates | 1 |
| Missing company names | 1 |

## Design requirements

- Reuse existing Python business logic.
- Avoid duplicate classification logic.
- Preserve configurable score thresholds.
- Handle empty datasets safely.
- Return appropriate errors for missing or malformed source files.
- Do not modify CRM records through this endpoint.

## Future testing

- Successful JSON response.
- Empty dataset.
- Missing or malformed source file.
- Custom classification thresholds.
- Response schema validation.

## Implementation status

Design completed. Underlying Python summary calculations verified locally. FastAPI endpoint implementation, Pydantic response models and API integration testing remain scheduled for later Builder Track sessions.