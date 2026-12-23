from typing import Literal
from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    region_id: str
    delta_sst: float = Field(0.0, ge=0.0, le=6.0, description="Sea surface warming in deg C")
    baseline_years: int = Field(5, ge=1, le=10)


class ScenarioRequest(BaseModel):
    region_id: str
    ssp: Literal["ssp126", "ssp245", "ssp585"] = "ssp245"
    horizon: Literal[2050, 2090] = 2050
    interventions: list[Literal["mpa_expansion", "fishing_restrictions", "coral_restoration"]] = []


class AssistantRequest(BaseModel):
    question: str = Field(..., min_length=5, max_length=1000)
    top_k: int = Field(6, ge=1, le=12)
