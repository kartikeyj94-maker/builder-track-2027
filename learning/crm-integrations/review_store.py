import json
import sqlite3

from contextlib import closing
from pathlib import Path

from review_decision import resolve_review_decision


def record_review_decision(
    db_path,
    queue_id,
    decision,
    reviewer,
    reason,
):
    """Record a decision and its audit event atomically."""

    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Reviewer is required")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Review reason is required")

    db_uri = Path(db_path).resolve().as_uri() + "?mode=rw"

    with closing(sqlite3.connect(db_uri, uri=True)) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        with conn:
            conn.execute("BEGIN IMMEDIATE")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS review_audit (
                    event_id INTEGER PRIMARY KEY,
                    queue_id TEXT NOT NULL,
                    previous_status TEXT NOT NULL,
                    new_status TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    reviewer TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (queue_id)
                        REFERENCES review_queue(queue_id)
                )
            """)

            row = conn.execute("""
                SELECT status, snapshot
                FROM review_queue
                WHERE queue_id = ?
            """, (queue_id,)).fetchone()

            if row is None:
                raise LookupError("Review record not found")

            previous_status, raw_snapshot = row
            snapshot = json.loads(raw_snapshot)

            new_status = resolve_review_decision(
                previous_status,
                decision,
                snapshot["preview"],
                snapshot["qualification"],
            )

            if new_status == previous_status:
                raise ValueError("Decision would not change status")

            conn.execute("""
                UPDATE review_queue
                SET status = ?
                WHERE queue_id = ?
            """, (new_status, queue_id))

            cursor = conn.execute("""
                INSERT INTO review_audit (
                    queue_id,
                    previous_status,
                    new_status,
                    decision,
                    reviewer,
                    reason
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                queue_id,
                previous_status,
                new_status,
                decision,
                reviewer.strip(),
                reason.strip(),
            ))

            event_id = cursor.lastrowid

    return {
        "queue_id": queue_id,
        "previous_status": previous_status,
        "status": new_status,
        "decision": decision,
        "audit_event_id": event_id,
        "crm_write_allowed": False,
        "crm_writes_executed": 0,
    }