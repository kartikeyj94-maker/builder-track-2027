import os

import requests

CONTACTS_URL = "http://127.0.0.1:8001/contacts"
TOKEN_ENV_VAR = "CONTACT_API_TOKEN"


class MissingTokenError(Exception):
    """Raised when the API token environment variable is not set."""


def get_auth_headers():
    """Build the Authorization header from the environment, never hardcoded."""
    token = os.environ.get(TOKEN_ENV_VAR)

    if not token:
        raise MissingTokenError(
            f"{TOKEN_ENV_VAR} is not set. Export it before running this script."
        )

    return {"Authorization": f"Bearer {token}"}


def fetch_contact(contact_id):
    """Retrieve a contact with an authenticated GET request."""
    response = requests.get(
        f"{CONTACTS_URL}/{contact_id}",
        headers=get_auth_headers(),
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def create_contact(contact):
    """Create a contact with an authenticated POST request."""
    response = requests.post(
        CONTACTS_URL,
        json=contact,
        headers=get_auth_headers(),
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    new_contact = {
        "firstname": "Alex",
        "lastname": "Morgan",
        "email": "alex@example.com",
        "company": "Alpha SaaS",
        "jobtitle": "Head of Revenue Operations",
    }

    try:
        existing = fetch_contact(1)
        print("Fetched:", existing["firstname"], "|", existing["email"])

        created = create_contact(new_contact)
        print("Created with ID:", created["id"])

    except MissingTokenError as error:
        print("Configuration error:", error)

    except requests.exceptions.HTTPError as error:
        print("API error:", error.response.status_code)

    except requests.exceptions.Timeout:
        print("Request timed out.")

    except requests.exceptions.RequestException:
        print("Network failure. Is the local API running on port 8001?")