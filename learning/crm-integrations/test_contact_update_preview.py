import pytest

from contact_update_preview import approve_mock_patch, build_contact_update_preview

RECORD_ID = "963942411506"
SAFE_PAYLOAD = {"properties": {"jobtitle": "Head of Growth"}}


@pytest.fixture
def existing():
    return {
        "firstname": "Ananya",
        "company": "Merivanta Systems",
        "jobtitle": None,
        "email": "ananya@example.com",
    }


@pytest.fixture
def safe_incoming():
    return {
        "firstname": "Ananya",
        "company": "",
        "jobtitle": "Head of Growth",
    }


def test_missing_job_title_included_in_patch(existing, safe_incoming):
    preview = build_contact_update_preview(existing, safe_incoming)

    assert preview["method"] == "PATCH"
    assert preview["payload"] == SAFE_PAYLOAD
    assert preview["crm_write_allowed"] is False
    assert preview["executed"] is False


def test_blank_incoming_company_preserves_existing(existing, safe_incoming):
    preview = build_contact_update_preview(existing, safe_incoming)

    assert "company" not in preview["payload"]["properties"]
    assert "company" not in preview["blocked_fields"]


def test_changed_email_is_blocked(existing):
    preview = build_contact_update_preview(
        existing, {"email": "different@example.com"}
    )

    assert preview["blocked_fields"] == ["email"]
    assert preview["payload"] is None


def test_existing_job_title_protected_from_overwrite(existing):
    existing["jobtitle"] = "VP Marketing"

    preview = build_contact_update_preview(
        existing, {"jobtitle": "Head of Growth"}
    )

    assert preview["blocked_fields"] == ["jobtitle"]
    assert preview["payload"] is None


@pytest.mark.parametrize("approval", [False, None, "True", 1])
def test_missing_human_approval_raises(existing, safe_incoming, approval):
    with pytest.raises(ValueError, match="Human approval required"):
        approve_mock_patch(
            existing, safe_incoming, RECORD_ID, RECORD_ID, SAFE_PAYLOAD,
            human_approved=approval,
        )


def test_approved_record_id_mismatch_raises(existing, safe_incoming):
    with pytest.raises(ValueError, match="record ID does not match"):
        approve_mock_patch(
            existing, safe_incoming, RECORD_ID, "111111111111", SAFE_PAYLOAD,
            human_approved=True,
        )


def test_payload_changed_after_approval_raises(existing, safe_incoming):
    stale_payload = {"properties": {"jobtitle": "Head of Sales"}}

    with pytest.raises(ValueError, match="payload does not match"):
        approve_mock_patch(
            existing, safe_incoming, RECORD_ID, RECORD_ID, stale_payload,
            human_approved=True,
        )


def test_conflicting_email_blocks_even_with_approval(existing, safe_incoming):
    conflicting = {**safe_incoming, "email": "different@example.com"}

    with pytest.raises(ValueError, match="conflicting fields"):
        approve_mock_patch(
            existing, conflicting, RECORD_ID, RECORD_ID, SAFE_PAYLOAD,
            human_approved=True,
        )


def test_safe_approved_payload_returned(existing, safe_incoming):
    result = approve_mock_patch(
        existing, safe_incoming, RECORD_ID, RECORD_ID, SAFE_PAYLOAD,
        human_approved=True,
    )

    assert result == SAFE_PAYLOAD

from fastapi import FastAPI
from fastapi.testclient import TestClient
from contact_preview import build_contact_preview


def test_mock_post_contact():
    app = FastAPI()

    @app.post("/contacts", status_code=201)
    def create_contact(payload: dict):
        return {"id": "mock-101", **payload}

    contact = {
        "First Name": "Priya",
        "Last Name": "Sharma",
        "Work Email": "priya@example.com",
        "Company Name": "Alpha SaaS",
        "Job Title": "Head of Growth",
        "Email Verified": True,
        "Human Approved": True,
    }

    preview = build_contact_preview(contact)
    assert preview["status"] == "approved_preview"

    client = TestClient(app)
    response = client.post("/contacts", json=preview["payload"])

    assert response.status_code == 201
    assert response.json()["properties"]["email"] == "priya@example.com"


def test_mock_patch_contact(existing, safe_incoming):
    app = FastAPI()
    stored = existing.copy()

    @app.patch("/contacts/{record_id}")
    def update_contact(record_id: str, payload: dict):
        stored.update(payload["properties"])
        return {"id": record_id, "properties": stored}

    payload = approve_mock_patch(
        existing, safe_incoming, RECORD_ID,
        RECORD_ID, SAFE_PAYLOAD, human_approved=True,
    )

    client = TestClient(app)
    response = client.patch(
        f"/contacts/{RECORD_ID}", json=payload
    )

    assert response.status_code == 200
    assert response.json()["id"] == RECORD_ID
    assert stored["jobtitle"] == "Head of Growth"
    assert stored["company"] == "Merivanta Systems"
    assert stored["email"] == "ananya@example.com"

@pytest.mark.parametrize("stored_email", [
    "Ananya@Example.com",
    " ANANYA@EXAMPLE.COM ",
])
def test_equivalent_email_does_not_block_update(
    existing, safe_incoming, stored_email
):
    existing["email"] = stored_email
    incoming = {
        **safe_incoming,
        "email": "ananya@example.com",
    }

    preview = build_contact_update_preview(existing, incoming)

    assert preview["blocked_fields"] == []
    assert preview["payload"] == SAFE_PAYLOAD
    assert "email" not in preview["payload"]["properties"]

    result = approve_mock_patch(
        existing, incoming, RECORD_ID,
        RECORD_ID, SAFE_PAYLOAD,
        human_approved=True,
    )

    assert result == SAFE_PAYLOAD