import hashlib
import json
import sqlite3

from contextlib import closing


def enqueue_review(db_path, preview, qualification):
    """Persist a review snapshot without performing CRM writes."""

    if preview["status"] == "blocked_unverified_email":
        return {
            "status": "blocked",
            "queue_id": None,
            "created": False,
        }

    if preview["status"] == "pending_review":
        status = "pending_contact_approval"
    elif qualification["missing_evidence"]:
        status = "pending_company_evidence"
    else:
        status = "pending_qualification_review"

    snapshot = json.dumps(
        {
            "preview": preview,
            "qualification": qualification,
        },
        sort_keys=True,
        separators=(",", ":"),
    )

    queue_id = hashlib.sha256(
        snapshot.encode("utf-8")
    ).hexdigest()

    with closing(sqlite3.connect(db_path)) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS review_queue (
                    queue_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    snapshot TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor = conn.execute("""
                INSERT INTO review_queue (
                    queue_id, status, snapshot
                )
                VALUES (?, ?, ?)
                ON CONFLICT(queue_id) DO NOTHING
            """, (queue_id, status, snapshot))

            created = cursor.rowcount == 1

            if not created:
                status = conn.execute("""
                    SELECT status
                    FROM review_queue
                    WHERE queue_id = ?
                """, (queue_id,)).fetchone()[0]

    return {
        "status": status,
        "queue_id": queue_id,
        "created": created,
    }
