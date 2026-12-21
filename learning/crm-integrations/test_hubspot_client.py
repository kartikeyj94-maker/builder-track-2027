
from unittest.mock import patch, Mock

import pytest
import requests

from hubspot_client import (
    fetch_company,
    get_api_token,
    classify_http_error,
    fetch_company_with_retry,
)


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

@pytest.mark.parametrize("status, expected", [
    (401, "authentication_error"),
    (403, "permission_error"),
    (404, "not_found"),
    (400, "invalid_request"),
    (422, "invalid_request"),
    (429, "rate_limited"),
    (500, "transient_server_error"),
    (502, "transient_server_error"),
    (503, "transient_server_error"),
    (504, "transient_server_error"),
    (418, "unexpected_http_error"),
])
def test_classify_http_error(status, expected):
    assert classify_http_error(status) == expected

@patch("hubspot_client.fetch_company")
def test_retry_first_attempt_success(mock_fetch):
    mock_fetch.return_value = {"id": "123"}
    mock_sleep = Mock()

    result = fetch_company_with_retry(
        "123", "fake-test-token", sleep=mock_sleep
    )

    assert result == {"id": "123"}
    mock_fetch.assert_called_once_with("123", "fake-test-token")
    mock_sleep.assert_not_called()

@patch("hubspot_client.fetch_company")
def test_retry_after_timeout(mock_fetch):
    mock_fetch.side_effect = [
        requests.exceptions.Timeout("Timeout"),
        {"id": "123"},
    ]
    mock_sleep = Mock()

    result = fetch_company_with_retry(
        "123", "fake-test-token", sleep=mock_sleep
    )

    assert result == {"id": "123"}
    assert mock_fetch.call_count == 2
    mock_sleep.assert_called_once_with(1)

@patch("hubspot_client.fetch_company")
def test_retry_exhausted(mock_fetch):
    mock_fetch.side_effect = requests.exceptions.Timeout
    mock_sleep = Mock()

    with pytest.raises(requests.exceptions.Timeout):
        fetch_company_with_retry(
            "123", "fake-test-token",
            max_attempts=3,
            sleep=mock_sleep,
        )

    assert mock_fetch.call_count == 3
    assert [
        call.args[0] for call in mock_sleep.call_args_list
    ] == [1, 2]

@patch("hubspot_client.fetch_company")
def test_retry_authentication_failure(mock_fetch):
    response = requests.Response()
    response.status_code = 401

    mock_fetch.side_effect = requests.exceptions.HTTPError(
        response=response
    )
    mock_sleep = Mock()

    with pytest.raises(requests.exceptions.HTTPError):
        fetch_company_with_retry(
            "123", "fake-test-token", sleep=mock_sleep
        )

    mock_fetch.assert_called_once_with("123", "fake-test-token")
    mock_sleep.assert_not_called()

@patch("hubspot_client.fetch_company")
def test_retry_server_error_recovery(mock_fetch):
    response = requests.Response()
    response.status_code = 503

    mock_fetch.side_effect = [
        requests.exceptions.HTTPError(response=response),
        {"id": "123"},
    ]
    mock_sleep = Mock()

    result = fetch_company_with_retry(
        "123", "fake-test-token", sleep=mock_sleep
    )

    assert result == {"id": "123"}
    assert mock_fetch.call_count == 2
    mock_sleep.assert_called_once_with(1)


@patch("hubspot_client.fetch_company")
def test_retry_rate_limit(mock_fetch):
    response = requests.Response()
    response.status_code = 429

    mock_fetch.side_effect = requests.exceptions.HTTPError(
        response=response
    )
    mock_sleep = Mock()

    with pytest.raises(requests.exceptions.HTTPError):
        fetch_company_with_retry(
            "123", "fake-test-token", sleep=mock_sleep
        )

    mock_fetch.assert_called_once_with("123", "fake-test-token")
    mock_sleep.assert_not_called()


@pytest.mark.parametrize("status", [400, 404, 422])
@patch("hubspot_client.fetch_company")
def test_retry_invalid_request(mock_fetch, status):
    response = requests.Response()
    response.status_code = status

    mock_fetch.side_effect = requests.exceptions.HTTPError(
        response=response
    )
    mock_sleep = Mock()

    with pytest.raises(requests.exceptions.HTTPError):
        fetch_company_with_retry(
            "123", "fake-test-token", sleep=mock_sleep
        )

    mock_fetch.assert_called_once_with("123", "fake-test-token")
    mock_sleep.assert_not_called()


@pytest.mark.parametrize("attempts", [0, -1, 6, True, 2.5, "3"])
@patch("hubspot_client.fetch_company")
def test_retry_invalid_max_attempts(mock_fetch, attempts):
    mock_sleep = Mock()

    with pytest.raises(ValueError):
        fetch_company_with_retry(
            "123", "fake-test-token",
            max_attempts=attempts,
            sleep=mock_sleep,
        )

    mock_fetch.assert_not_called()
    mock_sleep.assert_not_called()
