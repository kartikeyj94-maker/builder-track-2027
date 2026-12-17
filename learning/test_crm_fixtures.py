import pytest


@pytest.fixture
def sample_deal():
    return {
        "name": "Acme Technologies",
        "amount": 15000,
        "stage": "Qualification",
        "owner": "Sales Team"
    }


@pytest.fixture
def sample_lead():
    return {
        "score": 85,
        "status": "priority",
        "source": "Clay"
    }


def test_deal_amount(sample_deal):
    assert sample_deal["amount"] == 15000


def test_deal_stage(sample_deal):
    assert sample_deal["stage"] == "Qualification"


def test_deal_owner(sample_deal):
    assert sample_deal["owner"] is not None


def test_modify_deal(sample_deal):
    sample_deal["amount"] = 25000
    assert sample_deal["amount"] == 25000


def test_original_deal_unchanged(sample_deal):
    assert sample_deal["amount"] == 15000


def test_lead_score(sample_lead):
    assert sample_lead["score"] == 85


def test_lead_status(sample_lead):
    assert sample_lead["status"] == "priority"


def test_lead_source(sample_lead):
    assert sample_lead["source"] == "Clay"
