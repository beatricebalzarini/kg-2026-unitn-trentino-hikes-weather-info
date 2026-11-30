# Metadata — index

This folder collects the metadata of the inputs and outputs of the project, to be extracted for the data catalogues (see `info.md`). For now the metadata files stay **next to the data they describe**, so that every link keeps working; this index says where each one is. The formal catalogue records (e.g. DCAT) will be written in the metadata phase.

All paths below are inside `../Phase 1 - Purpose Definition/`.

## Input resources (Phase 1)

| Resource | Type | Licence and attribution | Metadata |
|---|---|---|---|
| OpenStreetMap, 22 Overpass exports (12 and 18 November 2026) | data, JSON | ODbL; "© OpenStreetMap contributors" | one description per export: `data/raw/<name>.md` (Overpass query, structure, fields, counts; the query of `trails`, `huts_landmarks` and `mixed_pois` is still to be recovered) |
| Open-Meteo Historical Forecast API, daily weather 2024-11-01 → day of the run | data, JSON (API) | CC BY 4.0; "Weather data by Open-Meteo.com" | `data/entities/weather.md` (source, decisions, rules, limits), `data/entities/weather_manifest.json` (period, run date, thresholds, counts) |
| Copernicus DEM GLO-30, 6 tiles | data, GeoTIFF (not in git) | free use with attribution: "Copernicus DEM © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA" | `data/entities/dem.md` (tiles, method, limits), `data/entities/dem_validation.json` |

Raw exports not used as a source, and why: `data/clean/unused_sources.md`.

## Intermediate resources

| Resource | Metadata |
|---|---|
| Cleaned OSM files, `data/clean/*.json` and `*.geojson` | `data/clean/README.md` (list of files and sources), one `.md` per cleaned source (fields kept and removed, rules, checks), `data/clean/cross_file_duplicates.md` |

## Output resources (entity files of the KG)

| Resource | Metadata |
|---|---|
| 11 entity files, `data/entities/*.json` (one per entity type), with geometry files `*.geojson` | `data/entities/SCHEMA.md` (every field: type, fill rate, values, meaning; references between files; generated from the data), `data/entities/README.md` (files, counts, conventions) |
| Trailheads (derived) and car parks | `decisions.md` (D13), `data/clean/parking.md` |
| Derived Route attributes | `decisions.md` (D7-D11: rules, options, limits), `data/entities/derived_validation.json` (parameters, check of the duration formula, counts) |
| ER model | `ER-model.md`, `ER-diagram.mmd` |

## Provenance and reproducibility

| What | Where |
|---|---|
| Scripts that produce every file, in order | `cleaning/run_all.py` (steps listed in `README.md`, section 9) |
| Fingerprint (SHA-256) of every output of the last run | `cleaning/last_run_hashes.json` |
| Provenance of single values | `*_source` fields and `source_dataset` in the entity files (see `SCHEMA.md`) |
| Decisions taken on the data | `decisions.md`, `OPEN_ISSUES.md` |
