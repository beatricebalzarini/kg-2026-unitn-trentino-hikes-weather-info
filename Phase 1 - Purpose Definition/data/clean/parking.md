# Cleaning: parking.json -> parking.json (public car parks)

- **Source**: `../raw/parking.json` (Overpass API 0.7.62.4, OSM data © OpenStreetMap contributors, ODbL; see `../raw/parking.md`)
- **Script**: `cleaning/clean_parking.py` (step of `run_all.py` after `clean_public_transport.py`)
- **Output**: `parking.json`, 5556 car parks; in `../entities/facilities.json` they are Facilities with `category = parking`
- **Decision**: `../../decisions.md`, D13 (it closes issue #8)

## Why
The car parks are used to place the **trailheads** (`build_trailheads.py`): a route endpoint with a public car park within 300 m is a place where a hike can start (CQ12, personas with a car).

## Rules
| Rule | Dropped | Why |
|---|---|---|
| Outside the province polygon (position = node or `center`) | 2 | outside Trentino |
| `access` not public (private, customers, permit, no, ...) | 3833 | not usable by hikers; `access` = yes, permissive or not stated is taken as public |
| `parking` = street_side or lane | 1466 | parking along urban streets, not a trailhead car park |
| **Kept** | **5556** | |

## Fields
| Field | From | Note |
|---|---|---|
| `osm_id` | `"{type}/{id}"` | key |
| `name`, `name_source` | `name`; if missing, generated "Parcheggio – {municipality}" | few car parks are named |
| `type` | `parking` tag (surface 3832, underground 40, multi-storey 15, ...; not stated 1648) | becomes `subtype` in the entity file |
| `lat`, `lon` | node position or `center` | spatial joins |
| `municipality_istat` | point in polygon | locatedIn |
| `wikidata` | as is | external linking |

Not kept: `fee`, `capacity` and the other tags (no CQ needs them; user decision, D13). The elevation is added from the DEM in `../entities/`.
