import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from api.schemas import CarFeatures, PredictionResponse
from api.service import service

app = FastAPI(title="AutoPulse Pakistan — Dataset-Exact Car Valuation Engine", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI_DIR = os.path.join(BASE_DIR, "ui")

@app.get("/health")
def health_check():
    return {"status": "healthy", "brand": "AutoPulse Pakistan", "model_loaded": True}

@app.get("/options")
def get_options():
    return service.get_options()

@app.post("/predict", response_model=PredictionResponse)
def predict_price(features: CarFeatures):
    return service.predict(features)

if os.path.exists(UI_DIR):
    app.mount("/static", StaticFiles(directory=UI_DIR), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse(os.path.join(UI_DIR, "index.html"))
