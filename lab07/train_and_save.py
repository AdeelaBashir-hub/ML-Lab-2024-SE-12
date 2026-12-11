import os
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import ExtraTreesRegressor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "pakistan_used_cars_clean.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "model.joblib")

def main():
    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["Price_lakh", "Brand", "Model", "Year"]).copy()

    feature_cols = [
        "Brand",
        "Model",
        "Year",
        "Condition",
        "Fuel",
        "Registered City",
        "Transaction Type",
        "KMs Driven",
    ]
    X = df[feature_cols]
    y = df["Price_lakh"]

    categorical_cols = [
        "Brand",
        "Model",
        "Condition",
        "Fuel",
        "Registered City",
        "Transaction Type",
    ]
    numeric_cols = ["Year", "KMs Driven"]

    cat_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    num_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", cat_pipeline, categorical_cols),
            ("num", num_pipeline, numeric_cols),
        ]
    )

    # ExtraTreesRegressor preserves exact brand/model price scales (e.g., BMW, Prado, Civic) without under-predicting
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", ExtraTreesRegressor(n_estimators=70, max_depth=28, min_samples_leaf=1, random_state=42, n_jobs=-1)),
        ]
    )

    pipeline.fit(X, y)

    brands = sorted(df["Brand"].dropna().unique().tolist())
    models_by_brand = {
        b: sorted(df[df["Brand"] == b]["Model"].dropna().unique().tolist())
        for b in brands
    }
    years_by_model = {}
    for (b, m), grp in df.groupby(["Brand", "Model"]):
        years_by_model[f"{b}||{m}"] = {
            "min_year": int(grp["Year"].min()),
            "max_year": int(grp["Year"].max()),
            "median_year": int(grp["Year"].max()),
            "median_kms": int(grp["KMs Driven"].median()) if grp["KMs Driven"].notna().any() else 55000,
        }

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    metadata = {
        "pipeline": pipeline,
        "brands": brands,
        "models_by_brand": models_by_brand,
        "years_by_model": years_by_model,
        "conditions": sorted(df["Condition"].dropna().unique().tolist()),
        "fuels": sorted(df["Fuel"].dropna().unique().tolist()),
        "registered_cities": sorted(df["Registered City"].dropna().unique().tolist()),
        "transaction_types": sorted(df["Transaction Type"].dropna().unique().tolist()),
        "year_min": int(df["Year"].min()),
        "year_max": int(df["Year"].max()),
        "total_records": int(len(df)),
    }
    joblib.dump(metadata, MODEL_PATH, compress=3)
    size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
    print(f"Trained on {len(df)} rows. Saved {MODEL_PATH} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    main()
