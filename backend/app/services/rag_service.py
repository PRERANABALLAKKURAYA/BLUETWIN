"""Retrieval-augmented answers over papers you indexed in Qdrant. The model may only use the retrieved
passages. Citations returned are the passages actually retrieved, with their metadata."""
import re
from functools import lru_cache
from qdrant_client import QdrantClient
from ..config import settings

MIN_SCORE = 0.30
SYSTEM = ("You are a marine science research assistant. Answer ONLY from the numbered passages provided. "
          "Cite every factual sentence with its passage number like [2]. If the passages do not contain "
          "the answer, say the evidence is insufficient. Never invent sources, numbers or quotes. Keep answers concise.")


class NotIndexed(RuntimeError):
    pass


@lru_cache
def _embedder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embed_model)


def retrieve(question: str, k: int) -> list[dict]:
    client = QdrantClient(url=settings.qdrant_url)
    try:
        vec = _embedder().encode(question, normalize_embeddings=True).tolist()
        pts = client.query_points(settings.qdrant_collection, query=vec, limit=k, with_payload=True).points
    except Exception as e:
        raise NotIndexed(f"Paper index unavailable ({type(e).__name__}). Run: make rag") from e
    return [{"n": i + 1, "score": float(p.score), **p.payload} for i, p in enumerate(pts) if p.score >= MIN_SCORE]


def answer(question: str, k: int = 6) -> dict:
    hits = retrieve(question, k)
    sources = [{"n": h["n"], "title": h.get("title"), "authors": h.get("authors"), "year": h.get("year"),
                "publisher": h.get("publisher"), "url": h.get("url"), "page": h.get("page"),
                "snippet": h["text"][:400], "score": round(h["score"], 3)} for h in hits]
    if not hits:
        return {"answer": "The indexed papers do not contain enough evidence to answer this.", "sources": [], "mode": "no-evidence"}
    if not settings.anthropic_api_key:
        return {"answer": "No LLM API key is set, so here are the most relevant passages instead.",
                "sources": sources, "mode": "retrieval-only"}
    import anthropic
    ctx = "\n\n".join(f"[{h['n']}] ({h.get('title')}, {h.get('year')}, p.{h.get('page')})\n{h['text']}" for h in hits)
    msg = anthropic.Anthropic(api_key=settings.anthropic_api_key).messages.create(
        model=settings.llm_model, max_tokens=900, system=SYSTEM,
        messages=[{"role": "user", "content": f"Passages:\n{ctx}\n\nQuestion: {question}"}])
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    used = {int(x) for x in re.findall(r"\[(\d+)\]", text)}
    for s in sources:
        s["cited"] = s["n"] in used
    return {"answer": text, "sources": sources, "mode": "rag",
            "warning": None if used & {s["n"] for s in sources} else "The answer contains no valid citations; treat with caution."}
