
from datetime import date, timedelta
from enum import Enum
from typing import Annotated
from decimal import Decimal

from pydantic import BaseModel, Field, StringConstraints


ONBOARDING_DURATION_DAYS = 14

# Title of the onboarding task that marks the customer as live. Shared by the
# plan template and health scoring; renaming it changes both together.
GO_LIVE_TASK_TITLE = "Go-live and handover"

MAX_ONBOARDING_START_DATE = (
    date.max - timedelta(days=ONBOARDING_DURATION_DAYS)
)


NonBlankString = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1
    )
]


class CustomerCreate(BaseModel):
    company: NonBlankString
    owner: NonBlankString
    contract_value_usd: float = Field(
        ge=0,
        allow_inf_nan=False
    )


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"


class OnboardingTask(BaseModel):
    id: str
    title: str = Field(min_length=1)
    status: TaskStatus = TaskStatus.PENDING
    due_date: date


class OnboardingCreate(BaseModel):
    start_date: date = Field(
        le=MAX_ONBOARDING_START_DATE
    )


class OnboardingPlan(BaseModel):
    start_date: date
    target_go_live: date
    tasks: list[OnboardingTask] = Field(
        default_factory=list
    )
    progress: int = Field(default=0, ge=0, le=100)


class TaskUpdate(BaseModel):
    status: TaskStatus


class CustomerResponse(CustomerCreate):
    id: str
    onboarding: OnboardingPlan | None = None
    deal_id: NonBlankString | None = None


class HealthStatus(str, Enum):
    ON_TRACK = "on_track"
    NEEDS_ATTENTION = "needs_attention"
    AT_RISK = "at_risk"
    NOT_ASSESSED = "not_assessed"


class CustomerHealthResponse(BaseModel):
    customer_id: str
    company: str
    score: int | None = Field(ge=0, le=100)
    status: HealthStatus
    overdue_tasks: int = Field(ge=0)
    blocked_tasks: int = Field(ge=0)
    missed_go_live: bool
    reasons: list[str]
    assessed_on: date


class ActionPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ActionType(str, Enum):
    CREATE_ONBOARDING = "create_onboarding"
    ESCALATE_GO_LIVE = "escalate_go_live"
    RESOLVE_BLOCKER = "resolve_blocker"
    FOLLOW_UP_TASK = "follow_up_task"
    CUSTOMER_HANDOVER = "customer_handover"
    MONITOR_PROGRESS = "monitor_progress"


class RecommendedAction(BaseModel):
    priority: ActionPriority
    action_type: ActionType
    action: str
    reason: str
    owner: str
    task_id: str | None = None


class CustomerActionsResponse(BaseModel):
    customer_id: str
    company: str
    assessed_on: date
    total_actions: int = Field(ge=0)
    actions: list[RecommendedAction]


class DealClosedEvent(CustomerCreate):
    deal_id: NonBlankString
    start_date: date = Field(
        le=MAX_ONBOARDING_START_DATE
    )


class DealClosedResponse(BaseModel):
    event: str
    deal_id: str
    created: bool
    customer: CustomerResponse


class HealthDistribution(BaseModel):
    on_track: int = Field(ge=0)
    needs_attention: int = Field(ge=0)
    at_risk: int = Field(ge=0)
    not_assessed: int = Field(ge=0)


class PortfolioSummaryResponse(BaseModel):
    total_customers: int = Field(ge=0)

    total_contract_value_usd: Decimal = Field(ge=0)
    at_risk_contract_value_usd: Decimal = Field(ge=0)

    assessed_customers: int = Field(ge=0)
    customers_with_onboarding: int = Field(ge=0)

    average_health_score: float | None = Field(
        ge=0, le=100
    )

    average_onboarding_progress: float | None = Field(
        ge=0, le=100
    )

    completed_onboardings: int = Field(ge=0)
    overdue_tasks: int = Field(ge=0)
    blocked_tasks: int = Field(ge=0)
    missed_go_live: int = Field(ge=0)

    health_distribution: HealthDistribution
    assessed_on: date
