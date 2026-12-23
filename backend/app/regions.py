import json
from functools import lru_cache
from fastapi import HTTPException
from .config import settings


@lru_cache
def load_regions() -> dict:
    data = json.loads((settings.config_dir / "regions.json").read_text())
    return {r["id"]: r for r in data["regions"]}


def get_region(region_id: str) -> dict:
    r = load_regions().get(region_id)
    if not r:
        raise HTTPException(404, f"Unknown region '{region_id}'. Known: {list(load_regions())}")
    return r


def bbox_params(region: dict) -> dict:
    x0, y0, x1, y1 = region["bbox"]
    return {"x0": x0, "y0": y0, "x1": x1, "y1": y1}
