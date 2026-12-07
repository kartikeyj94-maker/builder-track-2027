
import hashlib
import hmac
import json
import time

import pytest
from fastapi.testclient import TestClient
from app.main import app, customers
from app.storage import save_customers
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import app.main as main
client = TestClient(app)

WEBHOOK_URL = "/webhooks/deal-closed"

# Fake value used only by the test suite. Not a real credential.
TEST_WEBHOOK_SECRET = "test-only-webhook-secret-not-a-real-credential"


def sign_webhook(
    body: bytes,
    timestamp: str,
    secret: str = TEST_WEBHOOK_SECRET
) -> str:
    # Computed independently of app code, straight from the documented
    # protocol: "v1=" + hex(HMAC-SHA256(secret, timestamp + "." + body))
    signed_payload = timestamp.encode("ascii") + b"." + body

    digest = hmac.new(
        secret.encode("utf-8"),
        signed_payload,
        hashlib.sha256
    ).hexdigest()

    return f"v1={digest}"


def signed_post(
    http_client,
    payload=None,
    *,
    body: bytes | None = None,
    timestamp: str | None = None,
    secret: str = TEST_WEBHOOK_SECRET
):
    if body is None:
        body = json.dumps(payload).encode("utf-8")

    if timestamp is None:
        timestamp = str(int(time.time()))

    return http_client.post(
        WEBHOOK_URL,
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Webhook-Timestamp": timestamp,
            "X-Webhook-Signature": sign_webhook(body, timestamp, secret)
        }
    )


@pytest.fixture(autouse=True)
def reset_customers(tmp_path, monkeypatch):
    test_file = tmp_path / "customer_records.json"

    monkeypatch.setattr(
        main,
        "save_customers",
        lambda records: save_customers(records, test_file)
    )

    monkeypatch.setenv("WEBHOOK_SECRET", TEST_WEBHOOK_SECRET)

    customers.clear()
    yield
    customers.clear()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_empty_customer_list():
    response = client.get("/customers")
    assert response.status_code == 200
    assert response.json() == []


def test_create_customer():
    response = client.post("/customers", json={
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "contract_value_usd": 24000
    })

    assert response.status_code == 201
    assert "id" in response.json()
    assert response.json()["company"] == "Acme Technologies"


def test_retrieve_customer():
    created = client.post("/customers", json={
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "contract_value_usd": 24000
    })

    customer_id = created.json()["id"]
    response = client.get(f"/customers/{customer_id}")

    assert response.status_code == 200
    assert response.json() == created.json()


def test_list_customers():
    created = client.post("/customers", json={
        "company": "Orbit AI",
        "owner": "Alex Morgan",
        "contract_value_usd": 15000
    })

    response = client.get("/customers")

    assert response.status_code == 200
    assert response.json() == [created.json()]


def test_customer_not_found():
    response = client.get("/customers/invalid-id")
    assert response.status_code == 404



@pytest.mark.parametrize("field, value", [
    ("company", ""),
    ("owner", ""),
    ("company", "   "),
    ("owner", "   "),
    ("company", "\t\n"),
    ("owner", "\t\n"),
    ("contract_value_usd", -500),
    ("contract_value_usd", "Infinity"),
    ("contract_value_usd", "-Infinity"),
    ("contract_value_usd", "NaN"),
])
def test_invalid_customer(field, value):
    payload = {
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "contract_value_usd": 24000
    }

    payload[field] = value

    response = client.post("/customers", json=payload)

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", field]
        for error in response.json()["detail"]
    )
    assert customers == {}
    assert client.get("/customers").json() == []


