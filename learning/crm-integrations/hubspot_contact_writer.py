import argparse
import json
import subprocess

import requests

BASE_URL = "https://api.hubapi.com/crm/v3/objects/contacts"
TEST_PORTAL_ID = "150068270"
KNOWN_CONTACT_ID = "963599895773"

ALLOWED_EMAILS = {
    "rahul.builder-test@example.com",
    "rahul.python-test@example.com",
}


def get_token():
    token = subprocess.check_output(
        [
            "security", "find-generic-password",
            "-a", "hubspot",
            "-s", "builder-hubspot-contact-test-api",
            "-w",
        ],
        text=True,
    ).strip()

    if not token or any(c.isspace() for c in token):
        raise ValueError("Invalid credential format")

    return token


def api_request(method, url, token, **kwargs):
    response = requests.request(
        method,
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
        **kwargs,
    )
    response.raise_for_status()
    return response.json()


def verify_test_portal(token):
    contact = api_request(
        "GET",
        f"{BASE_URL}/{KNOWN_CONTACT_ID}",
        token,
    )

    expected_path = (
        f"/contacts/{TEST_PORTAL_ID}/record/0-1/"
        f"{KNOWN_CONTACT_ID}"
    )

    url = contact.get("url", "")

    if (
        contact.get("id") != KNOWN_CONTACT_ID
        or not url.endswith(expected_path)
        or contact.get("properties", {}).get("email")
        != "rahul.builder-test@example.com"
    ):
        raise ValueError("Test portal verification failed")


def find_contact(email, token):
    result = api_request(
        "POST",
        f"{BASE_URL}/search",
        token,
        json={
            "filterGroups": [{
                "filters": [{
                    "propertyName": "email",
                    "operator": "EQ",
                    "value": email,
                }]
            }],
            "properties": ["email", "firstname", "lastname"],
            "limit": 1,
        },
    )

    total = result.get("total")
    records = result.get("results")

    if type(total) is not int or total < 0:
        raise ValueError("Invalid search response")

    if not isinstance(records, list):
        raise ValueError("Invalid search results")

    if (total == 0 and records) or (total > 0 and not records):
        raise ValueError("Inconsistent search response")

    return total


def create_contact(email, token, execute=False):
    email = email.strip().lower()

    if email not in ALLOWED_EMAILS:
        raise ValueError("Only approved synthetic emails are allowed")

    verify_test_portal(token)

    if find_contact(email, token) > 0:
        return {
            "status": "duplicate_blocked",
            "email": email,
            "executed": False,
        }

    payload = {
        "properties": {
            "firstname": "Rahul",
            "lastname": "Python Test",
            "email": email,
            "company": "Merivanta Systems - TEST",
            "jobtitle": "Head of Growth",
        }
    }

    if not execute:
        return {
            "status": "pending_approval",
            "payload": payload,
            "executed": False,
        }

    confirmation = input(f"Type CREATE {email} to approve: ")

    if confirmation != f"CREATE {email}":
        return {
            "status": "approval_denied",
            "executed": False,
        }

    if find_contact(email, token) > 0:
        return {
            "status": "duplicate_blocked",
            "executed": False,
        }

    created = api_request(
        "POST", BASE_URL, token, json=payload
    )

    contact_id = created["id"]

    verified = api_request(
        "GET",
        f"{BASE_URL}/{contact_id}",
        token,
        params={"properties": "email"},
    )

    if verified["properties"]["email"] != email:
        raise ValueError("Created contact verification failed")

    return {
        "status": "created_and_verified",
        "contact_id": contact_id,
        "email": email,
        "executed": True,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    try:
        result = create_contact(
            args.email, get_token(), args.execute
        )
        print(json.dumps(result, indent=2))

    except requests.exceptions.HTTPError as error:
        print("HubSpot HTTP error:", error.response.status_code)
        print("Check CRM state before retrying.")
        raise SystemExit(1)

    except (ValueError, requests.exceptions.RequestException,
            subprocess.CalledProcessError):
        print("Operation stopped. Check credentials or CRM state.")
        raise SystemExit(1)