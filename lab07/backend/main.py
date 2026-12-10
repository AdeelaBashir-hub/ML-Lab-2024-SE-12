"""FastAPI app: three routes -> /options, /health, /predict."""
import logging
from pathlib import Path

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import service
from .schemas import CarRequest, PredictionResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("car-price")

app = FastAPI(
    title="Used Car Price Estimator",
    description="Lab 07 - serves the Lab 06 multiple linear regression model.",
    version="1.0.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

router = APIRouter()


@router.get("/options")
def options():
    """Valid choices for the form."""
    return service.get_options()


@router.get("/health")
def health():
    """Is the API (and the model) ready?"""
    ready = service.is_ready()
    return {"status": "ok" if ready else "model_not_loaded", "model_loaded": ready}


@router.post("/predict", response_model=PredictionResponse)
def predict(car: CarRequest):
    """Send car details, receive a price estimate."""
    try:
        return service.predict(car.model, car.year, car.km, car.fuel, car.condition, car.city)
    except ValueError as exc:                       # bad detail -> tell the user what to fix
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception:                               # technical failure -> record it for the team
        log.exception("prediction failed")
        raise HTTPException(status_code=500, detail="Something went wrong on our side. Please try again.")


# Same routes at / and at /api so both work locally and on Vercel.
app.include_router(router)
app.include_router(router, prefix="/api", include_in_schema=False)

# Local run only: also serve the web page from public/ (on Vercel the CDN serves public/ itself).
PUBLIC = Path(__file__).resolve().parent.parent / "public"
if PUBLIC.exists():
    app.mount("/", StaticFiles(directory=PUBLIC, html=True), name="ui")
