"""Load the processed tables into PostGIS so the API can serve them."""
import os
import pandas as pd
from sqlalchemy import create_engine, text
from ..common import PROC

URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://bluetwin:bluetwin@localhost:5432/bluetwin")
COLS = ["cell_lat", "cell_lon", "year", "richness", "n_records", "sst_mean", "sst_max", "sst_anom",
        "hot_months", "chl_mean", "ocean_frac", "shallow_frac", "mean_elev", "mpa_frac"]


def main():
    eng = create_engine(URL)
    cy = pd.read_parquet(PROC / "cell_year.parquet")[COLS]
    sp = pd.read_parquet(PROC / "species_cell.parquet")
    with eng.begin() as c:
        c.execute(text("TRUNCATE cell_year; TRUNCATE species_cell;"))
    cy.to_sql("cell_year", eng, if_exists="append", index=False, chunksize=5000, method="multi")
    sp.to_sql("species_cell", eng, if_exists="append", index=False, chunksize=5000, method="multi")
    with eng.begin() as c:
        c.execute(text("UPDATE cell_year SET geom = ST_SetSRID(ST_MakePoint(cell_lon, cell_lat), 4326)"))
        c.execute(text("UPDATE species_cell SET geom = ST_SetSRID(ST_MakePoint(cell_lon, cell_lat), 4326)"))
    print("loaded", len(cy), "cell-years and", len(sp), "species-cell rows")


if __name__ == "__main__":
    main()
