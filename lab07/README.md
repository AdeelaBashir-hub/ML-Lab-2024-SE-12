# Used Car Price & Mileage Estimator (ML Lab 07)

Full-stack FastAPI + Scikit-Learn application ready for GitHub and Vercel deployment.

## Run Locally
```bash
pip install -r requirements.txt
python train_and_save.py
uvicorn api.main:app --reload
```
Open `http://127.0.0.1:8000` in your browser.

## Deploy on Vercel
1. Push this entire folder to a GitHub repository.
2. Import the repository in Vercel (`vercel.json` is already configured).
3. Click **Deploy**.
