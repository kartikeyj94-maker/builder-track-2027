import sqlite3

import pytest

from review_queue import enqueue_review
from review_store import record_review_decision


@pytest.fixture
def queued_record(tmp_path):
    db = tmp_path / "review.db"

    preview = {
        "status": "approved_preview",
        "crm_write_allowed": False,
    }

    qualification = {
        "missing_evidence": [],
        "icp_score": 85,
    }

    result = enqueue_review(db, preview, qualification)

    return db, result["queue_id"], preview, qualification


def test_persist_approval(queued_record):
    db, queue_id, _, _ = queued_record

    result = record_review_decision(
        db, queue_id, "approve", "demo-reviewer",
        "Evidence checked",
    )

    assert result["status"] == "approved_for_preview"
    assert result["crm_writes_executed"] == 0
    assert result["crm_write_allowed"] is False

    with sqlite3.connect(db) as conn:
        status = conn.execute("""
            SELECT status FROM review_queue
            WHERE queue_id = ?
        """, (queue_id,)).fetchone()[0]

        audit = conn.execute("""
            SELECT decision, reviewer, reason
            FROM review_audit
        """).fetchone()

    assert status == "approved_for_preview"
    assert audit == (
        "approve", "demo-reviewer", "Evidence checked"
    )


def test_hold_then_reject(queued_record):
    db, queue_id, _, _ = queued_record

    first = record_review_decision(
        db, queue_id, "hold", "demo-reviewer", "Check details"
    )

    second = record_review_decision(
        db, queue_id, "reject", "demo-reviewer", "Not suitable"
    )

    assert first["status"] == "held"
    assert second["previous_status"] == "held"
    assert second["status"] == "rejected"

    with sqlite3.connect(db) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM review_audit"
        ).fetchone()[0]

    assert count == 2


def test_closed_record_cannot_change(queued_record):
    db, queue_id, _, _ = queued_record

    record_review_decision(
        db, queue_id, "reject", "demo-reviewer", "Not suitable"
    )

    with pytest.raises(ValueError, match="not open"):
        record_review_decision(
            db, queue_id, "approve", "demo-reviewer", "Changed mind"
        )


def test_duplicate_returns_latest_status(queued_record):
    db, queue_id, preview, qualification = queued_record

    record_review_decision(
        db, queue_id, "reject", "demo-reviewer", "Not suitable"
    )

    duplicate = enqueue_review(db, preview, qualification)

    assert duplicate["queue_id"] == queue_id
    assert duplicate["created"] is False
    assert duplicate["status"] == "rejected"


def test_unknown_queue_id(queued_record):
    db, _, _, _ = queued_record

    with pytest.raises(LookupError):
        record_review_decision(
            db, "unknown", "hold", "demo-reviewer", "Check"
        )


@pytest.mark.parametrize(
    "reviewer, reason",
    [("", "Check"), ("demo-reviewer", "")],
)
def test_missing_audit_fields(queued_record, reviewer, reason):
    db, queue_id, _, _ = queued_record

    with pytest.raises(ValueError):
        record_review_decision(
            db, queue_id, "hold", reviewer, reason
        )


def test_atomic_rollback(queued_record):
    db, queue_id, _, _ = queued_record

    record_review_decision(
        db, queue_id, "hold", "demo-reviewer", "Check"
    )

    with sqlite3.connect(db) as conn:
        conn.execute("""
            CREATE TRIGGER simulate_audit_failure
            BEFORE INSERT ON review_audit
            BEGIN
                SELECT RAISE(ABORT, 'Audit failure');
            END
        """)

    with pytest.raises(sqlite3.IntegrityError):
        record_review_decision(
            db, queue_id, "reject", "demo-reviewer", "Reject"
        )

    with sqlite3.connect(db) as conn:
        status = conn.execute("""
            SELECT status FROM review_queue
            WHERE queue_id = ?
        """, (queue_id,)).fetchone()[0]

        count = conn.execute(
            "SELECT COUNT(*) FROM review_audit"
        ).fetchone()[0]

    assert status == "held"
    assert count == 1