from unittest.mock import Mock


def fetch_companies(api_client):
    response = api_client.get("/crm/v3/objects/companies")
    response.raise_for_status()
    return response.json()


def test_fetch_companies_success():
    mock_client = Mock()

    mock_client.get.return_value.json.return_value = {
        "results": [
            {"id": "101", "name": "TechNova"},
            {"id": "102", "name": "Acme"}
        ]
    }

    result = fetch_companies(mock_client)

    assert len(result["results"]) == 2
    assert result["results"][0]["name"] == "TechNova"

    mock_client.get.assert_called_once_with(
        "/crm/v3/objects/companies"
    )

import pytest


def test_fetch_companies_auth_failure():
    mock_client = Mock()

    mock_client.get.return_value.raise_for_status.side_effect = (
        PermissionError("401 Unauthorized")
    )

    with pytest.raises(PermissionError):
        fetch_companies(mock_client)

    mock_client.get.return_value.json.assert_not_called()


def test_fetch_companies_timeout():
    mock_client = Mock()

    mock_client.get.side_effect = TimeoutError(
        "API request timed out"
    )

    with pytest.raises(TimeoutError):
        fetch_companies(mock_client)
