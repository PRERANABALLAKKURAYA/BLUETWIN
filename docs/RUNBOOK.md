# Runbook (in order)
Prerequisites: Docker, Python 3.11+, Node 20+, about 10 GB free disk.

1. `cp .env.example .env` and set `ANTHROPIC_API_KEY` if you want LLM answers.
2. `docker compose up -d postgres neo4j qdrant` (databases first).
3. `pip install -r pipeline/requirements.txt`
4. Accounts and manual downloads:
   - Copernicus Marine: create a free account, then run `copernicusmarine login`.
   - GEBCO grid: download NetCDF from gebco.net, save as `data/raw/gebco/GEBCO.nc`.
   - Protected Planet WDPA: download from protectedplanet.net (accept the terms), unzip to `data/raw/wdpa/`.
5. Ingest (run from the repo root):
   - `python -m pipeline.ingest.obis --region coral-triangle --start 2000 --end 2024`
   - `python -m pipeline.ingest.gbif --region coral-triangle --start 2000 --end 2024`
   - `python -m pipeline.ingest.oisst --region coral-triangle`
   - `python -m pipeline.ingest.copernicus_chl --region coral-triangle`
   - `python -m pipeline.ingest.gebco --region coral-triangle`
   - `python -m pipeline.ingest.protected_planet --region coral-triangle --wdpa "data/raw/wdpa/*polygons.shp"` (optional)
   - `python -m pipeline.ingest.cmip6 --region coral-triangle`
6. `python -m pipeline.features.build_features --region coral-triangle`
7. `python -m pipeline.ml.train` (check the printed spatial-CV scores; if R2 is near the baseline, the model has little skill).
8. `python -m pipeline.features.load_postgis`
9. `python -m pipeline.graph.seed_graph`, then check each edge reference and set `verified=true` in Neo4j (http://localhost:7474).
10. Put PDFs in `pipeline/rag/papers/`, write `manifest.csv` (see `manifest.example.csv`), run `python -m pipeline.rag.ingest_papers`.
11. `docker compose up -d --build backend frontend`, open http://localhost:8080 (API docs at http://localhost:8000/docs).
    For development: `cd frontend && npm install && npm run dev`.

Dataset IDs for NOAA OISST and Copernicus chlorophyll may change; if a download fails, check the current ID in the provider catalogue and pass it in.
