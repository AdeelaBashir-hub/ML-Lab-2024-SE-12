from pydantic import BaseModel, Field

class CarFeatures(BaseModel):
    brand: str = Field(..., example="Toyota")
    model: str = Field(..., example="Corolla")
    year: int = Field(..., ge=1990, le=2026, example=2022)
    condition: str = Field(..., example="Used")
    fuel_type: str = Field(..., example="Petrol")
    registered_city: str = Field(..., example="Islamabad")
    seller_type: str = Field(..., example="Individual")
    transmission: str = Field(..., example="Automatic")
    mileage: float = Field(..., ge=0, le=1000000, example=38000)

class PredictionResponse(BaseModel):
    predicted_price_lakhs: float
    price_range_min_lakhs: float
    price_range_max_lakhs: float
    estimated_mileage_kmpl: float
    condition_rating: str
    market_demand: str
