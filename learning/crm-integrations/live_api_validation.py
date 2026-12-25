import argparse
import json
import subprocess

import requests

from hubspot_client import get_api_token, fetch_company
from pipeline import process_company


CLAY_BASE_URL = "https://api.clay.com/public/v0"


def get_clay_token():
    """Retrieve the verified Clay credential from macOS Keychain."""
    token = subprocess.check_output(
        [
            "security",
            "find-generic-password",
            "-a", "clay",
            "-s", "builder-clay-live-rest-api",
            "-w",
        ],
        text=True,
    ).strip()

    if not token or any(c.isspace() for c in token):
        raise ValueError("Invalid Clay credential format.")

    return token


def clay_request(method, path, token, payload=None):
    """Execute an authenticated Clay API request."""
    response = requests.request(
        method,
        f"{CLAY_BASE_URL}{path}",
        headers={"clay-api-key": token},
        json=payload,
        timeout=60,
    )

    response.raise_for_status()
    return response.json()


def validate_integrations(company_id, search_one=False):
    """Validate live connectivity without modifying CRM records."""

    hubspot_company = fetch_company(
        company_id,
        get_api_token(),
    )

    hubspot_result = process_company(
        hubspot_company,
        source="hubspot",
    )

    clay_token = get_clay_token()

    balance = clay_request(
        "GET",
        "/credits/balance",
        clay_token,
    )

    report = {
        "mode": "dry_run",
        "hubspot_connected": True,
        "clay_connected": True,
        "clay_data_credits": balance.get("balance"),
        "clay_action_credits": balance.get(
            "action_execution_balance"
        ),
        "hubspot_result": hubspot_result,
        "clay_results": [],
        "crm_write_allowed": False,
        "crm_writes_executed": 0,
    }

    if search_one:
        search = clay_request(
            "POST",
            "/search/query-mode",
            clay_token,
            {
                "query": (
                    "select from companies where "
                    'industry = "Software Development"'
                )
            },
        )

        results = clay_request(
            "POST",
            f"/search/query-mode/{search['search_id']}/run",
            clay_token,
            {"limit": 1},
        )

        for company in results["data"][:1]:
            report["clay_results"].append(
                process_company(
                    company,
                    source="clay",
                    crm_records=[hubspot_company],
                )
            )

    return report


def main():
    parser = argparse.ArgumentParser(
        description="Read-only GTM API validation."
    )

    parser.add_argument(
        "--company-id",
        required=True,
        help="Authorised HubSpot company ID",
    )

    parser.add_argument(
        "--search-one",
        action="store_true",
        help="Retrieve one Clay company, consuming result quota",
    )

    args = parser.parse_args()

    report = validate_integrations(
        args.company_id,
        search_one=args.search_one,
    )

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()