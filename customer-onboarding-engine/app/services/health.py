
from datetime import date

from app.models import GO_LIVE_TASK_TITLE


OVERDUE_TASK_PENALTY = 10
BLOCKED_TASK_PENALTY = 20
MISSED_GO_LIVE_PENALTY = 25


def calculate_customer_health(
    customer: dict,
    as_of: date | None = None
) -> dict:

    today = as_of if as_of is not None else date.today()

    onboarding = customer.get("onboarding")

    if onboarding is None:
        return {
            "score": None,
            "status": "not_assessed",
            "overdue_tasks": 0,
            "blocked_tasks": 0,
            "missed_go_live": False,
            "reasons": ["No onboarding plan exists"]
        }

    score = 100
    reasons = []

    tasks = onboarding["tasks"]

    incomplete_tasks = [
        task for task in tasks
        if task["status"] != "completed"
    ]

    overdue_tasks = [
        task for task in incomplete_tasks
        if date.fromisoformat(task["due_date"]) < today
    ]

    blocked_tasks = [
        task for task in incomplete_tasks
        if task["status"] == "blocked"
    ]

    for task in overdue_tasks:
        score -= OVERDUE_TASK_PENALTY
        reasons.append(
            f"Overdue task: {task['title']}"
        )

    for task in blocked_tasks:
        score -= BLOCKED_TASK_PENALTY
        reasons.append(
            f"Blocked task: {task['title']}"
        )

    target_go_live = date.fromisoformat(
        onboarding["target_go_live"]
    )

    go_live_tasks = [
        task for task in tasks
        if task["title"] == GO_LIVE_TASK_TITLE
    ]

    if go_live_tasks:
        # A completed go-live milestone means the customer is live, even if
        # other tasks are still open. Those are penalised above as overdue
        # or blocked, so they are not counted a second time here.
        go_live_outstanding = any(
            task["status"] != "completed"
            for task in go_live_tasks
        )
    else:
        # Legacy fallback for plans without a go-live milestone: treat the
        # go-live as outstanding while any task is incomplete.
        go_live_outstanding = bool(incomplete_tasks)

    missed_go_live = (
        target_go_live < today
        and go_live_outstanding
    )

    if missed_go_live:
        score -= MISSED_GO_LIVE_PENALTY
        reasons.append("Go-live deadline missed")

    score = max(0, score)

    if score >= 80:
        status = "on_track"
    elif score >= 50:
        status = "needs_attention"
    else:
        status = "at_risk"

    if not reasons:
        reasons.append("No onboarding risks detected")

    return {
        "score": score,
        "status": status,
        "overdue_tasks": len(overdue_tasks),
        "blocked_tasks": len(blocked_tasks),
        "missed_go_live": missed_go_live,
        "reasons": reasons
    }
