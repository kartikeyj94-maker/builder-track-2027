
from datetime import date

from app.services.health import calculate_customer_health


PRIORITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3
}


def generate_recommended_actions(
    customer: dict,
    as_of: date | None = None
) -> list[dict]:

    today = as_of if as_of is not None else date.today()

    onboarding = customer.get("onboarding")

    actions = []

    if onboarding is None:
        return [
            {
                "priority": "high",
                "action_type": "create_onboarding",
                "action": "Schedule kickoff and create onboarding plan",
                "reason": "Customer has no onboarding plan",
                "owner": customer["owner"],
                "task_id": None
            }
        ]

    health = calculate_customer_health(
        customer,
        as_of=today
    )

    tasks = onboarding["tasks"]

    if health["missed_go_live"]:
        actions.append({
            "priority": "critical",
            "action_type": "escalate_go_live",
            "action": "Escalate and agree on a recovery plan",
            "reason": "Target go-live deadline has passed",
            "owner": customer["owner"],
            "task_id": None
        })

    for task in tasks:

        if task["status"] == "completed":
            continue

        if task["status"] == "blocked":
            actions.append({
                "priority": "high",
                "action_type": "resolve_blocker",
                "action": f"Investigate and unblock: {task['title']}",
                "reason": "Onboarding task is blocked",
                "owner": customer["owner"],
                "task_id": task["id"]
            })

        elif date.fromisoformat(task["due_date"]) < today:
            actions.append({
                "priority": "medium",
                "action_type": "follow_up_task",
                "action": f"Follow up on overdue task: {task['title']}",
                "reason": "Task deadline has passed",
                "owner": customer["owner"],
                "task_id": task["id"]
            })

    if tasks and all(
        task["status"] == "completed"
        for task in tasks
    ):
        actions.append({
            "priority": "low",
            "action_type": "customer_handover",
            "action": "Schedule customer handover and value review",
            "reason": "All onboarding tasks are completed",
            "owner": customer["owner"],
            "task_id": None
        })

    if not actions:
        actions.append({
            "priority": "low",
            "action_type": "monitor_progress",
            "action": "Continue monitoring onboarding progress",
            "reason": "No immediate onboarding risks detected",
            "owner": customer["owner"],
            "task_id": None
        })

    return sorted(
        actions,
        key=lambda action: PRIORITY_ORDER[action["priority"]]
    )
