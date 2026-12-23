"""Within-cell test: do warmer-than-usual years show lower richness, controlling for effort?"""
import numpy as np
import pandas as pd
from ..common import PROC

df = pd.read_parquet(PROC / "cell_year.parquet")
df["y"] = np.log1p(df.richness)
df["log_effort"] = np.log1p(df.n_records)
key = ["cell_lat", "cell_lon"]
df = df[df.groupby(key).year.transform("count") >= 3].copy()
cols = ["y", "log_effort", "sst_anom", "hot_months"]
for c in cols:
    df[c + "_d"] = df[c] - df.groupby(key)[c].transform("mean")
n_cells = df.groupby(key).ngroups
for term in ["sst_anom", "hot_months"]:
    X = df[["log_effort_d", term + "_d"]].values
    y = df["y_d"].values
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    s2 = resid @ resid / (len(y) - X.shape[1] - n_cells)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    print(f"{term}: effect on log richness per unit = {beta[1]:+.3f}  (se {se[1]:.3f}, t = {beta[1]/se[1]:+.1f})")
print("rows used:", len(df), "cells:", n_cells)