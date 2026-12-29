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

Implemented on December 30, 2026.

- Read-only FastAPI GET /crm/summary endpoint.
- Pydantic response model with non-negative metric validation.
- Configurable priority and review thresholds.
- Reuses existing validation, deduplication and classification logic.
- HTTP 422 for invalid thresholds.
- HTTP 503 for unavailable or invalid CSV sources.
- Swagger UI and OpenAPI schema verified.
- 12 new automated API tests passed.
- 571 learning regression tests passed.

## Run locally

python -m uvicorn crm_summary_api:app --app-dir learning --port 8001

API: http://127.0.0.1:8001/crm/summary

Swagger: http://127.0.0.1:8001/docs

## Limitations

Local read-only prototype using synthetic CRM data.
No production deployment, live CRM connectivity or authentication.