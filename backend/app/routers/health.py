from fastapi import APIRouter
from ..config import settings
from ..db import query
from ..services import graph_service, ml_service

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health():
    out = {}
    try:
        query("SELECT 1"); out["postgres"] = "ok"
    except Exception as e:
        out["postgres"] = f"down: {type(e).__name__}"
    try:
        graph_service.driver().verify_connectivity(); out["neo4j"] = "ok"
    except Exception as e:
        out["neo4j"] = f"down: {type(e).__name__}"
    try:
        from qdrant_client import QdrantClient
        c = QdrantClient(url=settings.qdrant_url)
        names = [x.name for x in c.get_collections().collections]
        out["qdrant"] = "ok" if settings.qdrant_collection in names else "up, no papers indexed"
    except Exception as e:
        out["qdrant"] = f"down: {type(e).__name__}"
    out["model"] = "ready" if ml_service.is_ready() else "not trained"
    out["llm"] = "configured" if settings.anthropic_api_key else "no API key (retrieval-only)"
    return out
