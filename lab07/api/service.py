import os
import joblib
import pandas as pd
from api.schemas import CarFeatures, PredictionResponse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "model.joblib")

class CarPriceService:
    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            from train_and_save import main as train_main
            train_main()
        self.artifact = joblib.load(MODEL_PATH)
        self.pipeline = self.artifact["pipeline"]

    def get_options(self):
        return {
            "brands": self.artifact["brands"],
            "models_by_brand": self.artifact["models_by_brand"],
            "conditions": self.artifact["conditions"],
            "fuel_types": self.artifact["fuel_types"],
            "registered_cities": self.artifact["registered_cities"],
            "seller_types": self.artifact["seller_types"],
            "transmissions": self.artifact["transmissions"],
        }

    def predict(self, features: CarFeatures) -> PredictionResponse:
        input_df = pd.DataFrame([features.model_dump()])
        pred_price = float(self.pipeline.predict(input_df)[0])
        pred_price = max(4.5, round(pred_price, 2))
        price_min = round(pred_price * 0.95, 2)
        price_max = round(pred_price * 1.05, 2)

        # Fuel economy (km/l) estimation
        if features.fuel_type == "Hybrid":
            base_kmpl = 21.5
        elif features.fuel_type == "Electric":
            base_kmpl = 35.0
        elif features.fuel_type == "Diesel":
            base_kmpl = 13.5
        elif features.fuel_type == "CNG":
            base_kmpl = 17.5
        else:
            base_kmpl = 14.5

        if features.transmission == "Manual":
            base_kmpl += 1.2
        age_penalty = max(0, (2026 - features.year) * 0.22)
        est_kmpl = round(max(7.5, base_kmpl - age_penalty), 1)

        if features.condition == "New" or (features.mileage < 25000 and features.year >= 2022):
            rating = "Showroom Grade (9.5/10)"
        elif features.mileage < 65000:
            rating = "Well Maintained (8.2/10)"
        else:
            rating = "Standard Used (6.8/10)"

        high_demand_brands = {"Toyota", "Suzuki", "Honda", "Kia", "Hyundai"}
        demand = "High Resale Liquidity" if features.brand in high_demand_brands else "Moderate Niche Demand"

        return PredictionResponse(
            predicted_price_lakhs=pred_price,
            price_range_min_lakhs=price_min,
            price_range_max_lakhs=price_max,
            estimated_mileage_kmpl=est_kmpl,
            condition_rating=rating,
            market_demand=demand,
        )

service = CarPriceService()
