import pytest

from csv_lead_reader import (
    classify_lead,
    deduplicate_leads,
    validate_leads,
)


def test_unicode_company_names_are_duplicates():
    leads = [
        {"company": "Straße GmbH", "score": 70},
        {"company": "STRASSE GMBH", "score": 90},
    ]

    result = deduplicate_leads(leads, "highest")

    assert result == [{"company": "STRASSE GMBH", "score": 90}]


def test_custom_thresholds_change_classification():
    assert classify_lead(75) == "manual_review"
    assert classify_lead(75, priority_threshold=70, review_threshold=40) == "priority"


def test_nan_priority_threshold_raises_on_empty_dataset():
    with pytest.raises(ValueError):
        validate_leads([], priority_threshold=float("nan"))