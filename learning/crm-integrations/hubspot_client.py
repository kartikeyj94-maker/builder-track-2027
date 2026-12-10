
import subprocess

import requests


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
