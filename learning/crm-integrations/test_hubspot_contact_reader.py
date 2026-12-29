from unittest.mock import Mock, patch

import pytest
import requests

import hubspot_contact_reader as reader

DUMMY_TOKEN = "test-token-not-real"
CONTACT = {
    "id": reader.CONTACT_ID,
    "properties": {
        "firstname": "Priya",
        "lastname": "Sharma",
        "email": "priya@example.com",
        "company": "Alpha SaaS",
        "jobtitle": "Head of RevOps",
        "lifecyclestage": "lead",
    },
}


def make_response(status_code=200, payload=None):
    """Build a fake requests response. Error codes raise HTTPError like the real thing."""
    response = Mock()
    response.status_code = status_code
    response.json.return_value = payload
    if status_code >= 400:
        response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            response=response
        )
    return response


@pytest.fixture
def token_env(monkeypatch):
    monkeypatch.setenv(reader.TOKEN_ENV_VAR, DUMMY_TOKEN)


def test_successful_retrieval():
    with patch("hubspot_contact_reader.requests.get",
               return_value=make_response(200, CONTACT)):
        contact = reader.fetch_contact(reader.CONTACT_ID, DUMMY_TOKEN)

    assert contact == CONTACT


def test_request_configuration():
    with patch("hubspot_contact_reader.requests.get",
               return_value=make_response(200, CONTACT)) as mock_get:
        reader.fetch_contact(reader.CONTACT_ID, DUMMY_TOKEN)

    mock_get.assert_called_once_with(
        f"{reader.BASE_URL}/{reader.CONTACT_ID}",
        headers={"Authorization": f"Bearer {DUMMY_TOKEN}"},
        params={"properties": "firstname,lastname,email,company,jobtitle,lifecyclestage"},
        timeout=15,
    )


@pytest.mark.parametrize("status, message", [
    (401, "Authentication failed"),
    (403, "Insufficient permissions"),
    (404, "Contact not found"),
])
def test_http_errors_are_handled(token_env, capsys, status, message):
    with patch("hubspot_contact_reader.requests.get",
               return_value=make_response(status)):
        reader.main()

    output = capsys.readouterr().out
    assert message in output
    assert DUMMY_TOKEN not in output


@pytest.mark.parametrize("status", [401, 403, 404])
def test_http_errors_raise_from_fetch(status):
    with patch("hubspot_contact_reader.requests.get",
               return_value=make_response(status)):
        with pytest.raises(requests.exceptions.HTTPError) as error:
            reader.fetch_contact(reader.CONTACT_ID, DUMMY_TOKEN)

    assert error.value.response.status_code == status


def test_timeout_is_handled(token_env, capsys):
    with patch("hubspot_contact_reader.requests.get",
               side_effect=requests.exceptions.Timeout):
        reader.main()

    assert "timed out" in capsys.readouterr().out


def test_missing_environment_variable(monkeypatch):
    monkeypatch.delenv(reader.TOKEN_ENV_VAR, raising=False)

    with pytest.raises(reader.MissingTokenError):
        reader.get_token()


def test_mismatched_contact_id():
    wrong = {**CONTACT, "id": "999"}

    with patch("hubspot_contact_reader.requests.get",
               return_value=make_response(200, wrong)):
        with pytest.raises(ValueError):
            reader.fetch_contact(reader.CONTACT_ID, DUMMY_TOKEN)

def test_connection_failure(token_env, capsys):
    with patch(
        "hubspot_contact_reader.requests.get",
        side_effect=requests.exceptions.ConnectionError,
    ):
        reader.main()

    assert "HubSpot connection failed" in capsys.readouterr().out