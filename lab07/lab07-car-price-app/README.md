# AutoWorth PK · Used Car Price Estimator (Lab 07)

CS-3105 Machine Learning Lab · Lab 07 "From trained model to real use"

Takes the **Lab 06 multiple linear regression model** (OLX Pakistan used-car ads), extends it with car condition and city,
saves it with `joblib`, serves it with **FastAPI** and gives people a welcome page + form to get a price estimate
with a breakdown of what makes up the price.

**Live URL:** _paste your Vercel link here_

## What is inside

| Path | Job |
|---|---|
| `Lab07.ipynb` | Rebuilds the Lab 06 model, saves it, tests it, writes all project files |
| `saved-model/` | `model.joblib` (used by the API), `model_lab06.joblib` (plain Lab 06 model), `metadata.json`, `input_schema.json`, `metrics.json` |
| `backend/` | `main.py` (routes), `schemas.py` (request/response checks), `service.py` (loads model, predicts) |
| `api/index.py` | Entry point Vercel uses to start the FastAPI app |
| `public/` | The web page: `index.html`, `styles.css`, `app.js` |
| `tests/` | Good and bad request checks (`pytest`) |
| `data/` | `pakistan_used_cars_clean.csv` (only for training; not deployed) |

## API

| Route | Use |
|---|---|
| `GET /options` | Valid car models, fuels, year and km limits (fills the form) |
| `GET /health` | Is the API and model ready? |
| `POST /predict` | Send `{"model": "Civic", "year": 2016, "km": 60000, "fuel": "Petrol", "condition": "Used", "city": "Karachi"}`, get the estimate, range and breakdown |

Interactive docs: `/docs`.

## Run on your computer

```bash
pip install -r requirements-dev.txt
uvicorn backend.main:app --reload
# open http://127.0.0.1:8000        (form)
# open http://127.0.0.1:8000/docs   (API docs)
pytest -q
```

## Deploy on Vercel

1. Push this folder to a GitHub repository (the files must be at the repository root).
2. On vercel.com: **Add New → Project → import the repository → Deploy** (no settings to change).
3. Open the URL Vercel gives you, test the form, then add the link at the top of this file.

## Notes and limits

* Model: Linear Regression on age, mileage (thousand km), CNG flag, new/used, car model (one-hot, Alto = baseline) and city (one-hot, Islamabad = baseline).
* Dataset columns: `Brand` follows from the car model, `Price` is the same as `Price_lakh` (target), `Transaction Type` is Cash for all selected cars.
* Trained on six popular cars, cash ads, 2005–2018. Prices are from the 2020 listings (age = 2020 − year).
* Typical test error is about 1.2 lakh PKR. The API warns when a car is unusual for its model.
* The model file is only valid with the same scikit-learn version it was saved with (see `requirements.txt`).
