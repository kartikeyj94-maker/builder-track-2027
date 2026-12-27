import os
import secrets
import sqlite3

from typing import Literal

from fastapi import (
    FastAPI,
    HTTPException,
    Header,
    Depends,
    Path,
)

from pydantic import BaseModel, ConfigDict, Field

from review_store import record_review_decision


app = FastAPI(
    title="GTM Human Review API",
    version="0.1.0",
)


class ReviewRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    decision: Literal["approve", "reject", "hold"]
    reason: str = Field(min_length=1, max_length=500)


def require_reviewer(
    token: str | None = Header(
        default=None,
        alias="X-Review-Token",
    ),
):
    expected = os.environ.get("GTM_REVIEW_TOKEN")
    reviewer = os.environ.get("GTM_REVIEWER_ID", "").strip()

    if not expected or not reviewer:
        raise HTTPException(
            status_code=503,
            detail="Reviewer authentication not configured",
        )

    if not token or not secrets.compare_digest(
        token.encode("utf-8"),
        expected.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing reviewer token",
        )

    return reviewer


@app.post("/reviews/{queue_id}/decision")
def submit_review(
    request: ReviewRequest,
    queue_id: str = Path(pattern=r"^[a-f0-9]{64}$"),
    reviewer: str = Depends(require_reviewer),
):
    db_path = os.environ.get("GTM_REVIEW_DB_PATH")

    if not db_path:
        raise HTTPException(
            status_code=503,
            detail="Review queue not configured",
        )

    try:
        return record_review_decision(
            db_path,
            queue_id,
            request.decision,
            reviewer,
            request.reason,
        )

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail="Review record not found",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail="Review database unavailable",
        ) from exc