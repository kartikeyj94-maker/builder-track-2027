import pytest
from unittest.mock import Mock
from contact_enrichment import (
    normalise_email,
    is_valid_email,
    select_email,
    enrich_contact,
)


@pytest.mark.parametrize("value, expected", [
    ("alex@acme.com", True),
    ("invalid-email", False),
    ("alex@@acme.com", False),
    ("@acme.com", False),
    ("alex@acme", False),
    ("alex@.com", False),
    ("alex@acme.", False),
    ("alex smith@acme.com", False),
    (None, False),
    (" Alex@Acme.CO.UK ", True),
    ("alex@acme..com", False),
])
def test_is_valid_email(value, expected):
    assert is_valid_email(value) is expected


@pytest.mark.parametrize("value, expected", [
    (" ALEX@ACME.COM ", "alex@acme.com"),
    ("N/A", None),
    ("   ", None),
    ("Unknown", None),
    (None, None),
    (123, None),
    ("TBD", None),
    ("", None),
    ("n/a", None),
    (True, None),
])
def test_normalise_email(value, expected):
    assert normalise_email(value) == expected


@pytest.mark.parametrize("provider_a, provider_b, eligible, expected", [
    ("alex@acme.com", "bob@acme.com", True,
     {"email": "alex@acme.com", "source": "Provider A", "status": "Format validated"}),

    ("N/A", "bob@acme.com", True,
     {"email": "bob@acme.com", "source": "Provider B", "status": "Format validated"}),

    ("invalid-email", "N/A", True,
     {"email": None, "source": None, "status": "Needs research"}),

    ("alex@acme.com", "N/A", False,
     {"email": None, "source": None, "status": "Not eligible"}),

    (None, None, True,
     {"email": None, "source": None, "status": "Needs research"}),

    ("ALEX@ACME.COM", "N/A", True,
     {"email": "alex@acme.com", "source": "Provider A", "status": "Format validated"}),

    ("alex@acme.com", "N/A", "True",
     {"email": None, "source": None, "status": "Not eligible"}),

    ("alex@acme.com", "N/A", 1,
     {"email": None, "source": None, "status": "Not eligible"}),
])
def test_select_email(provider_a, provider_b, eligible, expected):
    assert select_email(provider_a, provider_b, eligible) == expected


def test_enrich_contact_provider_a_success():
    fetch_a = Mock(return_value="alex@acme.example")
    fetch_b = Mock(return_value="bob@acme.example")

    result = enrich_contact(fetch_a, fetch_b, True)

    assert result == {
        "email": "alex@acme.example",
        "source": "Provider A",
        "status": "Format validated",
    }
    fetch_a.assert_called_once_with()
    fetch_b.assert_not_called()


def test_enrich_contact_provider_b_fallback():
    fetch_a = Mock(return_value="invalid-email")
    fetch_b = Mock(return_value="bob@acme.example")

    result = enrich_contact(fetch_a, fetch_b, True)

    assert result == {
        "email": "bob@acme.example",
        "source": "Provider B",
        "status": "Format validated",
    }
    fetch_a.assert_called_once_with()
    fetch_b.assert_called_once_with()


def test_enrich_contact_ineligible():
    fetch_a = Mock(return_value="alex@acme.example")
    fetch_b = Mock(return_value="bob@acme.example")

    result = enrich_contact(fetch_a, fetch_b, False)

    assert result == {
        "email": None,
        "source": None,
        "status": "Not eligible",
    }
    fetch_a.assert_not_called()
    fetch_b.assert_not_called()


def test_enrich_contact_both_providers_invalid():
    fetch_a = Mock(return_value="invalid-email")
    fetch_b = Mock(return_value="N/A")

    result = enrich_contact(fetch_a, fetch_b, True)

    assert result == {
        "email": None,
        "source": None,
        "status": "Needs research",
    }
    fetch_a.assert_called_once_with()
    fetch_b.assert_called_once_with()


@pytest.mark.parametrize("eligible", [1, "True", None, "False"])
def test_enrich_contact_invalid_eligibility(eligible):
    fetch_a = Mock(return_value="alex@acme.example")
    fetch_b = Mock(return_value="bob@acme.example")

    result = enrich_contact(fetch_a, fetch_b, eligible)

    assert result == {
        "email": None,
        "source": None,
        "status": "Not eligible",
    }
    fetch_a.assert_not_called()
    fetch_b.assert_not_called()


def test_enrich_contact_normalises_fallback():
    fetch_a = Mock(return_value=None)
    fetch_b = Mock(return_value=" BOB@ACME.EXAMPLE ")

    result = enrich_contact(fetch_a, fetch_b, True)

    assert result == {
        "email": "bob@acme.example",
        "source": "Provider B",
        "status": "Format validated",
    }
    fetch_a.assert_called_once_with()
    fetch_b.assert_called_once_with()
def test_enrich_contact_timeout_fallback():
    fetch_a = Mock(side_effect=TimeoutError("API timeout"))
    fetch_b = Mock(return_value="bob@acme.example")

    result = enrich_contact(fetch_a, fetch_b, True)

    assert result == {
        "email": "bob@acme.example",
        "source": "Provider B",
        "status": "Format validated",
        "errors": ["Provider A: timeout"],
    }

    fetch_a.assert_called_once_with()
    fetch_b.assert_called_once_with()

def test_enrich_contact_both_providers_timeout():
    fetch_a = Mock(side_effect=TimeoutError("A timeout"))
    fetch_b = Mock(side_effect=TimeoutError("B timeout"))

    result = enrich_contact(fetch_a, fetch_b, True)

    assert result == {
        "email": None,
        "source": None,
        "status": "Enrichment failed",
        "errors": [
            "Provider A: timeout",
            "Provider B: timeout",
        ],
    }

    fetch_a.assert_called_once_with()
    fetch_b.assert_called_once_with()

def test_enrich_contact_timeout_then_invalid():
    fetch_a = Mock(side_effect=TimeoutError("A timeout"))
    fetch_b = Mock(return_value="N/A")

    result = enrich_contact(fetch_a, fetch_b, True)

    assert result == {
        "email": None,
        "source": None,
        "status": "Enrichment failed",
        "errors": ["Provider A: timeout"],
    }

    fetch_a.assert_called_once_with()
    fetch_b.assert_called_once_with()

def test_enrich_contact_unexpected_error():
    fetch_a = Mock(side_effect=ValueError("Unexpected error"))
    fetch_b = Mock(return_value="bob@acme.example")

    with pytest.raises(ValueError, match="Unexpected error"):
        enrich_contact(fetch_a, fetch_b, True)

    fetch_a.assert_called_once_with()
    fetch_b.assert_not_called()
