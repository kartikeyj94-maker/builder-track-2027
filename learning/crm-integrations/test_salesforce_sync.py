from contextlib import closing
from unittest.mock import Mock, patch

import pytest
import requests

from salesforce_client import fetch_records, get_connection
from salesforce_sync import (
    create_database,
    normalize_record,
    record_counts,
    synchronize,
)


ACCOUNT = {
    "Id": "001TEST",
    "Name": "Alpha SaaS",
    "Industry": "Technology",
    "NumberOfEmployees": 150,
    "AnnualRevenue": 0,
}


def api_response(data):
    response = Mock()
    response.status_code = 200
    response.json.return_value = data
    return response


def test_account_mapping():
    result = normalize_record("accounts", ACCOUNT)
    assert result["salesforce_id"] == "001TEST"
    assert result["company_name"] == "Alpha SaaS"
    assert result["employees"] == 150


def test_zero_revenue_preserved():
    result = normalize_record("accounts", ACCOUNT)
    assert result["annual_revenue"] == "0"


def test_missing_fields_preserved():
    result = normalize_record(
        "accounts", {"Id": "001TEST", "Name": "Alpha"}
    )
    assert result["industry"] is None
    assert result["annual_revenue"] is None


def test_missing_id_rejected():
    with pytest.raises(ValueError):
        normalize_record("accounts", {"Name": "Alpha"})


def test_duplicate_prevention():
    with closing(create_database(":memory:")) as db:
        synchronize(db, {"accounts": [ACCOUNT]})
        synchronize(db, {"accounts": [ACCOUNT]})
        assert record_counts(db)["accounts"] == 1


def test_existing_record_updated():
    with closing(create_database(":memory:")) as db:
        synchronize(db, {"accounts": [ACCOUNT]})

        updated = {**ACCOUNT, "NumberOfEmployees": 250}
        synchronize(db, {"accounts": [updated]})

        row = db.execute(
            "SELECT employees FROM accounts"
        ).fetchone()

        assert row["employees"] == 250
        assert record_counts(db)["accounts"] == 1


def test_database_persistence(tmp_path):
    path = tmp_path / "test.sqlite3"

    with closing(create_database(path)) as db:
        synchronize(db, {"accounts": [ACCOUNT]})

    with closing(create_database(path)) as db:
        assert record_counts(db)["accounts"] == 1


def test_transaction_rollback():
    with closing(create_database(":memory:")) as db:
        with pytest.raises(ValueError):
            synchronize(db, {
                "accounts": [ACCOUNT],
                "leads": [{"Company": "Invalid Lead"}],
            })

        assert record_counts(db)["accounts"] == 0


def test_authenticated_query():
    response = api_response({
        "records": [ACCOUNT],
        "done": True,
    })

    with patch("salesforce_client.requests.get",
               return_value=response) as mock_get:

        result = fetch_records(
            "https://example.com",
            "fake-token",
            "SELECT Id FROM Account",
        )

        assert result == [ACCOUNT]
        assert mock_get.call_args.kwargs["headers"] == {
            "Authorization": "Bearer fake-token"
        }


def test_pagination():
    first = api_response({
        "records": [{"Id": "1"}],
        "done": False,
        "nextRecordsUrl": "/services/data/v60.0/query/next",
    })

    second = api_response({
        "records": [{"Id": "2"}],
        "done": True,
    })

    with patch("salesforce_client.requests.get",
               side_effect=[first, second]) as mock_get:

        result = fetch_records(
            "https://example.com", "fake-token", "SELECT Id"
        )

        assert result == [{"Id": "1"}, {"Id": "2"}]
        assert mock_get.call_count == 2


def test_api_timeout():
    with patch("salesforce_client.requests.get",
               side_effect=requests.exceptions.Timeout):

        with pytest.raises(requests.exceptions.Timeout):
            fetch_records(
                "https://example.com", "fake-token", "SELECT Id"
            )


def test_unauthorized_response():
    response = Mock()
    response.status_code = 401
    response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("Unauthorized")
    )

    with patch("salesforce_client.requests.get",
               return_value=response):

        with pytest.raises(requests.exceptions.HTTPError):
            fetch_records(
                "https://example.com", "fake-token", "SELECT Id"
            )


def test_connection_credentials():
    results = [
        {"instanceUrl": "https://example.com"},
        {"accessToken": "fake-token"},
    ]

    with patch("salesforce_client.run_sf",
               side_effect=results):

        assert get_connection() == (
            "https://example.com", "fake-token"
        )