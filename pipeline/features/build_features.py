"""Build the modelling table: one row per 1-degree ocean cell and year.
Target: richness = number of distinct species recorded (OBIS + GBIF, de-duplicated).
Sampling effort (n_records) is kept as a feature because richness counts depend strongly on it."""
import argparse
import numpy as np
import pandas as pd
import xarray as xr
from ..common import RAW, PROC, CELL, regions

MIN_RECORDS = 20


def load_occurrences(region: str) -> pd.DataFrame:
    frames = []
    for src in ("obis", "gbif"):
        for f in sorted((RAW / src / region).glob("*.parquet")):
            d = pd.read_parquet(f)
            if len(d):
                frames.append(d.assign(source=src))
    if not frames:
        raise SystemExit("No occurrences found. Run the ingest scripts first.")
    df = pd.concat(frames, ignore_index=True)
    df = df.rename(columns={"decimalLatitude": "lat", "decimalLongitude": "lon", "date_year": "year"})
    df = df.dropna(subset=["species", "lat", "lon", "year"])
    df["year"] = df["year"].astype(int)
    return df.drop_duplicates(["species", "lat", "lon", "year"])


def to_cell(v: pd.Series) -> pd.Series:
    return np.floor(v / CELL) * CELL + CELL / 2


def hot_months(monthly: pd.DataFrame, delta: float = 0.0) -> pd.DataFrame:
    """Months per year in which SST exceeds the local maximum monthly mean (MMM) + 1 deg C (a bleaching-stress proxy)."""
    m = monthly.assign(hot=(monthly.sst + delta > monthly.mmm + 1.0).astype(float))
    return m.groupby(["cell_lat", "cell_lon", "year"], as_index=False).hot.sum().rename(columns={"hot": "hot_months"})


def sst_tables(region: str):
    ds = xr.open_dataset(RAW / f"oisst_{region}.nc")
    df = ds["sst"].to_dataframe().reset_index().dropna(subset=["sst"])
    df["year"], df["month"] = df.time.dt.year, df.time.dt.month
    df["cell_lat"], df["cell_lon"] = to_cell(df.latitude), to_cell(df.longitude)
    clim = df[(df.year >= 1985) & (df.year <= 2012)].groupby(["cell_lat", "cell_lon", "month"]).sst.mean()
    mmm = clim.groupby(level=[0, 1]).max().rename("mmm")
    cmean = clim.groupby(level=[0, 1]).mean().rename("clim_mean")
    monthly = df[["cell_lat", "cell_lon", "year", "month", "sst"]].merge(mmm.reset_index(), on=["cell_lat", "cell_lon"])
    yearly = monthly.groupby(["cell_lat", "cell_lon", "year"], as_index=False).agg(sst_mean=("sst", "mean"), sst_max=("sst", "max"))
    yearly = yearly.merge(cmean.reset_index(), on=["cell_lat", "cell_lon"])
    yearly["sst_anom"] = yearly.sst_mean - yearly.clim_mean
    yearly = yearly.merge(hot_months(monthly), on=["cell_lat", "cell_lon", "year"]).drop(columns="clim_mean")
    return monthly, yearly


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    a = ap.parse_args()
    occ = load_occurrences(a.region)
    occ["cell_lat"], occ["cell_lon"] = to_cell(occ.lat), to_cell(occ.lon)
    agg = occ.groupby(["cell_lat", "cell_lon", "year"], as_index=False).agg(
        richness=("species", "nunique"), n_records=("species", "size"))
    sp = occ.groupby(["species", "cell_lat", "cell_lon"], as_index=False).agg(
        n_records=("year", "size"), first_year=("year", "min"), last_year=("year", "max"))
    sp.to_parquet(PROC / "species_cell.parquet")

    bathy = pd.read_parquet(PROC / f"bathymetry_{a.region}.parquet")
    bathy = bathy[bathy.ocean_frac >= 0.5]  # drop mostly-land cells (removes terrestrial GBIF records)
    monthly, yearly = sst_tables(a.region)
    monthly.to_parquet(PROC / "cell_monthly.parquet")

    df = agg.merge(bathy, on=["cell_lat", "cell_lon"]).merge(yearly, on=["cell_lat", "cell_lon", "year"])
    chl = PROC / f"chl_cell_year_{a.region}.parquet"
    df = df.merge(pd.read_parquet(chl), on=["cell_lat", "cell_lon", "year"], how="left") if chl.exists() else df.assign(chl_mean=np.nan)
    mpa = PROC / f"mpa_{a.region}.parquet"
    df = df.merge(pd.read_parquet(mpa), on=["cell_lat", "cell_lon"], how="left") if mpa.exists() else df.assign(mpa_frac=np.nan)
    df = df[df.n_records >= MIN_RECORDS].reset_index(drop=True)
    df.to_parquet(PROC / "cell_year.parquet")
    print(f"cell_year rows: {len(df)}, years {df.year.min()}-{df.year.max()}, cells {df[['cell_lat','cell_lon']].drop_duplicates().shape[0]}")


if __name__ == "__main__":
    main()
