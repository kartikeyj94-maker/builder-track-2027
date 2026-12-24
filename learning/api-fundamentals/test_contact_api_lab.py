import threading
from http.server import HTTPServer
from unittest.mock import patch

import pytest
import requests

import contact_api_lab as client


@pytest.fixture
def api_server(monkeypatch):
    test_token = "fake-pytest-token"

    monkeypatch.setenv("MOCK_CRM_TOKEN", test_token)
    monkeypatch.setenv(client.TOKEN_ENV_VAR, test_token)

    import mock_contact_api

    monkeypatch.setattr(mock_contact_api, "TOKEN", test_token)

    server = HTTPServer(
        ("127.0.0.1", 0),
        mock_contact_api.CRMHandler
    )

    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/contacts"

    monkeypatch.setattr(client, "CONTACTS_URL", url)

    thread = threading.Thread(
        target=server.serve_forever,
        daemon=True
    )
    thread.start()

    try:
        yield url
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_fetch_contact_success(api_server):
    result = client.fetch_contact(1)

    assert result["id"] == 1
    assert result["firstname"] == "Priya"
    assert result["email"] == "priya@example.com"


def test_create_contact_success(api_server):
    contact = {
        "firstname": "Alex",
        "lastname": "Morgan",
        "email": "alex@example.com",
        "company": "Alpha SaaS",
        "jobtitle": "Head of Revenue Operations",
    }

    result = client.create_contact(contact)

    assert result["id"] == 101

    for key, value in contact.items():
        assert result[key] == value


def test_invalid_email(api_server):
    contact = {
        "firstname": "Alex",
        "lastname": "Morgan",
        "email": "not-an-email",
        "company": "Alpha SaaS",
        "jobtitle": "Head of Revenue Operations",
    }

    with pytest.raises(requests.exceptions.HTTPError) as error:
        client.create_contact(contact)

    assert error.value.response.status_code == 400
    assert error.value.response.json()["error"] == "Valid email required"


def test_contact_not_found(api_server):
    with pytest.raises(requests.exceptions.HTTPError) as error:
        client.fetch_contact(999)

    assert error.value.response.status_code == 404
    assert error.value.response.json()["error"] == "Contact not found"


def test_invalid_token(api_server, monkeypatch):
    monkeypatch.setenv(client.TOKEN_ENV_VAR, "wrong-token")

    with pytest.raises(requests.exceptions.HTTPError) as error:
        client.fetch_contact(1)

    assert error.value.response.status_code == 401
    assert error.value.response.json()["error"] == "Unauthorized"


def test_missing_token(monkeypatch):
    monkeypatch.delenv(client.TOKEN_ENV_VAR, raising=False)

    with patch("contact_api_lab.requests.get") as mock_get:
        with pytest.raises(client.MissingTokenError):
            client.fetch_contact(1)

        mock_get.assert_not_called()


def test_request_timeout(monkeypatch):
    monkeypatch.setenv(client.TOKEN_ENV_VAR, "any-token")

    with patch(
        "contact_api_lab.requests.get",
        side_effect=requests.exceptions.Timeout,
    ):
        with pytest.raises(requests.exceptions.Timeout):
            client.fetch_contact(1)


def test_malformed_json(api_server):
    response = requests.post(
        client.CONTACTS_URL,
        data='{"firstname": "Alex", "email": ',
        headers={
            **client.get_auth_headers(),
            "Content-Type": "application/json",
        },
        timeout=10,
    )

    assert response.status_code == 400
    assert response.json()["error"] == "Invalid JSON"