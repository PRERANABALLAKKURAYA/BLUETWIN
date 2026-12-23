"""Download GBIF occurrences via the search API (limited to 100,000 records per query, so we query per year).
For larger pulls use the GBIF download API (needs a free account). GBIF also holds land records; these are
removed later using GEBCO bathymetry."""
import argparse
import pandas as pd
import requests
from tqdm import tqdm
from ..common import RAW, regions, bbox_wkt

URL = "https://api.gbif.org/v1/occurrence/search"


def fetch_year(wkt: str, year: int) -> pd.DataFrame:
    rows, offset = [], 0
    while offset < 100_000:
        r = requests.get(URL, params={"geometry": wkt, "year": year, "hasCoordinate": "true",
                                      "hasGeospatialIssue": "false", "limit": 300, "offset": offset}, timeout=120)
        r.raise_for_status()
        j = r.json()
        rows += [{"id": x.get("key"), "species": x.get("species"), "scientificName": x.get("scientificName"),
                  "date_year": x.get("year"), "decimalLatitude": x.get("decimalLatitude"),
                  "decimalLongitude": x.get("decimalLongitude"), "datasetName": x.get("datasetName")}
                 for x in j.get("results", [])]
        if j.get("endOfRecords"):
            break
        offset += 300
    if offset >= 100_000:
        print(f"WARNING: {year} truncated at 100k records; use the GBIF download API.")
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    ap.add_argument("--start", type=int, default=2000)
    ap.add_argument("--end", type=int, default=2024)
    a = ap.parse_args()
    reg = regions()[a.region]
    out = RAW / "gbif" / a.region
    out.mkdir(parents=True, exist_ok=True)
    for y in tqdm(range(a.start, a.end + 1), desc="GBIF years"):
        f = out / f"{y}.parquet"
        if not f.exists():
            fetch_year(bbox_wkt(reg["bbox"]), y).to_parquet(f)
    print("GBIF done ->", out)


if __name__ == "__main__":
    main()
