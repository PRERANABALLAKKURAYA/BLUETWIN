"""Train species-richness models on observed OBIS/GBIF cell-years plus environment.
Validation is SPATIAL (5-degree blocks held out) and TEMPORAL (last years held out), because random splits
leak information between neighbouring cells and overstate skill. Skill is reported honestly in model_card.json."""
import json
import datetime as dt
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold
from xgboost import XGBRegressor
from ..common import PROC, MODELS

FEATURES = ["sst_mean", "sst_max", "sst_anom", "hot_months", "chl_mean", "mean_elev", "shallow_frac",
            "mpa_frac", "cell_lat", "cell_lon", "log_effort"]
XGB = dict(n_estimators=400, max_depth=5, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, n_jobs=-1, random_state=0)


def metrics(y_log, p_log):
    y, p = np.expm1(y_log), np.clip(np.expm1(p_log), 0, None)
    return {"r2_log": float(r2_score(y_log, p_log)), "mae_species": float(mean_absolute_error(y, p))}


def main():
    df = pd.read_parquet(PROC / "cell_year.parquet")
    df["log_effort"] = np.log1p(df.n_records)
    y = np.log1p(df.richness.values)
    X = df[FEATURES]
    groups = (np.floor(df.cell_lat / 5).astype(int).astype(str) + "_" + np.floor(df.cell_lon / 5).astype(int).astype(str)).values

    cv = {"xgboost": [], "random_forest": [], "mean_baseline": []}
    for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
        xgb = XGBRegressor(**XGB).fit(X.iloc[tr], y[tr])
        rf = RandomForestRegressor(n_estimators=300, n_jobs=-1, random_state=0).fit(X.iloc[tr].fillna(-9), y[tr])
        cv["xgboost"].append(metrics(y[te], xgb.predict(X.iloc[te])))
        cv["random_forest"].append(metrics(y[te], rf.predict(X.iloc[te].fillna(-9))))
        cv["mean_baseline"].append(metrics(y[te], np.full(len(te), y[tr].mean())))
    spatial = {k: {m: float(np.mean([f[m] for f in v])) for m in v[0]} for k, v in cv.items()}

    cut = df.year.max() - 3
    tr, te = np.where(df.year <= cut)[0], np.where(df.year > cut)[0]
    temporal = metrics(y[te], XGBRegressor(**XGB).fit(X.iloc[tr], y[tr]).predict(X.iloc[te])) if len(te) and len(tr) else None

    mean = XGBRegressor(**XGB).fit(X, y)
    q10 = XGBRegressor(**XGB, objective="reg:quantileerror", quantile_alpha=0.1).fit(X, y)
    q90 = XGBRegressor(**XGB, objective="reg:quantileerror", quantile_alpha=0.9).fit(X, y)
    # importance on the last spatial fold's held-out block (honest, not in-sample)
    last_tr, last_te = list(GroupKFold(n_splits=5).split(X, y, groups))[-1]
    m_imp = XGBRegressor(**XGB).fit(X.iloc[last_tr], y[last_tr])
    imp = permutation_importance(m_imp, X.iloc[last_te], y[last_te], n_repeats=10, random_state=0)
    importance = sorted(({"feature": f, "importance": float(v)} for f, v in zip(FEATURES, imp.importances_mean)),
                        key=lambda d: -d["importance"])

    joblib.dump(mean, MODELS / "richness_mean.joblib")
    joblib.dump(q10, MODELS / "richness_q10.joblib")
    joblib.dump(q90, MODELS / "richness_q90.joblib")
    card = {
        "trained_at": dt.datetime.now(dt.timezone.utc).isoformat(), "rows": int(len(df)),
        "years": [int(df.year.min()), int(df.year.max())], "features": FEATURES,
        "reference_log_effort": float(df.log_effort.median()),
        "metrics": {"spatial_cv_5deg_blocks": spatial, "temporal_holdout_last_3_years": temporal},
        "feature_importance": importance,
        "data_sources": ["OBIS", "GBIF", "NOAA OISST v2.1", "Copernicus Marine chlorophyll", "GEBCO", "Protected Planet"],
        "caveats": ["Predictions are associations learned from observed records, not proof of cause.",
                    "Observed richness depends on sampling effort; scenarios hold effort constant.",
                    "Skill is measured on held-out regions and years; treat predictions outside the training range with caution.",
                    "Warming scenarios extrapolate beyond historically observed temperatures."]}
    (MODELS / "model_card.json").write_text(json.dumps(card, indent=2))
    print(json.dumps(card["metrics"], indent=2))


if __name__ == "__main__":
    main()
