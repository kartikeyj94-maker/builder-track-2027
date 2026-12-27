# GTM Intelligence Engine — REST API verification

Local dry-run testing of a FastAPI GTM webhook with synthetic contacts and a disposable test credential. This isolates the API contract from the temporary tunnel, Clay, n8n, and real CRM accounts.

## Reproduce locally

From the repository root, with Python 3.13 available:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r learning/api-fundamentals/requirements.txt

env -u GTM_REVIEW_DB_PATH \
GTM_WEBHOOK_TOKEN=local-demo-token \
python -m uvicorn webhook_api:app \
  --app-dir learning/crm-integrations \
  --host 127.0.0.1 \
  --port 8002
```

The demo token is explicitly disposable. Do not reuse production tokens or expose this demo server publicly. The queue database is unset and all CRM writes remain disabled.

In Postman, import [gtm-engine.postman_collection.json](gtm-engine.postman_collection.json), set the collection's local variables `base_url` to `http://127.0.0.1:8002` and `gtm_webhook_token` to `local-demo-token`. Run all seven requests locally for one iteration. The repository's collection contains an empty credential variable; it does not contain live credentials. Do not export or commit an environment containing real secrets.

Interactive API docs are also available at `http://127.0.0.1:8002/docs` while the server runs.

## API contract

| Method | Path | Authentication | Purpose |
|---|---|---|---|
| GET | /health | None | Health and CRM-write safety status |
| POST | /webhooks/clay | X-GTM-Token | Validate a synthetic contact, evaluate approval and produce qualification/CRM preview |

POST uses JSON with exactly the following fields; additional fields are forbidden and checkboxes must be JSON Booleans:

```json
{
  "First Name": "Ananya",
  "Last Name": "Sync Test",
  "Work Email": "ananya.sync-test@example.com",
  "Company Name": "Merivanta Systems - TEST",
  "Job Title": "Head of Growth",
  "Email Verified": true,
  "Human Approved": true
}
```

The successful response includes `source`, `received`, `preview`, `qualification`, `queue` and `crm_writes_executed`. Example response properties include `preview.status: approved_preview`, `queue.status: disabled`, and `crm_writes_executed: 0`. Approval does not imply complete company evidence or authorise any CRM write.

## Result codes and verified scenarios

| Request | Expected HTTP status | Assertions passed |
|---|---:|---:|
| Health check | 200 | 2 |
| Approved preview | 200 | 4 |
| Unverified email blocked | 200 | 4 |
| Pending human approval | 200 | 4 |
| Missing authentication | 401 | 1 |
| Incorrect authentication | 401 | 1 |
| Invalid Boolean type | 422 | 1 |
| **Total** | | **17** |

For unverified or unapproved contacts, HTTP 200 means the request was handled, not that the contact was authorised: the preview status is `blocked_unverified_email` or `pending_review`. Missing or invalid credentials produce 401; malformed or invalid payload fields produce 422. A missing server secret or review queue database failure produces 503; those cases are covered by Python tests, not this Postman run.

## Execution evidence

December 27, 2026: Postman Runner, one iteration, seven requests, 17 of 17 assertions passed, zero failures and errors. The observed local run took 1.401 seconds with a displayed average response time of 58 ms. These timings are observations of a single local run, not latency guarantees or a load test.

![Postman collection runner showing all seven cases and 17 passing assertions](evidence/collection-run.webp)

The run verifies API authentication, strict input types, commercial review gates and the dry-run safety contract. It does not independently verify live Clay or HubSpot data, production deployment, company evidence or unattended writes. The code and execution were mentor-guided and AI-assisted.
