"""Scenario comparison based on heat-stress exposure (NOAA Coral Reef Watch thresholds) under CMIP6 warming.
Conservation interventions are described qualitatively. No numeric effect sizes are applied, because none
have been sourced yet and local management does not change ocean temperature."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from ..config import settings
from . import bleaching_service

ASSUMPTIONS = Path(__file__).resolve().parents[1] / "data" / "scenario_assumptions.json"


class MissingClimateData(RuntimeError):
    pass


def load_assumptions() -> dict:
    return json.loads(ASSUMPTIONS.read_text())


def climate_delta(ssp: str, horizon: int) -> tuple[float, float, float, int]:
    f = settings.data_dir / "processed" / "cmip_delta_sst.csv"
    if not f.exists():
        raise MissingClimateData("cmip_delta_sst.csv missing. Run: python -m pipeline.ingest.cmip6")
    df = pd.read_csv(f)
    window = "2041-2060" if horizon <= 2060 else "2081-2100"
    d = df[(df.scenario == ssp) & (df.window == window)].delta_sst
    if len(d) < 2:
        raise MissingClimateData(f"Fewer than 2 CMIP6 models for {ssp} {window}.")
    return float(d.min()), float(np.median(d)), float(d.max()), int(len(d))


def simulate(region_id: str, ssp: str, horizon: int, interventions: list[str]) -> dict:
    lo, mid, hi, n = climate_delta(ssp, horizon)
    already = bleaching_service.already_warmed(region_id)
    cases = [("baseline", "Baseline years", 0.0, None),
             ("low", "Lowest model", max(0.0, lo - already), lo),
             ("median", "Median model", max(0.0, mid - already), mid),
             ("high", "Highest model", max(0.0, hi - already), hi)]
    results = []
    for key, label, extra, cmip in cases:
        a = bleaching_service.assess(region_id, extra)
        results.append({"key": key, "label": label, "extra_warming_c": extra, "cmip_warming_c": cmip,
                        "levels": a["levels"], "share_bleaching_likely": a["share_bleaching_likely"],
                        "peak_dhw": a["peak_dhw"]})
    meta = load_assumptions()
    return {
        "label": "literature-based heat-stress exposure",
        "region_id": region_id, "ssp": ssp, "horizon": horizon, "n_models": n,
        "already_warmed_c": already, "baseline_window": bleaching_service.assess(region_id, 0.0)["baseline_window"],
        "results": results,
        "interventions": {k: meta["interventions"][k] for k in interventions},
        "assumptions_status": meta["status"], "assumptions_note": meta["note"],
        "caveats": [
            "Warming comes from only %d CMIP6 models, shown as lowest, median and highest. That is a small ensemble." % n,
            "CMIP6 warming is measured against 1995 to 2014. The warming already seen in the baseline years is subtracted, but models and satellite data differ.",
            "The same warming is applied to every month of the year, which ignores seasonal and El Nino differences.",
            *bleaching_service.assess(region_id, 0.0)["notes"][1:3],
        ],
    }