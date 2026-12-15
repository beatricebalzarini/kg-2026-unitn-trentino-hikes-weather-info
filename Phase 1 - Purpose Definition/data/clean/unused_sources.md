# Raw exports not used as a source

Two raw OSM exports in `../raw/` are not used: `singular_paths.json` and the first `lakes.json`. `trailheads.json` is not used as a source of its own: 2 of its 3 nodes are merged into the trailheads built from the route endpoints. The files are kept unchanged in `../raw/`, because the raw data is never modified and the report refers to them.

## singular_paths.json: discarded
- **Source**: `../raw/singular_paths.json` (Overpass API 0.7.62.4, OSM data © OpenStreetMap contributors, ODbL). 11,954 `way` elements (`highway` = path 5357, track 3691, cycleway 2612, footway 276, pedestrian 18), each with `bounds` and full `geometry`.
- **Output**: none (user decision).

Overlap of its way ids with the other datasets:

| Way ids of `singular_paths.json` | Count |
|---|---|
| also way members of `trails.json` (→ covered by `ways.json`) | 3483 |
| also way members of `mtb.json` (→ covered by `full_stroller_mtb.json`) | 1951 |
| also way members of `stroller.json` | 48 |
| **in no route at all** | **6930** |

1. **No information is lost for the routes**: every way of `singular_paths.json` that belongs to a trail, MTB or foot route is already in `ways.json` or `full_stroller_mtb.json` with the same OSM id. Its geometry is also carried by the route relations themselves.
2. **The other 6930 ways are isolated segments**: they do not belong to any route. All the CQs ask "which **trails** …", so a segment without a route cannot answer any of them.
3. Keeping it would add 29 MB of geometry and a third copy of the same tags, which raises the risk of inconsistencies between files.

## lakes.json: replaced
The first lake export has only the centre of each lake and glacier, so the large lakes and the border glaciers could not be filtered by province. It was replaced by `lakes_geom.json`, with the polygons (see `lakes.md`).

## trailheads.json: only merged into the derived trailheads
- **Source**: `../raw/trailheads.json`. 3 `node` elements with `highway=trailhead`:

| Name | Nearest endpoint of a kept route |
|---|---|
| Salita al Maso di Agriconda | 1120 m ("Sentiero attrezzato dell'Angiom") |
| (no name) | 96 m ("Via Ferrata Marmolada Cresta Ovest") |
| punto di partenza del percorso dei mulini altolinor | 152 m (trail 531) |

None of them coincides with the endpoint of a kept route, and 3 points are not enough to be useful.

**The trailheads were built anyway, from the routes.** The first decision (option C below: no trailhead entity) was later changed to option B: a `Trailhead` entity derived from the start and end points of the routes, kept only near a car park, a stop, a hut or a village centre (`../../decisions.md`, D13; `cleaning/build_trailheads.py`). The first two nodes above are merged into it (within 200 m); the third, 1.1 km from any route, is not used.

### Analysis made for the first decision
A trailhead entity (`Trail startsAt Trailhead nearStop TransportStop`) would help CQ10 (reachable by public transport), CQ12 (trails near me; withdrawn later, Phase 2, L4) and the elderly and student personas.

The cleaned routes carry `start` and `end` coordinates: 3514 endpoints, 3240 inside Trentino. Clustering them gives almost no reduction:

| Cluster radius | Trailheads | With only 1 route | With ≥ 5 routes |
|---|---|---|---|
| 20 m | 2648 | 2259 | 21 |
| 50 m | 2577 | 2147 | 27 |
| 100 m | 2498 | 2035 | 32 |
| 200 m | 2323 | 1782 | 47 |

The SAT network in OSM is split into numbered stretches, and many trails end **where they join another trail** (e.g. "… (bivio 407)"), at a junction in the woods, not at a car park or a village: most "trailheads" built from all the endpoints would be junctions.

Options:
- **A**: one trailhead per cluster of endpoints (~2500 entities, mostly junctions).
- **B**: trailheads only where an endpoint is near a transport stop, a hut, a village centre or a car park (car parks needed a new export, now `../raw/parking.json`).
- **C**: no trailhead entity; use the route `start`/`end` directly. **First decision, later replaced by B (D13).**
