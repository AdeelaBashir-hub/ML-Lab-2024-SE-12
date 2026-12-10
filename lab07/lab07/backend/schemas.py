"""Request / response shapes for the API (validated by Pydantic)."""
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class CarRequest(BaseModel):
    model: str = Field(..., description="Car model, e.g. 'Civic' (see GET /options)")
    year: int = Field(..., ge=2005, le=2018, description="Manufacturing year (2005-2018)")
    km: int = Field(..., ge=1000, le=300000, description="Kilometres driven (1,000-300,000)")
    fuel: Literal["Petrol", "CNG"] = Field(..., description="Petrol or CNG")
    condition: Literal["Used", "New"] = Field("Used", description="Used or New")
    city: str = Field("Karachi", description="Registered city (see GET /options)")

    model_config = {"protected_namespaces": ()}


class BreakdownItem(BaseModel):
    label: str
    lakh: float


class PredictionResponse(BaseModel):
    estimate_lakh: float
    estimate_pkr: int
    currency: str = "PKR"
    range_lakh: List[float]
    range_pkr: List[int]
    warning: Optional[str] = None
    car: dict
    breakdown: List[BreakdownItem] = []
