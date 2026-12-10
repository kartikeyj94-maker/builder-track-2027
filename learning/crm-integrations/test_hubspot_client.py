
from unittest.mock import patch, Mock

import pytest
import requests

from hubspot_client import fetch_company, get_api_token


@patch("hubspot_client.subprocess.check_output")
def test_get_api_token(mock_keychain):
    mock_keychain.return_value = "fake-test-token\n"

    assert get_api_token() == "fake-test-token"


@patch("hubspot_client.requests.get")
def test_fetch_company_success(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = {
        "id": "123",
        "properties": {
            "name": "Test Company",
            "domain": "test.example",
            "numberofemployees": "280"
        }
    }

    mock_get.return_value = mock_response

    result = fetch_company("123", "fake-test-token")

    assert result["properties"]["name"] == "Test Company"
    assert result["properties"]["numberofemployees"] == "280"


@patch("hubspot_client.requests.get")
def test_request_configuration(mock_get):
    fetch_company("123", "fake-test-token")

    mock_get.assert_called_once_with(
        "https://api.hubapi.com/crm/v3/objects/companies/123",
        headers={"Authorization": "Bearer fake-test-token"},
        params={"properties": "name,domain,numberofemployees,country"},
        timeout=15
    )


@pytest.mark.parametrize("status_code", [401, 403, 404, 429, 500])
@patch("hubspot_client.requests.get")
def test_http_errors(mock_get, status_code):
    response = requests.Response()
    response.status_code = status_code

    mock_get.return_value = response

    with pytest.raises(requests.exceptions.HTTPError):
        fetch_company("123", "fake-test-token")


@patch("hubspot_client.requests.get")
def test_timeout(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout

    with pytest.raises(requests.exceptions.Timeout):
        fetch_company("123", "fake-test-token")


@patch("hubspot_client.requests.get")
def test_connection_error(mock_get):
    mock_get.side_effect = requests.exceptions.ConnectionError

    with pytest.raises(requests.exceptions.ConnectionError):
        fetch_company("123", "fake-test-token")
