
def build_crm_preview(qualification):
    """Prepare a proposed CRM update without executing it."""

    if not isinstance(qualification, dict):
        raise ValueError("Qualification must be a dictionary")

    score = qualification.get("icp_score")
    priority = qualification.get("priority")
    missing = qualification.get("missing_evidence")
    domain = qualification.get("domain")

    if not isinstance(missing, list):
        missing = ["evidence_status_unverified"]

    proposed_properties = {}

    if (
        type(score) is int
        and 0 <= score <= 100
        and not missing
        and priority != "Manual Review"
    ):
        proposed_properties["icp_score"] = str(score)

    proposed_properties["icp_review_status"] = "Pending Review"

    return {
        "mode": "dry_run",
        "company_name": qualification.get("company_name"),
        "domain": domain,
        "priority": priority,
        "missing_evidence": missing,
        "proposed_properties": proposed_properties,
        "target_record_verified": False,
        "requires_human_approval": True,
        "crm_write_allowed": False,
        "executed": False
    }
