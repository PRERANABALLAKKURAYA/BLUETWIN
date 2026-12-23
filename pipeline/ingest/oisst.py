"""NOAA OISST v2.1 sea surface temperature via ERDDAP (OPeNDAP), one year at a time (resumable),
coarsened to 1-degree monthly cells. Verify the dataset ID at https://coastwatch.pfeg.noaa.gov/erddap/ if it fails."""
import argparse
import time
import xarray as xr
from ..common import RAW, regions

DATASET = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/ncdcOisst21Agg_LonPM180"


def fetch_year(year: int, box, tries: int = 6):
    x0, y0, x1, y1 = box
    for attempt in range(1, tries + 1):
        try:
            ds = xr.open_dataset(DATASET)
            sst = ds["sst"].sel(time=slice(f"{year}-01-01", f"{year}-12-31"),
                                latitude=slice(y0, y1), longitude=slice(x0, x1))
            if "zlev" in sst.dims:
                sst = sst.isel(zlev=0, drop=True)
            return sst.resample(time="1MS").mean().load()
        except Exception as e:
            wait = 10 * attempt
            print(f"  {year}: attempt {attempt}/{tries} failed ({type(e).__name__}); retrying in {wait}s")
            time.sleep(wait)
    raise SystemExit(f"Giving up on {year}. Check your internet connection, then run the command again; finished years are kept.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    ap.add_argument("--start", type=int, default=1985)
    ap.add_argument("--end", type=int, default=2024)
    a = ap.parse_args()
    box = regions()[a.region]["bbox"]
    out_dir = RAW / "oisst" / a.region
    out_dir.mkdir(parents=True, exist_ok=True)
    for y in range(a.start, a.end + 1):
        f = out_dir / f"{y}.nc"
        if f.exists():
            print(y, "already downloaded")
            continue
        print(y, "downloading...")
        fetch_year(y, box).to_dataset(name="sst").to_netcdf(f)
    parts = []
    for y in range(a.start, a.end + 1):
        with xr.open_dataset(out_dir / f"{y}.nc") as d:
            parts.append(d.load())
    monthly = xr.concat(parts, dim="time")["sst"]
    cells = monthly.coarsen(latitude=4, longitude=4, boundary="trim").mean()
    out = RAW / f"oisst_{a.region}.nc"
    cells.to_dataset(name="sst").to_netcdf(out)
    print("SST saved ->", out, dict(cells.sizes))


if __name__ == "__main__":
    main()