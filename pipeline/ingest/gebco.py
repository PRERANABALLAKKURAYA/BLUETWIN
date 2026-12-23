"""GEBCO bathymetry to 1-degree cells. Download the GEBCO grid (NetCDF) manually from https://www.gebco.net
and place it at data/raw/gebco/GEBCO.nc (variable `elevation`, negative = below sea level)."""
import argparse
import numpy as np
import pandas as pd
import xarray as xr
from ..common import RAW, PROC, regions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    ap.add_argument("--file", default=str(RAW / "gebco" / "GEBCO.nc"))
    a = ap.parse_args()
    x0, y0, x1, y1 = regions()[a.region]["bbox"]
    ds = xr.open_dataset(a.file, chunks={"lat": 2400, "lon": 2400})
    e = ds["elevation"].sel(lat=slice(y0, y1), lon=slice(x0, x1))
    f = int(round(1.0 / float(abs(e.lat[1] - e.lat[0]))))
    co = lambda da: da.coarsen(lat=f, lon=f, boundary="trim").mean().compute()
    mean_elev = co(e.astype("float32"))
    ocean = co((e < 0).astype("float32"))
    shallow = co(((e < 0) & (e > -50)).astype("float32"))
    lat = np.arange(y0, y0 + mean_elev.sizes["lat"]) + 0.5
    lon = np.arange(x0, x0 + mean_elev.sizes["lon"]) + 0.5
    mk = lambda da, n: pd.DataFrame(da.values, index=lat, columns=lon).stack().rename(n)
    df = pd.concat([mk(mean_elev, "mean_elev"), mk(ocean, "ocean_frac"), mk(shallow, "shallow_frac")], axis=1)
    df.index.names = ["cell_lat", "cell_lon"]
    df.reset_index().to_parquet(PROC / f"bathymetry_{a.region}.parquet")
    print("bathymetry cells:", len(df))


if __name__ == "__main__":
    main()
