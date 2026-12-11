import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "pakistan_used_cars_clean.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "model.joblib")

def main():
    df = pd.read_csv(DATA_PATH)
    X = df[["brand", "model", "year", "mileage", "fuel_type", "transmission"]]
    y = df["price_lakhs"]

    categorical_cols = ["brand", "model", "fuel_type", "transmission"]
    numeric_cols = ["year", "mileage"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
            ("num", StandardScaler(), numeric_cols),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", LinearRegression()),
        ]
    )

    pipeline.fit(X, y)

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    metadata = {
        "pipeline": pipeline,
        "brands": sorted(df["brand"].unique().tolist()),
        "models_by_brand": {
            b: sorted(df[df["brand"] == b]["model"].unique().tolist())
            for b in df["brand"].unique()
        },
        "fuel_types": sorted(df["fuel_type"].unique().tolist()),
        "transmissions": sorted(df["transmission"].unique().tolist()),
    }
    joblib.dump(metadata, MODEL_PATH)
    print(f"Model successfully trained and saved to {MODEL_PATH}")

if __name__ == "__main__":
    main()
