
import pytest
from fastapi.testclient import TestClient
from app.main import app, customers

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_customers():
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


def test_invalid_customer():
    response = client.post("/customers", json={
        "company": "",
        "owner": "Alex Morgan",
        "contract_value_usd": -500
    })

    assert response.status_code == 422
    assert customers == {}
