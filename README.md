# BlueTwin AI

**Predict the future. Understand the ocean. Protect biodiversity.**

BlueTwin is a marine-ecosystem digital twin for exploring biodiversity observations, ocean conditions, richness predictions, ecological relationships, research, and conservation scenarios. The pilot is an approximate Coral Triangle analysis box; it is not the official Coral Triangle boundary.

> **Project status:** The application and pipeline are implemented, but have not been run end to end against real data. See [STATUS.md](docs/STATUS.md) for known gaps and [RUNBOOK.md](docs/RUNBOOK.md) for the detailed operational checklist. Treat model predictions and scenario effects as exploratory, not validated scientific conclusions.

## What’s in the repository

| Path | Purpose |
| --- | --- |
| `frontend/` | React, TypeScript, Vite, and Tailwind UI: landing page, dashboard, explorer, analytics, prediction studio, knowledge graph, and scenarios. |
| `backend/` | FastAPI API, PostGIS access, model serving, Neo4j graph queries, Qdrant retrieval, and scenario simulation. |
| `pipeline/` | OBIS, GBIF, NOAA OISST, Copernicus, GEBCO, Protected Planet and CMIP6 ingestion; feature building, model training, graph seeding, and paper indexing. |
| `config/regions.json` | Region IDs and analysis bounds shared by the project. |
| `data/` | Raw downloads and generated processed data. |
| `models/` | Trained model files and model card. |
| `docs/` | [Runbook](docs/RUNBOOK.md), [project status](docs/STATUS.md), and [data sources](docs/DATA_SOURCES.md). |
| `prototypes/` | Earlier standalone HTML prototypes. |

## Quick start: run the whole app with Docker

This starts the frontend, API, and PostGIS, Neo4j, and Qdrant services. It is the quickest way to explore the UI; it does **not** download datasets or run the training pipeline.

### Requirements

- Docker Desktop (or Docker Engine) with Docker Compose v2
- Git
- About 10 GB of free disk space for the full data pipeline; the app-only setup needs less

### Start

From the repository root:

1. Create the environment file:

   **Windows PowerShell**
   ```powershell
   Copy-Item .env.example .env
   ```

   **macOS/Linux**
   ```sh
   cp .env.example .env
   ```

2. Open `.env`. The example values work for local development. Optionally set `ANTHROPIC_API_KEY` to enable LLM-generated research-assistant answers; without it, the assistant is retrieval-only. Keep `.env` private.
3. Build and start all services:

   ```sh
   docker compose up -d --build
   ```

4. Open:
   - App: <http://localhost:8080>
   - API documentation: <http://localhost:8000/docs>
   - API/service health: <http://localhost:8000/api/health>
   - Neo4j browser: <http://localhost:7474>
   - Qdrant dashboard/API: <http://localhost:6333/dashboard>

The UI can open before the databases are ready. If health reports a dependency as down, wait a moment and refresh it. The API health response also reports whether a model is available and whether any papers have been indexed.

### Stop and restart

```sh
docker compose down
```

This stops containers but keeps database volumes. Start again with `docker compose up -d`. To remove the database volumes and **permanently delete their contents**, use `docker compose down -v`.

## Run the full data and model pipeline

The pipeline is optional for starting the UI, but required to populate it with real observations and train fresh models. Run commands from the repository root. For the detailed checklist and data-source notes, see [RUNBOOK.md](docs/RUNBOOK.md) and [DATA_SOURCES.md](docs/DATA_SOURCES.md).

### 1. Install prerequisites and start the data services

You need Docker, Python 3.11+, and Node.js 20+ (Node is only needed for frontend development). Some source datasets also require accounts or manual downloads.

Start the databases:

```sh
docker compose up -d postgres neo4j qdrant
```

Create a Python environment and install pipeline dependencies:

**Windows PowerShell**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r pipeline/requirements.txt
```

**macOS/Linux**
```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r pipeline/requirements.txt
```

If PowerShell blocks environment activation, use `.\.venv\Scripts\python.exe` in place of `python` for the remaining commands.

The pipeline connects to local services using the default `.env.example` credentials. If you changed database passwords or ports, set matching `DATABASE_URL`, `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, and/or `QDRANT_URL` environment variables in the shell where you run the pipeline.

### 2. Prepare data that needs an account or manual download

- **Copernicus Marine:** create an account and authenticate with `copernicusmarine login`.
- **GEBCO:** download the bathymetry NetCDF grid and save it as `data/raw/gebco/GEBCO.nc`.
- **Protected Planet / WDPA (optional):** download the WDPA polygons, accept the provider’s terms, and extract the shapefile under `data/raw/wdpa/`.
- **Research assistant (optional):** gather PDFs you are allowed to use into `pipeline/rag/papers/`. Copy `manifest.example.csv` to `manifest.csv` in that folder, then update its rows to match the PDF filenames and metadata. Do not index PDFs you do not have permission to use.

### 3. Download source data

Run the commands you need; each command can be re-run. NOAA OISST skips yearly files it has already downloaded.

```sh
python -m pipeline.ingest.obis --region coral-triangle --start 2000 --end 2024
python -m pipeline.ingest.gbif --region coral-triangle --start 2000 --end 2024
python -m pipeline.ingest.oisst --region coral-triangle
python -m pipeline.ingest.copernicus_chl --region coral-triangle
python -m pipeline.ingest.gebco --region coral-triangle
```

