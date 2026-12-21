
import subprocess

import requests

import time


BASE_URL = "https://api.hubapi.com"


def get_api_token():
    """Retrieve the HubSpot token from macOS Keychain."""
    return subprocess.check_output(
        [
            "security", "find-generic-password",
            "-a", "hubspot",
            "-s", "builder-hubspot-api",
            "-w"
        ],
        text=True
    ).strip()


def classify_http_error(status_code):
    """Classify HTTP failures for safe API recovery decisions."""

    if status_code == 401:
        return "authentication_error"

    if status_code == 403:
        return "permission_error"

    if status_code == 404:
        return "not_found"

    if status_code in (400, 422):
        return "invalid_request"

    if status_code == 429:
        return "rate_limited"

    if status_code in (500, 502, 503, 504):
        return "transient_server_error"

    return "unexpected_http_error"


def fetch_company(company_id, token):
    """Retrieve a company from the HubSpot CRM API."""
    response = requests.get(
        f"{BASE_URL}/crm/v3/objects/companies/{company_id}",
        headers={"Authorization": f"Bearer {token}"},
        params={"properties": "name,domain,numberofemployees,country"},
        timeout=15
    )

    response.raise_for_status()
    return response.json()

def fetch_company_with_retry(company_id, token, max_attempts=3, sleep=time.sleep):
    """Retry safe company reads after selected transient failures."""

    if type(max_attempts) is not int or not 1 <= max_attempts <= 5:
        raise ValueError("max_attempts must be between 1 and 5")

    for attempt in range(max_attempts):
        try:
            return fetch_company(company_id, token)

        except requests.exceptions.Timeout:
            if attempt == max_attempts - 1:
                raise

        except requests.exceptions.HTTPError as error:
            status = (
                error.response.status_code
                if error.response is not None
                else None
            )
            category = classify_http_error(status)

            if category != "transient_server_error":
                raise

            if attempt == max_attempts - 1:
                raise

        sleep(2 ** attempt)

def main():
    try:
        token = get_api_token()
        company = fetch_company("477942334654", token)
        properties = company["properties"]

        print("HubSpot connection successful")
        print("Company:", properties.get("name"))
        print("Domain:", properties.get("domain"))
        print("Employees:", properties.get("numberofemployees"))

    except subprocess.CalledProcessError:
        print("Unable to retrieve HubSpot credentials.")

    except requests.exceptions.Timeout:
        print("HubSpot request timed out.")

    except requests.exceptions.HTTPError as error:
        print("HubSpot API error:", error.response.status_code)

    except requests.exceptions.RequestException:
        print("HubSpot connection failed.")


if __name__ == "__main__":
    main()
