"""Download OBIS occurrences for a region, one parquet file per year (resumable).
OBIS API: https://api.obis.org/v3/occurrence  (paged with the `after` id cursor)."""
import argparse
import time
import pandas as pd
import requests
from tqdm import tqdm
from ..common import RAW, regions, bbox_wkt

URL = "https://api.obis.org/v3/occurrence"
FIELDS = "id,scientificName,species,date_year,decimalLatitude,decimalLongitude,datasetName,absence"


def fetch_year(wkt: str, year: int) -> pd.DataFrame:
    rows, after = [], None
    while True:
        params = {"geometry": wkt, "startdate": f"{year}-01-01", "enddate": f"{year}-12-31",
                  "size": 5000, "fields": FIELDS}
        if after:
            params["after"] = after
        for attempt in range(4):
            r = requests.get(URL, params=params, timeout=120)
            if r.status_code == 200:
                break
            time.sleep(2 ** attempt)
        r.raise_for_status()
        res = r.json().get("results", [])
        if not res:
            break
        rows += res
        after = res[-1]["id"]
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    ap.add_argument("--start", type=int, default=2000)
    ap.add_argument("--end", type=int, default=2024)
    a = ap.parse_args()
    reg = regions()[a.region]
    out = RAW / "obis" / a.region
    out.mkdir(parents=True, exist_ok=True)
    for y in tqdm(range(a.start, a.end + 1), desc="OBIS years"):
        f = out / f"{y}.parquet"
        if f.exists():
            continue
        df = fetch_year(bbox_wkt(reg["bbox"]), y)
        if "absence" in df:
            df = df[df["absence"] != True]  # noqa: E712
        df.to_parquet(f)
    print("OBIS done ->", out)


if __name__ == "__main__":
    main()
