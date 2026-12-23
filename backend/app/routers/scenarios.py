from fastapi import APIRouter, HTTPException
from ..schemas import ScenarioRequest
from ..services import bleaching_service, scenario_service

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])


@router.get("/assumptions")
def assumptions():
    return scenario_service.load_assumptions()


@router.post("/simulate")
def simulate(req: ScenarioRequest):
    try:
        return scenario_service.simulate(req.region_id, req.ssp, req.horizon, req.interventions)
    except (bleaching_service.BleachingDataMissing, scenario_service.MissingClimateData) as e:
        raise HTTPException(503, str(e))