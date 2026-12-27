PENDING_STATUSES = {
    "pending_contact_approval",
    "pending_company_evidence",
    "pending_qualification_review",
    "held",
}

VALID_DECISIONS = {
    "approve",
    "reject",
    "hold",
}


def resolve_review_decision(
    current_status,
    decision,
    preview,
    qualification,
):
    """Resolve a human review decision without CRM writes."""

    if decision not in VALID_DECISIONS:
        raise ValueError("Invalid review decision")

    if current_status not in PENDING_STATUSES:
        raise ValueError("Record is not open for review")

    if preview.get("status") not in {
        "approved_preview",
        "pending_review",
    }:
        raise ValueError("Contact is blocked")

    if decision == "reject":
        return "rejected"

    if decision == "hold":
        return "held"

    if preview.get("status") != "approved_preview":
        raise ValueError("Contact approval is required")

    if (
        qualification.get("missing_evidence") != []
        or type(qualification.get("icp_score")) is not int
    ):
        raise ValueError("Complete company evidence is required")

    return "approved_for_preview"