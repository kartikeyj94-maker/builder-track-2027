import pytest

from review_decision import resolve_review_decision


@pytest.fixture
def preview():
    return {"status": "approved_preview"}


@pytest.fixture
def qualification():
    return {
        "missing_evidence": [],
        "icp_score": 85,
    }


def test_approve_complete_record(preview, qualification):
    assert resolve_review_decision(
        "pending_qualification_review",
        "approve",
        preview,
        qualification,
    ) == "approved_for_preview"


def test_reject_record(preview, qualification):
    assert resolve_review_decision(
        "pending_company_evidence",
        "reject",
        preview,
        qualification,
    ) == "rejected"


def test_hold_record(preview, qualification):
    assert resolve_review_decision(
        "pending_company_evidence",
        "hold",
        preview,
        qualification,
    ) == "held"


def test_missing_contact_approval(preview, qualification):
    preview["status"] = "pending_review"

    with pytest.raises(ValueError, match="Contact approval"):
        resolve_review_decision(
            "pending_contact_approval",
            "approve",
            preview,
            qualification,
        )


def test_missing_company_evidence(preview, qualification):
    qualification["missing_evidence"] = ["industry"]
    qualification["icp_score"] = None

    with pytest.raises(ValueError, match="company evidence"):
        resolve_review_decision(
            "pending_company_evidence",
            "approve",
            preview,
            qualification,
        )


@pytest.mark.parametrize("decision", ["approve", "reject", "hold"])
def test_blocked_contact(decision, preview, qualification):
    preview["status"] = "blocked_unverified_email"

    with pytest.raises(ValueError, match="Contact is blocked"):
        resolve_review_decision(
            "pending_qualification_review",
            decision,
            preview,
            qualification,
        )


@pytest.mark.parametrize(
    "status", ["rejected", "approved_for_preview"]
)
def test_closed_record(status, preview, qualification):
    with pytest.raises(ValueError, match="not open"):
        resolve_review_decision(
            status,
            "approve",
            preview,
            qualification,
        )


def test_invalid_decision(preview, qualification):
    with pytest.raises(ValueError, match="Invalid review decision"):
        resolve_review_decision(
            "pending_qualification_review",
            "delete",
            preview,
            qualification,
        )


def test_approve_held_record(preview, qualification):
    assert resolve_review_decision(
        "held",
        "approve",
        preview,
        qualification,
    ) == "approved_for_preview"


@pytest.mark.parametrize("score", [None, True, "85", 85.5])
def test_invalid_score(score, preview, qualification):
    qualification["icp_score"] = score

    with pytest.raises(ValueError, match="company evidence"):
        resolve_review_decision(
            "pending_qualification_review",
            "approve",
            preview,
            qualification,
        )