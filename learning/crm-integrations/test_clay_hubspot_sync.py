import csv
from unittest.mock import patch

import pytest
import requests

import clay_hubspot_sync as sync


EMAIL = "ananya.sync-test@example.com"
TOKEN = "synthetic-test-token"

HEADERS = [
    "First Name",
    "Last Name",
    "Work Email",
    "Company Name",
    "Job Title",
    "Email Verified",
    "Human Approved",
]


def make_csv(tmp_path, rows):
    path = tmp_path / "contacts.csv"

    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(HEADERS)
        writer.writerows(rows)

    return path


def test_row(email=EMAIL, verified="true", approved="true"):
    return [
        "Ananya",
        "Sync Test",
        email,
        "Merivanta Systems - TEST",
        "Head of Growth",
        verified,
        approved,
    ]


# Prevent pytest from collecting this data helper.
test_row.__test__ = False


@pytest.fixture
def report(tmp_path):
    path = make_csv(tmp_path, [test_row()])
    result = sync.preview_sync(path)
    result["results"][0]["sync_status"] = (
        "pending_write_approval"
    )
    return result


@pytest.mark.parametrize(
    "value, expected",
    [
        ("true", True),
        ("false", False),
        (" TRUE ", True),
        ("FALSE", False),
    ],
)
def test_boolean_conversion(value, expected):
    assert sync.parse_boolean(value) is expected


@pytest.mark.parametrize("value", ["yes", "1", "", None])
def test_invalid_boolean(value):
    with pytest.raises(ValueError):
        sync.parse_boolean(value)


def test_invalid_headers(tmp_path):
    path = tmp_path / "invalid.csv"
    path.write_text("Name,Email\nTest,test@example.com\n")

    with pytest.raises(ValueError):
        sync.load_clay_contacts(path)


def test_malformed_row(tmp_path):
    path = make_csv(tmp_path, [["Ananya"]])

    with pytest.raises(ValueError):
        sync.load_clay_contacts(path)


def test_batch_limit(tmp_path):
    path = make_csv(tmp_path, [test_row()] * 51)

    with pytest.raises(ValueError):
        sync.load_clay_contacts(path)


def test_dry_run(tmp_path):
    path = make_csv(tmp_path, [test_row()])

    with patch.object(sync, "api_request") as api:
        report = sync.preview_sync(path)

    api.assert_not_called()
    assert report["records_processed"] == 1
    assert report["crm_writes_executed"] == 0


def test_unverified_contact(tmp_path):
    path = make_csv(
        tmp_path,
        [test_row(verified="false")],
    )

    report = sync.preview_sync(path)

    assert report["results"][0]["preview"]["status"] == (
        "blocked_unverified_email"
    )


def test_duplicate_in_batch(tmp_path):
    path = make_csv(tmp_path, [test_row(), test_row()])

    report = sync.preview_sync(path)

    with patch.object(sync, "verify_test_portal"):
        with patch.object(sync, "find_contact") as search:
            report = sync.check_hubspot_duplicates(
                report, TOKEN
            )

    search.assert_not_called()

    assert all(
        result["sync_status"] == "duplicate_in_batch"
        for result in report["results"]
    )


def test_existing_crm_duplicate(report):
    with patch.object(sync, "verify_test_portal"):
        with patch.object(
            sync, "find_contact", return_value=1
        ):
            result = sync.check_hubspot_duplicates(
                report, TOKEN
            )

    assert result["results"][0]["sync_status"] == (
        "duplicate_blocked"
    )


def test_non_test_email(report):
    with pytest.raises(ValueError):
        sync.execute_one_contact(
            report, TOKEN, "other@example.com"
        )


def test_modified_payload_blocked(report):
    report["results"][0]["preview"]["payload"][
        "properties"
    ]["company"] = "Unexpected Company"

    with pytest.raises(ValueError):
        sync.execute_one_contact(report, TOKEN, EMAIL)


def test_approval_denied(report):
    with patch("builtins.input", return_value="NO"):
        with patch.object(sync, "api_request") as api:
            result = sync.execute_one_contact(
                report, TOKEN, EMAIL
            )

    api.assert_not_called()
    assert result["status"] == "approval_denied"


def test_duplicate_after_approval(report):
    with patch("builtins.input",
               return_value=f"CREATE {EMAIL}"):
        with patch.object(sync, "verify_test_portal"):
            with patch.object(
                sync, "find_contact", return_value=1
            ):
                with patch.object(sync, "api_request") as api:
                    result = sync.execute_one_contact(
                        report, TOKEN, EMAIL
                    )

    api.assert_not_called()
    assert result["status"] == "duplicate_blocked"


def test_successful_creation(report):
    properties = report["results"][0]["preview"][
        "payload"
    ]["properties"]

    responses = [
        {"id": "123"},
        {"id": "123", "properties": properties},
    ]

    with patch("builtins.input",
               return_value=f"CREATE {EMAIL}"):
        with patch.object(sync, "verify_test_portal"):
            with patch.object(
                sync, "find_contact", return_value=0
            ):
                with patch.object(
                    sync,
                    "api_request",
                    side_effect=responses,
                ) as api:
                    result = sync.execute_one_contact(
                        report, TOKEN, EMAIL
                    )

    assert result["status"] == "created_and_verified"
    assert result["executed"] is True
    assert api.call_count == 2


def test_timeout_no_automatic_retry(report):
    with patch("builtins.input",
               return_value=f"CREATE {EMAIL}"):
        with patch.object(sync, "verify_test_portal"):
            with patch.object(
                sync, "find_contact", return_value=0
            ):
                with patch.object(
                    sync,
                    "api_request",
                    side_effect=requests.exceptions.Timeout,
                ) as api:
                    result = sync.execute_one_contact(
                        report, TOKEN, EMAIL
                    )

    assert api.call_count == 1
    assert result["status"] == "write_outcome_unknown"
    assert result["executed"] is None
    assert result["requires_reconciliation"] is True


def test_readback_mismatch(report):
    responses = [
        {"id": "123"},
        {"id": "123", "properties": {"email": "wrong@example.com"}},
    ]

    with patch("builtins.input",
               return_value=f"CREATE {EMAIL}"):
        with patch.object(sync, "verify_test_portal"):
            with patch.object(
                sync, "find_contact", return_value=0
            ):
                with patch.object(
                    sync,
                    "api_request",
                    side_effect=responses,
                ) as api:
                    result = sync.execute_one_contact(
                        report, TOKEN, EMAIL
                    )

    assert api.call_count == 2
    assert result["status"] == "write_outcome_unknown"
    assert result["requires_reconciliation"] is True