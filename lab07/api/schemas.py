from pydantic import BaseModel, Field

class CarFeatures(BaseModel):
    brand: str = Field(..., example="Toyota")
    model: str = Field(..., example="Corolla XLI")
    year: int = Field(..., ge=1915, le=2026, example=2013)
    condition: str = Field(..., example="Used")
    fuel: str = Field(..., example="Petrol")
    registered_city: str = Field(..., example="Karachi")
    transaction_type: str = Field(..., example="Cash")
    kms_driven: float = Field(..., ge=0, le=2000000, example=100000)

class PredictionResponse(BaseModel):
    predicted_price_lakhs: float
    predicted_price_pkr: int
    price_range_min_lakhs: float
    price_range_max_lakhs: float
    vehicle_age: int
    estimated_mileage_kmpl: float
    condition_rating: str
    market_demand: str
