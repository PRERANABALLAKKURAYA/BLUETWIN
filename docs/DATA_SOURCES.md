# Data sources and how each is used
| Source | Used for | Access |
|---|---|---|
| OBIS | Species occurrences (target: richness) | Open API |
| GBIF | Species occurrences | Open API (download API for large pulls) |
| NOAA OISST v2.1 | Sea surface temperature, heat-stress months | ERDDAP, open |
| Copernicus Marine | Chlorophyll | Free account |
| GEBCO | Bathymetry, ocean mask, shallow-water fraction | Manual download |
| Protected Planet (WDPA) | Marine protected area coverage | Manual download, terms apply |
| CMIP6 (Pangeo) | Regional warming under SSP126, SSP245, SSP585 | Open cloud catalogue |
| NASA Earthdata | Not used yet. Candidate: ocean colour or SST products to cross-check Copernicus/NOAA | Free account |
| NOAA, IUCN, UNEP papers | Research assistant corpus | You download, see pipeline/rag/SOURCES.md |
