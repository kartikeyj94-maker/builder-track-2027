from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from csv_lead_reader import (
    load_leads,
    validate_leads,
    summarise_statuses,
)

app = FastAPI(
    title="CRM Intelligence API",
    version="0.1.0",
)

DATA_PATH = Path(__file__).with_name("leads.csv")


class CRMSummary(BaseModel):
    total_records: int = Field(ge=0)
    unique_leads: int = Field(ge=0)
    priority: int = Field(ge=0)
    manual_review: int = Field(ge=0)
    disqualified: int = Field(ge=0)
    invalid_scores: int = Field(ge=0)
    duplicates: int = Field(ge=0)
    missing_company_names: int = Field(ge=0)


@app.get("/crm/summary", response_model=CRMSummary)
def get_crm_summary(
    priority_threshold: int = Query(default=80, ge=0, le=100),
    review_threshold: int = Query(default=50, ge=0, le=100),
):
    if review_threshold >= priority_threshold:
        raise HTTPException(
            status_code=422,
            detail="Review threshold must be below priority threshold",
        )

    try:
        rows = load_leads(DATA_PATH)

        clean, counts = validate_leads(
            rows,
            priority_threshold=priority_threshold,
            review_threshold=review_threshold,
        )

        statuses = summarise_statuses(
            clean,
            priority_threshold=priority_threshold,
            review_threshold=review_threshold,
        )

    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail="CRM data source unavailable or invalid",
        ) from exc

    return CRMSummary(
        total_records=counts["total"],
        unique_leads=len(clean),
        priority=statuses["priority"],
        manual_review=statuses["manual_review"],
        disqualified=statuses["disqualified"],
        invalid_scores=counts["invalid"],
        duplicates=counts["duplicate"],
        missing_company_names=counts["missing_company"],
    )