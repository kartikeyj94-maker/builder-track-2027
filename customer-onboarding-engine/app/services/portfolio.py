
from datetime import date
from decimal import Decimal

from app.services.health import calculate_customer_health
from app.services.onboarding import calculate_onboarding_progress


def generate_portfolio_summary(
    customers: list[dict],
    as_of: date | None = None
) -> dict:

    today = as_of if as_of is not None else date.today()

    health_distribution = {
        "on_track": 0,
        "needs_attention": 0,
        "at_risk": 0,
        "not_assessed": 0
    }

    total_contract_value = Decimal("0")
    at_risk_contract_value = Decimal("0")

    health_scores = []
    onboarding_progress = []

    completed_onboardings = 0
    overdue_tasks = 0
    blocked_tasks = 0
    missed_go_live = 0

    for customer in customers:

        contract_value = Decimal(
            str(customer["contract_value_usd"])
        )

        total_contract_value += contract_value

        health = calculate_customer_health(
            customer,
            as_of=today
        )

        status = health["status"]

        health_distribution[status] += 1

        if health["score"] is not None:
            health_scores.append(health["score"])

        if status == "at_risk":
            at_risk_contract_value += contract_value

        overdue_tasks += health["overdue_tasks"]
        blocked_tasks += health["blocked_tasks"]

        if health["missed_go_live"]:
            missed_go_live += 1

        onboarding = customer.get("onboarding")

        if onboarding is not None:

            progress = calculate_onboarding_progress(
                onboarding["tasks"]
            )

            onboarding_progress.append(progress)

            if progress == 100:
                completed_onboardings += 1

    average_health = (
        round(sum(health_scores) / len(health_scores), 2)
        if health_scores
        else None
    )

    average_progress = (
        round(
            sum(onboarding_progress)
            / len(onboarding_progress),
            2
        )
        if onboarding_progress
        else None
    )

    return {
        "total_customers": len(customers),
        "total_contract_value_usd": total_contract_value,
        "at_risk_contract_value_usd": at_risk_contract_value,
        "assessed_customers": len(health_scores),
        "customers_with_onboarding": len(onboarding_progress),
        "average_health_score": average_health,
        "average_onboarding_progress": average_progress,
        "completed_onboardings": completed_onboardings,
        "overdue_tasks": overdue_tasks,
        "blocked_tasks": blocked_tasks,
        "missed_go_live": missed_go_live,
        "health_distribution": health_distribution,
        "assessed_on": today
    }
