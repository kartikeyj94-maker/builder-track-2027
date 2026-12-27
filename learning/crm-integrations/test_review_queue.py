import json
import sqlite3

import pytest

from review_queue import enqueue_review


@pytest.fixture
def preview():
    return {
        "status": "approved_preview",
        "payload": {
            "properties": {
                "email": "ananya.sync-test@example.com"
            }
        },
        "crm_write_allowed": False,
        "executed": False,
    }


@pytest.fixture
def qualification():
    return {
        "priority": "Manual Review",
        "icp_score": None,
        "missing_evidence": ["industry"],
        "requires_human_review": True,
    }


def test_unverified_contact_not_queued(tmp_path, preview, qualification):
    db = tmp_path / "review.db"
    preview["status"] = "blocked_unverified_email"

    result = enqueue_review(db, preview, qualification)

    assert result["status"] == "blocked"
    assert result["queue_id"] is None
    assert not db.exists()


def test_missing_company_evidence(tmp_path, preview, qualification):
    db = tmp_path / "review.db"

    result = enqueue_review(db, preview, qualification)

    assert result["status"] == "pending_company_evidence"
    assert result["created"] is True

    with sqlite3.connect(db) as conn:
        snapshot = conn.execute(
            "SELECT snapshot FROM review_queue"
        ).fetchone()[0]

    assert json.loads(snapshot)["preview"] == preview
    assert json.loads(snapshot)["qualification"] == qualification


def test_missing_contact_approval(tmp_path, preview, qualification):
    preview["status"] = "pending_review"

    result = enqueue_review(
        tmp_path / "review.db", preview, qualification
    )

    assert result["status"] == "pending_contact_approval"


def test_duplicate_request(tmp_path, preview, qualification):
    db = tmp_path / "review.db"

    first = enqueue_review(db, preview, qualification)
    second = enqueue_review(db, preview, qualification)

    assert first["queue_id"] == second["queue_id"]
    assert first["created"] is True
    assert second["created"] is False

    with sqlite3.connect(db) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM review_queue"
        ).fetchone()[0]

    assert count == 1


def test_changed_snapshot(tmp_path, preview, qualification):
    db = tmp_path / "review.db"

    first = enqueue_review(db, preview, qualification)

    qualification["missing_evidence"] = ["geography"]

    second = enqueue_review(db, preview, qualification)

    assert first["queue_id"] != second["queue_id"]
    assert second["created"] is True


def test_complete_evidence_still_requires_review(
    tmp_path, preview, qualification
):
    qualification["missing_evidence"] = []
    qualification["icp_score"] = 100

    result = enqueue_review(
        tmp_path / "review.db", preview, qualification
    )

    assert result["status"] == "pending_qualification_review"