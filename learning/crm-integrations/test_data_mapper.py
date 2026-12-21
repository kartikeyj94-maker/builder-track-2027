
import pytest

from data_mapper import map_hubspot_company


def test_valid_company():
    company = {
        "id": "123",
        "properties": {
            "name": "Test Company",
            "domain": "test.example",
            "numberofemployees": "280",
            "country": "United States"
        }
    }

    assert map_hubspot_company(company) == {
        "source": "hubspot",
        "company_id": "123",
        "company_name": "Test Company",
        "domain": "test.example",
        "employee_count": 280,
        "country": "United States"
    }


@pytest.mark.parametrize(
    "raw_value, expected",
    [
        ("50", 50),
        ("500", 500),
        ("0", 0),
        ("-10", None),
        ("unknown", None),
        ("", None),
        (None, None)
    ]
)
def test_employee_count(raw_value, expected):
    company = {
        "properties": {
            "numberofemployees": raw_value
        }
    }

    result = map_hubspot_company(company)

    assert result["employee_count"] == expected


def test_missing_properties():
    result = map_hubspot_company({"id": "123"})

    assert result["company_id"] == "123"
    assert result["company_name"] is None
    assert result["domain"] is None
    assert result["employee_count"] is None


def test_empty_company():
    result = map_hubspot_company({})

    assert result["company_id"] is None
    assert result["employee_count"] is None
    assert result["source"] == "hubspot"


from data_mapper import map_clay_company


def test_map_clay_company():
    company = {
        "clay_company_id": 12345,
        "name": "Test SaaS",
        "domain": "test.example",
        "size": "51-200",
        "industry": "Software Development",
        "country": "United States",
        "description": "B2B SaaS platform",
        "annual_revenue": "10M-25M",
        "total_funding_amount_range_usd": 6500000
    }

    result = map_clay_company(company)

    assert result["source"] == "clay"
    assert result["company_id"] == 12345
    assert result["company_name"] == "Test SaaS"
    assert result["domain"] == "test.example"
    assert result["employee_range"] == "51-200"
    assert result["employee_count"] is None
    assert result["industry"] == "Software Development"
    assert result["country"] == "United States"
    assert result["description"] == "B2B SaaS platform"
    assert result["annual_revenue_range"] == "10M-25M"
    assert result["funding_amount_range_usd"] == 6500000


def test_clay_missing_funding():
    result = map_clay_company({
        "total_funding_amount_range_usd": None
    })

    assert result["funding_amount_range_usd"] is None


def test_clay_zero_funding():
    result = map_clay_company({
        "total_funding_amount_range_usd": 0
    })

    assert result["funding_amount_range_usd"] == 0


@pytest.mark.parametrize(
    "size",
    ["11-50", "51-200", "201-500", "501-1,000", None]
)
def test_clay_employee_range(size):
    result = map_clay_company({"size": size})

    assert result["employee_range"] == size
    assert result["employee_count"] is None


def test_empty_clay_company():
    result = map_clay_company({})

    assert result["source"] == "clay"

    for key, value in result.items():
        if key != "source":
            assert value is None


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        120.9,
        120.0,
        float("inf"),
        float("nan"),
        [],
        {},
        "120.5",
        "-20"
    ]
)
def test_invalid_employee_types(value):
    result = map_hubspot_company({
        "properties": {
            "numberofemployees": value
        }
    })

    assert result["employee_count"] is None


@pytest.mark.parametrize(
    "properties",
    [None, [], "invalid", 123]
)
def test_malformed_properties(properties):
    result = map_hubspot_company({
        "properties": properties
    })

    assert result["employee_count"] is None
    assert result["company_name"] is None
    assert result["domain"] is None


@pytest.mark.parametrize(
    "company",
    [None, [], "invalid"]
)
def test_invalid_company_input(company):
    with pytest.raises(ValueError):
        map_hubspot_company(company)


def test_employee_count_with_whitespace():
    result = map_hubspot_company({
        "properties": {
            "numberofemployees": " 280 "
        }
    })

    assert result["employee_count"] == 280

def test_hubspot_missing_country():
    result = map_hubspot_company({
        "properties": {
            "numberofemployees": "280"
        }
    })

    assert result["country"] is None

@pytest.mark.parametrize("company", [None, [], "invalid", 123])
def test_invalid_clay_company_input(company):
    with pytest.raises(ValueError):
        map_clay_company(company)
