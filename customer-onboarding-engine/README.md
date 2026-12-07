# Customer Onboarding & CRM Health Engine

Independent, fictional-data Python and RevOps portfolio project. **Not affiliated with any organization named in earlier project drafts.**

## Two working prototypes

### Customer onboarding and portfolio health

[portfolio_engine.py](portfolio_engine.py) processes customer onboarding tasks, calculates progress and classifies portfolio health. [test_portfolio.py](test_portfolio.py) contains **7 automated test functions**.

Run locally from this folder:

```bash
python3 portfolio_engine.py
python3 -m pytest test_portfolio.py -q
```

### Deal-closed webhook authentication (simulated CRM protocol)

`POST /webhooks/deal-closed` (in [app/main.py](app/main.py)) only accepts events signed with a shared secret. Verification lives in [app/webhook_auth.py](app/webhook_auth.py). *AI-assisted implementation.*

This is a **custom protocol for a simulated CRM**. It is not HubSpot's (or any vendor's) real webhook format, and there is no live CRM integration.

| Header | Value |
|---|---|
| `X-Webhook-Timestamp` | Unix time in whole seconds, ASCII digits only |
| `X-Webhook-Signature` | `v1=` + lowercase hex `HMAC-SHA256(key=WEBHOOK_SECRET, message=timestamp + "." + raw_body)` |

- The signature covers the **exact raw request bytes**. The server parses the JSON only after the signature has been verified.
- The timestamp must be within **300 seconds** of server time, in either direction.
- Signatures are compared in constant time (`hmac.compare_digest`).
- Responses: `401` for a missing, malformed, expired or invalid signature; `503` if `WEBHOOK_SECRET` is unset or blank (fails closed); `422` if the signature is valid but the payload is invalid.
- An unauthenticated request never reads, creates, returns or reserves a customer record.

Set the secret before starting the API. See [.env.example](.env.example). The app does not load `.env` files itself, so export the variable:

```bash
export WEBHOOK_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

**Limitations:**
- One shared secret with no rotation or multiple active keys.
- Replays of a valid request are possible within the 5-minute window. Deal-ID idempotency makes a replay return the existing record instead of creating a duplicate, but there is no nonce store.
- No rate limiting, IP allowlisting or TLS: those belong to deployment infrastructure, which this prototype does not have.
- The other API endpoints are not authenticated.
- Request body size is not capped, and `Content-Type` is not enforced (the signed body must still be valid UTF-8 JSON).

### Missed go-live rule

Health scoring ([app/services/health.py](app/services/health.py)) flags a **missed go-live** (−25 points, a `critical` `escalate_go_live` action, and a count in `/portfolio/summary`) only when the target go-live date has passed **and** the `"Go-live and handover"` task (`GO_LIVE_TASK_TITLE` in [app/models.py](app/models.py)) is not completed. *AI-assisted implementation.*

- A completed go-live task means the customer is live, even if other onboarding tasks are still open.
- Open tasks are still penalised on their own: −10 per overdue task, −20 per blocked task, with a follow-up or unblock action for each.
- **Legacy fallback:** a plan with no go-live task keeps the original rule: missed if the target date has passed and *any* task is incomplete.

**Limitations:**
- Completion dates are not tracked, so a customer who went live *late* looks the same as one who went live on time once the task is completed.
- The milestone is matched by exact title. A plan whose go-live task has a different title falls back to the legacy rule. A test guards that the template and the constant stay in sync.

### CSV-powered CRM Health Dashboard v1.0

[crm_health_dashboard.py](crm_health_dashboard.py) reads [five fictional records](crm_leads.csv), measures ownership and follow-up coverage, checks mandatory fields, and prints corrective actions.

```bash
python3 crm_health_dashboard.py
```

**Verified mock-data output:** 5 records; **60%** owner coverage, **60%** follow-up coverage and **40%** complete required fields. An invalid follow-up value such as `unknown` raises `ValueError` rather than silently affecting KPIs.

**Limitations:** This is CLI output, not a web dashboard or live HubSpot integration. All records are currently counted as SQLs. It does not yet calculate overdue follow-ups or stale opportunities, or have dedicated dashboard unit tests.

## Additional learning artifacts

The folder contains synthetic input files, CRM governance documentation, regex/error-handling practice and onboarding exercises. Some documents were initially drafted for a fictional 'Quivly' exercise; those references describe a mock scenario and **do not imply a relationship with any real company**.

## Planned

Better modularity, lifecycle-stage validation, dated follow-up and stale-deal checks, unit tests and a portfolio-ready visual.
