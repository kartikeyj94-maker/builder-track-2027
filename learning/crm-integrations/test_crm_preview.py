
import pytest

from crm_preview import build_crm_preview, find_crm_target, build_targeted_crm_preview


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


def test_unique_crm_target():
    records = [
        {"id": "101", "properties": {"domain": "alpha.example"}},
        {"id": "102", "properties": {"domain": "beta.example"}},
    ]

    result = find_crm_target("alpha.example", records)

    assert result == {"status": "matched", "record_id": "101"}


def test_missing_crm_target():
    result = find_crm_target("alpha.example", [])

    assert result == {"status": "not_found", "record_id": None}


def test_duplicate_crm_target():
    records = [
        {"id": "101", "properties": {"domain": "alpha.example"}},
        {"id": "102", "properties": {"domain": "alpha.example"}},
    ]

    result = find_crm_target("alpha.example", records)

    assert result == {"status": "ambiguous", "record_id": None}

@pytest.mark.parametrize("domain", [
    "ALPHA.EXAMPLE",
    " alpha.example ",
    "Alpha.Example",
])
def test_crm_target_normalisation(domain):
    records = [
        {"id": "101", "properties": {"domain": "alpha.example"}}
    ]

    assert find_crm_target(domain, records) == {
        "status": "matched",
        "record_id": "101",
    }


@pytest.mark.parametrize("domain", [None, "", "   ", 123, False])
def test_crm_target_invalid_domain(domain):
    assert find_crm_target(domain, []) == {
        "status": "invalid_domain",
        "record_id": None,
    }


def test_crm_target_missing_id():
    records = [
        {"properties": {"domain": "alpha.example"}}
    ]

    assert find_crm_target("alpha.example", records) == {
        "status": "invalid_records",
        "record_id": None,
    }


@pytest.mark.parametrize("records", [
    None,
    {},
    [None],
    [{"properties": None}],
])
def test_crm_target_malformed_records(records):
    assert find_crm_target("alpha.example", records) == {
        "status": "invalid_records",
        "record_id": None,
    }

def test_targeted_crm_preview():
    qualification = {
        "domain": "alpha.example",
        "icp_score": 100,
        "priority": "High",
        "missing_evidence": [],
    }

    records = [{
        "id": "101",
        "properties": {
            "domain": "alpha.example",
            "icp_score": None,
            "icp_review_status": None,
        },
    }]

    result = build_targeted_crm_preview(qualification, records)

    assert result["record_id"] == "101"
    assert result["payload"] == {
        "properties": {
            "icp_score": "100",
            "icp_review_status": "Pending Review",
        }
    }
    assert result["crm_write_allowed"] is False
    assert result["executed"] is False


def test_targeted_crm_preview_preserves_existing_data():
    qualification = {
        "domain": "alpha.example",
        "icp_score": 100,
        "priority": "High",
        "missing_evidence": [],
    }

    records = [{
        "id": "101",
        "properties": {
            "domain": "alpha.example",
            "icp_score": "85",
            "icp_review_status": None,
        },
    }]

    result = build_targeted_crm_preview(qualification, records)

    assert result["payload"] == {
        "properties": {
            "icp_review_status": "Pending Review",
        }
    }


def test_targeted_crm_preview_missing_target():
    qualification = {
        "domain": "alpha.example",
        "icp_score": 100,
        "priority": "High",
        "missing_evidence": [],
    }

    result = build_targeted_crm_preview(qualification, [])

    assert result["record_id"] is None
    assert result["payload"] is None
    assert result["crm_write_allowed"] is False

@pytest.mark.parametrize("existing", [
    {},
    {"icp_score": "100", "icp_review_status": "Approved"},
    {"icp_score": "0", "icp_review_status": "Rejected"},
])
def test_targeted_crm_preview_no_safe_changes(existing):
    qualification = {
        "domain": "alpha.example",
        "icp_score": 100,
        "priority": "High",
        "missing_evidence": [],
    }

    records = [{
        "id": "101",
        "properties": {
            "domain": "alpha.example",
            **existing,
        },
    }]

    result = build_targeted_crm_preview(qualification, records)

    assert result["payload"] is None
    assert result["crm_write_allowed"] is False
    assert result["executed"] is False

def test_targeted_crm_preview_incomplete_evidence():
    qualification = {
        "domain": "alpha.example",
        "icp_score": None,
        "priority": "Manual Review",
        "missing_evidence": ["industry"],
    }

    records = [{
        "id": "101",
        "properties": {
            "domain": "alpha.example",
            "icp_score": None,
            "icp_review_status": None,
        },
    }]

    result = build_targeted_crm_preview(qualification, records)

    assert result["payload"] is None
    assert result["crm_write_allowed"] is False


def test_targeted_crm_preview_duplicate_record_ids():
    qualification = {
        "domain": "alpha.example",
        "icp_score": 100,
        "priority": "High",
        "missing_evidence": [],
    }

    records = [
        {"id": "101", "properties": {"domain": "alpha.example"}},
        {"id": "101", "properties": {"domain": "beta.example"}},
    ]

    result = build_targeted_crm_preview(qualification, records)

    assert result["target_status"] == "ambiguous"
    assert result["payload"] is None
    assert result["record_id"] is None
