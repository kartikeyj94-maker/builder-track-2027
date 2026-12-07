
from datetime import date
from decimal import Decimal

from app.services.portfolio import generate_portfolio_summary


ASSESSMENT_DATE = date(2026, 12, 10)


def make_customer(
    contract_value=24000,
    status="pending",
    due_date="2026-12-15",
    target_go_live="2026-12-19"
):
    return {
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "contract_value_usd": contract_value,
        "onboarding": {
            "target_go_live": target_go_live,
            "tasks": [
                {
                    "id": "task-001",
                    "title": "Connect CRM",
                    "status": status,
                    "due_date": due_date
                }
            ]
        }
    }


def test_empty_portfolio():
    result = generate_portfolio_summary(
        [], ASSESSMENT_DATE
    )

    assert result["total_customers"] == 0
    assert result["total_contract_value_usd"] == Decimal("0")
    assert result["average_health_score"] is None
    assert result["average_onboarding_progress"] is None


def test_total_contract_value():
    customers = [
        make_customer(contract_value=24000),
        make_customer(contract_value=36000)
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["total_customers"] == 2
    assert result["total_contract_value_usd"] == Decimal("60000")


def test_at_risk_contract_value():
    customers = [
        make_customer(contract_value=24000),
        make_customer(
            contract_value=36000,
            status="blocked",
            due_date="2026-12-08",
            target_go_live="2026-12-09"
        )
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["at_risk_contract_value_usd"] == Decimal("36000")
    assert result["health_distribution"]["at_risk"] == 1


def test_unassessed_customers_excluded_from_averages():
    customers = [
        make_customer(status="completed"),
        {
            "company": "Orbit AI",
            "owner": "Alex Morgan",
            "contract_value_usd": 12000
        }
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["total_customers"] == 2
    assert result["assessed_customers"] == 1
    assert result["customers_with_onboarding"] == 1
    assert result["average_health_score"] == 100
    assert result["average_onboarding_progress"] == 100
    assert result["health_distribution"]["not_assessed"] == 1


def test_average_health_score():
    customers = [
        make_customer(),
        make_customer(status="blocked")
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["average_health_score"] == 90


def test_average_onboarding_progress():
    customers = [
        make_customer(status="completed"),
        make_customer(status="pending")
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["average_onboarding_progress"] == 50
    assert result["completed_onboardings"] == 1


def test_portfolio_operational_risks():
    customers = [
        make_customer(
            status="blocked",
            due_date="2026-12-08",
            target_go_live="2026-12-09"
        ),
        make_customer(
            status="pending",
            due_date="2026-12-08"
        )
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["blocked_tasks"] == 1
    assert result["overdue_tasks"] == 2
    assert result["missed_go_live"] == 1


def test_health_distribution():
    customers = [
        make_customer(),
        make_customer(
            status="blocked",
            due_date="2026-12-08"
        ),
        make_customer(
            status="blocked",
            due_date="2026-12-08",
            target_go_live="2026-12-09"
        ),
        {
            "company": "Orbit AI",
            "owner": "Alex Morgan",
            "contract_value_usd": 12000
        }
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["health_distribution"] == {
        "on_track": 1,
        "needs_attention": 1,
        "at_risk": 1,
        "not_assessed": 1
    }


def test_decimal_contract_aggregation():
    customers = [
        make_customer(contract_value=0.1),
        make_customer(contract_value=0.2)
    ]

    result = generate_portfolio_summary(
        customers, ASSESSMENT_DATE
    )

    assert result["total_contract_value_usd"] == Decimal("0.3")


def test_portfolio_assessment_date():
    result = generate_portfolio_summary(
        [], ASSESSMENT_DATE
    )

    assert result["assessed_on"] == ASSESSMENT_DATE


# ---------------------------------------------------------------------------
# Go-live milestone regression tests (Proofline finding 2).
# ---------------------------------------------------------------------------

def make_customer_with_tasks(tasks, contract_value=24000):
    return {
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "contract_value_usd": contract_value,
        "onboarding": {
            "target_go_live": "2026-12-09",
            "tasks": [
                {
                    "id": f"task-{index}",
                    "title": title,
                    "status": status,
                    "due_date": due_date
                }
                for index, (title, status, due_date) in enumerate(tasks)
            ]
        }
    }


def test_portfolio_excludes_live_customers_from_missed_go_live():
    live_with_open_task = make_customer_with_tasks([
        ("Train customer success team", "in_progress", "2026-12-07"),
        ("Go-live and handover", "completed", "2026-12-09"),
    ])

    go_live_still_pending = make_customer_with_tasks([
        ("Connect CRM", "completed", "2026-12-07"),
        ("Go-live and handover", "pending", "2026-12-09"),
    ])

    legacy_without_milestone = make_customer_with_tasks([
        ("Connect CRM", "pending", "2026-12-08"),
    ])

    result = generate_portfolio_summary(
        [
            live_with_open_task,
            go_live_still_pending,
            legacy_without_milestone
        ],
        ASSESSMENT_DATE
    )

    assert result["missed_go_live"] == 2
    # Overdue work is still counted for the live customer.
    assert result["overdue_tasks"] == 3
    assert result["health_distribution"]["on_track"] == 1
