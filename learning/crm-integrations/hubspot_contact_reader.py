import os

import requests

from hubspot_client import classify_http_error

BASE_URL = "https://api.hubapi.com/crm/v3/objects/contacts"
CONTACT_ID = "963942411506"
TOKEN_ENV_VAR = "HUBSPOT_CONTACT_READ_TOKEN"
PROPERTIES = "firstname,lastname,email,company,jobtitle,lifecyclestage"

ERROR_MESSAGES = {
    "authentication_error": "Authentication failed. Check that the token is valid.",
    "permission_error": "Insufficient permissions. The key needs contacts read access.",
    "not_found": "Contact not found.",
}


class MissingTokenError(Exception):
    """Raised when the HubSpot token is not set in the environment."""


def get_token():
    token = os.environ.get(TOKEN_ENV_VAR)
    if not token:
        raise MissingTokenError(f"{TOKEN_ENV_VAR} is not set.")
    return token


def fetch_contact(contact_id, token):
    """Retrieve one HubSpot contact and verify its ID."""
    response = requests.get(
        f"{BASE_URL}/{contact_id}",
        headers={"Authorization": f"Bearer {token}"},
        params={"properties": PROPERTIES},
        timeout=15,
    )
    response.raise_for_status()
    contact = response.json()

    if contact.get("id") != contact_id:
        raise ValueError("Returned contact ID does not match the requested ID.")

    return contact


def main():
    try:
        contact = fetch_contact(CONTACT_ID, get_token())
        properties = contact["properties"]

        print("Verified synthetic contact")
        print("ID:", contact["id"])
        for field in PROPERTIES.split(","):
            print(f"{field}:", properties.get(field))

    except MissingTokenError as error:
        print("Configuration error:", error)

    except requests.exceptions.HTTPError as error:
        status = error.response.status_code if error.response is not None else None
        category = classify_http_error(status)
        print(ERROR_MESSAGES.get(category, f"HubSpot API error: {status}"))

    except requests.exceptions.Timeout:
        print("HubSpot request timed out.")

    except requests.exceptions.RequestException:
        print("HubSpot connection failed.")

    except ValueError as error:
        print("Verification failed:", error)


if __name__ == "__main__":
    main()