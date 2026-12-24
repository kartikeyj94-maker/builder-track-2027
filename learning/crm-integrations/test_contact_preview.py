import pytest

from contact_preview import (
    map_clay_contact,
    build_contact_preview,
)


@pytest.fixture
def contact():
    return {
        "First Name": " Rahul ",
        "Last Name": " Mehta ",
        "Work Email": " RAHUL@EXAMPLE.COM ",
        "Company Name": " Delhi SaaS Demo ",
        "Job Title": " Head of Growth ",
        "Email Verified": True,
        "Human Approved": False
    }


def test_contact_mapping(contact):
    result = map_clay_contact(contact)

    assert result == {
        "properties": {
            "firstname": "Rahul",
            "lastname": "Mehta",
            "email": "rahul@example.com",
            "company": "Delhi SaaS Demo",
            "jobtitle": "Head of Growth"
        }
    }


@pytest.mark.parametrize("email", [
    None,
    "",
    "invalid-email",
    "rahul@@example.com",
    "rahul @example.com"
])
def test_invalid_email(contact, email):
    contact["Work Email"] = email

    with pytest.raises(ValueError):
        map_clay_contact(contact)


@pytest.mark.parametrize(
    "verified, approved, expected",
    [
        (True, False, "pending_review"),
        (True, True, "approved_preview"),
        (False, False, "blocked_unverified_email"),
        (False, True, "blocked_unverified_email"),
        ("True", True, "blocked_unverified_email"),
        (True, "True", "pending_review"),
        (None, True, "blocked_unverified_email"),
        (True, None, "pending_review")
    ]
)
def test_approval_gate(
    contact, verified, approved, expected
):
    contact["Email Verified"] = verified
    contact["Human Approved"] = approved

    result = build_contact_preview(contact)

    assert result["status"] == expected
    assert result["crm_write_allowed"] is False
    assert result["executed"] is False
    assert result["mode"] == "dry_run"

    if expected == "blocked_unverified_email":
        assert result["payload"] is None
    else:
        assert result["payload"] is not None


def test_invalid_record():
    with pytest.raises(ValueError):
        map_clay_contact(None)


def test_missing_field(contact):
    del contact["First Name"]

    with pytest.raises(ValueError):
        map_clay_contact(contact)


def test_non_string_field(contact):
    contact["Company Name"] = 123

    with pytest.raises(ValueError):
        map_clay_contact(contact)
