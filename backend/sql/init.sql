CREATE EXTENSION IF NOT EXISTS postgis;

-- Observed occurrence aggregates (OBIS + GBIF) joined with environment, one row per 1-degree cell and year
CREATE TABLE IF NOT EXISTS cell_year (
  cell_lat DOUBLE PRECISION NOT NULL, cell_lon DOUBLE PRECISION NOT NULL, year INT NOT NULL,
  richness INT, n_records INT, sst_mean REAL, sst_max REAL, sst_anom REAL, hot_months REAL,
  chl_mean REAL, ocean_frac REAL, shallow_frac REAL, mean_elev REAL, mpa_frac REAL,
  geom geometry(Point, 4326),
  PRIMARY KEY (cell_lat, cell_lon, year)
);
CREATE INDEX IF NOT EXISTS cell_year_geom ON cell_year USING GIST (geom);
CREATE INDEX IF NOT EXISTS cell_year_year ON cell_year (year);

-- Per-species presence by cell (for species distribution views)
CREATE TABLE IF NOT EXISTS species_cell (
  species TEXT NOT NULL, cell_lat DOUBLE PRECISION NOT NULL, cell_lon DOUBLE PRECISION NOT NULL,
  n_records INT, first_year INT, last_year INT,
  geom geometry(Point, 4326)
);
CREATE INDEX IF NOT EXISTS species_cell_geom ON species_cell USING GIST (geom);
CREATE INDEX IF NOT EXISTS species_cell_species ON species_cell (species);
