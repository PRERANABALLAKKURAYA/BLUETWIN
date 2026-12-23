from fastapi import APIRouter, Query
from ..db import query
from ..regions import load_regions, get_region, bbox_params

router = APIRouter(prefix="/api/regions", tags=["regions"])
BBOX = "cell_lon BETWEEN :x0 AND :x1 AND cell_lat BETWEEN :y0 AND :y1"


@router.get("")
def list_regions():
    out = []
    for r in load_regions().values():
        stats = None
        try:
            stats = query(f"""SELECT count(DISTINCT (cell_lat, cell_lon))::int AS n_cells, min(year) AS first_year,
                              max(year) AS last_year, coalesce(sum(n_records),0)::bigint AS n_records
                              FROM cell_year WHERE {BBOX}""", **bbox_params(r))[0]
        except Exception:
            pass
        loaded = bool(stats and stats["n_records"])
        out.append({**r, "stats": stats if loaded else None,
                    "data_status": "observed data loaded (OBIS/GBIF)" if loaded else "no data loaded yet"})
    return out


@router.get("/{region_id}/trend")
def trend(region_id: str):
    r = get_region(region_id)
    return query(f"""SELECT year, avg(richness)::float AS mean_richness, avg(n_records)::float AS mean_effort,
                     avg(sst_mean)::float AS sst_mean, avg(hot_months)::float AS hot_months,
                     avg(chl_mean)::float AS chl_mean, count(*)::int AS n_cells
                     FROM cell_year WHERE {BBOX} GROUP BY year ORDER BY year""", **bbox_params(r))


@router.get("/{region_id}/cells")
def cells(region_id: str, year: int):
    r = get_region(region_id)
    return query(f"""SELECT cell_lat AS lat, cell_lon AS lon, richness, n_records, sst_mean, sst_anom,
                     hot_months, chl_mean, mpa_frac FROM cell_year WHERE year=:year AND {BBOX}""",
                 year=year, **bbox_params(r))


@router.get("/{region_id}/top-species")
def top_species(region_id: str, limit: int = Query(20, ge=1, le=100)):
    r = get_region(region_id)
    return query(f"""SELECT species, sum(n_records)::int AS n_records, count(*)::int AS n_cells
                     FROM species_cell WHERE {BBOX} GROUP BY species ORDER BY n_records DESC LIMIT :limit""",
                 limit=limit, **bbox_params(r))
