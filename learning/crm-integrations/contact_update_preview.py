import json

ALLOWED_FIELDS = ("firstname", "lastname", "company", "jobtitle")


def build_contact_update_preview(existing, incoming):
    if not isinstance(existing, dict) or not isinstance(incoming, dict):
        raise ValueError("Contact data must be dictionaries")

    changes = {}
    blocked_fields = []

    for field, value in incoming.items():
        if value is None:
            continue

        if not isinstance(value, str):
            raise ValueError(f"Invalid value for {field}")

        value = value.strip()

        if not value:
            continue

        current = existing.get(field)

        if current == value:
            continue

        if field not in ALLOWED_FIELDS:
            blocked_fields.append(field)
            continue

        if field not in existing:
            blocked_fields.append(field)
            continue

        if current is None or current == "":
            changes[field] = value
        else:
            blocked_fields.append(field)

    return {
        "mode": "dry_run",
        "method": "PATCH",
        "payload": {"properties": changes} if changes else None,
        "blocked_fields": blocked_fields,
        "requires_human_approval": True,
        "crm_write_allowed": False,
        "executed": False,
    }

def approve_mock_patch(
    existing,
    incoming,
    record_id,
    approved_record_id,
    approved_payload,
    human_approved=False,
):
    preview = build_contact_update_preview(existing, incoming)

    if human_approved is not True:
        raise ValueError("Human approval required")

    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError("Invalid record ID")

    if record_id != approved_record_id:
        raise ValueError("Approved record ID does not match")

    if preview["blocked_fields"]:
        raise ValueError("Resolve conflicting fields before approval")

    if preview["payload"] is None:
        raise ValueError("No safe updates available")

    if preview["payload"] != approved_payload:
        raise ValueError("Approved payload does not match")

    return preview["payload"]

def approve_mock_patch(
    existing,
    incoming,
    record_id,
    approved_record_id,
    approved_payload,
    human_approved=False,
):
    preview = build_contact_update_preview(existing, incoming)

    if human_approved is not True:
        raise ValueError("Human approval required")

    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError("Invalid record ID")

    if record_id != approved_record_id:
        raise ValueError("Approved record ID does not match")

    if preview["blocked_fields"]:
        raise ValueError("Resolve conflicting fields before approval")

    if preview["payload"] is None:
        raise ValueError("No safe updates available")

    if preview["payload"] != approved_payload:
        raise ValueError("Approved payload does not match")

    return preview["payload"]

if __name__ == "__main__":
    existing = {
        "firstname": "Ananya",
        "company": "Merivanta Systems",
        "jobtitle": None,
        "email": "ananya@example.com",
    }

    incoming = {
        "firstname": "Ananya",
        "company": "",
        "jobtitle": "Head of Growth",
        "email": "different@example.com",
    }

    result = build_contact_update_preview(existing, incoming)

    print(json.dumps(result, indent=2))