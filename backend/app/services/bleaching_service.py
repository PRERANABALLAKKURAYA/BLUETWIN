"""Coral heat-stress indicator using NOAA Coral Reef Watch definitions, approximated from monthly SST.
Hotspot = months where SST exceeds the cell's maximum monthly mean (MMM) by 1 C or more.
DHW is approximated as 4 x the 3-month rolling sum of hotspots >= 1 C (12 weeks ~ 3 months).
Every cell-year is classified by its own yearly peak, so year-to-year variability is kept.
Monthly means smooth out daily peaks, so values understate NOAA's daily-based DHW."""
from functools import lru_cache
import numpy as np
import pandas as pd
from ..config import settings
from ..regions import get_region

REF_PERIOD = (1995, 2014)  # CMIP6 warming values are relative to this period
DEFAULT_YEARS = 10
LABELS = {
    "none": "No heat stress (DHW 0)",
    "alert1": "Alert 1 (DHW 4 to 8)",
    "alert2": "Alert 2 (DHW 8 to 12)",
    "alert3plus": "Alert 3 to 5 (DHW 12 or more)",
}


class BleachingDataMissing(RuntimeError):
    pass


@lru_cache
def _load() -> pd.DataFrame:
    proc = settings.data_dir / "processed"
    for n in ("cell_monthly.parquet", "cell_year.parquet"):
        if not (proc / n).exists():
            raise BleachingDataMissing(f"{n} is missing. Run the feature build step (see docs/RUNBOOK.md).")
    monthly = pd.read_parquet(proc / "cell_monthly.parquet")
    cells = pd.read_parquet(proc / "cell_year.parquet")[["cell_lat", "cell_lon"]].drop_duplicates()
    monthly = monthly.merge(cells, on=["cell_lat", "cell_lon"])
    return monthly.sort_values(["cell_lat", "cell_lon", "year", "month"]).reset_index(drop=True)


def _region(region_id: str) -> pd.DataFrame:
    x0, y0, x1, y1 = get_region(region_id)["bbox"]
    m = _load()
    out = m[m.cell_lon.between(x0, x1) & m.cell_lat.between(y0, y1)]
    if out.empty:
        raise BleachingDataMissing(f"No temperature cells found for {region_id}.")
    return out


def _window(m: pd.DataFrame, baseline_years: int) -> tuple[int, int]:
    ymax = int(m.year.max())
    return ymax - baseline_years + 1, ymax


def already_warmed(region_id: str, baseline_years: int = DEFAULT_YEARS) -> float:
    """Observed warming between the CMIP6 reference period and the baseline years, same cells."""
    m = _region(region_id)
    a, b = _window(m, baseline_years)
    ref = m[m.year.between(*REF_PERIOD)].sst.mean()
    now = m[m.year.between(a, b)].sst.mean()
    return float(now - ref)


def _peaks(m: pd.DataFrame, delta: float, window: tuple[int, int]) -> np.ndarray:
    """Yearly peak DHW for every cell-year in the window (not averaged across years)."""
    hs = m.sst + delta - m.mmm
    d = m.assign(hs=hs.where(hs >= 1.0, 0.0))
    d["dhw"] = 4.0 * d.groupby(["cell_lat", "cell_lon"]).hs.transform(lambda s: s.rolling(3, min_periods=1).sum())
    d = d[d.year.between(*window)]
    return d.groupby(["cell_lat", "cell_lon", "year"]).dhw.max().values


def _levels(peak: np.ndarray) -> list[dict]:
    masks = {
        "none": peak <= 1e-9,
        "alert1": (peak >= 4) & (peak < 8),
        "alert2": (peak >= 8) & (peak < 12),
        "alert3plus": peak >= 12,
    }
    return [{"key": k, "label": LABELS[k], "share": float(v.mean())} for k, v in masks.items()]


def assess(region_id: str, delta_sst: float = 0.0, baseline_years: int = DEFAULT_YEARS) -> dict:
    m = _region(region_id)
    a, b = _window(m, baseline_years)
    peak = _peaks(m, delta_sst, (a, b))
    return {
        "label": "literature-based (NOAA Coral Reef Watch thresholds), approximated from monthly SST",
        "region_id": region_id, "delta_sst": delta_sst, "baseline_window": [a, b],
        "n_cells": int(m[["cell_lat", "cell_lon"]].drop_duplicates().shape[0]), "n_cell_years": int(len(peak)),
        "levels": _levels(peak),
        "share_bleaching_likely": float((peak >= 4).mean()),
        "peak_dhw": {"median": float(np.median(peak)), "p90": float(np.percentile(peak, 90)), "mean": float(peak.mean())},
        "notes": [
            "Heat stress is the accumulated degree heating weeks (DHW) above each cell's usual warmest month plus 1 C, as defined by NOAA Coral Reef Watch.",
            "Computed from monthly mean temperatures with 12 weeks approximated as 3 months. One month at least 1 C above the usual warmest month already counts as DHW 4 or more, so this version has no 'Warning' level and the step from no stress to bleaching-likely is abrupt. Monthly means also hide daily peaks.",
            "The warmest-month reference is the 1985 to 2012 average of this dataset, not NOAA's own climatology.",
            "Each cell-year is classified by its own yearly peak, so the real year-to-year variability of the baseline years is kept.",
            "Warming is added equally to every month, and corals may acclimate or adapt, which this does not model. Results above DHW 20 are beyond NOAA's scale.",
            "Thresholds follow NOAA Coral Reef Watch's Bleaching Alert scale (version 3.1). Real bleaching also depends on species, local history and acclimation.",
            "This is an exposure indicator, not a prediction of species loss.",
        ],
    }