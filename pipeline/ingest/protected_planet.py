"""Marine protected area coverage per 1-degree cell from the WDPA (Protected Planet).
Download the WDPA shapefile/GeoPackage from https://www.protectedplanet.net (terms must be accepted manually),
then pass the path(s). Fields used: MARINE (1 or 2 = marine/coastal) and STATUS == 'Designated'."""
import argparse
import glob
import geopandas as gpd
import pandas as pd
from shapely.geometry import box
from ..common import PROC, CELL, regions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="coral-triangle")
    ap.add_argument("--wdpa", required=True, help="glob, e.g. 'data/raw/wdpa/*polygons.shp'")
    a = ap.parse_args()
    x0, y0, x1, y1 = regions()[a.region]["bbox"]
    parts = [gpd.read_file(p, bbox=(x0, y0, x1, y1)) for p in glob.glob(a.wdpa)]
    g = pd.concat(parts, ignore_index=True)
    g = g[g["MARINE"].astype(str).isin(["1", "2"]) & (g["STATUS"] == "Designated")]
    g = gpd.GeoDataFrame(g, geometry="geometry", crs="EPSG:4326").to_crs("EPSG:6933")
    union = g.geometry.union_all() if hasattr(g.geometry, "union_all") else g.unary_union
    rows = []
    for lat in range(int(y0), int(y1)):
        for lon in range(int(x0), int(x1)):
            cell = gpd.GeoSeries([box(lon, lat, lon + CELL, lat + CELL)], crs="EPSG:4326").to_crs("EPSG:6933").iloc[0]
            rows.append({"cell_lat": lat + 0.5, "cell_lon": lon + 0.5,
                         "mpa_frac": float(cell.intersection(union).area / cell.area)})
    pd.DataFrame(rows).to_parquet(PROC / f"mpa_{a.region}.parquet")
    print("MPA cells written:", len(rows))


if __name__ == "__main__":
    main()
