import pytest
from csv_lead_reader import classify_lead


def test_priority_boundary():
    assert classify_lead(80) == "priority"


def test_review_boundary():
    assert classify_lead(50) == "manual_review"


def test_below_review_boundary():
    assert classify_lead(49) == "disqualified"


def test_invalid_score_raises_value_error():
    with pytest.raises(ValueError):
        classify_lead(105)
