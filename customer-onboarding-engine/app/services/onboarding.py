
from datetime import date, timedelta
from uuid import uuid4

from app.models import (
    OnboardingPlan,
    OnboardingTask,
    ONBOARDING_DURATION_DAYS,
    MAX_ONBOARDING_START_DATE,
    GO_LIVE_TASK_TITLE
)

from portfolio_engine import calculate_progress


TASK_TEMPLATE = [
    ("Kickoff meeting", 2),
    ("Connect CRM", 5),
    ("Import customer data", 7),
    ("Configure workflows", 10),
    ("Train customer success team", 12),
    (GO_LIVE_TASK_TITLE, ONBOARDING_DURATION_DAYS),
]


def generate_onboarding_plan(
    start_date: date
) -> OnboardingPlan:

    if start_date > MAX_ONBOARDING_START_DATE:
        raise ValueError("Onboarding start date exceeds supported range")

    tasks = []

    for title, days in TASK_TEMPLATE:
        task = OnboardingTask(
            id=str(uuid4()),
            title=title,
            due_date=start_date + timedelta(days=days)
        )

        tasks.append(task)

    return OnboardingPlan(
        start_date=start_date,
        target_go_live=start_date + timedelta(
            days=ONBOARDING_DURATION_DAYS
        ),
        tasks=tasks
    )


def calculate_onboarding_progress(tasks: list[dict]) -> int:
    completed = sum(
        1 for task in tasks
        if task["status"] == "completed"
    )

    return round(calculate_progress(completed, len(tasks)))
