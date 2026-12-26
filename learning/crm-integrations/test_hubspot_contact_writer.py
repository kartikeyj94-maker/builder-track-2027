from unittest.mock import Mock

import pytest
import requests
import hubspot_contact_writer as writer


EMAIL = "rahul.python-test@example.com"
TOKEN = "mock-test-token"


@pytest.fixture
def safety_checks(monkeypatch):
    verify = Mock()
    search = Mock(return_value=0)
    api = Mock()

    monkeypatch.setattr(writer, "verify_test_portal", verify)
    monkeypatch.setattr(writer, "find_contact", search)
    monkeypatch.setattr(writer, "api_request", api)

    return verify, search, api


def test_invalid_email(safety_checks):
    verify, search, api = safety_checks

    with pytest.raises(ValueError):
        writer.create_contact("invalid@example.org", TOKEN)

    api.assert_not_called()


def test_duplicate_blocked(safety_checks):
    verify, search, api = safety_checks
    search.return_value = 1

    result = writer.create_contact(EMAIL, TOKEN)

    assert result["status"] == "duplicate_blocked"
    assert result["executed"] is False
    api.assert_not_called()


def test_dry_run(safety_checks):
    verify, search, api = safety_checks

    result = writer.create_contact(EMAIL, TOKEN)

    assert result["status"] == "pending_approval"
    assert result["executed"] is False
    api.assert_not_called()


def test_approval_denied(safety_checks, monkeypatch):
    verify, search, api = safety_checks
    monkeypatch.setattr("builtins.input", lambda _: "NO")

    result = writer.create_contact(EMAIL, TOKEN, execute=True)

    assert result["status"] == "approval_denied"
    assert result["executed"] is False
    api.assert_not_called()


def test_portal_verification_failure(safety_checks):
    verify, search, api = safety_checks
    verify.side_effect = ValueError("Wrong portal")

    with pytest.raises(ValueError):
        writer.create_contact(EMAIL, TOKEN, execute=True)

    search.assert_not_called()
    api.assert_not_called()


def test_duplicate_after_approval(safety_checks, monkeypatch):
    verify, search, api = safety_checks
    search.side_effect = [0, 1]

    monkeypatch.setattr(
        "builtins.input", lambda _: f"CREATE {EMAIL}"
    )

    result = writer.create_contact(EMAIL, TOKEN, execute=True)

    assert result["status"] == "duplicate_blocked"
    api.assert_not_called()


def test_approved_creation(safety_checks, monkeypatch):
    verify, search, api = safety_checks

    monkeypatch.setattr(
        "builtins.input", lambda _: f"CREATE {EMAIL}"
    )

    api.side_effect = [
        {"id": "123"},
        {"id": "123", "properties": {"email": EMAIL}},
    ]

    result = writer.create_contact(EMAIL, TOKEN, execute=True)

    assert result["status"] == "created_and_verified"
    assert result["contact_id"] == "123"
    assert result["executed"] is True
    assert api.call_count == 2


@pytest.mark.parametrize("status", [400, 401, 403, 409, 429, 500])
def test_http_failure(safety_checks, monkeypatch, status):
    verify, search, api = safety_checks

    monkeypatch.setattr(
        "builtins.input", lambda _: f"CREATE {EMAIL}"
    )

    response = requests.Response()
    response.status_code = status

    api.side_effect = requests.exceptions.HTTPError(
        response=response
    )

    with pytest.raises(requests.exceptions.HTTPError):
        writer.create_contact(EMAIL, TOKEN, execute=True)

    assert api.call_count == 1