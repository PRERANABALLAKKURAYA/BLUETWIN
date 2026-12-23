up:        ; docker compose up -d --build
down:      ; docker compose down
pipeline-install: ; pip install -r pipeline/requirements.txt
ingest:    ; python -m pipeline.ingest.obis --region coral-triangle --start 2000 --end 2024 && python -m pipeline.ingest.gbif --region coral-triangle --start 2000 --end 2024 && python -m pipeline.ingest.oisst --region coral-triangle
features:  ; python -m pipeline.features.build_features --region coral-triangle
train:     ; python -m pipeline.ml.train
load-db:   ; python -m pipeline.features.load_postgis
graph:     ; python -m pipeline.graph.seed_graph
rag:       ; python -m pipeline.rag.ingest_papers
frontend-dev: ; cd frontend && npm install && npm run dev
