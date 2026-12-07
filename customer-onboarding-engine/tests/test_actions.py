
from datetime import date

from app.services.actions import generate_recommended_actions


ASSESSMENT_DATE = date(2026, 12, 10)


def make_task(
    task_id="task-001",
    title="Connect CRM",
    status="pending",
    due_date="2026-12-15"
):
    return {
        "id": task_id,
        "title": title,
        "status": status,
        "due_date": due_date
    }


def make_customer(
    tasks,
    target_go_live="2026-12-19"
):
    return {
        "company": "Acme Technologies",
        "owner": "Alex Morgan",
        "onboarding": {
            "tasks": tasks,
            "target_go_live": target_go_live
        }
    }


def test_action_without_onboarding():
    customer = {
        "company": "Acme Technologies",
        "owner": "Alex Morgan"
    }

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 1
    assert actions[0]["priority"] == "high"
    assert actions[0]["action_type"] == "create_onboarding"


def test_blocked_task_action():
    customer = make_customer([
        make_task(status="blocked")
    ])

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 1
    assert actions[0]["priority"] == "high"
    assert actions[0]["action_type"] == "resolve_blocker"
    assert actions[0]["task_id"] == "task-001"


def test_overdue_task_action():
    customer = make_customer([
        make_task(due_date="2026-12-09")
    ])

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 1
    assert actions[0]["priority"] == "medium"
    assert actions[0]["action_type"] == "follow_up_task"


def test_missed_go_live_action():
    customer = make_customer(
        [make_task(due_date="2026-12-08")],
        target_go_live="2026-12-09"
    )

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 2
    assert actions[0]["priority"] == "critical"
    assert actions[0]["action_type"] == "escalate_go_live"


def test_completed_onboarding_action():
    customer = make_customer([
        make_task(status="completed")
    ])

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 1
    assert actions[0]["priority"] == "low"
    assert actions[0]["action_type"] == "customer_handover"


def test_healthy_customer_action():
    customer = make_customer([make_task()])

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 1
    assert actions[0]["action_type"] == "monitor_progress"


def test_blocked_and_overdue_no_duplicate_actions():
    customer = make_customer([
        make_task(
            status="blocked",
            due_date="2026-12-09"
        )
    ])

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 1
    assert actions[0]["action_type"] == "resolve_blocker"


def test_actions_sorted_by_priority():
    customer = make_customer(
        [
            make_task(
                task_id="task-001",
                due_date="2026-12-08"
            ),
            make_task(
                task_id="task-002",
                status="blocked",
                due_date="2026-12-08"
            )
        ],
        target_go_live="2026-12-09"
    )

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert [action["priority"] for action in actions] == [
        "critical",
        "high",
        "medium"
    ]


def test_actions_assigned_to_customer_owner():
    customer = make_customer([
        make_task(status="blocked")
    ])

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert all(
        action["owner"] == "Alex Morgan"
        for action in actions
    )


def test_task_due_today_requires_no_follow_up():
    customer = make_customer([
        make_task(due_date="2026-12-10")
    ])

    actions = generate_recommended_actions(
        customer, ASSESSMENT_DATE
    )

    assert len(actions) == 1
    assert actions[0]["action_type"] == "monitor_progress"


# ---------------------------------------------------------------------------
# Go-live milestone regression tests (Proofline finding 2).
# ---------------------------------------------------------------------------

GO_LIVE_TITLE = "Go-live and handover"


def test_completed_go_live_does_not_escalate():
    customer = make_customer(
        [
            make_task(
                task_id="task-train",
                title="Train customer success team",
                status="in_progress",
                due_date="2026-12-07"
            ),
            make_task(
                task_id="task-go-live",
                title=GO_LIVE_TITLE,
                status="completed",
                due_date="2026-12-09"
            )
        ],
        target_go_live="2026-12-09"
    )

    actions = generate_recommended_actions(customer, ASSESSMENT_DATE)

    action_types = [action["action_type"] for action in actions]

    assert "escalate_go_live" not in action_types
    assert all(action["priority"] != "critical" for action in actions)
    assert action_types == ["follow_up_task"]
    assert actions[0]["task_id"] == "task-train"


def test_completed_go_live_still_resolves_blocker():
    customer = make_customer(
        [
            make_task(
                task_id="task-blocked",
                title="Configure workflows",
                status="blocked",
                due_date="2026-12-15"
            ),
            make_task(
                task_id="task-go-live",
                title=GO_LIVE_TITLE,
                status="completed",
                due_date="2026-12-09"
            )
        ],
        target_go_live="2026-12-09"
    )

    actions = generate_recommended_actions(customer, ASSESSMENT_DATE)

    assert [action["action_type"] for action in actions] == [
        "resolve_blocker"
    ]
    assert actions[0]["priority"] == "high"


def test_incomplete_go_live_after_target_escalates():
    customer = make_customer(
        [
            make_task(
                task_id="task-crm",
                status="completed",
                due_date="2026-12-07"
            ),
            make_task(
                task_id="task-go-live",
                title=GO_LIVE_TITLE,
                status="pending",
                due_date="2026-12-09"
            )
        ],
        target_go_live="2026-12-09"
    )

    actions = generate_recommended_actions(customer, ASSESSMENT_DATE)

    assert actions[0]["priority"] == "critical"
    assert actions[0]["action_type"] == "escalate_go_live"
