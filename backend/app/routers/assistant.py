from fastapi import APIRouter, HTTPException
from ..schemas import AssistantRequest
from ..services import rag_service

router = APIRouter(prefix="/api/assistant", tags=["assistant"])


@router.post("")
def ask(req: AssistantRequest):
    try:
        return rag_service.answer(req.question, req.top_k)
    except rag_service.NotIndexed as e:
        raise HTTPException(503, str(e))
