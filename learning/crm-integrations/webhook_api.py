import os
import secrets
import sqlite3

from review_queue import enqueue_review
from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel, ConfigDict, Field, StrictBool

from contact_preview import build_contact_preview
from qualification_adapter import qualify_company


app = FastAPI(
    title="GTM Intelligence Engine",
    version="0.1.0",
)


class ClayContact(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    first_name: str = Field(alias="First Name")
    last_name: str = Field(alias="Last Name")
    email: str = Field(alias="Work Email")
    company: str = Field(alias="Company Name")
    job_title: str = Field(alias="Job Title")
    email_verified: StrictBool = Field(alias="Email Verified")
    human_approved: StrictBool = Field(alias="Human Approved")


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "gtm-intelligence-engine",
        "crm_writes_enabled": False,
    }


def require_webhook_token(
    token: str | None = Header(default=None, alias="X-GTM-Token"),
):
    expected = os.environ.get("GTM_WEBHOOK_TOKEN")

    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Webhook authentication not configured",
        )

    if not token or not secrets.compare_digest(
        token.encode("utf-8"),
        expected.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing webhook token",
        )


@app.post(
    "/webhooks/clay",
    dependencies=[Depends(require_webhook_token)],
)
def receive_clay_contact(contact: ClayContact):
    record = contact.model_dump(by_alias=True)

    try:
        preview = build_contact_preview(record)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    qualification = qualify_company({
        "source": "clay_webhook",
        "company_name": contact.company.strip(),
        "domain": None,
        "employee_count": None,
        "employee_range": None,
        "country": None,
    })

    db_path = os.environ.get("GTM_REVIEW_DB_PATH")

    queue = {
        "status": "disabled",
        "queue_id": None,
        "created": False,
    }

    if db_path:
        if contact.email.strip().lower() not in {
            "ananya.sync-test@example.com",
            "rahul.python-test@example.com",
            "vikram.sync-test@example.com",
        }:
            queue["status"] = "not_queued_non_test_contact"
        else:
            try:
                queue = enqueue_review(
                    db_path, preview, qualification
                )
            except sqlite3.Error as exc:
                raise HTTPException(
                    status_code=503,
                    detail="Review queue unavailable",
                ) from exc

    return {
        "source": "clay_webhook",
        "received": True,
        "preview": preview,
        "qualification": qualification,
        "queue": queue,
        "crm_writes_executed": 0,
    }