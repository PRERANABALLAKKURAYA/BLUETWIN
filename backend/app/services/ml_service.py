"""Serves the trained richness models. The what-if response is a model response to environmental
features (associational), not proof of causation. When a warming scenario pushes most cells beyond
the temperatures seen in training, the result is flagged as unreliable."""
import json
from functools import lru_cache
import joblib
import numpy as np
import pandas as pd
from ..config import settings
from ..regions import get_region

# If more than this share of cells would be warmer than anything in the training data,
# the change is reported as unreliable.
MAX_EXTRAPOLATION = 0.25


class ModelNotReady(RuntimeError):
    pass


@lru_cache
def _load():
    d = settings.model_dir
    need = ["richness_mean.joblib", "richness_q10.joblib", "richness_q90.joblib", "model_card.json"]
    missing = [n for n in need if not (d / n).exists()]
    proc = settings.data_dir / "processed"
    for n in ("cell_year.parquet", "cell_monthly.parquet"):
        if not (proc / n).exists():
            missing.append(n)
    if missing:
        raise ModelNotReady("Model or data not ready. Missing: " + ", ".join(missing) +
                            ". Run the pipeline: ingest, features, train (see docs/RUNBOOK.md).")
    return {
        "mean": joblib.load(d / "richness_mean.joblib"),
        "q10": joblib.load(d / "richness_q10.joblib"),
        "q90": joblib.load(d / "richness_q90.joblib"),
        "card": json.loads((d / "model_card.json").read_text()),
        "cell_year": pd.read_parquet(proc / "cell_year.parquet"),
        "monthly": pd.read_parquet(proc / "cell_monthly.parquet"),
    }


def is_ready() -> bool:
    try:
        _load()
        return True
    except ModelNotReady:
        return False


def model_card() -> dict:
    return _load()["card"]


def _in_box(df: pd.DataFrame, bbox) -> pd.DataFrame:
    x0, y0, x1, y1 = bbox
    return df[df.cell_lon.between(x0, x1) & df.cell_lat.between(y0, y1)]


def _run(cells: pd.DataFrame, monthly: pd.DataFrame, delta: float, m: dict) -> dict:
    feats = m["card"]["features"]
    X = cells.copy()
    mo = monthly.assign(hot=(monthly.sst + delta > monthly.mmm + 1.0).astype(float))
    hot = (mo.groupby(["cell_lat", "cell_lon", "year"]).hot.sum()
             .groupby(level=[0, 1]).mean().rename("hot_new").reset_index())
    X = X.merge(hot, on=["cell_lat", "cell_lon"], how="left")
    for c in ("sst_mean", "sst_max", "sst_anom"):
        X[c] = X[c] + delta
    X["hot_months"] = X["hot_new"].fillna(X["hot_months"])
    X["log_effort"] = m["card"]["reference_log_effort"]  # hold sampling effort constant
    X = X[feats]
    out = {k: np.clip(np.expm1(m[k].predict(X)), 0, None) for k in ("mean", "q10", "q90")}
    return {"mean": float(out["mean"].mean()), "q10": float(out["q10"].mean()),
            "q90": float(out["q90"].mean()), "per_cell": out}


def predict(region_id: str, delta_sst: float = 0.0, baseline_years: int = 5) -> dict:
    m = _load()
    region = get_region(region_id)
    sel = _in_box(m["cell_year"], region["bbox"])
    if sel.empty:
        raise ModelNotReady(f"No cells for {region_id} in cell_year.parquet.")
    ymax = int(sel.year.max())
    win = sel[sel.year > ymax - baseline_years]
    cells = win.groupby(["cell_lat", "cell_lon"], as_index=False).mean(numeric_only=True)
    mo = _in_box(m["monthly"], region["bbox"])
    mo = mo[mo.year > ymax - baseline_years]
    base = _run(cells, mo, 0.0, m)
    scen = _run(cells, mo, delta_sst, m)

    # Extrapolation check: how many cells would be warmer than anything seen in training?
    train_min = float(m["cell_year"].sst_mean.min())
    train_max = float(m["cell_year"].sst_mean.max())
    outside = float(((cells["sst_mean"] + delta_sst) > train_max).mean())
    reliable = outside <= MAX_EXTRAPOLATION

    strip = lambda d: {k: d[k] for k in ("mean", "q10", "q90")}
    notes = ["Richness is expected species per 1-degree cell at a fixed, standard sampling effort.",
             "The band is the mean of cell-level 10th-90th percentile predictions, an approximation.",
             *m["card"]["caveats"]]
    if not reliable:
        notes.insert(0, f"{round(outside * 100)}% of cells would be warmer than anything in the training data "
                        f"({train_min:.1f} to {train_max:.1f} C), so the change below is not a reliable estimate.")
    return {
        "label": "model-generated",
        "region_id": region_id, "delta_sst": delta_sst, "baseline_window": [ymax - baseline_years + 1, ymax],
        "baseline": strip(base), "scenario": strip(scen),
        "change_pct": 100.0 * (scen["mean"] - base["mean"]) / max(base["mean"], 1e-9),
        "n_cells": int(len(cells)),
        "extrapolation_fraction": outside,
        "reliable": reliable,
        "train_sst_range": [train_min, train_max],
        "notes": notes,
        "model_metrics": m["card"]["metrics"],
    }