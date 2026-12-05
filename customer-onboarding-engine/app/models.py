from pydantic import BaseModel, Field


class CustomerCreate(BaseModel):
    company: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    contract_value_usd: float = Field(ge=0, allow_inf_nan=False)
