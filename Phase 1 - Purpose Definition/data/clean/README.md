# data/clean — cleaned OSM datasets (Phase 1)

> These files are the intermediate step of the pipeline. The final data, **one file per entity type of the ER model**, is in `../entities/` (see `../entities/README.md` and `../entities/SCHEMA.md`).

Cleaned versions of the OpenStreetMap exports in `../raw/` (OSM data © OpenStreetMap contributors, ODbL). The originals are never modified. Every output has a `.md` that documents what was kept, removed and transformed, and why. Decisions are in `../../decisions.md`, open questions in `../../OPEN_ISSUES.md`. The weather data is handled separately (not in this folder).

How to rebuild, conventions (ids, provenance, generated labels, geometry, duplicates) and the whole process: `../../README.md`.

## Files
| File | Entities | Source | Doc |
|---|---|---|---|
| `province.json` + `province_boundary.geojson` | 1 | province_boundaries.json | `province_boundaries.md` |
| `municipalities.json` + `municipalities_boundaries.geojson` | 166 | municipalities.json | `municipalities.md` |
| `trails.json` + `trails_geometry.geojson` | 1585 | trails.json | `trails.md` |
| `mtb.json` + `mtb_geometry.geojson` | 134 | mtb.json | `mtb.md` |
| `foot_routes.json` + `foot_routes_geometry.geojson` | 12 | stroller.json | `foot_routes.md` |
| `via_ferrata.json` + `via_ferrata_geometry.geojson` | 26 | via_ferrata_routes.json | `via_ferrata.md` |
| `ways.json` | 26,047 | ways.json, full_stroller_mtb.json, via_ferrata_routes.json | `ways.md`, `full_stroller_mtb.md` |
| `huts.json` | 745 | huts_landmarks.json | `huts_landmarks.md` |
| `landmarks.json` | 4386 | huts_landmarks.json | `huts_landmarks.md` |
| `accommodations.json` | 2347 | accomodations.json, hotels.json | `accommodations.md` |
| `food_drink.json` | 2957 | amenities.json | `food_drink.md` |
| `lakes.json` + `lakes_geometry.geojson` | 160 | lakes_geom.json | `lakes.md` |
| `glaciers.json` + `glaciers_geometry.geojson` | 67 | lakes_geom.json | `lakes.md` |
| `water_points.json` | 3950 | mixed_pois.json | `mixed_pois.md` |
| `cultural_landmarks.json` | 4910 | mixed_pois.json | `mixed_pois.md` |
| `guideposts.json` | 1352 | mixed_pois.json | `mixed_pois.md` |
| `tourist_info.json` | 105 | mixed_pois.json | `mixed_pois.md` |
| `rest_areas.json` | 268 | huts_landmarks.json | `mixed_pois.md` |
| `transport_stops.json` | 3781 | public_transportation.json (+ bus shelters) | `public_transportation.md` |
| `aerialways.json` | 204 | public_transportation.json | `public_transportation.md` |
| `parking.json` | 5556 | parking.json | `parking.md` |
| **Total** | **58,758** | | |

Not used: `singular_paths.json`, `lakes.json` (replaced by `lakes_geom.json`); `trailheads.json` is only merged into the trailheads built in `../entities/`: see `unused_sources.md`.

Technical files: `_pending_bus_shelters.json`, `_pending_rest_areas.json` are intermediate files between steps (`_pending_accommodations.json` is no longer written: nothing is pending since the hotels were added); `_unmatched_bus_shelters.json` (42 shelters with no stop); `_shared_objects.json` (13 objects with two roles).
