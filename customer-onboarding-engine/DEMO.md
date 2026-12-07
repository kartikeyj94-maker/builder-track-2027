# Five-minute product demo

An end-to-end walkthrough of the Customer Onboarding & Health Engine using **fictional** customers. It shows the full story: a CRM deal closes → onboarding starts automatically → risk is detected and explained → the CSM gets a prioritised to-do list → leadership sees the portfolio.

All commands and outputs below were rehearsed from a fresh clone of commit `5c68284` on 2026-12-07, re-run after the Proofline findings 3–4 fixes, and re-run with the isolated demo copy (finding 5). Dates, IDs and the "today" used for scoring will differ on your run; scores and actions will match.

**Remember while presenting:** the intelligence is **rule-based** (no LLM), and the CRM is **simulated** (you play the CRM by sending signed events).

| Fictional customer | Owner (CSM) | Contract | Role in the story |
|---|---|---|---|
| Bluepeak Logistics | Priya Raman | $48,000 | Fresh deal, healthy onboarding |
| Harbor & Pine Foods | Diego Alvarez | $36,000 | Deal closed 30 days ago, onboarding has slipped |
| Lumen Ridge Health | Sam Okafor | $60,000 | Entered manually, no plan yet |

**All 10 endpoints are exercised:**

| Endpoint | Scene |
|---|---|
| `GET /health` | 1 |
| `GET /portfolio/summary` | 1, 5 |
| `POST /webhooks/deal-closed` | 2 (401 forged, 201 created, 200 retry), 3 |
| `GET /customers` | 2 |
| `GET /customers/{id}/health` | 3, 4 |
| `GET /customers/{id}/actions` | 3, 4, 5 |
| `PATCH /customers/{id}/tasks/{task_id}` | 4 |
| `POST /customers` | 5 |
| `POST /customers/{id}/onboarding` | 5 |
| `GET /customers/{id}` | 5 (also used by the `task_id` helper in scene 4) |

---

## Before the demo (2 minutes, not timed)

