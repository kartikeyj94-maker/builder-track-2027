import json
import subprocess

import requests


API_VERSION = "v60.0"
ORG_ALIAS = "builder-salesforce"

QUERIES = {
    "accounts": """
        SELECT Id, Name, Industry, NumberOfEmployees, AnnualRevenue
        FROM Account ORDER BY Id LIMIT 100
    """,
    "leads": """
        SELECT Id, Company, Industry, NumberOfEmployees,
               AnnualRevenue, Status
        FROM Lead ORDER BY Id LIMIT 100
    """,
    "opportunities": """
        SELECT Id, AccountId, Name, StageName,
               Amount, CloseDate, IsClosed, IsWon
        FROM Opportunity ORDER BY Id LIMIT 100
    """,
}


def run_sf(*args):
    result = subprocess.run(
        ["sf", *args, "--target-org", ORG_ALIAS, "--json"],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return json.loads(result.stdout)["result"]


def get_connection():
    org = run_sf("org", "display")
    token = run_sf("org", "auth", "show-access-token")

    return org["instanceUrl"], token["accessToken"]


def fetch_records(instance_url, token, query, max_pages=10):
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError("max_pages must be a positive integer")

    records = []
    base_url = instance_url.rstrip("/")
    path = f"/services/data/{API_VERSION}/query"
    params = {"q": query}

    for _ in range(max_pages):
        response = requests.get(
            base_url + path,
            headers={"Authorization": f"Bearer {token}"},
            params=params,
            timeout=15,
            allow_redirects=False,
        )

        response.raise_for_status()

        if response.status_code != 200:
            raise RuntimeError("Unexpected API response")

        data = response.json()
        records.extend(data["records"])

        if data["done"]:
            return records

        path = data["nextRecordsUrl"]

        if not path.startswith(
            f"/services/data/{API_VERSION}/query/"
        ):
            raise ValueError("Unexpected pagination URL")

        params = None

    raise RuntimeError("Pagination limit exceeded")


def main():
    instance_url, token = get_connection()

    print("SALESFORCE REST API EXTRACTION")
    print("=" * 40)

    for object_type, query in QUERIES.items():
        records = fetch_records(instance_url, token, query)
        print(f"{object_type}: {len(records)} records retrieved")


if __name__ == "__main__":
    main()