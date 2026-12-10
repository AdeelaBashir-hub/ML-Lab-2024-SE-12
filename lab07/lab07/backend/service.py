"""Loads the saved model once and turns car details into a price estimate."""
import json
import logging
from pathlib import Path

import joblib
import numpy as np

log = logging.getLogger("car-price")

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "saved-model"

_pipeline = None
_metadata = None
_schema = None


def load():
    """Load model + notes (only the first time; later calls reuse them)."""
    global _pipeline, _metadata, _schema
    if _pipeline is None:
        _pipeline = joblib.load(MODEL_DIR / "model.joblib")
        _metadata = json.loads((MODEL_DIR / "metadata.json").read_text(encoding="utf-8"))
        _schema = json.loads((MODEL_DIR / "input_schema.json").read_text(encoding="utf-8"))
        log.info("Model loaded: %s", _metadata.get("model_name"))
    return _pipeline, _metadata, _schema


def get_options() -> dict:
    _, meta, schema = load()
    return {
        "models": schema["models"],
        "fuels": schema["fuels"],
        "conditions": schema["conditions"],
        "cities": schema["cities"],
        "dataset": meta["dataset"],
        "metrics": meta["metrics"],
        "year": schema["year"],
        "km": schema["km"],
        "reference_year": meta["reference_year"],
        "typical_error_lakh": meta["metrics"]["test_mae_lakh"],
    }


def is_ready() -> bool:
    try:
        load()
        return True
    except Exception:  # noqa: BLE001
        log.exception("Model failed to load")
        return False


def _breakdown(pipeline, x, schema) -> list:
    """How each input moves the price (coefficient x value), as in Lab 06's interpretation."""
    reg = pipeline.named_steps["regression"]
    row = pipeline.named_steps["prep"].transform(x)[0]
    contrib = row * reg.coef_
    n_models, n_cities = len(schema["models"]) - 1, len(schema["cities"]) - 1
    groups = [("Age", contrib[0:1]), ("Mileage", contrib[1:2]), ("CNG fuel", contrib[2:3]),
              ("New condition", contrib[3:4]), ("Car model (vs Alto)", contrib[4:4 + n_models]),
              ("City (vs " + schema["cities"][0] + ")", contrib[4 + n_models:4 + n_models + n_cities])]
    out = [{"label": "Starting price (intercept)", "lakh": round(float(reg.intercept_), 2)}]
    out += [{"label": name, "lakh": round(float(v.sum()), 2) + 0.0} for name, v in groups]
    return out


def predict(model: str, year: int, km: int, fuel: str, condition: str = "Used", city: str = "Karachi") -> dict:
    pipeline, meta, schema = load()

    names = [m["name"] for m in schema["models"]]
    if model not in names:
        raise ValueError(f"Unknown car model '{model}'. Choose one of: {', '.join(names)}.")

    if city not in schema["cities"]:
        raise ValueError(f"Unknown city '{city}'. Choose one of: {', '.join(schema['cities'])}.")

    ref_year = meta["reference_year"]
    age = ref_year - year
    km_k = km / 1000.0
    cng = 1 if fuel == "CNG" else 0

    # Same column order as training: Age, KM_k, CNG, New, Model, City
    new = 1 if condition == "New" else 0
    x = np.array([[age, km_k, cng, new, model, city]], dtype=object)
    raw = float(pipeline.predict(x)[0])
    breakdown = _breakdown(pipeline, x, schema)

    warnings = []
    est = raw
    if raw < 0.5:
        est = 0.5
        warnings.append("The model gave a very low or negative value for these details, "
                        "so the estimate is shown at a minimum of 0.5 lakh. Treat it with caution.")

    info = next(m for m in schema["models"] if m["name"] == model)
    if not (info["year_lo"] <= year <= info["year_hi"]) or not (info["km_lo"] <= km <= info["km_hi"]):
        warnings.append(f"Few {info['label']} ads in the data are like this (year or mileage is unusual), "
                        "so this estimate is less reliable.")
    if info["ads"] < 300:
        warnings.append(f"Only {info['ads']} {info['label']} ads were used for training, so treat the estimate as rough.")

    err = meta["metrics"]["test_mae_lakh"]
    low, high = max(est - err, 0.0), est + err
    log.info("predict ok: %s %s %skm %s -> %.2f lakh", model, year, km, fuel, est)

    return {
        "estimate_lakh": round(est, 2),
        "estimate_pkr": int(round(est * 100000, -3)),
        "currency": "PKR",
        "range_lakh": [round(low, 2), round(high, 2)],
        "range_pkr": [int(round(low * 100000, -3)), int(round(high * 100000, -3))],
        "warning": " ".join(warnings) if warnings else None,
        "car": {"label": info["label"], "year": year, "km": km, "fuel": fuel, "condition": condition, "city": city},
        "breakdown": breakdown,
    }
