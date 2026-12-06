
import pytest
from fastapi.testclient import TestClient
from app.main import app, customers
from app.storage import save_customers
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import app.main as main
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_customers(tmp_path, monkeypatch):
    test_file = tmp_path / "customer_records.json"

    monkeypatch.setattr(
        main,
        "save_customers",
        lambda records: save_customers(records, test_file)
    )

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
