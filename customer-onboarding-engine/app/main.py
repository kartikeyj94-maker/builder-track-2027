
from math import isfinite
from threading import Lock
from uuid import uuid4
from datetime import date
from app.models import CustomerHealthResponse
from app.services.health import calculate_customer_health
from app.models import CustomerActionsResponse
from app.services.actions import generate_recommended_actions
from fastapi import Response
from app.models import DealClosedEvent, DealClosedResponse
from app.models import PortfolioSummaryResponse
from app.services.portfolio import generate_portfolio_summary

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import ValidationError
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from app.models import (
    CustomerCreate,
    CustomerResponse,
    OnboardingCreate,
    TaskUpdate
)
from app.storage import load_customers, save_customers
from app.webhook_auth import (
    SIGNATURE_HEADER,
    SIGNATURE_PATTERN,
    TIMESTAMP_HEADER,
    TIMESTAMP_PATTERN,
    TIMESTAMP_TOLERANCE_SECONDS,
    verify_webhook_signature
)
from app.services.onboarding import (
    generate_onboarding_plan,
    calculate_onboarding_progress
)

app = FastAPI(
    title="Customer Onboarding & Health Engine",
    description="Independent customer onboarding automation prototype",
    version="0.1.0"
)

customers = load_customers()
customers_lock = Lock()


