import pytest
import requests
from unittest.mock import patch, Mock

from first_api_call import fetch_user


def test_successful_request():
    with patch("first_api_call.requests.get") as mock_get:
        response = Mock()
        response.json.return_value = {"name": "Test User"}
        mock_get.return_value = response

        result = fetch_user(1)

        assert result["name"] == "Test User"


def test_http_error():
    with patch("first_api_call.requests.get") as mock_get:
        response = Mock()
        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError("404 Not Found")
        )
        mock_get.return_value = response

        with pytest.raises(requests.exceptions.HTTPError):
            fetch_user(999)


def test_timeout():
    with patch("first_api_call.requests.get") as mock_get:
        mock_get.side_effect = requests.exceptions.Timeout

        with pytest.raises(requests.exceptions.Timeout):
            fetch_user(1)


def test_invalid_json():
    with patch("first_api_call.requests.get") as mock_get:
        response = Mock()
        response.json.side_effect = (
            requests.exceptions.JSONDecodeError(
                "Invalid JSON", "", 0
            )
        )
        mock_get.return_value = response

        with pytest.raises(requests.exceptions.JSONDecodeError):
            fetch_user(1)