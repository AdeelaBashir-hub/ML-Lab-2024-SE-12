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
            "fuel_types": self.artifact["fuel_types"],
            "transmissions": self.artifact["transmissions"],
        }

    def predict(self, features: CarFeatures) -> PredictionResponse:
        input_df = pd.DataFrame([features.model_dump()])
        pred_price = float(self.pipeline.predict(input_df)[0])
        pred_price = max(5.0, round(pred_price, 2))

        # Estimate fuel economy (km/l) based on fuel type, transmission, and age
        base_kmpl = 21.0 if features.fuel_type == "Hybrid" else 14.5
        if features.transmission == "Manual":
            base_kmpl += 1.2
        age_penalty = max(0, (2026 - features.year) * 0.25)
        est_kmpl = round(max(8.0, base_kmpl - age_penalty), 1)

        if features.mileage < 35000 and features.year >= 2021:
            condition = "Excellent (Like New)"
        elif features.mileage < 75000:
            condition = "Good (Well Maintained)"
        else:
            condition = "Fair (High Mileage)"

        return PredictionResponse(
            predicted_price_lakhs=pred_price,
            estimated_mileage_kmpl=est_kmpl,
            condition_rating=condition,
        )

service = CarPriceService()
