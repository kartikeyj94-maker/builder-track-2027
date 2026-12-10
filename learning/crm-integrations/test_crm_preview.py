
import pytest

from crm_preview import build_crm_preview


def test_complete_qualification():
    result = build_crm_preview({
        "company_name": "Test SaaS",
        "domain": "test.example",
        "icp_score": 100,
        "priority": "High",
        "missing_evidence": []
    })

    assert result["proposed_properties"]["icp_score"] == "100"
    assert result["priority"] == "High"


def test_incomplete_qualification():
    result = build_crm_preview({
        "icp_score": None,
        "priority": "Manual Review",
        "missing_evidence": ["industry", "buying_signal"]
    })

    assert "icp_score" not in result["proposed_properties"]
    assert result["priority"] == "Manual Review"


@pytest.mark.parametrize("score", [0, 50, 80, 100])
def test_valid_score_boundaries(score):
    result = build_crm_preview({
        "icp_score": score,
        "missing_evidence": []
    })

    assert result["proposed_properties"]["icp_score"] == str(score)


@pytest.mark.parametrize(
    "score",
    [-1, 101, True, False, "80", 80.5, None]
)
def test_invalid_scores(score):
    result = build_crm_preview({
        "icp_score": score
    })

    assert "icp_score" not in result["proposed_properties"]


def test_missing_evidence_blocks_score():
    result = build_crm_preview({
        "icp_score": 100,
        "missing_evidence": ["buying_signal"]
    })

    assert "icp_score" not in result["proposed_properties"]


def test_review_status():
    result = build_crm_preview({})

    assert result["proposed_properties"][
        "icp_review_status"
    ] == "Pending Review"


def test_company_identity_preserved():
    result = build_crm_preview({
        "company_name": "Test Company",
        "domain": "test.example"
    })

    assert result["company_name"] == "Test Company"
    assert result["domain"] == "test.example"


def test_write_protection():
    result = build_crm_preview({
        "icp_score": 100,
        "crm_write_allowed": True,
        "executed": True,
        "target_record_verified": True
    })

    assert result["mode"] == "dry_run"
    assert result["crm_write_allowed"] is False
    assert result["executed"] is False
    assert result["target_record_verified"] is False
    assert result["requires_human_approval"] is True


def test_absent_evidence_status():
    result = build_crm_preview({
        "icp_score": 100
    })

    assert "icp_score" not in result["proposed_properties"]


@pytest.mark.parametrize(
    "missing",
    [None, False, 0, "", {}, "unknown"]
)
def test_invalid_evidence_status(missing):
    result = build_crm_preview({
        "icp_score": 100,
        "missing_evidence": missing
    })

    assert "icp_score" not in result["proposed_properties"]
    assert result["missing_evidence"] == [
        "evidence_status_unverified"
    ]


def test_manual_review_blocks_score():
    result = build_crm_preview({
        "icp_score": 100,
        "priority": "Manual Review",
        "missing_evidence": []
    })

    assert "icp_score" not in result["proposed_properties"]


@pytest.mark.parametrize(
    "qualification",
    [None, [], "invalid"]
)
def test_invalid_qualification_input(qualification):
    with pytest.raises(ValueError):
        build_crm_preview(qualification)
