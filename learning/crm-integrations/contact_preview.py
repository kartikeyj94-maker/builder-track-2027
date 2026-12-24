def map_clay_contact(record):
    if not isinstance(record, dict):
        raise ValueError("Contact must be a dictionary")

    field_mapping = {
        "First Name": "firstname",
        "Last Name": "lastname",
        "Work Email": "email",
        "Company Name": "company",
        "Job Title": "jobtitle"
    }

    properties = {}

    for source, target in field_mapping.items():
        value = record.get(source)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid or missing field: {source}")

        properties[target] = value.strip()

    email = properties["email"].lower()
    local, separator, domain = email.partition("@")

    if (
        not separator
        or not local
        or not domain
        or "@" in domain
        or any(character.isspace() for character in email)
    ):
        raise ValueError("Invalid email")

    properties["email"] = email

    return {"properties": properties}


def build_contact_preview(record):
    payload = map_clay_contact(record)

    result = {
        "mode": "dry_run",
        "status": "pending_review",
        "payload": payload,
        "crm_write_allowed": False,
        "executed": False
    }

    if record.get("Email Verified") is not True:
        result["status"] = "blocked_unverified_email"
        result["payload"] = None

    elif record.get("Human Approved") is True:
        result["status"] = "approved_preview"

    return result


if __name__ == "__main__":
    clay_contact = {
        "First Name": "Rahul",
        "Last Name": "Mehta",
        "Work Email": " RAHUL@EXAMPLE.COM ",
        "Company Name": "Delhi SaaS Demo",
        "Job Title": "Head of Growth",
        "Email Verified": True,
        "Human Approved": False
    }

    print(build_contact_preview(clay_contact))
