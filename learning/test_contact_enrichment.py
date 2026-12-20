import pytest
from contact_enrichment import normalise_email, is_valid_email, select_email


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
