# Status
## Written (code exists, not yet run end to end)
Backend API, PostGIS schema, ingestion scripts for 7 sources, feature builder, ML training with spatial and temporal validation,
model serving with uncertainty bands, Neo4j seed and queries, RAG indexing and cited answering, scenario Monte Carlo,
React app with 8 pages, Docker setup. Python files pass a syntax check. The frontend TypeScript/production build passes;
the application and data pipeline have not been run end to end against real data.

## Needs you
Run the pipeline (docs/RUNBOOK.md), create the Copernicus account, download GEBCO and WDPA, collect PDFs, set the LLM key.

## Remaining work
- Run everything once and fix the bugs that real data exposes (very likely a few).
- Verify NOAA and Copernicus dataset IDs, and the CMIP6 regional averaging (no area weighting yet).
- Check every knowledge-graph reference and mark edges verified.
- Replace placeholder intervention effect sizes with literature values.
- Species-level models (only richness is modelled so far).
- Tests, authentication, deployment, NASA Earthdata, more regions, full land/sea masking at point level.
