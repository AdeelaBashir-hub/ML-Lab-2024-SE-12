"""Run with:  pytest -q   (needs: pip install pytest httpx)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from backend import main as backend_main  # noqa: E402

client = TestClient(backend_main.app)
GOOD = {"model": "Civic", "year": 2016, "km": 60000, "fuel": "Petrol", "condition": "Used", "city": "Karachi"}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["model_loaded"] is True


def test_options_lists_six_models():
    r = client.get("/options")
    assert r.status_code == 200
    body = r.json()
    assert len(body["models"]) == 6 and body["fuels"] == ["Petrol", "CNG"]
    assert body["conditions"] == ["Used", "New"] and "Lahore" in body["cities"]
    assert body["dataset"]["ads"] > 20000


def test_predict_good_request():
    r = client.post("/predict", json=GOOD)
    assert r.status_code == 200
    body = r.json()
    assert 15 < body["estimate_lakh"] < 25          # Lab 06 gave about 20.0 lakh
    assert body["range_lakh"][0] < body["estimate_lakh"] < body["range_lakh"][1]


def test_predict_year_out_of_range():
    assert client.post("/predict", json={**GOOD, "year": 1999}).status_code == 422


def test_predict_negative_km():
    assert client.post("/predict", json={**GOOD, "km": -5}).status_code == 422


def test_predict_unknown_model():
    r = client.post("/predict", json={**GOOD, "model": "Ferrari"})
    assert r.status_code == 422 and "Unknown car model" in r.json()["detail"]


def test_predict_bad_fuel():
    assert client.post("/predict", json={**GOOD, "fuel": "Diesel"}).status_code == 422


def test_api_prefix_also_works():
    assert client.get("/api/health").status_code == 200


def test_new_car_costs_more_than_used():
    used = client.post("/predict", json=GOOD).json()["estimate_lakh"]
    new = client.post("/predict", json={**GOOD, "condition": "New"}).json()["estimate_lakh"]
    assert new > used


def test_breakdown_adds_up_to_estimate():
    body = client.post("/predict", json=GOOD).json()
    assert abs(sum(i["lakh"] for i in body["breakdown"]) - body["estimate_lakh"]) < 0.05


def test_unknown_city_and_condition():
    r = client.post("/predict", json={**GOOD, "city": "Atlantis"})
    assert r.status_code == 422 and "Unknown city" in r.json()["detail"]
    assert client.post("/predict", json={**GOOD, "condition": "Broken"}).status_code == 422
