
from fastapi import FastAPI, HTTPException
from uuid import uuid4
from app.models import CustomerCreate

app = FastAPI(
    title="Customer Onboarding & Health Engine",
    description="Independent customer onboarding automation prototype",
    version="0.1.0"
)

customers = {}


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
