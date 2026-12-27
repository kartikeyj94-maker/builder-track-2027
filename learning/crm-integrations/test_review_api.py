import pytest

from fastapi.testclient import TestClient

from review_api import app
from review_queue import enqueue_review


TEST_TOKEN = "synthetic-review-token"

client = TestClient(
    app,
    headers={"X-Review-Token": TEST_TOKEN},
)


@pytest.fixture
def review_record(tmp_path, monkeypatch):
    db = tmp_path / "review.db"

    monkeypatch.setenv("GTM_REVIEW_TOKEN", TEST_TOKEN)
    monkeypatch.setenv("GTM_REVIEWER_ID", "demo-reviewer")
    monkeypatch.setenv("GTM_REVIEW_DB_PATH", str(db))

    preview = {"status": "approved_preview"}

    qualification = {
        "missing_evidence": [],
        "icp_score": 85,
    }

    result = enqueue_review(db, preview, qualification)

    return db, result["queue_id"]


def test_approve_record(review_record):
    _, queue_id = review_record

    response = client.post(
        f"/reviews/{queue_id}/decision",
        json={
            "decision": "approve",
            "reason": "Evidence verified",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "approved_for_preview"
    assert response.json()["crm_writes_executed"] == 0
    assert response.json()["crm_write_allowed"] is False


def test_missing_authentication(review_record):
    _, queue_id = review_record

    response = TestClient(app).post(
        f"/reviews/{queue_id}/decision",
        json={"decision": "hold", "reason": "Check"},
    )

    assert response.status_code == 401


def test_incorrect_token(review_record):
    _, queue_id = review_record

    response = client.post(
        f"/reviews/{queue_id}/decision",
        headers={"X-Review-Token": "incorrect"},
        json={"decision": "hold", "reason": "Check"},
    )

    assert response.status_code == 401


def test_ingestion_token_cannot_review(review_record):
    _, queue_id = review_record

    response = TestClient(app).post(
        f"/reviews/{queue_id}/decision",
        headers={"X-GTM-Token": TEST_TOKEN},
        json={"decision": "hold", "reason": "Check"},
    )

    assert response.status_code == 401


def test_invalid_queue_id(review_record):
    response = client.post(
        "/reviews/invalid/decision",
        json={"decision": "hold", "reason": "Check"},
    )

    assert response.status_code == 422


def test_unknown_record(review_record):
    response = client.post(
        f"/reviews/{'0' * 64}/decision",
        json={"decision": "hold", "reason": "Check"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize("payload", [
    {"decision": "delete", "reason": "Check"},
    {"decision": "hold", "reason": ""},
    {"decision": "hold", "reason": "   "},
    {"decision": "hold", "reason": "Check", "reviewer": "admin"},
])
def test_invalid_payload(review_record, payload):
    _, queue_id = review_record

    response = client.post(
        f"/reviews/{queue_id}/decision",
        json=payload,
    )

    assert response.status_code == 422


def test_missing_evidence_blocks_approval(review_record):
    db, _ = review_record

    result = enqueue_review(
        db,
        {"status": "approved_preview"},
        {"missing_evidence": ["industry"], "icp_score": None},
    )

    response = client.post(
        f"/reviews/{result['queue_id']}/decision",
        json={"decision": "approve", "reason": "Review"},
    )

    assert response.status_code == 409


def test_repeated_terminal_decision(review_record):
    _, queue_id = review_record

    url = f"/reviews/{queue_id}/decision"
    payload = {"decision": "reject", "reason": "Not suitable"}

    assert client.post(url, json=payload).status_code == 200
    assert client.post(url, json=payload).status_code == 409


def test_missing_reviewer_configuration(
    review_record, monkeypatch
):
    _, queue_id = review_record
    monkeypatch.delenv("GTM_REVIEW_TOKEN")

    response = client.post(
        f"/reviews/{queue_id}/decision",
        json={"decision": "hold", "reason": "Check"},
    )

    assert response.status_code == 503


def test_unavailable_database(review_record, monkeypatch):
    db, queue_id = review_record

    monkeypatch.setenv(
        "GTM_REVIEW_DB_PATH",
        str(db.parent / "missing.db"),
    )

    response = client.post(
        f"/reviews/{queue_id}/decision",
        json={"decision": "hold", "reason": "Check"},
    )

    assert response.status_code == 503