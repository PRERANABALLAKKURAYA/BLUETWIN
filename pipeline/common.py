import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.getenv("DATA_DIR", ROOT / "data"))
RAW, PROC = DATA / "raw", DATA / "processed"
MODELS = Path(os.getenv("MODEL_DIR", ROOT / "models"))
for p in (RAW, PROC, MODELS):
    p.mkdir(parents=True, exist_ok=True)
CELL = 1.0  # grid cell size in degrees


def regions() -> dict:
    return {r["id"]: r for r in json.loads((ROOT / "config" / "regions.json").read_text())["regions"]}


def bbox_wkt(b) -> str:
    x0, y0, x1, y1 = b  # counter-clockwise, as GBIF requires
    return f"POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))"
