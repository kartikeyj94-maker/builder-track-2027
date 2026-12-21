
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

def find_crm_target(domain, records):
    """Identify a unique CRM company using its domain."""

    if not isinstance(domain, str) or not domain.strip():
        return {"status": "invalid_domain", "record_id": None}

    domain = domain.strip().lower()

    if not isinstance(records, list):
        return {"status": "invalid_records", "record_id": None}

    matches = []

    for record in records:
        if not isinstance(record, dict):
            return {"status": "invalid_records", "record_id": None}

        properties = record.get("properties")

        if not isinstance(properties, dict):
            return {"status": "invalid_records", "record_id": None}

        record_domain = properties.get("domain")

        if not isinstance(record_domain, str) or not record_domain.strip():
            return {"status": "invalid_records", "record_id": None}

        record_domain = record_domain.strip().lower()

        if record_domain == domain:
            record_id = record.get("id")

            if not isinstance(record_id, str) or not record_id.strip():
                return {"status": "invalid_records", "record_id": None}

            matches.append(record_id)

    if len(matches) == 0:
        return {"status": "not_found", "record_id": None}

    if len(matches) == 1:
        return {"status": "matched", "record_id": matches[0]}

    return {"status": "ambiguous", "record_id": None}

def build_targeted_crm_preview(qualification, records):
    """Prepare a target-specific CRM update without executing it."""

    preview = build_crm_preview(qualification)
    target = find_crm_target(preview["domain"], records)

    result = {
        "mode": "dry_run",
        "target_status": target["status"],
        "record_id": target["record_id"],
        "payload": None,
        "requires_human_approval": True,
        "crm_write_allowed": False,
        "executed": False,
    }

    if target["status"] != "matched":
        return result

    matching_records = [
        record for record in records
        if record.get("id") == target["record_id"]
    ]

    if len(matching_records) != 1:
        result["target_status"] = "ambiguous"
        result["record_id"] = None
        return result

    existing = matching_records[0]["properties"]
    proposed = preview["proposed_properties"]

    if "icp_score" not in proposed:
        return result

    safe_properties = {}

    for key, value in proposed.items():
        if (
            key in existing
            and existing[key] in (None, "")
            and value is not None
            and value != ""
        ):
            safe_properties[key] = value

    if safe_properties:
        result["payload"] = {
            "properties": safe_properties
        }

    return result