**Prerequisites:** complete [README section 10](README.md#10-local-installation-and-setup) once (clone, create `.venv`, `pip install -r requirements.txt`). You also need `curl`, `openssl` and `python3` (preinstalled on macOS). Port 8000 must be free (stop any other copy of the server first).

**Terminal 1: run the server from a throwaway copy (empty portfolio)**

The demo never moves, reads or writes your own `data/customer_records.json`. Instead, it copies the app code (`app/` and `portfolio_engine.py`, no data) into a new, uniquely named folder created with `mktemp -d` in your system temp directory, and runs the server from there. The demo starts with an empty portfolio and every demo record stays in that folder.

Once per terminal:

```bash
cd customer-onboarding-engine
source .venv/bin/activate
export WEBHOOK_SECRET="demo-only-secret-change-me"
```

Start the demo:

```bash
if [ -n "${DEMO_DIR:-}" ] && [ -d "$DEMO_DIR" ]; then
  echo "A demo copy from this terminal still exists: $DEMO_DIR"
  echo "Run the cleanup block in 'After the demo' first. Nothing was changed."
else
  # mktemp -d creates a brand-new folder with a random name, so setup
  # never reuses or deletes an existing folder.
  DEMO_DIR="$(mktemp -d "${TMPDIR:-/tmp}/customer-onboarding-demo.XXXXXX")" \
    && touch "$DEMO_DIR/.demo-copy" \
    && cp -R app portfolio_engine.py "$DEMO_DIR/" \
    && echo "Demo copy for this session: $DEMO_DIR" \
    && (cd "$DEMO_DIR" && python -m uvicorn app.main:app)
fi
```

**Interrupted, restarting or repeating?** In terminal 1, stop the server (`Ctrl+C`), run the cleanup block from [After the demo](#after-the-demo), then the start block again. You get a fresh, empty portfolio in a new folder. Your own data is not involved at any point, so there is nothing to restore. If you closed terminal 1 instead, see the note under [After the demo](#after-the-demo).

**Used an earlier version of this guide?** It moved your data to `data/customer_records.backup.json`. The steps above never touch that file. Inspect it before restoring it yourself: if an earlier demo was interrupted and restarted, it may contain demo records rather than your original data.

**Terminal 2: load the demo helpers** (paste once)

```bash
export WEBHOOK_SECRET="demo-only-secret-change-me"   # must match terminal 1
API="http://127.0.0.1:8000"

pretty() { python3 -m json.tool; }

days_ago() {
  python3 -c "import datetime,sys; print(datetime.date.today() - datetime.timedelta(days=int(sys.argv[1])))" "$1"
}

# Sign a deal-closed event exactly as the simulated CRM would, then send it.
send_deal() {
  local body="$1" ts sig
  ts=$(date +%s)
  sig="v1=$(printf '%s.%s' "$ts" "$body" | openssl dgst -sha256 -hmac "$WEBHOOK_SECRET" | awk '{print $NF}')"
  curl -s -X POST "$API/webhooks/deal-closed" \
    -H "Content-Type: application/json" \
    -H "X-Webhook-Timestamp: $ts" \
    -H "X-Webhook-Signature: $sig" \
    -d "$body"
}

# Find a task id by title for a customer.
task_id() {
  curl -s "$API/customers/$1" | python3 -c "import sys,json; t=[x for x in json.load(sys.stdin)['onboarding']['tasks'] if x['title']==sys.argv[1]]; print(t[0]['id'])" "$2"
}
```

Optionally open **http://127.0.0.1:8000/docs** in a browser tab for the final scene.

---

## Scene 1 · 0:00–0:30 · The problem and an empty portfolio

> *"When a deal closes, Customer Success usually finds out late, sets up onboarding by hand, and only notices slipping work when the customer complains. This service automates that handover and makes risk visible, using transparent rules rather than AI."*

```bash
curl -s "$API/health"; echo
curl -s "$API/portfolio/summary" | python3 -c "import sys,json; d=json.load(sys.stdin); print({k: d[k] for k in ('total_customers','total_contract_value_usd','missed_go_live')})"
```

```text
{"status":"healthy"}
{'total_customers': 0, 'total_contract_value_usd': '0', 'missed_go_live': 0}
```

## Scene 2 · 0:30–1:30 · A deal closes, securely and only once

> *"First, someone tries to fake a closed deal. The webhook needs an HMAC signature from the CRM, so the request is rejected before any customer data is touched."*

```bash
curl -s -X POST "$API/webhooks/deal-closed" -H "Content-Type: application/json" \
  -d '{"deal_id":"DEAL-9001","company":"Bluepeak Logistics","owner":"Priya Raman","contract_value_usd":48000,"start_date":"'"$(days_ago 0)"'"}' \
  -w "  -> HTTP %{http_code}\n"
```

```text
{"detail":"Missing webhook signature headers"}  -> HTTP 401
```

> *"Now the real CRM sends the same event, signed. The customer and a 14-day, six-task onboarding plan are created automatically."*

```bash
BLUEPEAK=$(send_deal '{"deal_id":"DEAL-9001","company":"Bluepeak Logistics","owner":"Priya Raman","contract_value_usd":48000,"start_date":"'"$(days_ago 0)"'"}')
echo "$BLUEPEAK" | python3 -c "import sys,json; d=json.load(sys.stdin); c=d['customer']; print('created:', d['created'], '| company:', c['company'], '| go-live:', c['onboarding']['target_go_live']); [print('  ', t['due_date'], t['title']) for t in c['onboarding']['tasks']]"
```

```text
created: True | company: Bluepeak Logistics | go-live: 2026-12-21
   2026-12-09 Kickoff meeting
   2026-12-12 Connect CRM
   2026-12-14 Import customer data
   2026-12-17 Configure workflows
   2026-12-19 Train customer success team
   2026-12-21 Go-live and handover
```

> *"CRMs retry webhooks. The same deal ID returns the existing customer instead of creating a duplicate."*

```bash
send_deal '{"deal_id":"DEAL-9001","company":"Bluepeak Logistics","owner":"Priya Raman","contract_value_usd":48000,"start_date":"'"$(days_ago 0)"'"}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('created:', d['created'])"
curl -s "$API/customers" | python3 -c "import sys,json; print('customers in system:', len(json.load(sys.stdin)))"
```

```text
created: False
customers in system: 1
```

## Scene 3 · 1:30–2:45 · Risk is detected and explained

> *"Here's a deal that closed 30 days ago where nothing has been done. The health score doesn't just say 'at risk', it lists every reason, and the CSM gets a ranked to-do list."*

```bash
HARBOR_ID=$(send_deal '{"deal_id":"DEAL-9002","company":"Harbor & Pine Foods","owner":"Diego Alvarez","contract_value_usd":36000,"start_date":"'"$(days_ago 30)"'"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['customer']['id'])")
curl -s "$API/customers/$HARBOR_ID/health" | pretty
curl -s "$API/customers/$HARBOR_ID/actions" | python3 -c "import sys,json; [print(f\"  {a['priority']:8} {a['action_type']:16} {a['action']}\") for a in json.load(sys.stdin)['actions']]"
```

```text
{
    "customer_id": "94c97d46-…",
    "company": "Harbor & Pine Foods",
    "score": 15,
    "status": "at_risk",
    "overdue_tasks": 6,
    "blocked_tasks": 0,
    "missed_go_live": true,
    "reasons": [
        "Overdue task: Kickoff meeting",
        "Overdue task: Connect CRM",
        "Overdue task: Import customer data",
        "Overdue task: Configure workflows",
        "Overdue task: Train customer success team",
        "Overdue task: Go-live and handover",
        "Go-live deadline missed"
    ],
    "assessed_on": "2026-12-07"
}
  critical escalate_go_live Escalate and agree on a recovery plan
  medium   follow_up_task   Follow up on overdue task: Kickoff meeting
  medium   follow_up_task   Follow up on overdue task: Connect CRM
  medium   follow_up_task   Follow up on overdue task: Import customer data
  medium   follow_up_task   Follow up on overdue task: Configure workflows
  medium   follow_up_task   Follow up on overdue task: Train customer success team
  medium   follow_up_task   Follow up on overdue task: Go-live and handover
```

> *"The score is plain arithmetic: 100, minus 10 for each of six overdue tasks, minus 25 for the missed go-live, gives 15."*

## Scene 4 · 2:45–3:45 · The CSM acts and the picture updates

> *"Suppose the customer did actually go live. Escalating would be wrong, and that was a real bug caught in code review and fixed. The critical escalation disappears, but the unfinished work stays visible."*

```bash
curl -s -X PATCH "$API/customers/$HARBOR_ID/tasks/$(task_id "$HARBOR_ID" 'Go-live and handover')" \
  -H "Content-Type: application/json" -d '{"status":"completed"}' -o /dev/null -w "  PATCH go-live -> HTTP %{http_code}\n"
curl -s "$API/customers/$HARBOR_ID/health" | python3 -c "import sys,json; d=json.load(sys.stdin); print({k: d[k] for k in ('score','status','missed_go_live','overdue_tasks','blocked_tasks')})"
```

```text
  PATCH go-live -> HTTP 200
{'score': 50, 'status': 'needs_attention', 'missed_go_live': False, 'overdue_tasks': 5, 'blocked_tasks': 0}
```

> *"Now workflow configuration gets blocked by the customer's IT team. The blocker jumps to the top of the list."*

```bash
curl -s -X PATCH "$API/customers/$HARBOR_ID/tasks/$(task_id "$HARBOR_ID" 'Configure workflows')" \
  -H "Content-Type: application/json" -d '{"status":"blocked"}' -o /dev/null -w "  PATCH configure workflows -> HTTP %{http_code}\n"
curl -s "$API/customers/$HARBOR_ID/actions" | python3 -c "import sys,json; [print(f\"  {a['priority']:8} {a['action_type']:16} {a['action']}\") for a in json.load(sys.stdin)['actions']]"
```

```text
  PATCH configure workflows -> HTTP 200
  high     resolve_blocker  Investigate and unblock: Configure workflows
  medium   follow_up_task   Follow up on overdue task: Kickoff meeting
  medium   follow_up_task   Follow up on overdue task: Connect CRM
  medium   follow_up_task   Follow up on overdue task: Import customer data
  medium   follow_up_task   Follow up on overdue task: Train customer success team
```

## Scene 5 · 3:45–4:30 · A manual customer gets a plan, then the leadership view

> *"Sales also logs a customer by hand. With no plan yet, the system's first recommendation is to create one. One call generates it."*

```bash
LUMEN_ID=$(curl -s -X POST "$API/customers" -H "Content-Type: application/json" \
  -d '{"company":"Lumen Ridge Health","owner":"Sam Okafor","contract_value_usd":60000}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
curl -s "$API/customers/$LUMEN_ID/actions" | python3 -c "import sys,json; [print(f\"  {a['priority']:8} {a['action_type']:16} {a['action']}\") for a in json.load(sys.stdin)['actions']]"
curl -s -X POST "$API/customers/$LUMEN_ID/onboarding" -H "Content-Type: application/json" \
  -d '{"start_date":"'"$(days_ago 0)"'"}' -o /dev/null -w "  POST onboarding -> HTTP %{http_code}\n"
curl -s "$API/customers/$LUMEN_ID" | python3 -c "import sys,json; c=json.load(sys.stdin); p=c['onboarding']; print('  ', c['company'], '| tasks:', len(p['tasks']), '| progress:', p['progress'], '| go-live:', p['target_go_live'])"
```

```text
  high     create_onboarding Schedule kickoff and create onboarding plan
  POST onboarding -> HTTP 201
   Lumen Ridge Health | tasks: 6 | progress: 0 | go-live: 2026-12-21
```

> *"And here's what a CS leader sees across the whole book of business."*

```bash
curl -s "$API/portfolio/summary" | pretty
```

```text
{
    "total_customers": 3,
    "total_contract_value_usd": "144000.0",
    "at_risk_contract_value_usd": "36000.0",
    "assessed_customers": 3,
    "customers_with_onboarding": 3,
    "average_health_score": 76.67,
    "average_onboarding_progress": 5.67,
    "completed_onboardings": 0,
    "overdue_tasks": 5,
    "blocked_tasks": 1,
    "missed_go_live": 0,
    "health_distribution": {
        "on_track": 2,
        "needs_attention": 0,
        "at_risk": 1,
        "not_assessed": 0
    },
    "assessed_on": "2026-12-07"
}
```

> *"$36k of $144k is at risk: that's Harbor & Pine, now scoring 30 because of four overdue tasks plus a task that is both blocked and overdue. Bluepeak and Lumen Ridge have fresh plans and are on track, so the average is (100 + 30 + 100) / 3 = 76.67."*

## Scene 6 · 4:30–5:00 · Swagger and honest limits

Switch to **http://127.0.0.1:8000/docs**: show the 10 endpoints, the documented signature headers on the webhook, and its 201/200/401/422/503 responses.

> *"To be clear about what this is: a rule-based prototype with a simulated CRM, not an AI product or a live integration. It's backed by 211 automated tests that run in CI. Next steps would be completion timestamps, a real database and authentication for the CSM endpoints."*

---

## After the demo

Stop the server in terminal 1 (`Ctrl+C`), then, **in the same terminal**, delete this session's demo copy. The block deletes only the folder stored in `DEMO_DIR` by the start block, and only if it is a demo folder (its name and the `.demo-copy` marker both match). It is safe to run more than once. There is nothing to restore: your own data was never moved.

```bash
case "${DEMO_DIR:-}" in
  */customer-onboarding-demo.??????)
    if [ ! -e "$DEMO_DIR" ]; then
      echo "Demo copy already gone: $DEMO_DIR" && unset DEMO_DIR
    elif [ -d "$DEMO_DIR" ] && [ -f "$DEMO_DIR/.demo-copy" ]; then
      rm -rf "$DEMO_DIR" && echo "Removed demo copy: $DEMO_DIR" && unset DEMO_DIR
    else
      echo "$DEMO_DIR has no .demo-copy marker. Nothing was removed."
    fi
    ;;
  *)
    echo "DEMO_DIR does not point to a demo copy. Nothing was removed."
    ;;
esac
```

**Closed terminal 1 before cleaning up?** The copy stays in your temp folder (the OS clears it eventually). To remove it now, open a terminal, set `DEMO_DIR` to the path that was printed as "Demo copy for this session", and run the cleanup block. Running `ls -d "${TMPDIR:-/tmp}"/customer-onboarding-demo.*` lists any copies left behind.

## Likely questions

| Question | Short answer |
|---|---|
| *Is this AI?* | No. These are deterministic rules (README sections 6–7), so every score is explainable and reproducible. |
| *Does it connect to HubSpot?* | No. The CRM is simulated, using a custom HMAC-signed webhook protocol (README section 8). |
| *What stops someone faking a deal?* | An HMAC-SHA256 signature over the raw body plus a 5-minute timestamp window, checked before and after the body upload; an upload that stalls is cut off with 401 when the window closes. Unsigned calls get 401 before any data is touched. |
| *What if the CRM sends the event twice?* | Idempotent by `deal_id`: the second call returns the existing customer with `created: false`. |
| *Why did Harbor & Pine's score go from 15 to 50?* | The −25 missed-go-live penalty and one −10 overdue penalty were removed once the go-live task was completed. |
| *Who wrote the code?* | It was built with AI assistance (Claude Code) under my direction. See "Development approach" in the README. |
