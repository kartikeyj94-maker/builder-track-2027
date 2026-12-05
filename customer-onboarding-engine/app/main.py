
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from math import isfinite
from uuid import uuid4
from app.models import CustomerCreate

app = FastAPI(
    title="Customer Onboarding & Health Engine",
    description="Independent customer onboarding automation prototype",
    version="0.1.0"
)

customers = {}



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


@app.post("/customers", status_code=201)
def create_customer(customer: CustomerCreate):
    customer_id = str(uuid4())

    record = {
        "id": customer_id,
        **customer.model_dump()
    }

    customers[customer_id] = record

    return record


@app.get("/customers")
def list_customers():
    return list(customers.values())


@app.get("/customers/{customer_id}")
def get_customer(customer_id: str):
    if customer_id not in customers:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customers[customer_id]
