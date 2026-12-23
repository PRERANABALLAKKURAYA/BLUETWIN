"""Copernicus Marine monthly chlorophyll (gap-free multi-sensor L4), aggregated to 1-degree cell-years.
Run `copernicusmarine login` first (free account). VERIFY the dataset ID in the Copernicus catalogue."""
import argparse
import numpy as np
import pandas as pd
import xarray as xr
import copernicusmarine
from ..common import RAW, PROC, CELL, regions

DATASET = "cmems_obs-oc_glo_bgc-plankton_my_l4-gapfree-multi-4km_P1M"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    ap.add_argument("--start", default="1998-01-01")
    ap.add_argument("--end", default="2024-12-31")
    ap.add_argument("--dataset-id", default=DATASET)
    a = ap.parse_args()
    x0, y0, x1, y1 = regions()[a.region]["bbox"]
    fname = f"chl_{a.region}.nc"
    copernicusmarine.subset(dataset_id=a.dataset_id, variables=["CHL"],
                            minimum_longitude=x0, maximum_longitude=x1, minimum_latitude=y0, maximum_latitude=y1,
                            start_datetime=a.start, end_datetime=a.end, output_filename=fname, output_directory=str(RAW))
    ds = xr.open_dataset(RAW / fname)
    yearly = ds["CHL"].resample(time="1YS").mean()
    df = yearly.to_dataframe().reset_index().dropna(subset=["CHL"])
    df["year"] = pd.to_datetime(df["time"]).dt.year
    df["cell_lat"] = np.floor(df["latitude"] / CELL) * CELL + CELL / 2
    df["cell_lon"] = np.floor(df["longitude"] / CELL) * CELL + CELL / 2
    out = df.groupby(["cell_lat", "cell_lon", "year"], as_index=False)["CHL"].mean().rename(columns={"CHL": "chl_mean"})
    out.to_parquet(PROC / f"chl_cell_year_{a.region}.parquet")
    print("chlorophyll cell-years:", len(out))


if __name__ == "__main__":
    main()