If you downloaded WDPA data, ingest the matching polygon file (adjust the path if needed):

```sh
python -m pipeline.ingest.protected_planet --region coral-triangle --wdpa "data/raw/wdpa/*polygons.shp"
```

CMIP6 ingestion is available as an additional climate-data workflow:

```sh
python -m pipeline.ingest.cmip6 --region coral-triangle
```

Provider dataset identifiers and remote services can change. If an ingestion command fails, consult the relevant provider catalogue and the detailed [runbook](docs/RUNBOOK.md).

### 4. Build features, train, and load the model data

Run in order:

```sh
python -m pipeline.features.build_features --region coral-triangle
python -m pipeline.ml.train
python -m pipeline.features.load_postgis
```

The feature builder needs OBIS/GBIF observations, NOAA OISST, and GEBCO bathymetry. Copernicus chlorophyll and WDPA are optional inputs; without them, their features are left unavailable. Training prints spatial and temporal validation metrics and writes model files and `models/model_card.json`. Review the scores and caveats before using predictions.

### 5. Seed the knowledge graph and (optionally) index papers

```sh
python -m pipeline.graph.seed_graph
```

Review the seeded relationships in Neo4j at <http://localhost:7474>; graph references still require verification.

To index the PDFs and manifest prepared above:

```sh
python -m pipeline.rag.ingest_papers
```

This downloads/loads the sentence-transformer embedding model on first use and stores paper chunks in Qdrant. The assistant can use indexed papers without an Anthropic key; configure `ANTHROPIC_API_KEY` in `.env` to enable LLM answers.

### 6. Start or rebuild the app

```sh
docker compose up -d --build
```

Open <http://localhost:8080>. If containers were already running before the pipeline completed, this rebuild/restart command refreshes the backend and frontend services.

## Local development (without containerized frontend/backend)

You can run the UI and API directly while keeping PostGIS, Neo4j, and Qdrant in Docker:

1. Create `.env` as described above, then start the databases:

   ```sh
   docker compose up -d postgres neo4j qdrant
   ```

2. Install the backend dependencies:

   ```sh
   python -m pip install -r backend/requirements.txt
   ```

3. In one terminal, from the repository root, start the API:

   ```sh
   python -m uvicorn backend.app.main:app --reload --port 8000
   ```

4. In another terminal:

   ```sh
   cd frontend
   npm ci
   npm run dev
   ```

5. Visit <http://localhost:5173>. The frontend uses `http://localhost:8000` by default. To point it at another API, set `VITE_API_URL` before starting Vite.

For a production-style frontend build, run from `frontend/`:

```sh
npm ci
npm run build
```

The compiled files are written to `frontend/dist/`.

## Useful commands

Run from the repository root unless noted:

| Task | Command |
| --- | --- |
| Start all Docker services | `docker compose up -d --build` |
| Start only the databases | `docker compose up -d postgres neo4j qdrant` |
| See service status | `docker compose ps` |
| Follow backend logs | `docker compose logs -f backend` |
| Stop containers, keep data | `docker compose down` |
| Check API dependencies | `http://localhost:8000/api/health` |
| Open interactive API docs | `http://localhost:8000/docs` |
| Build frontend | From `frontend/`: `npm run build` |

## API and app pages

The API root is <http://localhost:8000/>. Interactive OpenAPI docs are at `/docs`. Main endpoint groups include:

- `/api/health`
- `/api/regions`
- `/api/predict` and `/api/model-card`
- `/api/graph` and `/api/graph/chains`
- `/api/assistant`
- `/api/scenarios`
- `/api/bleaching`

The web app has the landing page at `/`, with the dashboard at `/app` and pages for `/app/explorer`, `/app/analytics`, `/app/predict`, `/app/graph`, and `/app/scenarios`.

## Troubleshooting

- **Docker cannot start:** confirm Docker Desktop/Engine is running, then check `docker compose ps` and `docker compose logs`.
- **Compose reports a missing `.env`:** copy `.env.example` to `.env` at the repository root.
- **Health reports Postgres, Neo4j, or Qdrant down:** wait for the container to finish starting and check `docker compose logs postgres`, `docker compose logs neo4j`, or `docker compose logs qdrant`.
- **Frontend says it cannot reach the backend:** check that the API responds at <http://localhost:8000/api/health>. For local Vite development, confirm `VITE_API_URL` points to the API.
- **Feature building says no occurrences or cannot find inputs:** run the OBIS, GBIF, NOAA OISST, and GEBCO ingestion steps first; verify expected files exist under `data/raw/`.
- **An ingestion source fails:** check connectivity, account access, manual-download paths, and whether the provider changed its dataset identifier. See [DATA_SOURCES.md](docs/DATA_SOURCES.md).
- **Assistant has no sources:** add permitted PDFs and matching rows to `pipeline/rag/papers/manifest.csv`, run paper indexing, and check Qdrant health.

## Scientific limitations

The pilot region is a rectangular approximation. The model predicts recorded species richness from observations and environmental covariates; observation effort affects richness, and predictions are associations rather than causal claims. Validation, data coverage, and model skill need real-data review. Scenario intervention effect sizes and graph citations are not yet fully validated. Read the [status notes](docs/STATUS.md) before interpreting results.
