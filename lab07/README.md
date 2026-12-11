# AutoPulse Pakistan — Dataset-Exact Car Price & Mileage Estimator (ML Lab 07)

Trained directly on the provided `pakistan_used_cars_clean.csv` dataset (20,484 records, 23 Brands, 303 Models, 61 Cities, Years 1915–2020).

## Run Locally
```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```
Open `http://127.0.0.1:8000` in your browser.

## Deploy on Vercel
1. Push all files inside this folder to a GitHub repository.
2. Import the repository in Vercel (`vercel.json` is already configured).
3. Click **Deploy**.
