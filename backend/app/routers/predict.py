from fastapi import APIRouter, HTTPException
from ..schemas import PredictRequest
from ..services import ml_service

router = APIRouter(prefix="/api", tags=["prediction"])


@router.get("/model-card")
def model_card():
    try:
        return ml_service.model_card()
    except ml_service.ModelNotReady as e:
        raise HTTPException(503, str(e))


@router.post("/predict")
def predict(req: PredictRequest):
    try:
        return ml_service.predict(req.region_id, req.delta_sst, req.baseline_years)
    except ml_service.ModelNotReady as e:
        raise HTTPException(503, str(e))
