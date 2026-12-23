from fastapi import APIRouter, HTTPException, Query
from ..services import bleaching_service

router = APIRouter(prefix="/api/bleaching", tags=["bleaching"])


@router.get("")
def bleaching(region_id: str, delta_sst: float = Query(0.0, ge=0.0, le=6.0),
              baseline_years: int = Query(10, ge=1, le=10)):
    try:
        return bleaching_service.assess(region_id, delta_sst, baseline_years)
    except bleaching_service.BleachingDataMissing as e:
        raise HTTPException(503, str(e))