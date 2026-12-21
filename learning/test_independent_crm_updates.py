import pytest

from independent_crm_updates import safe_property_updates


def test_example_from_brief():
    existing = {"name": "Alpha", "industry": None, "icp_score": 85}
    proposed = {
        "name": "AlphaCloud",
        "industry": "SaaS",
        "icp_score": 100,
        "country": "India",
    }
    assert safe_property_updates(existing, proposed) == {"industry": "SaaS"}


@pytest.mark.parametrize("empty", [None, ""])
def test_fills_empty_existing_value(empty):
    assert safe_property_updates({"city": empty}, {"city": "Delhi"}) == {"city": "Delhi"}


@pytest.mark.parametrize("kept", [0, False, "Alpha"])
def test_preserves_non_empty_existing_value(kept):
    assert safe_property_updates({"field": kept}, {"field": "new"}) == {}


@pytest.mark.parametrize("empty", [None, ""])
def test_ignores_empty_proposed_value(empty):
    assert safe_property_updates({"city": None}, {"city": empty}) == {}


def test_ignores_keys_missing_from_existing():
    assert safe_property_updates({}, {"country": "India"}) == {}


@pytest.mark.parametrize(
    "existing, proposed", [(None, {}), ({}, None), ([], {}), ({}, "text")]
)
def test_rejects_non_dictionary_inputs(existing, proposed):
    with pytest.raises(ValueError):
        safe_property_updates(existing, proposed)


def test_does_not_modify_inputs():
    existing = {"industry": None}
    proposed = {"industry": "SaaS", "country": "India"}
    safe_property_updates(existing, proposed)
    assert existing == {"industry": None}
    assert proposed == {"industry": "SaaS", "country": "India"}