"""Regional SST warming from CMIP6 (Pangeo cloud catalogue, anonymous access).
Output: data/processed/cmip_delta_sst.csv with one row per model x scenario x window:
delta = mean SST in the future window minus mean SST in 1995-2014. Area weighting is not applied (approximation)."""
import argparse
import fsspec
import numpy as np
import pandas as pd
import xarray as xr
from ..common import PROC, regions

CATALOG = "https://storage.googleapis.com/cmip6/pangeo-cmip6.csv"
SCEN = ["ssp126", "ssp245", "ssp585"]
WINDOWS = {"2041-2060": (2041, 2060), "2081-2100": (2081, 2100)}


def regional_series(zstore: str, bbox) -> pd.Series:
    x0, y0, x1, y1 = bbox
    ds = xr.open_zarr(fsspec.get_mapper(zstore, token="anon"), consolidated=True, use_cftime=True)
    lat = ds["lat"] if "lat" in ds else ds["latitude"]
    lon = (ds["lon"] if "lon" in ds else ds["longitude"]) % 360
    mask = (lat >= y0) & (lat <= y1) & (lon >= x0 % 360) & (lon <= x1 % 360)
    da = ds["tos"].where(mask).mean(dim=list(lat.dims))
    return da.groupby("time.year").mean().to_series()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    ap.add_argument("--max-models", type=int, default=8)
    a = ap.parse_args()
    bbox = regions()[a.region]["bbox"]
    cat = pd.read_csv(CATALOG)
    cat = cat[(cat.table_id == "Omon") & (cat.variable_id == "tos") & (cat.grid_label == "gn")]
    models = [m for m, g in cat.groupby("source_id") if set(["historical", *SCEN]) <= set(g.experiment_id)]
    rows = []
    for m in models[: a.max_models]:
        g = cat[cat.source_id == m]
        try:
            member = sorted(set.intersection(*[set(g[g.experiment_id == e].member_id) for e in ["historical", *SCEN]]))[0]
            hist = regional_series(g[(g.experiment_id == "historical") & (g.member_id == member)].zstore.iloc[0], bbox)
            ref = hist.loc[1995:2014].mean()
            for s in SCEN:
                fut = regional_series(g[(g.experiment_id == s) & (g.member_id == member)].zstore.iloc[0], bbox)
                for w, (a0, a1) in WINDOWS.items():
                    rows.append({"model": m, "scenario": s, "window": w, "delta_sst": float(fut.loc[a0:a1].mean() - ref)})
            print("ok", m)
        except Exception as e:
            print("skip", m, type(e).__name__, e)
    out = pd.DataFrame(rows)
    out.to_csv(PROC / "cmip_delta_sst.csv", index=False)
    print(out.groupby(["scenario", "window"]).delta_sst.median())


if __name__ == "__main__":
    main()
