# data/entities — one file per entity type (ER model)

The final data of Phase 1: **one JSON file per entity type** of the ER model (11 files: the OSM ones, the trailheads and the weather ones) (`../../ER-model.md`), built from the cleaned files in `../clean/` by `cleaning/build_entities.py` (last steps of `cleaning/run_all.py`). OSM data © OpenStreetMap contributors, ODbL.

**`dem.md`** documents the elevation enrichment with the Copernicus DEM (missing elevations, ascent/descent, `max_incline_pct`), with its validation in `dem_validation.json`.

**`weather.md`** documents the weather data (Open-Meteo, one point per municipality, 2024-11-01 → day of the run): source, decisions, derived flags with the origin of every threshold, limits. `weather_manifest.json` holds the period, the run date and the thresholds.

**`SCHEMA.md`** describes every file and every field (type, how often it is filled, values, meaning) and the references between files. It is generated from the data by `cleaning/schema_report.py`, so it always matches the files.

| File | EType | Entities |
|---|---|---|
| `routes.json` (+ `routes_geometry.geojson`) | Route | 1757 |
| `segments.json` | Segment | 26,047 |
| `landmarks.json` (+ `landmarks_geometry.geojson`, lake and glacier polygons) | Landmark | 9523 |
| `hospitality.json` | Hospitality | 5698 |
| `facilities.json` | Facility (including 5556 public car parks) | 11,582 |
| `trailheads.json` | Trailhead (derived from the route endpoints) | 1043 |
| `transport.json` | Transport | 3985 |
| `municipalities.json` (+ `municipalities_boundaries.geojson`) | Municipality | 166 |
| `province.json` (+ `province_boundary.geojson`) | Province | 1 |
| `weather_points.json` | WeatherPoint | 166 |
| `weather_observations.json` | WeatherObservation | 126,160 |
| **total** | | **186,128** (OSM: 58,759; trailheads: 1043; weather: 126,326) |

## Uniform schema
- Every row of a file has the **same fields in the same order**; `null` = not applicable or not known.
- `id` first: `{osm type}/{osm id}` (ISTAT code for municipalities and the province, `via_ferrata/<slug>` for the rebuilt via ferrata). It will be the entity URI.
- Then `name`, `name_source` (`name`, `name_stage`, `name_disambiguated`, `ref_from_to`, `ref`, `from_to`, `generated`), `name_osm` (the OSM name tag) and `category` (the subtype).
- Position: `lat`/`lon` for points, `start`/`end` (+ line geometry) for routes.
- `municipality_istat` (or `municipalities_istat` for landmarks, since a lake can touch several municipalities) → `municipalities.id`.
- Provenance last: `wikidata`, `source_dataset` (raw OSM export); every inferred value has a `*_source` field; `ele_source = "tag"`. The trace of the OSM objects merged into one entity (`merged_osm_ids`, `duplicates`) is **not** in these files: it stays in `../clean/` (see `../clean/cross_file_duplicates.md`).
- The weather files are the exception: no `name_source`, `name_osm`, `wikidata`, `source_dataset` (source in `weather_manifest.json`).
- Fields that no CQ needs, or that are almost always empty, are not carried here: see `../../decisions.md`.

## What changed with respect to `../clean/`
| Change | Why |
|---|---|
| trails + mtb + foot_routes + via_ferrata → `routes.json`, `category` = trail / mtb / bicycle / foot / via_ferrata | one Route EType |
| landmarks + lakes + glaciers + cultural_landmarks → `landmarks.json`, `landmark_type` = natural / cultural | one Landmark EType (lakes and glaciers are landmarks) |
| huts (alpine/wilderness) + accommodations + food_drink → `hospitality.json`, with `overnight` and `food_service` | CQ4, CQ5 become two attributes of one EType |
| water_points + rest_areas + guideposts + tourist_info + emergency shelters → `facilities.json` | services along the way; emergency shelters are not hospitality |
| transport_stops + aerialways → `transport.json`, `category` = bus_stop, bus_station, train_station, funicular_station, lift_station, chair_lift, gondola, cable_car, lift_unknown | one Transport EType |
| `osm_id` → `id`; `main_way_ids` → `segment_ids`; `length_km_computed` → `length_km`; municipality `centre` → `lat`/`lon`; `province_istat` → `province_id` | uniform names |
| `name_source` values unified (`osm` → `name`, `osm_basin`/`osm_part`/`osm_municipality` → `name_disambiguated`, `osm_id` → `generated`); `name_osm` added everywhere | one vocabulary |
| `merged_osm_ids` and `duplicates` stay in `../clean/` only | the trace is for the cleaning record, not for the language of the KG (field review) |
| `ele_source`, `source_dataset` added everywhere; segment `stroller` yes/no → boolean; food & drink places get `food_service = true` (`food_service_source = category`) and `overnight = false` | uniform provenance and types |

Elevations: every missing elevation, ascent/descent and `max_incline_pct` are filled from the Copernicus DEM (`dem.md`); OSM tags always win.

Derived Route attributes (`derive_routes.py`): `paved_pct`, `paved_tagged_pct`, `stroller_suitable`, `wheelchair_suitable`, estimated walking durations (`duration_*_source = estimated`) and `municipalities_istat`. Rules, reasons and limits: `../../decisions.md` (D7-D11); check of the duration formula and counts: `derived_validation.json`.

Trailheads (`build_trailheads.py`): route endpoints kept only near a car park, a stop, a hut or a municipality centre, with their routes and what is near them (`../../decisions.md`, D13).

Not computed yet (integration step): the relationships (`passesBy`, `nearTo`, `hasWeather`).

## Field names after Language Definition (Phase 2)
The files in this folder were **filtered and renamed** at the end of Phase 2 (`cleaning/rename_fields.py`, the last step of `cleaning/run_all.py`): the field names are the camelCase terms of the vocabulary (e.g. `ele_m` → `elevationM`, `food_service` → `offersFoodService`, `segment_ids` → `segmentIds`), the fields that no term defines were removed (e.g. `ref`, `from`, `to`, `weather_code`; they stay in `../clean/`), and the keys `lat`/`lon` of `start` / `end` are `latitude` / `longitude`. The names generated by us for unnamed objects (e.g. "Punto panoramico – Pergine Valsugana") were translated into English ("Viewpoint – Pergine Valsugana") by `cleaning/translate_generated_names.py` (L15); the OSM names are unchanged. The mapping (old name → new name → action) is `../../../Phase 2 - Language Definition/field_mapping.csv`; the decisions are in `../../../Phase 2 - Language Definition/decisions.md` (L6, L7, D5). Of the provenance fields only four are kept, with values `tag` / `estimated` (`forwardDurationSource`, `backwardDurationSource`, `pavedSurfaceSource` derived from `paved_tagged_pct` with threshold 100, `surfaceSource`); the others were removed (decision D4, L11 in Phase 2 `decisions.md`). **The other documents of Phase 1** (this README, `ER-model.md`, `dem.md`, `weather.md`, `decisions.md`, the files in `../clean/`) use the Phase 1 names.
