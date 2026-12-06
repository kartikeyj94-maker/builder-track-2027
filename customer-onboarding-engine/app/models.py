
from datetime import date, timedelta
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


ONBOARDING_DURATION_DAYS = 14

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
