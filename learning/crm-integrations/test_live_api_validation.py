from unittest.mock import Mock

import pytest
import requests

import live_api_validation as live


@pytest.fixture
def mock_connections(monkeypatch):
    company = {
        "id": "123",
        "properties": {
            "name": "Test Company",
            "domain": "test.example",
            "numberofemployees": "280",
            "country": None,
        },
    }

    monkeypatch.setattr(
        live, "get_api_token", lambda: "mock-hubspot"
    )

    monkeypatch.setattr(
        live, "fetch_company",
        lambda company_id, token: company
    )

    monkeypatch.setattr(
        live, "get_clay_token", lambda: "mock-clay"
    )


def test_valid_clay_token(monkeypatch):
    monkeypatch.setattr(
        live.subprocess,
        "check_output",
        lambda *args, **kwargs: "mock-token\n",
    )

    assert live.get_clay_token() == "mock-token"


@pytest.mark.parametrize(
    "token",
    ["", "invalid token", "invalid\ntoken"],
)
def test_invalid_clay_token(monkeypatch, token):
    monkeypatch.setattr(
        live.subprocess,
        "check_output",
        lambda *args, **kwargs: token,
    )

    with pytest.raises(ValueError):
        live.get_clay_token()


def test_clay_request_authentication(monkeypatch):
    response = Mock()
    response.json.return_value = {"balance": 190.6}

    request = Mock(return_value=response)

    monkeypatch.setattr(
        live.requests, "request", request
    )

    result = live.clay_request(
        "GET", "/credits/balance", "mock-token"
    )

    assert result["balance"] == 190.6

    request.assert_called_once_with(
        "GET",
        f"{live.CLAY_BASE_URL}/credits/balance",
        headers={"clay-api-key": "mock-token"},
        json=None,
        timeout=60,
    )

    response.raise_for_status.assert_called_once()


def test_clay_http_error(monkeypatch):
    response = Mock()

    response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("401")
    )

    monkeypatch.setattr(
        live.requests,
        "request",
        Mock(return_value=response),
    )

    with pytest.raises(requests.exceptions.HTTPError):
        live.clay_request(
            "GET", "/credits/balance", "invalid-token"
        )


def test_default_mode_does_not_search(
    monkeypatch, mock_connections
):
    request = Mock(
        return_value={
            "balance": 190.6,
            "action_execution_balance": 484,
        }
    )

    monkeypatch.setattr(
        live, "clay_request", request
    )

    result = live.validate_integrations("123")

    request.assert_called_once_with(
        "GET", "/credits/balance", "mock-clay"
    )

    assert result["hubspot_connected"] is True
    assert result["clay_connected"] is True
    assert result["clay_results"] == []
    assert result["crm_write_allowed"] is False
    assert result["crm_writes_executed"] == 0


def test_opt_in_search_is_bounded(
    monkeypatch, mock_connections
):
    request = Mock(
        side_effect=[
            {
                "balance": 190.6,
                "action_execution_balance": 484,
            },
            {"search_id": "mock-search"},
            {
                "data": [
                    {
                        "name": "Example Software",
                        "domain": "different.example",
                        "size": "201-500",
                        "country": "United States",
                    }
                ]
            },
        ]
    )

    monkeypatch.setattr(
        live, "clay_request", request
    )

    result = live.validate_integrations(
        "123", search_one=True
    )

    request.assert_called_with(
        "POST",
        "/search/query-mode/mock-search/run",
        "mock-clay",
        {"limit": 1},
    )

    assert request.call_count == 3
    assert len(result["clay_results"]) == 1

    preview = result["clay_results"][0][
        "targeted_crm_preview"
    ]

    assert preview["target_status"] == "not_found"
    assert preview["payload"] is None
    assert preview["executed"] is False
    assert result["crm_write_allowed"] is False
    assert result["crm_writes_executed"] == 0