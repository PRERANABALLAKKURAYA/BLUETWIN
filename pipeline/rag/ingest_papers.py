"""Chunk, embed and index PDFs from pipeline/rag/papers/ into Qdrant.
Add a manifest.csv beside the PDFs: filename,title,authors,year,publisher,url (see manifest.example.csv).
Only documents you add are searchable, so citations are always to real files you provide."""
import csv
import os
import uuid
from pathlib import Path
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

PAPERS = Path(__file__).parent / "papers"
URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLL = os.getenv("QDRANT_COLLECTION", "marine_papers")
MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
WORDS, OVERLAP = 220, 40


def chunks(text: str):
    w = text.split()
    for i in range(0, max(len(w), 1), WORDS - OVERLAP):
        piece = " ".join(w[i:i + WORDS])
        if len(piece) > 200:
            yield piece


def main():
    manifest = {r["filename"]: r for r in csv.DictReader((PAPERS / "manifest.csv").open())}
    emb = SentenceTransformer(MODEL)
    q = QdrantClient(url=URL)
    if COLL not in [c.name for c in q.get_collections().collections]:
        q.create_collection(COLL, vectors_config=VectorParams(size=emb.get_sentence_embedding_dimension(), distance=Distance.COSINE))
    total = 0
    for fn, meta in manifest.items():
        f = PAPERS / fn
        if not f.exists():
            print("missing PDF, skipped:", fn); continue
        pts = []
        for pno, page in enumerate(PdfReader(str(f)).pages, start=1):
            for c in chunks(page.extract_text() or ""):
                pts.append((c, pno))
        if not pts:
            print("no text extracted (scanned?):", fn); continue
        vecs = emb.encode([c for c, _ in pts], normalize_embeddings=True, batch_size=32)
        q.upsert(COLL, [PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{fn}-{i}")), vector=v.tolist(),
                 payload={**meta, "page": p, "text": c}) for i, ((c, p), v) in enumerate(zip(pts, vecs))])
        total += len(pts); print(f"{fn}: {len(pts)} chunks")
    print("indexed chunks:", total)


if __name__ == "__main__":
    main()
