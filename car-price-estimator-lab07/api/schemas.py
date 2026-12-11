from pydantic import BaseModel, Field

class CarFeatures(BaseModel):
    brand: str = Field(..., example="Toyota")
    model: str = Field(..., example="Corolla")
    year: int = Field(..., ge=1990, le=2026, example=2021)
    mileage: float = Field(..., ge=0, le=1000000, example=42000)
    fuel_type: str = Field(..., example="Petrol")
    transmission: str = Field(..., example="Automatic")

class PredictionResponse(BaseModel):
    predicted_price_lakhs: float
    estimated_mileage_kmpl: float
    condition_rating: str
