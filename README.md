# BlueTwin AI

Predict the future. Understand the ocean. Protect biodiversity.

An AI-powered digital twin for marine ecosystems: observed biodiversity and ocean data, trained ML models,
an ecological knowledge graph, a cited research assistant, and conservation scenarios.
Pilot region: Coral Triangle (analysis box). Add regions in `config/regions.json`.

## Layout
- `frontend/`  React + TypeScript + Tailwind. Landing (real-time 3D ocean), Dashboard, Digital Twin globe, Analytics, Prediction Studio, Knowledge Graph, Research Assistant, Scenarios.
- `backend/`   FastAPI. PostGIS queries, model serving, Neo4j graph, Qdrant retrieval + LLM, scenario simulation.
- `pipeline/`  Data ingestion (OBIS, GBIF, NOAA OISST, Copernicus, GEBCO, Protected Planet, CMIP6), feature building, ML training, graph seeding, paper indexing.
- `config/`    Region definitions shared by backend and pipeline.
- `prototypes/` The three standalone HTML pages built first (landing, globe, analytics).
- `docs/`      RUNBOOK.md (step by step), STATUS.md (done and remaining), DATA_SOURCES.md.

Start with `docs/RUNBOOK.md`. Honest status: `docs/STATUS.md`. This code has not been run end to end yet.
