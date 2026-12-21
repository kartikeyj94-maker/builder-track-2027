

def map_hubspot_company(company):
    """Transform HubSpot company data into a standard schema."""

    if not isinstance(company, dict):
        raise ValueError("Company must be a dictionary")

    properties = company.get("properties", {})

    if not isinstance(properties, dict):
        properties = {}

    raw_employees = properties.get("numberofemployees")
    employee_count = None

    if type(raw_employees) is int:
        if raw_employees >= 0:
            employee_count = raw_employees

    elif isinstance(raw_employees, str):
        value = raw_employees.strip()

        if value.isascii() and value.isdecimal():
            try:
                employee_count = int(value)
            except ValueError:
                employee_count = None

    return {
        "source": "hubspot",
        "company_id": company.get("id"),
        "company_name": properties.get("name"),
        "domain": properties.get("domain"),
        "employee_count": employee_count,
        "country": properties.get("country")
    }


def map_clay_company(company):
    """Transform Clay company data into a standard schema."""

    if not isinstance(company, dict):
        raise ValueError("Company must be a dictionary")

    return {
        "source": "clay",
        "company_id": company.get("clay_company_id"),
        "company_name": company.get("name"),
        "domain": company.get("domain"),
        "employee_count": None,
        "employee_range": company.get("size"),
        "industry": company.get("industry"),
        "country": company.get("country"),
        "description": company.get("description"),
        "annual_revenue_range": company.get("annual_revenue"),
        "funding_amount_range_usd": company.get(
            "total_funding_amount_range_usd"
        )
    }
