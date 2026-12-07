
from datetime import date

import pytest

from app.services.health import calculate_customer_health


ASSESSMENT_DATE = date(2026, 12, 10)


def make_task(
    title="Connect CRM",
    status="pending",
    due_date="2026-12-15"
):
    return {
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
        "onboarding": {
            "tasks": tasks,
            "target_go_live": target_go_live
        }
    }


def test_customer_without_onboarding():
    result = calculate_customer_health(
        {},
        ASSESSMENT_DATE
    )

    assert result["score"] is None
    assert result["status"] == "not_assessed"


def test_healthy_customer():
    customer = make_customer([make_task()])

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 100
    assert result["status"] == "on_track"


def test_overdue_task_penalty():
    customer = make_customer([
        make_task(due_date="2026-12-09")
    ])

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 90
    assert result["overdue_tasks"] == 1


def test_blocked_task_penalty():
    customer = make_customer([
        make_task(status="blocked")
    ])

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 80
    assert result["blocked_tasks"] == 1
    assert result["status"] == "on_track"


def test_overdue_and_blocked_task():
    customer = make_customer([
        make_task(
            status="blocked",
            due_date="2026-12-09"
        )
    ])

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 70
    assert result["status"] == "needs_attention"
    assert result["overdue_tasks"] == 1
    assert result["blocked_tasks"] == 1


def test_missed_go_live_penalty():
    customer = make_customer(
        [make_task(due_date="2026-12-08")],
        target_go_live="2026-12-09"
    )

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 65
    assert result["missed_go_live"] is True


def test_completed_tasks_receive_no_penalty():
    customer = make_customer(
        [
            make_task(
                status="completed",
                due_date="2026-12-08"
            )
        ],
        target_go_live="2026-12-09"
    )

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 100
    assert result["overdue_tasks"] == 0
    assert result["missed_go_live"] is False


def test_health_score_cannot_be_negative():
    customer = make_customer([
        make_task(
            status="blocked",
            due_date="2026-12-08"
        )
        for _ in range(6)
    ])

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 0
    assert result["status"] == "at_risk"


def test_task_due_today_is_not_overdue():
    customer = make_customer([
        make_task(due_date="2026-12-10")
    ])

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert result["score"] == 100
    assert result["overdue_tasks"] == 0


def test_health_reasons_are_explainable():
    customer = make_customer([
        make_task(
            title="Connect CRM",
            status="blocked",
            due_date="2026-12-08"
        )
    ])

    result = calculate_customer_health(
        customer,
        ASSESSMENT_DATE
    )

    assert "Overdue task: Connect CRM" in result["reasons"]
    assert "Blocked task: Connect CRM" in result["reasons"]


@pytest.mark.parametrize(
    "overdue,blocked,expected_score,expected_status",
    [
        (0, 1, 80, "on_track"),
        (1, 1, 70, "needs_attention"),
        (1, 2, 50, "needs_attention"),
        (2, 2, 40, "at_risk"),
    ]
)
def test_health_classification_boundaries(
    overdue,
    blocked,
    expected_score,
    expected_status
):
    tasks = [
        make_task(due_date="2026-12-09")
        for _ in range(overdue)
    ]

    tasks.extend([
        make_task(status="blocked")
        for _ in range(blocked)
    ])

    result = calculate_customer_health(
        make_customer(tasks),
        ASSESSMENT_DATE
    )

    assert result["score"] == expected_score
    assert result["status"] == expected_status


# ---------------------------------------------------------------------------
# Go-live milestone regression tests (Proofline finding 2).
# A completed go-live task means the customer is live: no missed-go-live
# penalty, while overdue and blocked tasks are still penalised on their own.
# ---------------------------------------------------------------------------

GO_LIVE_TITLE = "Go-live and handover"


