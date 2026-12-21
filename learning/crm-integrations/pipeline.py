
import json

from data_mapper import (
    map_clay_company,
    map_hubspot_company,
)

from qualification_adapter import qualify_company

from crm_preview import (
    build_crm_preview,
    build_targeted_crm_preview,
)

def process_company(
    raw_company,
    source,
    verified_industry=None,
    hiring_support=None,
    crm_records=None
):
    """Normalise, qualify and prepare a CRM preview."""

    if source == "clay":
        company = map_clay_company(raw_company)

    elif source == "hubspot":
        company = map_hubspot_company(raw_company)

    else:
        raise ValueError("Unsupported company source")

    qualification = qualify_company(
        company,
        verified_industry=verified_industry,
        hiring_support=hiring_support
    )

    result = {
        "company": company,
        "qualification": qualification,
        "crm_preview": build_crm_preview(qualification)
    }

    if crm_records is not None:
        result["targeted_crm_preview"] = (
            build_targeted_crm_preview(qualification, crm_records)
        )

    return result


def main():
    """Run a demonstration using offline sample data."""

    companies = [
        {
            "name": "Alpha SaaS Demo",
            "domain": "alpha.example",
            "size": "51-200",
            "industry": "Software Development",
            "country": "United States"
        },
        {
            "name": "Beta SaaS Demo",
            "domain": "beta.example",
            "size": "201-500",
            "industry": "Software Development",
            "country": "United States"
        },
        {
            "name": "Gamma Manufacturing Demo",
            "domain": "gamma.example",
            "size": "501-1,000",
            "industry": "Manufacturing",
            "country": "India"
        }
    ]

    evidence = [
        ("B2B SaaS", True),
        (None, None),
        ("Manufacturing", False)
    ]

    results = []

    for company, (industry, hiring) in zip(
        companies, evidence
    ):
        result = process_company(
            company,
            source="clay",
            verified_industry=industry,
            hiring_support=hiring
        )

        results.append(result)

    print("GTM QUALIFICATION PIPELINE")
    print("Mode: Offline demonstration")
    print(json.dumps(results, indent=2))

    print("\nQUALIFICATION SUMMARY")

    for result in results:
        qualification = result["qualification"]

        print(
            qualification["company_name"],
            "| Score:", qualification["icp_score"],
            "| Priority:", qualification["priority"]
        )

    print("\nCompanies processed:", len(results))
    print("CRM writes executed: 0")


if __name__ == "__main__":
    main()
