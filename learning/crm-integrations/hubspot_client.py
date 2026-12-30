from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from math import ceil

import subprocess

import requests

import time

import random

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

MAX_RETRY_AFTER_SECONDS = 60


def retry_after_seconds(value, now):
    """Parse Retry-After as seconds or an HTTP date."""
    if not isinstance(value, str):
        return None

    value = value.strip()

    if value.isascii() and value.isdecimal():
        digits = value.lstrip("0") or "0"

        # Avoid converting extremely large integers.
        if len(digits) > 2:
            return float("inf")

        return int(digits)

    try:
        retry_date = parsedate_to_datetime(value)

        if retry_date.tzinfo is None:
            retry_date = retry_date.replace(tzinfo=timezone.utc)

        seconds = (retry_date - now()).total_seconds()

        return max(0, ceil(seconds))

    except (TypeError, ValueError, OverflowError):
        return None


def fetch_company_with_retry(
    company_id,
    token,
    max_attempts=3,
    sleep=time.sleep,
    jitter=random.random,
    now=lambda: datetime.now(timezone.utc),
):
    """Retry safe company reads with bounded backoff."""

    if type(max_attempts) is not int or not 1 <= max_attempts <= 5:
        raise ValueError("max_attempts must be between 1 and 5")

    for attempt in range(max_attempts):
        delay = None

        try:
            return fetch_company(company_id, token)

        except requests.exceptions.Timeout:
            if attempt == max_attempts - 1:
                raise

        except requests.exceptions.HTTPError as error:
            response = error.response
            status = response.status_code if response is not None else None
            category = classify_http_error(status)

            if category not in (
                "transient_server_error", "rate_limited"
            ):
                raise

            if attempt == max_attempts - 1:
                raise

            if status in (429, 503):
                delay = retry_after_seconds(
                    response.headers.get("Retry-After"), now
                )

                if (
                    delay is not None
                    and delay > MAX_RETRY_AFTER_SECONDS
                ):
                    raise

        if delay is None:
            delay = 2 ** attempt + jitter()

        sleep(delay)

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