@pytest.mark.parametrize("number", [
    "1e999",
    "-1e999",
    "Infinity",
    "-Infinity",
    "NaN",
])
def test_nonfinite_numeric_request(number):
    response = client.post(
        "/customers",
        content=(
            '{"company":"Acme","owner":"Alex",'
            '"contract_value_usd":' + number + '}'
        ),
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert customers == {}

    portfolio = client.get("/customers")

    assert portfolio.status_code == 200
    assert portfolio.json() == []



@pytest.mark.parametrize("body", [
    '{"contract_value_usd": 1e999}',
    '{"contract_value_usd": -1e999}',
    '{"contract_value_usd": NaN}',
    '{"company": "Acme", "contract_value_usd": 1e999}',
    '{"owner": "Alex", "contract_value_usd": 1e999}',
    '{"company": {"nested": [1e999]}, "owner": "Alex", "contract_value_usd": 24000}',
])
def test_nested_nonfinite_validation(body):
    response = client.post(
        "/customers",
        content=body,
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert customers == {}

    portfolio = client.get("/customers")

    assert portfolio.status_code == 200
    assert portfolio.json() == []

def test_customer_names_are_trimmed():
    response = client.post("/customers", json={
        "company": "  Acme Technologies  ",
        "owner": "  Alex Morgan  ",
        "contract_value_usd": 24000
    })

    assert response.status_code == 201

    data = response.json()

    assert data["company"] == "Acme Technologies"
    assert data["owner"] == "Alex Morgan"
    assert data["onboarding"] is None


def create_test_customer():
    response = client.post("/customers", json={
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "contract_value_usd": 24000
    })

    assert response.status_code == 201
    return response.json()["id"]


def create_test_onboarding(customer_id):
    return client.post(
        f"/customers/{customer_id}/onboarding",
        json={"start_date": "2026-12-05"}
    )


def test_create_onboarding_plan():
    customer_id = create_test_customer()

    response = create_test_onboarding(customer_id)

    assert response.status_code == 201

    plan = response.json()["onboarding"]

    assert len(plan["tasks"]) == 6
    assert plan["progress"] == 0
    assert plan["target_go_live"] == "2026-12-19"

    assert all(
        task["status"] == "pending"
        for task in plan["tasks"]
    )


def test_duplicate_onboarding_plan():
    customer_id = create_test_customer()

    first = create_test_onboarding(customer_id)
    second = create_test_onboarding(customer_id)

    assert first.status_code == 201
    assert second.status_code == 409

    retrieved = client.get(f"/customers/{customer_id}")

    assert retrieved.json() == first.json()


def test_onboarding_customer_not_found():
    response = create_test_onboarding("invalid-id")

    assert response.status_code == 404


def test_update_task_progress():
    customer_id = create_test_customer()

    created = create_test_onboarding(customer_id)
    tasks = created.json()["onboarding"]["tasks"]

    task_id = tasks[0]["id"]

    response = client.patch(
        f"/customers/{customer_id}/tasks/{task_id}",
        json={"status": "completed"}
    )

    assert response.status_code == 200

    plan = response.json()["onboarding"]

    assert plan["progress"] == 17
    assert plan["tasks"][0]["status"] == "completed"

    assert plan["tasks"][1:] == tasks[1:]

    retrieved = client.get(f"/customers/{customer_id}")

    assert retrieved.json() == response.json()


def test_update_nonexistent_task():
    customer_id = create_test_customer()
    create_test_onboarding(customer_id)

    response = client.patch(
        f"/customers/{customer_id}/tasks/invalid-task",
        json={"status": "completed"}
    )

    assert response.status_code == 404


def test_invalid_task_status():
    customer_id = create_test_customer()

    created = create_test_onboarding(customer_id)

    task_id = created.json()["onboarding"]["tasks"][0]["id"]

    response = client.patch(
        f"/customers/{customer_id}/tasks/{task_id}",
        json={"status": "finished"}
    )

    assert response.status_code == 422

    retrieved = client.get(f"/customers/{customer_id}")

    assert retrieved.json() == created.json()


def test_complete_onboarding():
    customer_id = create_test_customer()

    created = create_test_onboarding(customer_id)

    tasks = created.json()["onboarding"]["tasks"]

    for task in tasks:
        response = client.patch(
            f"/customers/{customer_id}/tasks/{task['id']}",
            json={"status": "completed"}
        )

        assert response.status_code == 200

    assert response.json()["onboarding"]["progress"] == 100

@pytest.mark.parametrize("start_date", [
    "9999-12-18",
    "9999-12-25",
    "9999-12-31",
])
def test_onboarding_date_overflow(start_date):
    customer_id = create_test_customer()

    response = client.post(
        f"/customers/{customer_id}/onboarding",
        json={"start_date": start_date}
    )

    assert response.status_code == 422

    retrieved = client.get(f"/customers/{customer_id}")

    assert retrieved.status_code == 200
    assert retrieved.json()["onboarding"] is None


def test_maximum_valid_onboarding_start_date():
    customer_id = create_test_customer()

    response = client.post(
        f"/customers/{customer_id}/onboarding",
        json={"start_date": "9999-12-17"}
    )

    assert response.status_code == 201

    plan = response.json()["onboarding"]

    assert plan["target_go_live"] == "9999-12-31"
    assert len(plan["tasks"]) == 6

def test_concurrent_customer_creation(tmp_path):
    barrier = Barrier(5)

    def create_customer_request(index):
        with TestClient(app) as worker_client:
            barrier.wait(timeout=10)

            return worker_client.post("/customers", json={
                "company": f"Company {index}",
                "owner": "Alex Morgan",
                "contract_value_usd": 24000
            })

    with ThreadPoolExecutor(max_workers=5) as executor:
        responses = list(executor.map(
            create_customer_request,
            range(20)
        ))

    assert all(
        response.status_code == 201
        for response in responses
    )

    customer_ids = {
        response.json()["id"]
        for response in responses
    }

    assert len(customer_ids) == 20

    portfolio = client.get("/customers")

    assert portfolio.status_code == 200
    assert len(portfolio.json()) == 20

    from app.storage import load_customers

    persisted = load_customers(
        tmp_path / "customer_records.json"
    )

    assert set(persisted) == customer_ids


def test_concurrent_duplicate_onboarding():
    customer_id = create_test_customer()
    barrier = Barrier(2)

    def create_plan(_):
        with TestClient(app) as worker_client:
            barrier.wait(timeout=10)

            return worker_client.post(
                f"/customers/{customer_id}/onboarding",
                json={"start_date": "2026-12-05"}
            )

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(
            create_plan,
            range(2)
        ))

    statuses = sorted(
        response.status_code
        for response in responses
    )

    assert statuses == [201, 409]

    customer = client.get(f"/customers/{customer_id}")

    successful = next(
        response for response in responses
        if response.status_code == 201
    )

    assert customer.json() == successful.json()


def test_concurrent_task_updates(tmp_path):
    customer_id = create_test_customer()

    created = create_test_onboarding(customer_id)

    tasks = created.json()["onboarding"]["tasks"]

    barrier = Barrier(len(tasks))

    def complete_task(task):
        with TestClient(app) as worker_client:
            barrier.wait(timeout=10)

            return worker_client.patch(
                f"/customers/{customer_id}/tasks/{task['id']}",
                json={"status": "completed"}
            )

    with ThreadPoolExecutor(max_workers=6) as executor:
        responses = list(executor.map(
            complete_task,
            tasks
        ))

    assert all(
        response.status_code == 200
        for response in responses
    )

    customer = client.get(f"/customers/{customer_id}")

    plan = customer.json()["onboarding"]

    assert plan["progress"] == 100

    assert all(
        task["status"] == "completed"
        for task in plan["tasks"]
    )

    from app.storage import load_customers

    persisted = load_customers(
        tmp_path / "customer_records.json"
    )

    assert persisted[customer_id]["onboarding"] == plan


def test_customer_health_without_onboarding():
    customer_id = create_test_customer()

    response = client.get(
        f"/customers/{customer_id}/health"
    )

    assert response.status_code == 200

    health = response.json()

    assert health["customer_id"] == customer_id
    assert health["score"] is None
    assert health["status"] == "not_assessed"


def test_customer_health_not_found():
    response = client.get(
        "/customers/nonexistent-customer/health"
    )

    assert response.status_code == 404


def test_customer_health_on_track():
    from datetime import date

    customer_id = create_test_customer()

    response = client.post(
        f"/customers/{customer_id}/onboarding",
        json={"start_date": date.today().isoformat()}
    )

    assert response.status_code == 201

    response = client.get(
        f"/customers/{customer_id}/health"
    )

    assert response.status_code == 200

    health = response.json()

    assert health["score"] == 100
    assert health["status"] == "on_track"
    assert health["overdue_tasks"] == 0
    assert health["blocked_tasks"] == 0


def test_customer_health_after_blocked_task():
    from datetime import date

    customer_id = create_test_customer()

    response = client.post(
        f"/customers/{customer_id}/onboarding",
        json={"start_date": date.today().isoformat()}
    )

    assert response.status_code == 201

    task_id = response.json()["onboarding"]["tasks"][0]["id"]

    response = client.patch(
        f"/customers/{customer_id}/tasks/{task_id}",
        json={"status": "blocked"}
    )

    assert response.status_code == 200

    response = client.get(
        f"/customers/{customer_id}/health"
    )

    assert response.status_code == 200

    health = response.json()

    assert health["score"] == 80
    assert health["blocked_tasks"] == 1
    assert health["status"] == "on_track"
    assert "Blocked task: Kickoff meeting" in health["reasons"]


def test_customer_actions_without_onboarding():
    customer_id = create_test_customer()

    response = client.get(
        f"/customers/{customer_id}/actions"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["customer_id"] == customer_id
    assert result["total_actions"] == 1
    assert result["actions"][0]["priority"] == "high"
    assert result["actions"][0]["action_type"] == "create_onboarding"


def test_customer_actions_not_found():
    response = client.get(
        "/customers/nonexistent-customer/actions"
    )

    assert response.status_code == 404


def test_customer_actions_healthy_onboarding():
    from datetime import date

    customer_id = create_test_customer()

    created = client.post(
        f"/customers/{customer_id}/onboarding",
        json={"start_date": date.today().isoformat()}
    )

    assert created.status_code == 201

    response = client.get(
        f"/customers/{customer_id}/actions"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_actions"] == 1
    assert result["actions"][0]["action_type"] == "monitor_progress"


def test_customer_actions_blocked_task():
    from datetime import date

    customer_id = create_test_customer()

    created = client.post(
        f"/customers/{customer_id}/onboarding",
        json={"start_date": date.today().isoformat()}
    )

    assert created.status_code == 201

    task_id = created.json()["onboarding"]["tasks"][0]["id"]

    updated = client.patch(
        f"/customers/{customer_id}/tasks/{task_id}",
        json={"status": "blocked"}
    )

    assert updated.status_code == 200

    response = client.get(
        f"/customers/{customer_id}/actions"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_actions"] == 1

    action = result["actions"][0]

    assert action["action_type"] == "resolve_blocker"
    assert action["priority"] == "high"
    assert action["task_id"] == task_id
    assert action["owner"] == created.json()["owner"]


def make_deal_event(**overrides):
    event = {
        "deal_id": "DEAL-2026-001",
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "contract_value_usd": 24000,
        "start_date": "2026-12-08"
    }

    event.update(overrides)

    return event


def test_webhook_creates_customer_and_onboarding():
    response = signed_post(
        client,
        make_deal_event()
    )

    assert response.status_code == 201

    result = response.json()

    assert result["created"] is True
    assert result["event"] == "deal_closed"
    assert result["deal_id"] == "DEAL-2026-001"

    customer = result["customer"]

    assert customer["company"] == "Acme Technologies"
    assert customer["contract_value_usd"] == 24000
    assert customer["deal_id"] == "DEAL-2026-001"

    plan = customer["onboarding"]

    assert len(plan["tasks"]) == 6
    assert plan["progress"] == 0
    assert plan["target_go_live"] == "2026-12-22"


def test_webhook_duplicate_event():
    event = make_deal_event()

    first = signed_post(
        client,
        event
    )

    second = signed_post(
        client,
        event
    )

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["created"] is False

    assert (
        first.json()["customer"]
        == second.json()["customer"]
    )

    assert len(client.get("/customers").json()) == 1


def test_webhook_different_deals():
    first = signed_post(
        client,
        make_deal_event()
    )

    second = signed_post(
        client,
        make_deal_event(
            deal_id="DEAL-2026-002"
        )
    )

    assert first.status_code == 201
    assert second.status_code == 201

    assert (
        first.json()["customer"]["id"]
        != second.json()["customer"]["id"]
    )

    assert len(client.get("/customers").json()) == 2


def test_webhook_rejects_blank_deal_id():
    response = signed_post(
        client,
        make_deal_event(deal_id="   ")
    )

    assert response.status_code == 422
    assert client.get("/customers").json() == []


def test_webhook_rejects_negative_contract():
    response = signed_post(
        client,
        make_deal_event(
            contract_value_usd=-100
        )
    )

    assert response.status_code == 422
    assert client.get("/customers").json() == []


def test_webhook_rejects_date_overflow():
    response = signed_post(
        client,
        make_deal_event(
            start_date="9999-12-31"
        )
    )

    assert response.status_code == 422
    assert client.get("/customers").json() == []


def test_webhook_persists_customer_and_plan(tmp_path):
    from app.storage import load_customers

    response = signed_post(
        client,
        make_deal_event()
    )

    assert response.status_code == 201

    customer = response.json()["customer"]

    persisted = load_customers(
        tmp_path / "customer_records.json"
    )

    assert persisted[customer["id"]] == customer


def test_webhook_replay_preserves_progress():
    event = make_deal_event()

    created = signed_post(
        client,
        event
    )

    assert created.status_code == 201

    customer = created.json()["customer"]
    customer_id = customer["id"]
    task_id = customer["onboarding"]["tasks"][0]["id"]

    updated = client.patch(
        f"/customers/{customer_id}/tasks/{task_id}",
        json={"status": "completed"}
    )

    assert updated.status_code == 200

    repeated = signed_post(
        client,
        event
    )

    assert repeated.status_code == 200
    assert repeated.json()["created"] is False

    plan = repeated.json()["customer"]["onboarding"]

    assert plan["progress"] == 17
    assert plan["tasks"][0]["status"] == "completed"


def test_webhook_concurrent_duplicate_events():
    barrier = Barrier(5)

    def send_event(_):
        with TestClient(app) as worker_client:
            barrier.wait(timeout=10)

            return signed_post(
                worker_client,
                make_deal_event()
            )

    with ThreadPoolExecutor(max_workers=5) as executor:
        responses = list(
            executor.map(send_event, range(5))
        )

    statuses = sorted(
        response.status_code
        for response in responses
    )

    assert statuses == [200, 200, 200, 200, 201]

    customer_ids = {
        response.json()["customer"]["id"]
        for response in responses
    }

    assert len(customer_ids) == 1
    assert len(client.get("/customers").json()) == 1


def test_webhook_failed_storage_does_not_publish(monkeypatch):
    def fail_save(records):
        raise OSError("Simulated storage failure")

    monkeypatch.setattr(
        main,
        "save_customers",
        fail_save
    )

    with TestClient(
        app,
        raise_server_exceptions=False
    ) as worker_client:

        response = signed_post(
            worker_client,
            make_deal_event()
        )

        assert response.status_code == 500

        assert worker_client.get(
            "/customers"
        ).json() == []


# ---------------------------------------------------------------------------
# Webhook authentication regression tests (Proofline finding 1).
# Unsigned or badly signed events must never create, reveal or reserve
# customer records.
# ---------------------------------------------------------------------------

def assert_no_customer_written(tmp_path):
    assert customers == {}
    assert not (tmp_path / "customer_records.json").exists()


def valid_webhook_headers(body: bytes) -> dict:
    timestamp = str(int(time.time()))

    return {
        "Content-Type": "application/json",
        "X-Webhook-Timestamp": timestamp,
        "X-Webhook-Signature": sign_webhook(body, timestamp)
    }


def test_webhook_rejects_unsigned_event(tmp_path):
    response = client.post(WEBHOOK_URL, json=make_deal_event())

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


@pytest.mark.parametrize(
    "missing_header",
    ["X-Webhook-Timestamp", "X-Webhook-Signature"]
)
def test_webhook_rejects_missing_auth_header(tmp_path, missing_header):
    body = json.dumps(make_deal_event()).encode("utf-8")
    headers = valid_webhook_headers(body)
    del headers[missing_header]

    response = client.post(WEBHOOK_URL, content=body, headers=headers)

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


def test_webhook_rejects_signature_from_wrong_secret(tmp_path):
    response = signed_post(
        client,
        make_deal_event(),
        secret="some-other-secret"
    )

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


@pytest.mark.parametrize(
    "mangle",
    [
        lambda sig: "",
        lambda sig: "v1=",
        lambda sig: sig.removeprefix("v1="),
        lambda sig: "v2=" + sig.removeprefix("v1="),
        lambda sig: "sha256=" + sig.removeprefix("v1="),
        lambda sig: sig[:-1],
        lambda sig: sig + "0",
        lambda sig: "v1=" + "z" * 64,
        lambda sig: sig.upper(),
        lambda sig: sig + "\t",
        # Raw Latin-1 bytes: must be rejected, never reach the ASCII encode.
        lambda sig: ("v1=" + "\u00e9" * 64).encode("latin-1"),
    ],
    ids=[
        "empty", "prefix-only", "no-prefix", "wrong-version",
        "wrong-scheme", "too-short", "too-long", "non-hex",
        "uppercase", "trailing-tab", "non-ascii-bytes"
    ]
)
def test_webhook_rejects_malformed_signature(tmp_path, mangle):
    body = json.dumps(make_deal_event()).encode("utf-8")
    headers = valid_webhook_headers(body)
    headers["X-Webhook-Signature"] = mangle(headers["X-Webhook-Signature"])

    response = client.post(WEBHOOK_URL, content=body, headers=headers)

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


def test_webhook_rejects_tampered_body(tmp_path):
    original = json.dumps(make_deal_event()).encode("utf-8")
    headers = valid_webhook_headers(original)

    tampered = json.dumps(
        make_deal_event(contract_value_usd=5_000_000)
    ).encode("utf-8")

    response = client.post(WEBHOOK_URL, content=tampered, headers=headers)

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


def test_webhook_rejects_signature_moved_to_new_timestamp(tmp_path):
    # An attacker who captured an old request cannot refresh its timestamp
    # without invalidating the signature.
    body = json.dumps(make_deal_event()).encode("utf-8")
    headers = valid_webhook_headers(body)
    headers["X-Webhook-Timestamp"] = str(
        int(headers["X-Webhook-Timestamp"]) - 1
    )

    response = client.post(WEBHOOK_URL, content=body, headers=headers)

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


@pytest.mark.parametrize(
    "offset_seconds",
    [-310, 310, -3600, 86400],
    ids=["just-expired", "just-too-future", "hour-old", "day-ahead"]
)
def test_webhook_rejects_timestamp_outside_tolerance(
    tmp_path,
    offset_seconds
):
    timestamp = str(int(time.time()) + offset_seconds)

    response = signed_post(
        client,
        make_deal_event(),
        timestamp=timestamp
    )

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


@pytest.mark.parametrize(
    "offset_seconds",
    [-290, 0, 290],
    ids=["old-but-allowed", "now", "slightly-future-clock-skew"]
)
def test_webhook_accepts_timestamp_within_tolerance(offset_seconds):
    timestamp = str(int(time.time()) + offset_seconds)

    response = signed_post(
        client,
        make_deal_event(),
        timestamp=timestamp
    )

    assert response.status_code == 201


@pytest.mark.parametrize(
    "timestamp",
    [
        "", "not-a-number", "-1", "1.5", "1e9", "0x10",
        "+1700000000", "1_700_000_000", "9" * 40,
        # Raw Latin-1 bytes: Python's str.isdigit() and \d accept "¹²³".
        "¹²³".encode("latin-1")
    ],
    ids=[
        "empty", "text", "negative", "decimal", "exponent", "hex",
        "plus-sign", "underscores", "huge", "superscript-digits"
    ]
)
def test_webhook_rejects_malformed_timestamp(tmp_path, timestamp):
    body = json.dumps(make_deal_event()).encode("utf-8")

    response = client.post(
        WEBHOOK_URL,
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Webhook-Timestamp": timestamp,
            "X-Webhook-Signature": sign_webhook(body, "0")
        }
    )

    assert response.status_code == 401
    assert_no_customer_written(tmp_path)


@pytest.mark.parametrize(
    "configured_secret",
    [None, "", "   "],
    ids=["unset", "empty", "whitespace"]
)
def test_webhook_fails_closed_without_secret(
    tmp_path,
    monkeypatch,
    configured_secret
):
    if configured_secret is None:
        monkeypatch.delenv("WEBHOOK_SECRET", raising=False)
    else:
        monkeypatch.setenv("WEBHOOK_SECRET", configured_secret)

    # Even a request "signed" with the same blank secret must be refused.
    response = signed_post(
        client,
        make_deal_event(),
        secret=configured_secret or ""
    )

    assert response.status_code == 503
    assert_no_customer_written(tmp_path)


def test_webhook_unsigned_invalid_payload_gets_401_not_422(tmp_path):
    # Authentication runs before validation, so unauthenticated callers
    # learn nothing about the payload schema.
    invalid = client.post(
        WEBHOOK_URL,
        json=make_deal_event(deal_id="   ")
    )

    malformed = client.post(
        WEBHOOK_URL,
        content=b"{not valid json",
        headers={"Content-Type": "application/json"}
    )

    assert invalid.status_code == 401
    assert malformed.status_code == 401
    assert "deal_id" not in invalid.text
    assert_no_customer_written(tmp_path)


def test_webhook_unsigned_duplicate_does_not_reveal_customer():
    created = signed_post(client, make_deal_event())

    assert created.status_code == 201

    customer = created.json()["customer"]

    probe = client.post(WEBHOOK_URL, json=make_deal_event())

    assert probe.status_code == 401
    assert customer["id"] not in probe.text
    assert customer["company"] not in probe.text
    assert customer["owner"] not in probe.text
    assert "customer" not in probe.json()


def test_webhook_unsigned_event_cannot_reserve_deal_id(tmp_path):
    squat = client.post(
        WEBHOOK_URL,
        json=make_deal_event(company="Attacker Shell Co")
    )

    assert squat.status_code == 401
    assert_no_customer_written(tmp_path)

    genuine = signed_post(client, make_deal_event())

    assert genuine.status_code == 201
    assert genuine.json()["created"] is True
    assert genuine.json()["customer"]["company"] == "Acme Technologies"


@pytest.mark.parametrize(
    "body",
    [
        b"{not valid json", b"[]", b"null", b"",
        b"\xff\xfe\xfd",
        b"[" * 100_000 + b"]" * 100_000
    ],
    ids=[
        "malformed-json", "array", "null", "empty-body",
        "invalid-utf8", "deeply-nested"
    ]
)
def test_webhook_signed_but_invalid_body_is_422(tmp_path, body):
    # Authentication must not weaken validation: a correctly signed but
    # invalid payload is still rejected cleanly.
    response = signed_post(client, body=body)

    assert response.status_code == 422
    assert_no_customer_written(tmp_path)


# ---------------------------------------------------------------------------
# Timestamp freshness across a slow body upload (Proofline finding 3).
#
# TestClient reads the whole request body before the app sees it, so these
# tests drive the ASGI app directly: the body arrives in chunks, and a fake
# clock advances between chunks to simulate a slow upload. No real sleeps.
# ---------------------------------------------------------------------------

FAKE_NOW = 1_800_000_000


class FakeClock:
    def __init__(self, now: float):
        self.now = now

    def time(self) -> float:
        return self.now


@pytest.fixture
def fake_clock(monkeypatch):
    import app.webhook_auth as webhook_auth

    clock = FakeClock(FAKE_NOW)
    # Replace only the clock that webhook_auth sees, not the global time module.
    monkeypatch.setattr(webhook_auth, "time", clock)
    return clock


def post_webhook_in_chunks(
    chunks,
    headers,
    before_chunk=None,
    stall_after=None,
    guard_seconds=None
):
    """Send a POST to the webhook as a chunked upload via raw ASGI.

    before_chunk(index) runs just before each chunk is handed to the app,
    which is where a test simulates upload delay. stall_after=n makes the
    sender go silent forever after n chunks (a stalled upload).
    guard_seconds bounds the whole request in real time, so a server that
    never answers fails the test instead of hanging the test run. Returns
    (status, json_body, chunks_delivered).
    """
    import asyncio

    delivered = 0
    sent = []

    async def receive():
        nonlocal delivered
        if stall_after is not None and delivered >= stall_after:
            await asyncio.Event().wait()  # never set: the upload stalls
        if delivered < len(chunks):
            if before_chunk is not None:
                before_chunk(delivered)
            index = delivered
            delivered += 1
            return {
                "type": "http.request",
                "body": chunks[index],
                "more_body": index < len(chunks) - 1
            }
        return {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": WEBHOOK_URL,
        "raw_path": WEBHOOK_URL.encode("ascii"),
        "query_string": b"",
        "root_path": "",
        "headers": [
            (name.lower().encode("latin-1"), value.encode("latin-1"))
            for name, value in headers.items()
        ],
        "client": ("testclient", 50000),
        "server": ("testserver", 80)
    }

    if guard_seconds is None:
        asyncio.run(app(scope, receive, send))
    else:
        async def guarded():
            await asyncio.wait_for(app(scope, receive, send), guard_seconds)

        try:
            asyncio.run(guarded())
        except TimeoutError:
            pytest.fail(
                f"no response within {guard_seconds}s: the request is still "
                "waiting for a stalled body"
            )

    status = next(
        message["status"] for message in sent
        if message["type"] == "http.response.start"
    )
    body = b"".join(
        message.get("body", b"") for message in sent
        if message["type"] == "http.response.body"
    )

    return status, json.loads(body), delivered


def signed_chunked_upload(timestamp: int):
    body = json.dumps(make_deal_event()).encode("utf-8")
    middle = len(body) // 2

    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Timestamp": str(timestamp),
        "X-Webhook-Signature": sign_webhook(body, str(timestamp))
    }

    return [body[:middle], body[middle:]], headers


def test_webhook_rejects_signature_that_expires_during_upload(
    tmp_path,
    fake_clock
):
    # Fresh when the headers arrive, stale by the time the body finishes.
    chunks, headers = signed_chunked_upload(FAKE_NOW)

    def slow_upload(index):
        if index == 1:
            fake_clock.now += 301

    status, payload, delivered = post_webhook_in_chunks(
        chunks, headers, before_chunk=slow_upload
    )

    assert delivered == 2
    assert status == 401
    assert "customer" not in payload
    assert_no_customer_written(tmp_path)


def test_webhook_accepts_slow_upload_within_tolerance(fake_clock):
    chunks, headers = signed_chunked_upload(FAKE_NOW)

    def slow_upload(index):
        if index == 1:
            fake_clock.now += 299

    status, payload, _ = post_webhook_in_chunks(
        chunks, headers, before_chunk=slow_upload
    )

    assert status == 201
    assert payload["created"] is True


@pytest.mark.parametrize(
    "age_on_arrival, upload_seconds, expected_status",
    [
        (300, 0, 201),
        (301, 0, 401),
        (-300, 0, 201),
        (-301, 0, 401),
        (0, 300, 201),
        (0, 300.5, 401),
        (0, 301, 401),
        (290, 10, 201),
        (290, 11, 401),
        (-300, 600, 201),
        (-300, 601, 401),
    ],
    ids=[
        "arrive-at-max-age", "arrive-just-expired",
        "arrive-at-max-future", "arrive-just-too-future",
        "upload-to-exact-limit", "upload-half-second-over",
        "upload-one-second-over",
        "old-arrival-quick-upload", "old-arrival-tips-over",
        "future-to-exact-past-limit", "future-to-past-limit-plus-one"
    ]
)
def test_webhook_timestamp_boundaries_with_upload_delay(
    tmp_path,
    fake_clock,
    age_on_arrival,
    upload_seconds,
    expected_status
):
    chunks, headers = signed_chunked_upload(FAKE_NOW - age_on_arrival)

    def upload_delay(index):
        if index == 1:
            fake_clock.now += upload_seconds

    status, _, _ = post_webhook_in_chunks(
        chunks, headers, before_chunk=upload_delay
    )

    assert status == expected_status

    if expected_status == 401:
        assert_no_customer_written(tmp_path)


def test_webhook_expired_timestamp_rejected_before_body_is_read(
    tmp_path,
    fake_clock
):
    # The early check must stay: an already-stale request is refused
    # without waiting for (or reading) its body.
    chunks, headers = signed_chunked_upload(FAKE_NOW - 301)

    status, _, delivered = post_webhook_in_chunks(chunks, headers)

    assert status == 401
    assert delivered == 0
    assert_no_customer_written(tmp_path)


# ---------------------------------------------------------------------------
# Stalled uploads must be rejected when the freshness window closes, not
# left pending (Proofline warning on webhook_auth.py, reintroduced thread).
#
# The body read is bounded by the time left in the window. Tests use the
# fake clock to choose that time; 0 s means "already at the deadline", so
# the stall is rejected immediately with no real waiting. guard_seconds
# makes a test fail, rather than hang, if the read is not bounded.
# ---------------------------------------------------------------------------

STALL_GUARD_SECONDS = 2


@pytest.mark.parametrize(
    "age_seconds, remaining",
    [
        (0, 300),
        (150, 150),
        (299.5, 0.5),
        (300, 0),
        (-120, 420),
        (-300, 600),
    ],
    ids=[
        "just-signed", "half-way", "half-second-left", "at-deadline",
        "future-dated", "max-future-dated"
    ]
)
def test_remaining_freshness_window(fake_clock, age_seconds, remaining):
    import app.webhook_auth as webhook_auth

    fake_clock.now = FAKE_NOW + age_seconds

    # A future-dated timestamp (negative age) stays fresh until its age
    # passes +300 s, so it can have up to 600 s left.
    assert webhook_auth.remaining_freshness_seconds(str(FAKE_NOW)) == remaining


def test_webhook_rejects_upload_that_stalls_past_the_deadline(
    tmp_path,
    fake_clock
):
    chunks, headers = signed_chunked_upload(FAKE_NOW - 300)

    status, payload, delivered = post_webhook_in_chunks(
        chunks,
        headers,
        stall_after=1,
        guard_seconds=STALL_GUARD_SECONDS
    )

    assert status == 401
    assert payload == {
        "detail": "Webhook timestamp expired before the body was received"
    }
    assert delivered == 1
    assert_no_customer_written(tmp_path)


def test_webhook_stall_timer_fires_for_a_positive_deadline(
    tmp_path,
    fake_clock
):
    # 0.05 s left: proves the real timer path, not only the 0 s case.
    chunks, headers = signed_chunked_upload(FAKE_NOW)
    fake_clock.now = FAKE_NOW + 299.95

    status, _, delivered = post_webhook_in_chunks(
        chunks,
        headers,
        stall_after=1,
        guard_seconds=STALL_GUARD_SECONDS
    )

    assert status == 401
    assert delivered == 1
    assert_no_customer_written(tmp_path)


@pytest.mark.parametrize(
    "age_seconds, expected_deadline",
    [(0, 300), (299.5, 0.5), (300, 0), (-120, 420), (-300, 600)],
    ids=[
        "just-signed", "half-second-left", "at-deadline",
        "future-dated", "max-future-dated"
    ]
)
def test_webhook_body_read_is_bounded_by_remaining_window(
    monkeypatch,
    fake_clock,
    age_seconds,
    expected_deadline
):
    import app.webhook_auth as webhook_auth

    deadlines = []
    real_read = webhook_auth.read_body_within

    async def spy(request, timeout_seconds):
        deadlines.append(timeout_seconds)
        return await real_read(request, timeout_seconds)

    monkeypatch.setattr(webhook_auth, "read_body_within", spy)

    # Timestamps are whole seconds, so move the clock to set the age.
    chunks, headers = signed_chunked_upload(FAKE_NOW)
    fake_clock.now = FAKE_NOW + age_seconds
    status, _, _ = post_webhook_in_chunks(chunks, headers)

    # Every case here is inside the window and uploads instantly, so it is
    # accepted, including exactly at the deadline (age 300 s).
    assert status == 201
    assert deadlines == [expected_deadline]


def test_webhook_stall_rejection_leaves_existing_customer_untouched(
    tmp_path,
    monkeypatch,
    fake_clock
):
    import copy

    event = make_deal_event()
    existing = {
        "id": "existing-customer",
        "deal_id": event["deal_id"],
        "company": "Existing Co",
        "owner": "Existing Owner",
        "contract_value_usd": 1000,
        "onboarding": None
    }
    customers[existing["id"]] = existing
    before = copy.deepcopy(dict(customers))

    saves = []
    monkeypatch.setattr(main, "save_customers", saves.append)

    chunks, headers = signed_chunked_upload(FAKE_NOW - 300)
    status, payload, _ = post_webhook_in_chunks(
        chunks,
        headers,
        stall_after=1,
        guard_seconds=STALL_GUARD_SECONDS
    )

    # Same deal_id as the stored customer: a non-stalled request would get
    # 200 with that customer. A stalled one learns nothing and changes nothing.
    assert status == 401
    assert set(payload) == {"detail"}
    assert dict(customers) == before
    assert saves == []
    assert not (tmp_path / "customer_records.json").exists()


def test_read_body_within_cancels_its_read_when_cancelled_from_outside():
    # If the caller is cancelled (for example the client disconnects or the
    # server shuts down), the child body-read task must be cancelled and
    # awaited too, not left running as an orphan.
    import asyncio
    import app.webhook_auth as webhook_auth

    events = []

    class StalledRequest:
        async def body(self):
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                events.append("read cancelled")
                raise

    async def scenario():
        caller = asyncio.create_task(
            webhook_auth.read_body_within(StalledRequest(), 600)
        )

        for _ in range(3):
            await asyncio.sleep(0)  # let the caller start its read

        caller.cancel()

        with pytest.raises(asyncio.CancelledError):
            await caller

        leftover = [
            task for task in asyncio.all_tasks()
            if task is not asyncio.current_task()
        ]

        return list(events), leftover

    events_at_cancel, leftover = asyncio.run(scenario())

    assert events_at_cancel == ["read cancelled"]
    assert leftover == []


def test_webhook_accepts_complete_upload_after_a_stall_test(fake_clock):
    # The stall rejection must not leave shared state that breaks the
    # next, normal delivery.
    chunks, headers = signed_chunked_upload(FAKE_NOW - 300)
    stalled, _, _ = post_webhook_in_chunks(
        chunks,
        headers,
        stall_after=1,
        guard_seconds=STALL_GUARD_SECONDS
    )
    chunks, headers = signed_chunked_upload(FAKE_NOW)
    status, payload, _ = post_webhook_in_chunks(chunks, headers)

    assert stalled == 401
    assert status == 201
    assert payload["created"] is True


# ---------------------------------------------------------------------------
# OpenAPI replay response (Proofline finding 4).
# ---------------------------------------------------------------------------

def test_webhook_openapi_documents_replay_response():
    operation = client.get("/openapi.json").json()[
        "paths"]["/webhooks/deal-closed"]["post"]

    responses = operation["responses"]
    response_ref = "#/components/schemas/DealClosedResponse"

    assert "200" in responses
    assert "created=false" in responses["200"]["description"]
    assert (
        responses["200"]["content"]["application/json"]["schema"]["$ref"]
        == response_ref
    )
    assert "created=true" in responses["201"]["description"]
    assert (
        responses["201"]["content"]["application/json"]["schema"]["$ref"]
        == response_ref
    )


def test_webhook_replay_response_matches_documented_contract():
    # Runtime behaviour the OpenAPI 200 entry must describe.
    event = make_deal_event()

    first = signed_post(client, event)
    replay = signed_post(client, event)

    assert first.status_code == 201
    assert first.json()["created"] is True
    assert replay.status_code == 200
    assert replay.json()["created"] is False
    assert set(replay.json()) == {"event", "deal_id", "created", "customer"}


def test_webhook_openapi_documents_signed_request():
    from app.models import DealClosedEvent

    operation = client.get("/openapi.json").json()[
        "paths"]["/webhooks/deal-closed"]["post"]

    body = operation["requestBody"]

    assert body["required"] is True
    assert (
        body["content"]["application/json"]["schema"]
        == DealClosedEvent.model_json_schema()
    )

    headers = {
        parameter["name"]: parameter
        for parameter in operation["parameters"]
        if parameter["in"] == "header"
    }

    assert headers["X-Webhook-Timestamp"]["required"] is True
    assert headers["X-Webhook-Signature"]["required"] is True
    assert (
        headers["X-Webhook-Signature"]["schema"]["pattern"]
        == "^v1=[0-9a-f]{64}$"
    )

    assert {"201", "401", "422", "503"} <= set(operation["responses"])
    assert (
        operation["responses"]["422"]["content"]["application/json"]
        ["schema"]["$ref"]
        == "#/components/schemas/HTTPValidationError"
    )


def test_completing_go_live_clears_escalation_across_api():
    # Proofline finding 2, end to end: the API uses today's date, so start
    # the plan 30 days ago to put every task and the target in the past.
    from datetime import date, timedelta

    customer_id = create_test_customer()

    created = client.post(
        f"/customers/{customer_id}/onboarding",
        json={
            "start_date": (date.today() - timedelta(days=30)).isoformat()
        }
    )

    assert created.status_code == 201

    tasks = created.json()["onboarding"]["tasks"]

    before = client.get(f"/customers/{customer_id}/actions").json()

    assert before["actions"][0]["action_type"] == "escalate_go_live"

    go_live_task = next(
        task for task in tasks
        if task["title"] == "Go-live and handover"
    )

    completed = client.patch(
        f"/customers/{customer_id}/tasks/{go_live_task['id']}",
        json={"status": "completed"}
    )

    assert completed.status_code == 200

    health = client.get(f"/customers/{customer_id}/health").json()

    assert health["missed_go_live"] is False
    assert health["overdue_tasks"] == 5
    assert health["score"] == 50
    assert "Go-live deadline missed" not in health["reasons"]

    actions = client.get(f"/customers/{customer_id}/actions").json()
    action_types = [action["action_type"] for action in actions["actions"]]

    assert "escalate_go_live" not in action_types
    assert action_types == ["follow_up_task"] * 5

    summary = client.get("/portfolio/summary").json()

    assert summary["missed_go_live"] == 0
    assert summary["overdue_tasks"] == 5


def test_portfolio_summary_empty():
    response = client.get("/portfolio/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["total_customers"] == 0
    assert result["average_health_score"] is None
    assert result["average_onboarding_progress"] is None


def test_portfolio_summary_customer_without_plan():
    create_test_customer()

    response = client.get("/portfolio/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["total_customers"] == 1
    assert result["assessed_customers"] == 0
    assert result["health_distribution"]["not_assessed"] == 1


def test_portfolio_summary_after_deal_closed():
    from datetime import date
    from decimal import Decimal

    created = signed_post(
        client,
        make_deal_event(
            start_date=date.today().isoformat()
        )
    )

    assert created.status_code == 201

    response = client.get("/portfolio/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["total_customers"] == 1
    assert result["assessed_customers"] == 1

    assert Decimal(
        result["total_contract_value_usd"]
    ) == Decimal("24000")

    assert result["average_health_score"] == 100
    assert result["average_onboarding_progress"] == 0
    assert result["health_distribution"]["on_track"] == 1


def test_portfolio_summary_reflects_task_updates():
    from datetime import date

    created = signed_post(
        client,
        make_deal_event(
            start_date=date.today().isoformat()
        )
    )

    assert created.status_code == 201

    customer = created.json()["customer"]
    customer_id = customer["id"]
    task_id = customer["onboarding"]["tasks"][0]["id"]

    updated = client.patch(
        f"/customers/{customer_id}/tasks/{task_id}",
        json={"status": "completed"}
    )

    assert updated.status_code == 200

    response = client.get("/portfolio/summary")

    assert response.status_code == 200

    result = response.json()

    assert result["average_onboarding_progress"] == 17
    assert result["average_health_score"] == 100
