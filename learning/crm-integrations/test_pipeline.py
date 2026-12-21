
import pytest

from pipeline import process_company, main


def test_complete_clay_pipeline():
    result = process_company(
        {
            "name": "Alpha Demo",
            "domain": "alpha.example",
            "size": "51-200",
            "country": "United States"
        },
        source="clay",
        verified_industry="B2B SaaS",
        hiring_support=True
    )

    assert result["company"]["source"] == "clay"
    assert result["qualification"]["icp_score"] == 100
    assert result["qualification"]["priority"] == "High"
    assert result["crm_preview"]["proposed_properties"][
        "icp_score"
    ] == "100"


def test_incomplete_clay_pipeline():
    result = process_company(
        {
            "name": "Beta Demo",
            "size": "201-500",
            "country": "United States"
        },
        source="clay"
    )

    assert result["qualification"]["known_points"] == 50
    assert result["qualification"]["icp_score"] is None
    assert result["qualification"]["priority"] == "Manual Review"
    assert "icp_score" not in result["crm_preview"][
        "proposed_properties"
    ]


def test_low_priority_pipeline():
    result = process_company(
        {
            "name": "Gamma Demo",
            "size": "501-1,000",
            "country": "India"
        },
        source="clay",
        verified_industry="Manufacturing",
        hiring_support=False
    )

    assert result["qualification"]["icp_score"] == 0
    assert result["qualification"]["priority"] == "Low"


def test_hubspot_pipeline():
    result = process_company(
        {
            "id": "123",
            "properties": {
                "name": "HubSpot Demo",
                "domain": "hubspot-demo.example",
                "numberofemployees": "280"
            }
        },
        source="hubspot"
    )

    assert result["company"]["employee_count"] == 280
    assert result["qualification"]["known_points"] == 30
    assert result["qualification"]["priority"] == "Manual Review"
    assert result["qualification"]["icp_score"] is None


def test_unsupported_source():
    with pytest.raises(ValueError, match="Unsupported"):
        process_company({}, source="unknown")


@pytest.mark.parametrize("source", ["clay", "hubspot"])
def test_empty_company_pipeline(source):
    result = process_company({}, source=source)

    assert result["qualification"]["icp_score"] is None
    assert result["qualification"]["priority"] == "Manual Review"


@pytest.mark.parametrize("source", ["clay", "hubspot"])
def test_pipeline_write_protection(source):
    result = process_company({}, source=source)

    preview = result["crm_preview"]

    assert preview["mode"] == "dry_run"
    assert preview["executed"] is False
    assert preview["crm_write_allowed"] is False
    assert preview["requires_human_approval"] is True
    assert preview["target_record_verified"] is False


def test_demo_execution(capsys):
    main()

    output = capsys.readouterr().out

    assert "Companies processed: 3" in output
    assert "CRM writes executed: 0" in output
    assert "Priority: High" in output
    assert "Priority: Manual Review" in output
    assert "Priority: Low" in output

def test_complete_hubspot_pipeline():
    result = process_company(
        {
            "id": "123",
            "properties": {
                "name": "HubSpot Demo",
                "domain": "hubspot-demo.example",
                "numberofemployees": "280",
                "country": "United States"
            }
        },
        source="hubspot",
        verified_industry="B2B SaaS",
        hiring_support=True
    )

    qualification = result["qualification"]

    assert qualification["icp_score"] == 100
    assert qualification["priority"] == "High"
    assert qualification["missing_evidence"] == []
    assert qualification["score_components"]["geography"] == 20

    assert result["crm_preview"]["crm_write_allowed"] is False

@pytest.mark.parametrize("records, expected_status", [
    (
        [{
            "id": "101",
            "properties": {
                "domain": "alpha.example",
                "icp_score": None,
                "icp_review_status": None,
            },
        }],
        "matched",
    ),
    ([], "not_found"),
    (
        [
            {"id": "101", "properties": {"domain": "alpha.example"}},
            {"id": "102", "properties": {"domain": "alpha.example"}},
        ],
        "ambiguous",
    ),
])
def test_targeted_clay_pipeline(records, expected_status):
    result = process_company(
        {
            "name": "Alpha Demo",
            "domain": "alpha.example",
            "size": "51-200",
            "country": "United States",
        },
        source="clay",
        verified_industry="B2B SaaS",
        hiring_support=True,
        crm_records=records,
    )

    preview = result["targeted_crm_preview"]

    assert preview["target_status"] == expected_status
    assert preview["crm_write_allowed"] is False
    assert preview["executed"] is False

    if expected_status == "matched":
        assert preview["payload"]["properties"]["icp_score"] == "100"
    else:
        assert preview["payload"] is None
