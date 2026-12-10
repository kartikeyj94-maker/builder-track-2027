
import pytest

from qualification_adapter import (
    evaluate_company_size,
    qualify_company
)


@pytest.mark.parametrize(
    "employees, expected",
    [
        (50, 30),
        (120, 30),
        (500, 30),
        (49, 0),
        (501, 0),
        (1000, 0),
        (-1, None),
        (True, None),
        (120.5, None),
        ("120", None)
    ]
)
def test_exact_employee_count(employees, expected):
    company = {"employee_count": employees}
    assert evaluate_company_size(company) == expected


@pytest.mark.parametrize(
    "size, expected",
    [
        ("51-200", 30),
        ("201-500", 30),
        ("50-500", 30),
        ("11-50", None),
        ("400-600", None),
        ("2-10", 0),
        ("501-1,000", 0),
        ("200-100", None),
        ("unknown", None),
        (None, None)
    ]
)
def test_employee_range(size, expected):
    company = {"employee_range": size}
    assert evaluate_company_size(company) == expected


def test_complete_high_priority_company():
    result = qualify_company(
        {
            "employee_count": 120,
            "country": "United States"
        },
        verified_industry="B2B SaaS",
        hiring_support=True
    )

    assert result["icp_score"] == 100
    assert result["priority"] == "High"
    assert result["missing_evidence"] == []


def test_complete_medium_priority_company():
    result = qualify_company(
        {
            "employee_count": 120,
            "country": "India"
        },
        verified_industry="B2B SaaS",
        hiring_support=False
    )

    assert result["icp_score"] == 60
    assert result["priority"] == "Medium"


def test_complete_low_priority_company():
    result = qualify_company(
        {
            "employee_count": 1000,
            "country": "India"
        },
        verified_industry="Manufacturing",
        hiring_support=False
    )

    assert result["icp_score"] == 0
    assert result["priority"] == "Low"


def test_incomplete_clay_company():
    result = qualify_company({
        "source": "clay",
        "employee_range": "51-200",
        "industry": "Software Development",
        "country": "United States"
    })

    assert result["known_points"] == 50
    assert result["icp_score"] is None
    assert result["priority"] == "Manual Review"
    assert result["missing_evidence"] == [
        "industry", "buying_signal"
    ]


def test_unknown_buying_signal():
    result = qualify_company(
        {
            "employee_count": 120,
            "country": "United States"
        },
        verified_industry="B2B SaaS"
    )

    assert result["known_points"] == 80
    assert result["icp_score"] is None
    assert result["priority"] == "Manual Review"


def test_empty_company():
    result = qualify_company({})

    assert result["known_points"] == 0
    assert result["icp_score"] is None
    assert len(result["missing_evidence"]) == 4


@pytest.mark.parametrize(
    "hiring_support",
    [True, False, None]
)
def test_human_review_and_write_protection(hiring_support):
    result = qualify_company(
        {
            "employee_count": 120,
            "country": "United States"
        },
        verified_industry="B2B SaaS",
        hiring_support=hiring_support
    )

    assert result["requires_human_review"] is True
    assert result["crm_write_allowed"] is False


@pytest.mark.parametrize(
    "size, expected",
    [
        ("1", 0),
        ("10,001+", 0),
        ("501+", 0),
        ("500+", None),
        ("50+", None),
        ("11+", None),
        (" 51-200 ", 30),
        ("1,001-5,000", 0),
        ("-10", None),
        ("", None)
    ]
)
def test_additional_employee_formats(size, expected):
    result = evaluate_company_size({
        "employee_range": size
    })

    assert result == expected


@pytest.mark.parametrize(
    "size",
    [
        "5,0-200",
        "1,,00",
        "51-2,00",
        "50,-500",
        ",100",
        "10,00+",
        "1,00,000",
        "100,"
    ]
)
def test_malformed_comma_grouping(size):
    assert evaluate_company_size({
        "employee_range": size
    }) is None


@pytest.mark.parametrize(
    "industry, country",
    [
        (" B2B SaaS", "United States"),
        ("B2B SaaS ", "United States"),
        ("B2B SaaS", " United States"),
        ("B2B SaaS", "United States "),
        (" B2B SaaS ", " United States ")
    ]
)
def test_whitespace_normalisation(industry, country):
    result = qualify_company(
        {
            "employee_count": 120,
            "country": country
        },
        verified_industry=industry,
        hiring_support=True
    )

    assert result["icp_score"] == 100
    assert result["priority"] == "High"
    assert result["missing_evidence"] == []
