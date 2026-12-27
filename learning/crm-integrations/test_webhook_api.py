import pytest
from fastapi.testclient import TestClient

from webhook_api import app


TEST_TOKEN = "synthetic-test-token"

client = TestClient(
    app,
    headers={"X-GTM-Token": TEST_TOKEN},
)


@pytest.fixture(autouse=True)
def configure_test_token(monkeypatch):
    monkeypatch.setenv("GTM_WEBHOOK_TOKEN", TEST_TOKEN)
    monkeypatch.delenv("GTM_REVIEW_DB_PATH", raising=False)


@pytest.fixture
def contact():
    return {
        "First Name": "Ananya",
        "Last Name": "Sync Test",
        "Work Email": "ananya.sync-test@example.com",
        "Company Name": "Merivanta Systems - TEST",
        "Job Title": "Head of Growth",
        "Email Verified": True,
        "Human Approved": True,
    }


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["crm_writes_enabled"] is False


def test_valid_contact(contact):
    response = client.post("/webhooks/clay", json=contact)
    assert response.status_code == 200

    data = response.json()
    assert data["received"] is True
    assert data["preview"]["status"] == "approved_preview"
    assert data["preview"]["crm_write_allowed"] is False
    assert data["crm_writes_executed"] == 0


def test_unverified_email(contact):
    contact["Email Verified"] = False

    response = client.post("/webhooks/clay", json=contact)
    assert response.status_code == 200

    preview = response.json()["preview"]
    assert preview["status"] == "blocked_unverified_email"
    assert preview["payload"] is None


def test_missing_approval(contact):
    contact["Human Approved"] = False

    response = client.post("/webhooks/clay", json=contact)
    assert response.status_code == 200
    assert response.json()["preview"]["status"] == "pending_review"
    assert response.json()["crm_writes_executed"] == 0


@pytest.mark.parametrize("value", ["false", "true", 1, 0, None])
def test_invalid_boolean(contact, value):
    contact["Email Verified"] = value

    response = client.post("/webhooks/clay", json=contact)
    assert response.status_code == 422


def test_missing_field(contact):
    del contact["Work Email"]

    response = client.post("/webhooks/clay", json=contact)
    assert response.status_code == 422


def test_unexpected_field(contact):
    contact["unexpected"] = "invalid"

    response = client.post("/webhooks/clay", json=contact)
    assert response.status_code == 422


def test_invalid_email(contact):
    contact["Work Email"] = "invalid-email"

    response = client.post("/webhooks/clay", json=contact)
    assert response.status_code == 422


def test_missing_token(contact):
    unauthenticated = TestClient(app)

    response = unauthenticated.post(
        "/webhooks/clay",
        json=contact,
    )

    assert response.status_code == 401


def test_incorrect_token(contact):
    response = client.post(
        "/webhooks/clay",
        json=contact,
        headers={"X-GTM-Token": "incorrect-token"},
    )

    assert response.status_code == 401


def test_missing_server_secret(contact, monkeypatch):
    monkeypatch.delenv(
        "GTM_WEBHOOK_TOKEN",
        raising=False,
    )

    response = client.post(
        "/webhooks/clay",
        json=contact,
    )

    assert response.status_code == 503


def test_empty_server_secret(contact, monkeypatch):
    monkeypatch.setenv("GTM_WEBHOOK_TOKEN", "")

    response = client.post(
        "/webhooks/clay",
        json=contact,
    )

    assert response.status_code == 503

def test_qualification_requires_company_evidence(contact):
    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200

    qualification = response.json()["qualification"]

    assert qualification["icp_score"] is None
    assert qualification["priority"] == "Manual Review"
    assert qualification["known_points"] == 0
    assert set(qualification["missing_evidence"]) == {
        "company_size",
        "industry",
        "geography",
        "buying_signal",
    }


def test_qualification_does_not_infer_domain(contact):
    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200

    qualification = response.json()["qualification"]

    assert qualification["domain"] is None
    assert qualification["company_name"] == "Merivanta Systems - TEST"


def test_contact_approval_does_not_override_qualification(contact):
    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200

    data = response.json()

    assert data["preview"]["status"] == "approved_preview"
    assert data["qualification"]["priority"] == "Manual Review"
    assert data["qualification"]["requires_human_review"] is True
    assert data["qualification"]["crm_write_allowed"] is False
    assert data["crm_writes_executed"] == 0

def test_queue_disabled_by_default(contact):
    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200
    assert response.json()["queue"]["status"] == "disabled"


def test_contact_queued(contact, tmp_path, monkeypatch):
    db = tmp_path / "review.db"
    monkeypatch.setenv("GTM_REVIEW_DB_PATH", str(db))

    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200

    data = response.json()

    assert data["queue"]["status"] == "pending_company_evidence"
    assert data["queue"]["created"] is True
    assert data["crm_writes_executed"] == 0
    assert db.exists()


def test_webhook_duplicate(contact, tmp_path, monkeypatch):
    monkeypatch.setenv(
        "GTM_REVIEW_DB_PATH", str(tmp_path / "review.db")
    )

    first = client.post("/webhooks/clay", json=contact)
    second = client.post("/webhooks/clay", json=contact)

    assert first.status_code == second.status_code == 200

    first_queue = first.json()["queue"]
    second_queue = second.json()["queue"]

    assert first_queue["queue_id"] == second_queue["queue_id"]
    assert first_queue["created"] is True
    assert second_queue["created"] is False


def test_unverified_contact_not_persisted(
    contact, tmp_path, monkeypatch
):
    db = tmp_path / "review.db"
    monkeypatch.setenv("GTM_REVIEW_DB_PATH", str(db))

    contact["Email Verified"] = False

    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200
    assert response.json()["queue"]["status"] == "blocked"
    assert not db.exists()


def test_pending_approval_queued(contact, tmp_path, monkeypatch):
    monkeypatch.setenv(
        "GTM_REVIEW_DB_PATH", str(tmp_path / "review.db")
    )

    contact["Human Approved"] = False

    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200
    assert response.json()["queue"]["status"] == \
        "pending_contact_approval"


def test_non_test_contact_not_persisted(
    contact, tmp_path, monkeypatch
):
    db = tmp_path / "review.db"
    monkeypatch.setenv("GTM_REVIEW_DB_PATH", str(db))

    contact["Work Email"] = "other@example.com"

    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 200
    assert response.json()["queue"]["status"] == \
        "not_queued_non_test_contact"
    assert not db.exists()


def test_queue_database_failure(contact, tmp_path, monkeypatch):
    monkeypatch.setenv(
        "GTM_REVIEW_DB_PATH",
        str(tmp_path / "missing_directory" / "review.db"),
    )

    response = client.post("/webhooks/clay", json=contact)

    assert response.status_code == 503
    assert response.json()["detail"] == "Review queue unavailable"
