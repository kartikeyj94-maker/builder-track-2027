
import json
import subprocess



class ClayClientError(Exception):
    """Raised when a Clay CLI operation fails."""


def run_clay_command(*args):
    """Execute a Clay CLI command and return parsed JSON."""

    try:
        result = subprocess.run(
            ["clay", *args],
            capture_output=True,
            text=True,
            check=True,
            timeout=30
        )

    except FileNotFoundError:
        raise ClayClientError(
            "Clay CLI is not installed or not on PATH."
        ) from None

    except subprocess.TimeoutExpired:
        raise ClayClientError(
            "Clay request timed out."
        ) from None

    except subprocess.CalledProcessError as error:
        messages = {
            1: "Clay operation failed or quota exceeded.",
            2: "Invalid Clay request.",
            3: "Clay authentication or permission error.",
            4: "Clay rate limit exceeded.",
            5: "Clay network error.",
            6: "Clay resource not found."
        }

        raise ClayClientError(
            messages.get(error.returncode, "Clay command failed.")
        ) from None

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        raise ClayClientError(
            "Clay returned invalid JSON."
        ) from None

    if not isinstance(data, dict):
        raise ClayClientError(
            "Unexpected Clay response format."
        )

    return data

def get_workspace():
    """Retrieve the authenticated Clay workspace."""
    return run_clay_command("whoami")["workspace"]


def list_workbooks():
    """Retrieve existing Clay workbooks."""
    return run_clay_command("workbooks", "list")


def list_tables():
    """Retrieve existing Clay tables."""
    return run_clay_command("tables", "list")


def create_company_search(query):
    """Create a company search and return its ID."""
    result = run_clay_command(
        "searches",
        "query-mode",
        "create",
        "--query",
        query
    )

    return result["searchId"]


def fetch_search_results(search_id, limit=3):
    """Retrieve a bounded page of Clay search results."""

    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50")

    return run_clay_command(
        "searches",
        "query-mode",
        "run",
        search_id,
        "--limit",
        str(limit)
    )

if __name__ == "__main__":
    workspace = get_workspace()

    print("Clay connection successful")
    print("Workspace:", workspace["name"])
    print("Workspace ID:", workspace["id"])
