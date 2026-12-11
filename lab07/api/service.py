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
            "years_by_model": self.artifact["years_by_model"],
            "conditions": self.artifact["conditions"],
            "fuels": self.artifact["fuels"],
            "registered_cities": self.artifact["registered_cities"],
            "transaction_types": self.artifact["transaction_types"],
            "year_min": self.artifact["year_min"],
            "year_max": self.artifact["year_max"],
            "total_records": self.artifact["total_records"],
        }

    def predict(self, features: CarFeatures) -> PredictionResponse:
        # Map exact column names from pakistan_used_cars_clean.csv
        row = {
            "Brand": features.brand,
            "Model": features.model,
            "Year": features.year,
            "Condition": features.condition,
            "Fuel": features.fuel,
            "Registered City": features.registered_city,
            "Transaction Type": features.transaction_type,
            "KMs Driven": features.kms_driven,
        }
        input_df = pd.DataFrame([row])
        pred_lakh = float(self.pipeline.predict(input_df)[0])
        pred_lakh = max(0.5, round(pred_lakh, 2))
        pred_pkr = int(round(pred_lakh * 100000))
        price_min = round(pred_lakh * 0.94, 2)
        price_max = round(pred_lakh * 1.06, 2)

        # Dataset baseline year is 2020 (Age = 2020 - Year in CSV)
        ref_year = max(2020, features.year)
        vehicle_age = max(0, ref_year - features.year)

        # Fuel average estimation based on dataset fuel types (Petrol, Hybrid, Diesel, CNG, LPG)
        fuel_map = {
            "Hybrid": 21.0,
            "LPG": 16.5,
            "CNG": 17.5,
            "Diesel": 13.5,
            "Petrol": 14.0,
        }
        base_kmpl = fuel_map.get(features.fuel, 14.0)
        age_penalty = min(4.5, vehicle_age * 0.2)
        est_kmpl = round(max(7.0, base_kmpl - age_penalty), 1)

        if features.condition == "New" or (features.kms_driven < 30000 and features.year >= 2018):
            rating = "Excellent (Showroom Condition)"
        elif features.kms_driven < 85000:
            rating = "Good (Well Maintained)"
        else:
            rating = "Fair (High Mileage)"

        high_demand = {"Toyota", "Suzuki", "Honda", "Daihatsu", "KIA", "Hyundai"}
        demand = "High Resale Demand" if features.brand in high_demand else "Specialized / Niche Market"

        return PredictionResponse(
            predicted_price_lakhs=pred_lakh,
            predicted_price_pkr=pred_pkr,
            price_range_min_lakhs=price_min,
            price_range_max_lakhs=price_max,
            vehicle_age=vehicle_age,
            estimated_mileage_kmpl=est_kmpl,
            condition_rating=rating,
            market_demand=demand,
        )

service = CarPriceService()
