from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import health, regions, predict, graph, assistant, scenarios, bleaching

app = FastAPI(title="BlueTwin AI API", version="0.1.0",
              description="Marine biodiversity digital twin: observed data, trained models, knowledge graph, cited RAG.")
app.add_middleware(CORSMiddleware,
                   allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
                   allow_methods=["*"], allow_headers=["*"])
for r in (health, regions, predict, graph, assistant, scenarios, bleaching):
    app.include_router(r.router)


@app.get("/")
def root():
    return {"name": "BlueTwin AI API", "docs": "/docs", "health": "/api/health"}