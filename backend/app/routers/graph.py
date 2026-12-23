from fastapi import APIRouter, HTTPException, Query
from ..services import graph_service

router = APIRouter(prefix="/api/graph", tags=["knowledge-graph"])


@router.get("")
def full_graph(limit: int = Query(300, ge=1, le=1000)):
    try:
        return graph_service.subgraph(limit)
    except Exception as e:
        raise HTTPException(503, f"Neo4j unavailable or empty ({type(e).__name__}). Run: make graph")


@router.get("/chains")
def chains(start: str, max_depth: int = Query(4, ge=1, le=6)):
    try:
        return graph_service.chains(start, max_depth)
    except Exception as e:
        raise HTTPException(503, f"Neo4j unavailable ({type(e).__name__})")