def test_completed_go_live_prevents_missed_go_live_penalty():
    customer = make_customer(
        [
            make_task(
                title="Train customer success team",
                status="in_progress",
                due_date="2026-12-07"
            ),
            make_task(
                title=GO_LIVE_TITLE,
                status="completed",
                due_date="2026-12-09"
            )
        ],
        target_go_live="2026-12-09"
    )

    result = calculate_customer_health(customer, ASSESSMENT_DATE)

    assert result["missed_go_live"] is False
    assert result["overdue_tasks"] == 1
    assert result["score"] == 90
    assert result["status"] == "on_track"
    assert "Go-live deadline missed" not in result["reasons"]
    assert "Overdue task: Train customer success team" in result["reasons"]


def test_completed_go_live_still_penalises_blocked_task():
    customer = make_customer(
        [
            make_task(
                title="Configure workflows",
                status="blocked",
                due_date="2026-12-15"
            ),
            make_task(
                title=GO_LIVE_TITLE,
                status="completed",
                due_date="2026-12-09"
            )
        ],
        target_go_live="2026-12-09"
    )

    result = calculate_customer_health(customer, ASSESSMENT_DATE)

    assert result["missed_go_live"] is False
    assert result["blocked_tasks"] == 1
    assert result["score"] == 80
    assert "Blocked task: Configure workflows" in result["reasons"]


def test_incomplete_go_live_after_target_is_missed():
    customer = make_customer(
        [
            make_task(
                title="Connect CRM",
                status="completed",
                due_date="2026-12-07"
            ),
            make_task(
                title=GO_LIVE_TITLE,
                status="in_progress",
                due_date="2026-12-09"
            )
        ],
        target_go_live="2026-12-09"
    )

    result = calculate_customer_health(customer, ASSESSMENT_DATE)

    assert result["missed_go_live"] is True
    assert result["score"] == 65
    assert "Go-live deadline missed" in result["reasons"]


def test_incomplete_go_live_before_target_is_not_missed():
    customer = make_customer(
        [make_task(title=GO_LIVE_TITLE, due_date="2026-12-19")],
        target_go_live="2026-12-19"
    )

    result = calculate_customer_health(customer, ASSESSMENT_DATE)

    assert result["missed_go_live"] is False
    assert result["score"] == 100


def test_go_live_due_today_is_not_missed():
    customer = make_customer(
        [make_task(title=GO_LIVE_TITLE, due_date="2026-12-10")],
        target_go_live="2026-12-10"
    )

    result = calculate_customer_health(customer, ASSESSMENT_DATE)

    assert result["missed_go_live"] is False


@pytest.mark.parametrize(
    "statuses, expected_missed",
    [
        (["completed"], False),
        (["pending"], True),
        ([], False),
    ],
    ids=["legacy-all-complete", "legacy-incomplete", "legacy-no-tasks"]
)
def test_legacy_plan_without_go_live_task_uses_fallback(
    statuses,
    expected_missed
):
    # Plans created without a go-live milestone keep the original rule:
    # missed if the target has passed and any task is still incomplete.
    customer = make_customer(
        [
            make_task(status=status, due_date="2026-12-08")
            for status in statuses
        ],
        target_go_live="2026-12-09"
    )

    result = calculate_customer_health(customer, ASSESSMENT_DATE)

    assert result["missed_go_live"] is expected_missed


def test_go_live_title_matches_onboarding_template():
    # Guard: health scoring identifies the milestone by this shared constant,
    # so renaming the template task must not silently disable the fix.
    from app.models import GO_LIVE_TASK_TITLE
    from app.services.onboarding import generate_onboarding_plan

    plan = generate_onboarding_plan(date(2026, 12, 1))

    go_live_tasks = [
        task for task in plan.tasks
        if task.title == GO_LIVE_TASK_TITLE
    ]

    assert GO_LIVE_TASK_TITLE == GO_LIVE_TITLE
    assert len(go_live_tasks) == 1
    assert go_live_tasks[0].due_date == plan.target_go_live