def sanitize_json(value):
    if isinstance(value, float) and not isfinite(value):
        return str(value)

    if isinstance(value, dict):
        return {
            key: sanitize_json(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [
            sanitize_json(item)
            for item in value
        ]

    return value


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError
):
    errors = sanitize_json(
        jsonable_encoder(exc.errors())
    )

    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.post(
    "/customers",
    status_code=201,
    response_model=CustomerResponse
)
def create_customer(customer: CustomerCreate):
    with customers_lock:
        customer_id = str(uuid4())

        record = {
            "id": customer_id,
            **customer.model_dump()
        }

        updated_customers = {
            **customers,
            customer_id: record
        }

        save_customers(updated_customers)

        customers[customer_id] = record

        return record


@app.get(
    "/customers",
    response_model=list[CustomerResponse]
)
def list_customers():
    with customers_lock:
        return list(customers.values())


@app.get(
    "/customers/{customer_id}",
    response_model=CustomerResponse
)
def get_customer(customer_id: str):
    with customers_lock:
        if customer_id not in customers:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        return customers[customer_id]


@app.post(
    "/customers/{customer_id}/onboarding",
    status_code=201,
    response_model=CustomerResponse
)
def create_onboarding(
    customer_id: str,
    onboarding: OnboardingCreate
):
    with customers_lock:
        if customer_id not in customers:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        customer = customers[customer_id]

        if customer.get("onboarding") is not None:
            raise HTTPException(
                status_code=409,
                detail="Onboarding plan already exists"
            )

        plan = generate_onboarding_plan(
            onboarding.start_date
        )

        plan_data = plan.model_dump(mode="json")

        plan_data["progress"] = calculate_onboarding_progress(
            plan_data["tasks"]
        )

        updated_customer = {
            **customer,
            "onboarding": plan_data
        }

        updated_customers = {
            **customers,
            customer_id: updated_customer
        }

        save_customers(updated_customers)

        customers[customer_id] = updated_customer

        return updated_customer


@app.patch(
    "/customers/{customer_id}/tasks/{task_id}",
    response_model=CustomerResponse
)
def update_task(
    customer_id: str,
    task_id: str,
    task_update: TaskUpdate
):
    with customers_lock:
        if customer_id not in customers:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        customer = customers[customer_id]

        if customer.get("onboarding") is None:
            raise HTTPException(
                status_code=404,
                detail="Onboarding plan not found"
            )

        onboarding = customer["onboarding"]

        updated_tasks = []
        task_found = False

        for task in onboarding["tasks"]:
            if task["id"] == task_id:
                updated_tasks.append({
                    **task,
                    "status": task_update.status.value
                })
                task_found = True
            else:
                updated_tasks.append(task)

        if not task_found:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        updated_onboarding = {
            **onboarding,
            "tasks": updated_tasks,
            "progress": calculate_onboarding_progress(
                updated_tasks
            )
        }

        updated_customer = {
            **customer,
            "onboarding": updated_onboarding
        }

        updated_customers = {
            **customers,
            customer_id: updated_customer
        }

        save_customers(updated_customers)

        customers[customer_id] = updated_customer

        return updated_customer


@app.get(
    "/customers/{customer_id}/health",
    response_model=CustomerHealthResponse
)
def get_customer_health(customer_id: str):
    with customers_lock:
        if customer_id not in customers:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        customer = customers[customer_id]

        assessment_date = date.today()

        health = calculate_customer_health(
            customer,
            as_of=assessment_date
        )

        return {
            "customer_id": customer_id,
            "company": customer["company"],
            **health,
            "assessed_on": assessment_date
        }

@app.get(
    "/customers/{customer_id}/actions",
    response_model=CustomerActionsResponse
)
def get_customer_actions(customer_id: str):
    with customers_lock:
        if customer_id not in customers:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        customer = customers[customer_id]

        assessment_date = date.today()

        actions = generate_recommended_actions(
            customer,
            as_of=assessment_date
        )

        return {
            "customer_id": customer_id,
            "company": customer["company"],
            "assessed_on": assessment_date,
            "total_actions": len(actions),
            "actions": actions
        }


@app.post(
    "/webhooks/deal-closed",
    status_code=201,
    response_model=DealClosedResponse,
    response_description=(
        "New deal: customer and onboarding plan created (created=true)"
    ),
    responses={
        200: {
            "model": DealClosedResponse,
            "description": (
                "Existing deal (idempotent replay): the stored customer is "
                "returned unchanged with created=false"
            )
        },
        401: {"description": "Missing, malformed, expired or invalid signature"},
        422: {
            "description": "Signature valid, but the payload failed validation",
            "content": {
                "application/json": {
                    "schema": {
                        "$ref": "#/components/schemas/HTTPValidationError"
                    }
                }
            }
        },
        503: {"description": "WEBHOOK_SECRET is not configured"}
    },
    # Headers and body are read inside verify_webhook_signature, not as
    # FastAPI parameters, so describe them explicitly for /docs.
    openapi_extra={
        "parameters": [
            {
                "name": TIMESTAMP_HEADER,
                "in": "header",
                "required": True,
                "description": "Unix time in whole seconds; must be within "
                               f"{TIMESTAMP_TOLERANCE_SECONDS} seconds of server time",
                "schema": {
                    "type": "string",
                    "pattern": f"^{TIMESTAMP_PATTERN.pattern}$"
                }
            },
            {
                "name": SIGNATURE_HEADER,
                "in": "header",
                "required": True,
                "description": '"v1=" + hex HMAC-SHA256(WEBHOOK_SECRET, '
                               'timestamp + "." + raw body)',
                "schema": {
                    "type": "string",
                    "pattern": f"^{SIGNATURE_PATTERN.pattern}$"
                }
            }
        ],
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {
                    "schema": DealClosedEvent.model_json_schema()
                }
            }
        }
    }
)
def handle_deal_closed(
    response: Response,
    raw_body: bytes = Depends(verify_webhook_signature)
):
    # Parse the exact bytes that were signed. The body is deliberately not
    # declared as a FastAPI parameter: that would make FastAPI read and
    # validate it before authentication, so unsigned callers could get
    # detailed 422 errors.
    #
    # Decode explicitly: if pydantic receives raw bytes, its error echoes
    # them back, and the 422 handler crashes trying to encode invalid UTF-8.
    try:
        body_text = raw_body.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise RequestValidationError([{
            "type": "json_invalid",
            "loc": ("body",),
            "msg": "Request body must be UTF-8 encoded JSON",
            "input": None
        }]) from exc

    try:
        event = DealClosedEvent.model_validate_json(body_text)
    except ValidationError as exc:
        raise RequestValidationError([
            {**error, "loc": ("body", *error["loc"])}
            for error in exc.errors(include_url=False)
        ]) from exc

    with customers_lock:

        for customer in customers.values():
            if customer.get("deal_id") == event.deal_id:

                response.status_code = 200

                return {
                    "event": "deal_closed",
                    "deal_id": event.deal_id,
                    "created": False,
                    "customer": customer
                }

        customer_id = str(uuid4())

        plan = generate_onboarding_plan(
            event.start_date
        )

        plan_data = plan.model_dump(mode="json")

        plan_data["progress"] = (
            calculate_onboarding_progress(
                plan_data["tasks"]
            )
        )

        record = {
            "id": customer_id,
            "deal_id": event.deal_id,
            "company": event.company,
            "owner": event.owner,
            "contract_value_usd": event.contract_value_usd,
            "onboarding": plan_data
        }

        updated_customers = {
            **customers,
            customer_id: record
        }

        save_customers(updated_customers)

        customers[customer_id] = record

        return {
            "event": "deal_closed",
            "deal_id": event.deal_id,
            "created": True,
            "customer": record
        }

@app.get(
    "/portfolio/summary",
    response_model=PortfolioSummaryResponse
)
def get_portfolio_summary():
    with customers_lock:
        return generate_portfolio_summary(
            list(customers.values()),
            as_of=date.today()
        )
