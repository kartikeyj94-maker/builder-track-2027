import argparse
import csv
import json
import requests

from collections import Counter
from contact_preview import build_contact_preview
from hubspot_contact_writer import (
    BASE_URL,
    api_request,
    get_token,
    verify_test_portal,
    find_contact,
)


REQUIRED_COLUMNS = {
    "First Name",
    "Last Name",
    "Work Email",
    "Company Name",
    "Job Title",
    "Email Verified",
    "Human Approved",
}

MAX_RECORDS = 50


def parse_boolean(value):
    """Convert a CSV string to a strict Python boolean."""
    if not isinstance(value, str):
        raise ValueError("Invalid boolean value")

    value = value.strip().lower()

    if value == "true":
        return True

    if value == "false":
        return False

    raise ValueError("Expected true or false")


def load_clay_contacts(file_path):
    """Read and validate a bounded Clay CSV export."""
    contacts = []

    with open(file_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)

        headers = reader.fieldnames or []

        if (
            set(headers) != REQUIRED_COLUMNS
            or len(headers) != len(REQUIRED_COLUMNS)
        ):
            raise ValueError("Invalid CSV headers")

        for row in reader:
            if len(contacts) >= MAX_RECORDS:
                raise ValueError("Record limit exceeded")

            if None in row or any(
                value is None for value in row.values()
            ):
                raise ValueError("Malformed CSV row")

            row["Email Verified"] = parse_boolean(
                row["Email Verified"]
            )

            row["Human Approved"] = parse_boolean(
                row["Human Approved"]
            )

            contacts.append(row)

    return contacts


def preview_sync(file_path):
    """Prepare contact previews without writing to HubSpot."""
    contacts = load_clay_contacts(file_path)

    results = []

    for contact in contacts:
        preview = build_contact_preview(contact)

        results.append({
            "email": contact["Work Email"].strip().lower(),
            "preview": preview,
        })

    return {
        "mode": "dry_run",
        "source": "clay_csv",
        "records_processed": len(contacts),
        "results": results,
        "crm_writes_executed": 0,
    }

def check_hubspot_duplicates(report, token):
    """Validate synthetic contacts and check CRM duplicates."""

    verify_test_portal(token)

    allowed_emails = {
        "ananya.sync-test@example.com",
        "rahul.python-test@example.com",
        "vikram.sync-test@example.com",
    }

    email_counts = Counter(
        result["email"]
        for result in report["results"]
    )

    for result in report["results"]:
        preview = result["preview"]
        email = result["email"]

        if email not in allowed_emails:
            result["sync_status"] = "blocked_non_test_contact"
            continue

        if email_counts[email] > 1:
            result["sync_status"] = "duplicate_in_batch"
            continue

        if preview["status"] != "approved_preview":
            result["sync_status"] = preview["status"]
            continue

        if find_contact(email, token) > 0:
            result["sync_status"] = "duplicate_blocked"
        else:
            result["sync_status"] = "pending_write_approval"

    report["hubspot_connected"] = True
    report["crm_writes_executed"] = 0

    return report

def execute_one_contact(report, token, email):
    """Execute one explicitly approved synthetic contact write."""

    email = email.strip().lower()

    if email != "ananya.sync-test@example.com":
        raise ValueError("Only the designated test contact is allowed")

    matches = [
        result for result in report["results"]
        if result["email"] == email
    ]

    if len(matches) != 1:
        raise ValueError("Contact missing or ambiguous")

    result = matches[0]

    if result.get("sync_status") != "pending_write_approval":
        return {"status": "write_blocked", "executed": False}

    preview = result["preview"]

    if preview["status"] != "approved_preview":
        raise ValueError("Source approval missing")

    payload = preview["payload"]

    expected_properties = {
        "firstname": "Ananya",
        "lastname": "Sync Test",
        "email": "ananya.sync-test@example.com",
        "company": "Merivanta Systems - TEST",
        "jobtitle": "Head of Growth",
    }

    if payload != {"properties": expected_properties}:
        raise ValueError("Unexpected test contact payload")

    print(json.dumps(payload, indent=2))

    confirmation = input(
        f"Type CREATE {email} to approve: "
    )

    if confirmation != f"CREATE {email}":
        return {
            "status": "approval_denied",
            "executed": False,
        }

    verify_test_portal(token)

    if find_contact(email, token) > 0:
        return {
            "status": "duplicate_blocked",
            "executed": False,
        }

    try:
        created = api_request(
            "POST",
            BASE_URL,
            token,
            json=payload,
        )

        contact_id = created["id"]

        verified = api_request(
            "GET",
            f"{BASE_URL}/{contact_id}",
            token,
            params={
                "properties": ",".join(expected_properties)
            },
        )

        actual = verified["properties"]

        if verified["id"] != contact_id or any(
            actual.get(key) != value
            for key, value in expected_properties.items()
        ):
            raise ValueError("Contact verification mismatch")

    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        TypeError,
    ):
        return {
            "status": "write_outcome_unknown",
            "executed": None,
            "requires_reconciliation": True,
        }

    return {
        "status": "created_and_verified",
        "contact_id": contact_id,
        "email": email,
        "executed": True,
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--csv", required=True)

    parser.add_argument(
        "--check-hubspot",
        action="store_true",
    )

    parser.add_argument("--execute-email")

    args = parser.parse_args()

    if args.execute_email and not args.check_hubspot:
        parser.error("--execute-email requires --check-hubspot")

    report = preview_sync(args.csv)

    if args.check_hubspot:
        token = get_token()

        report = check_hubspot_duplicates(report, token)

        if args.execute_email:
            outcome = execute_one_contact(
                report,
                token,
                args.execute_email,
            )

            report["mode"] = "controlled_execution"
            report["write_result"] = outcome

            executed = outcome["executed"]

            report["crm_writes_executed"] = (
                None if executed is None else int(executed)
            )

    print(json.dumps(report, indent=2))