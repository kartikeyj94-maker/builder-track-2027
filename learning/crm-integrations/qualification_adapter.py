
import sys
import re
from pathlib import Path

SCORER_PATH = (
    Path(__file__).resolve().parents[2]
    / "icp-scoring-engine"
)

sys.path.insert(0, str(SCORER_PATH))

from icp_scorer import (
    CONFIG,
    score_company_size,
    score_industry,
    score_geography,
    score_buying_signal,
    classify_lead
)


def evaluate_company_size(company):
    """Evaluate exact headcount or a known employee range."""

    employees = company.get("employee_count")

    if employees is not None:
        if type(employees) is not int or employees < 0:
            return None

        return score_company_size(employees)

    size_range = company.get("employee_range")

    if not isinstance(size_range, str):
        return None

    value = size_range.strip()

    number_pattern = r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)"

    if not re.fullmatch(
        rf"{number_pattern}(?:-{number_pattern}|\+)?",
        value
    ):
        return None

    value = value.replace(",", "")

    rules = CONFIG["company_size"]
    minimum = rules["min_employees"]
    maximum = rules["max_employees"]

    try:
        if re.fullmatch(r"[0-9]+", value):
            return score_company_size(int(value))

        if re.fullmatch(r"[0-9]+\+", value):
            lower = int(value[:-1])

            if lower > maximum:
                return 0

            return None

        match = re.fullmatch(
            r"([0-9]+)-([0-9]+)", value
        )

        if not match:
            return None

        lower, upper = map(int, match.groups())

    except ValueError:
        return None

    if lower > upper:
        return None

    if lower >= minimum and upper <= maximum:
        return rules["points"]

    if upper < minimum or lower > maximum:
        return 0

    return None


def qualify_company(
    company,
    verified_industry=None,
    hiring_support=None
):
    """Evaluate company evidence before assigning priority."""

    country = company.get("country")

    components = {
        "company_size": evaluate_company_size(company),

        "industry": (
            score_industry(verified_industry.strip())
            if isinstance(verified_industry, str)
            and verified_industry.strip()
            else None
        ),

        "geography": (
            score_geography(country.strip())
            if isinstance(country, str)
            and country.strip()
            else None
        ),

        "buying_signal": (
            score_buying_signal(hiring_support)
            if type(hiring_support) is bool
            else None
        )
    }

    missing = [
        field
        for field, value in components.items()
        if value is None
    ]

    known_points = sum(
        value for value in components.values()
        if value is not None
    )

    final_score = None if missing else known_points

    return {
        "source": company.get("source"),
        "company_name": company.get("company_name"),
        "domain": company.get("domain"),
        "score_components": components,
        "known_points": known_points,
        "missing_evidence": missing,
        "icp_score": final_score,
        "priority": (
            "Manual Review"
            if missing
            else classify_lead(final_score)
        ),
        "requires_human_review": True,
        "crm_write_allowed": False
    }
