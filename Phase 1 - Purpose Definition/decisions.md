# Decision log (Phase 1)

Record of the decisions taken in Phase 1 (Purpose Definition, information gathering) on the data: the problems solved while gathering the data, which attributes the entity files keep (field review, D1-D6), how the derived attributes are computed (D7-D11) and the changes to the model (D12, D13). Each decision was taken by the team, with the options considered and the reason. No question is left open at the end of the phase.

The criterion is the list of the competency questions of the project report (18 after the withdrawal of CQ12 in Phase 2, L4) and the ER model (`ER-model.md`). The field review (D1-D6, 2026-11-19) was made on an earlier draft of the questions; its CQ numbers were converted to the final numbering.

## Data gathering issues (solved)
Issue numbers as in the first version of the list of open issues (the file `OPEN_ISSUES.md`, removed at the end of the phase).

| # | Issue | File | Status | Possible fix |
|---|---|---|---|---|
| 1 | **Hotels missing**: the Overpass query for accommodations selected only `guest_house`, `camp_site`, `chalet`, `hostel`; there is no `tourism=hotel` / `apartment` / `motel`. 4 hotels found in `mixed_pois.json` are parked in `_pending_accommodations.json` | `data/clean/accommodations.md`, `data/clean/mixed_pois.md` | **solved**: `data/raw/hotels.json` (1765) cleaned and merged into `accommodations.json` (now 2348); the 4 pending hotels are included, `_pending_accommodations.json` is empty | – |
| 2 | **Province filter for large lakes and glaciers**: 14 elements have their centre outside Trentino (Lago di Garda, Lago d'Idro, 12 border glaciers), but are partly inside. Only the centre is available | `data/clean/lakes.md`, `data/raw/lakes_geom.md` | **solved**: `data/raw/lakes_geom.json` (227 with polygons) cleaned with rule (a) "any part inside" (user decision): all kept, with `area_inside_pct` and the list of Trentino municipalities | – |
| 3 | ~~Same-name lakes/glaciers~~ | `data/clean/lakes.md` | **solved**: kept as different objects and renamed ("– basin N" / "– part N" / "(municipality)"), original name in `name_osm` | – |
| 4 | **Slope, height difference, max elevation**: `incline` is on 1.6% of the segments, `ascent` on ~70% of the trails and almost no bike routes, `ele` missing on many POIs | `data/clean/ways.md`, `data/clean/trails.md`, `data/clean/mtb.md`, `data/entities/dem.md` | **solved**: Copernicus DEM GLO-30 (`fetch_dem.py`, `enrich_dem.py`), only filling missing values on `data/entities/`; every route and point now has an elevation, routes have ascent/descent and `max_incline_pct`. Known limits (peaks ~20 m low, direction of DEM ascent) in `dem.md` | – |
| 5 | ~~Pending files~~: `_pending_rest_areas.json` → consumed into `rest_areas.json` (`clean_mixed_pois.py`); `_pending_bus_shelters.json` → consumed into `transport_stops.has_shelter` (`clean_public_transport.py`, 161 matched, 42 unmatched kept in `_unmatched_bus_shelters.json`) | `data/clean/huts_landmarks.md`, `data/clean/mixed_pois.md`, `data/clean/public_transportation.md` | **solved** | – |
| 7 | ~~Weather data~~ (it was handled by another team member; now done here) | `data/entities/weather.md` | **solved**: Open-Meteo Historical Forecast API, one point per municipality (166), 2024-11-01 → 2026-11-30 (126,160 daily rows, no missing values; extended on 2026-11-30), derived flags `dry`, `good_weather`, `snow`, `frost` (rules R2, thresholds in `cleaning/weather_rules.py`, the arbitrary ones documented). Weather entities `WeatherPoint` / `WeatherObservation` added to the ER model. `new_script.py` (removed, in the git history) is replaced by `fetch_weather.py` + `build_weather.py` (steps of `run_all.py`). Known limits (model data, elevation corrects only the temperature) in `weather.md`. The routes have `municipalities_istat` (D11); the relation Route → weather is built in Phase 4 | – |
| 9 | **Hut building as a trail segment**: "Rifugio Boé" (way/42224521, a building) is a member of a trail relation, so it is in `ways.json` (no `highway`) and its perimeter counts in the trail length. Possibly other buildings among the 9 segments without `highway` | `data/clean/cross_file_duplicates.md`, `data/clean/trails.md`, `data/clean/foot_routes.md`, `data/clean/ways.md` | **solved**: ways tagged `building` are excluded from the route segments (3: Rifugio Boé, Rifugio Pisciadù, Santuario di Làghel). The other 10 segments without `highway` are kept: 2 via ferrata sections, 7 untagged/name-only ways (probably paths missing the tag), 1 `barrier=yes` followed by a trail | – |
| 11 | **Temporary diversions among the routes**: "deviazione temporanea direzione Trento" (`relation/18543556`) and "deviazione temporanea direzione Bassano del Grappa" (`relation/18543644`), cycle routes that may no longer exist | `data/clean/mtb.md`, `data/entities/routes.json` | **decided** (2026-11-30, user decision): kept in the dataset and reported as a known limit; the rules of the derived attributes are not changed for them | to be re-checked in a new OSM export |
| 6 | **Trailheads** (first decision: no trailhead entity, option C; then changed to option B) | `data/clean/unused_sources.md` | **solved** (2026-11-30): `Trailhead` entity built from the route endpoints (D13, `cleaning/build_trailheads.py`) | – |
| 8 | **Car parks**: `data/raw/parking.json` (10,857) exported, not cleaned | `data/clean/parking.md` | **solved** (2026-11-30): public car parks off the street cleaned (5556) and added to the Facilities, `category = parking` (D13, `cleaning/clean_parking.py`) | – |

# Field review: which attributes the entity files keep (issue #10, "too many `null` values")

## Why
After the integration, many fields of `data/entities/` were mostly `null` (see the *Filled* column of `data/entities/SCHEMA.md`). A field that is empty and that no CQ asks for does not produce answers: it only makes the files and, later, the graph heavier. The review decides, field by field, whether to drop it, keep it, or keep it and document its limit.

## Method
1. For every field, the share of non-null values was computed **overall** and **inside each category** of the entity. This separates two kinds of sparse fields:
   - **structural**: empty only because the field exists for one category (e.g. `area_km2` is 2% of `landmarks`, but 100% of the lakes; `tents` is 1% of `hospitality`, 85% of the camp sites). These are **not** a problem: they stay, and `SCHEMA.md` says to which category they apply;
   - **truly sparse**: low in every category (e.g. `segments.incline_pct`, `hospitality.rooms`). These are the object of the decisions.
2. Each truly sparse field was matched against the competency questions: needed by a CQ, or not.

## Decisions
Taken by the team (user decisions), with the reason.

### Fields removed from the entity files
| Entity | Removed fields | Reason |
|---|---|---|
| Route | `merged_osm_ids`, `name_variants`, `osm_relation_id`, `description` | traceability or label details; no CQ; `description` 5% |
| Route | **`guidepost_ids`** (decision D1) | the links route → guidepost were present on 12% of the routes only; guideposts are Facilities, not landmarks, so they are not needed for CQ16. The relation `passesBy` Route → Facility will be a spatial join |
| Segment | `aerialway`, `stroller` | 0% and 0.2% |
| Segment | **`incline_pct`** (D2) | 1.6% filled; every route has `max_incline_pct` from the DEM (`data/entities/dem.md`), which answers CQ2, CQ3 |
| Landmark | `swimming`, `fishing`, `boat`, `subtype`, `merged_osm_ids` | ≤ 0.5%; no CQ |
| Hospitality | `diet_vegetarian`, `diet_vegan`, `diet_gluten_free`, `takeaway`, `outdoor_seating`, `internet_access`, `dog`, `fee`, `operator`, `merged_osm_ids` | 0.5–6% (`operator` 4%); no CQ |
| Hospitality | `capacity`, `capacity_source`, `winter_room`, `rooms` | CQ5 asks *whether* one can sleep there, not how many places: `overnight` is enough |
| Hospitality | `opening_hours`, `wheelchair`, `stars` | no CQ (`wheelchair` of the CQ11 refers to routes) |
| Hospitality | **`capacity_pitches`, `tents`, `caravans`, `motorhome`** (D3) | details of the camp sites; no CQ |
| Facility | `capacity`, `operator`, `merged_osm_ids` | 0–0.2% |
| Transport | `summer_access`, `operator`, `merged_osm_ids` | 3%, 13%; see "Consequences" for `summer_access` |

### Fields kept
| Fields | Why they stay | Limit to document |
|---|---|---|
| `segments.surface`, `smoothness`, `width_m`, `wheelchair` | input of the derived Route attributes `paved_pct`, `stroller_suitable`, `wheelchair_suitable` (CQ3, CQ6, CQ11) | `smoothness` 9%, `width_m` 8%, `wheelchair` 1%: the derived attributes use a **three-valued logic**: `true` only if every segment is known and suitable; `false` if at least one is known to be unsuitable; `null` (= not verified) otherwise. No value is guessed. Rules and thresholds agreed on 2026-11-30: see D7-D9 below, which replace this general statement where they differ |
| `wikidata` on every entity | external linking | sparse by nature |
| the structural fields (`area_km2`, `area_inside_pct`, `cuisine`, `duration_min`, `via_ferrata_scale`, ...) | empty only outside their category | the category is written in `SCHEMA.md` |
| `facilities.on_kept_route` | the guideposts on a kept route | removed in Phase 2 (see "Closed at the end of the phase"); it no longer has the link to the route |

### Where the change is made (decision D6)
The fields are removed **only in `Phase 1 - Purpose Definition/cleaning/build_entities.py`**, the script that builds `data/entities/` (the `*_ORDER` lists). The cleaned files in `data/clean/` and their `.md` documents are **not modified**: they keep every field extracted from OSM, including the trace of the OSM objects merged into one entity (`merged_osm_ids`, `duplicates`; described in `data/clean/cross_file_duplicates.md`, decision D5). Reason: the cleaning is the record of what the source contains; deciding which attributes the entity files keep is a separate choice, made on the basis of the CQs in a single place and can be changed without redoing the cleaning. The raw exports in `data/` are never modified.

## Effect
| File | Fields before | Fields after |
|---|---|---|
| `routes.json` | 46 | 41 |
| `segments.json` | 17 | 14 |
| `landmarks.json` | 21 | 16 |
| `hospitality.json` | 40 | 19 |
| `facilities.json` | 18 | 15 |
| `transport.json` | 20 | 17 |
| `municipalities.json`, `province.json` | 13, 13 | 13, 13 |

The number of entities does not change (the review removes attributes, not entities). The ER model (`ER-model.md`) was updated to match (attributes of Segment, Hospitality, Transport). The files were rebuilt with `cleaning/run_all.py`; all the integrity checks passed, and the files in `data/clean/` have the same hashes as before.

## Consequences to know
- **CQ10 and lifts**: `transport.summer_access` ("lift usable in summer") was the only field that supported the sub-question "reachable by a lift that works in summer". Without it, lifts are in the graph but their summer use is not.
- **Hospitality**: only `overnight` and `food_service` answer CQ4, CQ5; there is no capacity, opening hours, stars or wheelchair information any more.
- **Guideposts**: the route → guidepost link is gone from the routes; guideposts remain Facilities.

## Closed at the end of the phase (2026-12-23)
The last two open points were closed when the file of the open issues was removed.
- **D4, `routes.mtb_scale`:** **option C, no derivation from the segments.** The value of the route is the OSM tag where it exists (8 of 85 MTB routes) and `null` elsewhere. Reason: where a route has both its own tag and tagged segments, the maximum of the segments agrees with the tag in only 2 of 8 cases, and only 19 routes have the tagged segments on at least 50% of the length, so a derived value would not be reliable; no CQ asks for the MTB scale of a route. The `mtb_scale_source` field was never created.
- **`facilities.on_kept_route`:** removed in Phase 2 (`Phase 2 - Language Definition/decisions.md`, L6: no term of the vocabulary defines it).

## Derived Route attributes (decisions of 2026-11-30)
User decisions, taken one attribute at a time. Status: **computed on 2026-11-30** by `Phase 1 - Purpose Definition/cleaning/derive_routes.py` (step of `run_all.py` after `enrich_dem.py`). The counts of the computed files coincide with the ones used to take the decisions; they are recorded in `data/entities/derived_validation.json`. The counts of this section are those of this run.

### D7. `paved_pct` and `paved_tagged_pct` (CQ6, share of asphalt)
**Rule.** For each route, over its segments (`segment_ids`), weighted by `length_m`:
- `paved_pct` = length with `surface_class = paved` / length with a known `surface_class` x 100. `surface_class` comes from the `surface` tag or, when the tag is missing, is inferred from `highway` / `tracktype` (`segments.surface_source`);
- `paved_pct` = `null` if the known length is less than **90%** of the route;
- `paved_tagged_pct` = share of the route length whose class comes from the `surface` tag (`surface_source = tag`): it says how much the value relies on inference.

No threshold for "mostly asphalted" is stored: it is chosen in the query (e.g. `paved_pct > 50`; `paved_pct = 0` for no asphalt).

| Option | Segments used | Minimum known length | Routes with a value (of 1757) |
|---|---|---|---|
| **A (chosen)** | tagged and inferred | 90% | **1753** |
| B | tagged and inferred | 100% | 1698 |
| C | tagged only | 90% | 466 |

**Why A.** It gives a value to almost every route (1753 against 466 with tagged surfaces only), so CQ6 can be asked on the whole set; B loses 55 routes for gaps shorter than 10% of their length. The inference is not hidden: `paved_tagged_pct` reports how much of each value rests on tags. No "mostly" threshold is stored, so that the query can serve different needs (no asphalt, mostly asphalted).

**Limits.** The 90% threshold is a project choice (arbitrary, not from a convention). Part of the value relies on inferred classes: only 877 routes have a tagged surface on at least 50% of their length.

### D8. `stroller_suitable` (CQ3)
**Rule** (three-valued).
- `false` if at least one of these is known: `max_incline_pct` > **10**; a segment with a tagged `surface` outside the admitted list; `smoothness` worse than 3; `width_m` < **0.9**; `highway` = `steps` or `via_ferrata`, or a `via_ferrata_scale`; `sac_scale` >= 2.
- `true` if nothing excludes the route, `max_incline_pct` is known and **every** segment has a tagged `surface`.
- `null` (= not verified) otherwise.
- Admitted surfaces: `asphalt`, `paved`, `concrete`, `concrete:plates`, `paving_stones`, `compacted`, `fine_gravel`.

This replaces, for this attribute, the stricter statement of "Fields kept" (`true` only if *everything* is known): `smoothness` (9% filled) and `width_m` (8%) exclude a route only when tagged. An inferred surface class is not enough for `true`.

| Option | Maximum slope | Admitted surfaces | `true` | `false` | `null` |
|---|---|---|---|---|---|
| **A (chosen)** | 10% | list above | **10** | 1734 | 13 |
| B | 10% | list above + `gravel`, `sett` | 15 | 1726 | 16 |
| C | 15% | list above + `gravel`, `sett` | 21 | 1705 | 31 |

**Why A.** Gravel and setts are uncomfortable with a stroller, and the persona asks for short, flat, well-surfaced paths: a false `true` is worse than a missing one.

**Limits.**
- The thresholds (10%, 0.9 m, smoothness 3, SAC 2) and the surface list are project choices (arbitrary, not from a convention).
- All 10 `true` routes are cycle routes (7 `bicycle`, 3 `mtb`), 0.3-4 km long; no hiking trail qualifies.
- Main causes of exclusion (a route can have several): slope 1679 routes, surface 1279, SAC 1198.
- A `true` does not exclude problems that are not tagged (width, smoothness).
- The routes coming from `stroller.json` get no automatic `true`: nothing in the data declares them stroller-friendly (the filter was only in the query).

### D9. `wheelchair_suitable` (CQ11)
**Rule** (three-valued).
- `false` if at least one of these is known: `max_incline_pct` > **8**; a segment with a tagged `surface` outside the admitted list; `smoothness` worse than 2; `width_m` < 0.9; `highway` = `steps` or `via_ferrata`, or a `via_ferrata_scale`; `sac_scale` >= 2; a segment with `wheelchair = no`.
- `true` if nothing excludes the route, `max_incline_pct` is known, every segment has a tagged `surface` (a segment with `wheelchair = yes` passes the surface check) and no segment has `wheelchair = limited`.
- `null` (= not verified) otherwise.
- Admitted surfaces: `asphalt`, `paved`, `concrete`, `concrete:plates`, `paving_stones`, `compacted` (no `fine_gravel`).

**Result:** 7 `true`, 1740 `false`, 10 `null`.

| Slope rule considered | `true` |
|---|---|
| 95th percentile <= 5% | 3 |
| **R1 (chosen): 95th percentile <= 8%** | **7** |
| 95th percentile <= 10% | 10 |
| R2: above 8% on at most 1/3 of the route, 95th percentile <= 12% | 10 |
| R3: above 8% on at most 1/3 of the route, no cap | 11 |

**Why R1.** A tolerance on the share of the route limits how much exceeds 8%, not by how much (with R3 a route with stretches at 35% would be `true`); for a wheelchair a false `true` is a safety risk.

**Reference for the 8%.** Italian DM 236/1989, taken as a reference only: it concerns accessibility in buildings and urban paths, not trails (ordinary value for external paths 5%, up to 8% where this is not possible). Checked on secondary sources only: **verify on the official text before citing it in the report**. Its rest landings and cross slope cannot be checked with our data.

**Limits.**
- The 95th percentile tolerates short steeper stretches (about 5% of the 100 m windows); the temporary diversions reach 18% on about 3% of their length.
- The slope comes from a 30 m DEM: it is approximate.
- `smoothness` and `width_m` are mostly missing on the segments of the suitable routes.
- All 7 `true` routes are cycle routes; two are temporary diversions (issue #11 above).
- The other thresholds and the surface list are project choices.

### D10. Estimated walking duration (CQ7)
**Problem.** `duration_forward_min` is filled on 64.6% of the routes and `duration_backward_min` on 62.2%: CQ7 ("walkable in less than X hours") cannot be asked on the others.

**Rule.**
- `t_h` = `length_km` / **4 km/h**; `t_v` = `ascent_m` / **350 m/h** + `descent_m` / **500 m/h** (hours);
- duration = max(`t_h`, `t_v`) + min(`t_h`, `t_v`) / 2, stored in minutes;
- backward direction: the same formula with ascent and descent swapped;
- a value stated by OSM always wins: only `null` values are filled;
- new fields `duration_forward_source`, `duration_backward_source`: `tag` / `estimated` (`null` where there is no duration).

**Scope.** Routes with `category` = `trail` or `foot`.

| Category | Treatment | Reason |
|---|---|---|
| `trail`, `foot` | estimated where missing | CQ7 is about walking |
| `via_ferrata` (26) | left `null` | no declared duration to validate the formula against; the pace is very different |
| `mtb`, `bicycle` | left `null` | CQ7 refers to walking time |

| Walking routes (`trail`, `foot`, `via_ferrata`: 1623) | Declared | Estimated | With a value |
|---|---|---|---|
| forward | 1135 | 462 | **1597 (98%)** |
| backward | 1092 | 505 | **1597 (98%)** |

**Validation.** The formula was applied to the trails that **have** a declared duration (1135 forward, 1089 backward comparisons), using the **DEM** ascent and descent and not the tagged ones, because 445 of the 462 forward estimates have both values from the DEM (11 both from the tag, 6 ascent from the tag and descent from the DEM). Error = (estimate - declared) / declared.

| Option (km/h; ascent, descent m/h) | Median absolute error, forward / backward | Within ±20%, forward / backward | Under-estimated by more than 20%, forward / backward |
|---|---|---|---|
| A: 4; 400, 600 | 14% / 15% | 64% / 62% | 30% / 12% |
| **B (chosen): 4; 350, 500** | 15% / 21% | **68%** / 48% | **17% / 8%** |
| C: 4; 300, 500 | 19% / 24% | 51% / 42% | 15% / 7% |
| D: no estimate | - | CQ7 stays at 65% | - |

**Why B.** For "walkable in less than X hours" the worst error is to promise a duration that is too short: B under-estimates much less often than A (17% against 30% forward) and keeps a similar median error forward. C under-estimates slightly less but is clearly less accurate. The price is a less precise backward estimate than A (median bias +16%, i.e. too long).

**First test, not used for the choice.** With the elevation values as stored in `routes.json` (mostly tags on the routes with a declared duration) A had the lowest forward error (10% median). It does not represent the routes to be estimated, whose elevations come from the DEM.

**Limits.**
- The parameters are chosen by comparing three combinations on the same data used to measure the error: they are calibrated project values, not the application of a standard.
- Terrain, difficulty and breaks are ignored; about one forward estimate in three is off by more than 20%.
- The DEM measures ascent and descent along the geometry (`start` to `end`), which is not always the OSM `from` to `to` direction (`data/entities/dem.md`): on some routes forward and backward may be swapped.
- Declared durations are themselves crowdsourced values.
- The validation is reproducible: `derive_routes.py` repeats it at every run, for the three options, and writes it to `data/entities/derived_validation.json` (the table above rounds those values).

### D11. `routes.municipalities_istat` (CQ17, CQ18)
**Problem.** Weather is stored per municipality (one point each), but a route has no municipality: it cannot be linked to its weather.

**Rule.** `municipalities_istat` = list of **all** the municipalities whose area the route line crosses (any length > 0), ordered by the length of route inside each one, longest first (the first is the main municipality). Computed in UTM 32N from `routes_geometry.geojson` and `municipalities_boundaries.geojson`.

| Option | Municipalities assigned | Routes with at least one (of 1757) | Per route, mean / maximum |
|---|---|---|---|
| **A (chosen)** | all those crossed | **1757** | 1.78 / 36 |
| B | only with at least 100 m of route | 1716 (41 without) | 1.67 / 35 |
| C | only the municipality of the start point | not computed | 1 / 1 |

**Why A.** It covers every route, needs no threshold and misses no area: snow in a crossed municipality is not lost (relevant for safety). It also uses the same field name as the landmarks.

**Query rules** (agreed; applied at query time, nothing is stored in the data). For a given date:
| CQ | A route is ... | when |
|---|---|---|
| CQ17 | not wet | `dry` is true in **all** its municipalities (false in at least one: wet) |
| CQ18 | snowy | `snow` is true in **at least one** of its municipalities (false in all: not snowy) |

If an observation or a flag is missing and the other municipalities do not settle the answer, the result is "not verified".

**Phase.** The field materialises the `crosses` relationship of the ER model as a reference field, in the same way as `municipality_istat` on the other spatial entities: it is treated as enrichment of the dataset. `hasWeather` is left to the later phases.

**Limits.**
- A route touching a border for a few metres also gets that municipality.
- One weather point per municipality, at the median elevation: snow on high routes can be under-estimated.
- 245 routes have more than 10% of their length outside the province: there is no weather for that part.

### Effect of D7-D11
`routes.json` goes from 41 to 48 fields: `paved_pct`, `paved_tagged_pct`, `stroller_suitable`, `wheelchair_suitable`, `duration_forward_source`, `duration_backward_source`, `municipalities_istat`. Values already filled are unchanged (checked against the previous file); `duration_*_min` was filled only where it was `null`. The files in `data/clean/` are unchanged.

*Update 2026-12-10 (Phase 2, decision L3 in `../Phase 2 - Language Definition/decisions.md`):* `distance_km` and `distance_source` were removed from `routes.json` (48 -> 46 fields): `length_km`, computed on the geometry and present for every route, is the only length.

## D12. Relationship `hasStation` removed (2026-11-30)
User decision. `hasStation` (Transport lift line -> Transport station) is removed from the ER model and from the report.

| Option | For | Against |
|---|---|---|
| **A (chosen): remove it** | simpler model; no relationship to build without a question that uses it | lift lines are not linked to their stations |
| B: keep it | it would tell which lift reaches a station near a route | to be built in a later phase; 16 lines would have no station |

**Why A.** No CQ asks for it: CQ10 is answered through the trailheads, which reach the stations directly (D13, D14).

The lines and the stations stay in `transport.json`. If the link is needed later: in the raw export `data/raw/public_transportation.json`, 188 of the 204 lines share at least one way node with a station (181 at least two), so no distance threshold is required.

## D13. Trailheads and car parks (2026-11-30)
User decision; it closes issues #6 and #8. It implements option B of the trailhead analysis (`data/clean/unused_sources.md`), chosen earlier instead of the first decision C (no trailhead entity).

**Why.** Many routes start or end at a junction in the woods, not at a place one can reach. A trailhead tells where a route can actually be started, and what is there: a car park, a stop, a hut. It supports CQ10 (reachable by public transport) and CQ12 (routes starting near me; CQ12 was withdrawn later, in Phase 2, decision L4), and the personas without a car (student, wheelchair user).

**Rule** (`cleaning/build_trailheads.py`, distances in metres in UTM 32N):
1. the `start` and `end` points of the routes inside the province (3240) are merged when linked by distances up to **100 m**; the trailhead is at the mean position;
2. a merged point becomes a trailhead **only if** something useful is near it: a public car park within **300 m**, a stop or station within **300 m**, an alpine or wilderness hut within **300 m**, the centre of a municipality within **500 m**, or one of the OSM `highway=trailhead` nodes within **200 m**;
3. the trailhead stores the routes that start or end there (`route_ids`) and the car parks, stops and huts within the radii (`parking_ids`, `stop_ids`, `hut_ids`): they are the reason why it exists;
4. name: the OSM trailhead name if there is one, else "Partenza – " + the nearest named stop, hut or car park, else "Partenza sentieri – {municipality}" (`name_source` says which). Labels are not unique (two trailheads can be near the same hut): the key is `id`;
5. elevation from the DEM.

**Car parks** (`cleaning/clean_parking.py`): inside the province; public (`access` = yes, permissive or not stated); not along a street (`parking` = street_side, lane dropped); kept: name (generated if missing), type (as `subtype`), position, municipality, wikidata. They become Facilities with `category = parking`.

| # | Choice | Options (simulated) | Chosen |
|---|---|---|---|
| 1 | Merge distance of the endpoints | 50 m: 2577 candidates; 100 m: 2498 | **100 m**: almost the same result, and the two sides of a road are joined |
| 2 | Distance of stops and huts (car parks fixed at 300 m) | 200 m: 978 trailheads; 300 m: 1042; 500 m: 1208 | **300 m**, as the car parks: about 5 minutes on foot |
| 3 | Village centre | centre of the municipality within 500 m (162 trailheads) | **kept**: it was part of option B; only the municipality centre is available, not every village |
| 4 | Street-side and lane parking | included: 7024 car parks; excluded: 5558 | **excluded**: urban street parking; trailheads near a car park go only from 779 to 729 |
| 5 | Fields of the car parks | `fee`, `capacity` | **not kept**: no CQ needs them (same criterion as the field review) |
| 6 | The 3 OSM trailheads | 96 m and 152 m from a candidate; the third 1.1 km from any route | merged within **200 m**; the third is not used |
| 7 | Links stored in the data | routes, car parks, stops, huts | **all stored** on the trailhead, like `segment_ids`: they define it, and CQ10 can be answered directly |

**Result** (run of 2026-11-30): 1043 trailheads (1042 by the rule, 1 more kept because of an OSM trailhead); 1133 of 1757 routes have at least one. Near a car park 729, a stop 582, a hut 227, a municipality centre 162. 774 trailheads serve one route, 159 two, the others more. Car parks: 5556 (2 of the 5558 simulated fall outside the province polygon).

**Limits.**
- The radii are project choices (arbitrary, not from a convention); 300 m is a short walk, not a measured access path (a stop across a river or a motorway still counts).
- 624 routes have no trailhead: they start and end at junctions far from any service. They keep `start` and `end`, so CQ12 would still have worked on them (CQ12 withdrawn later, Phase 2, L4).
- Car parks with `access` not stated are taken as public; seasonal or paid access is not checked (`fee` is not kept).
- The centre of a municipality is the administrative centre: smaller villages are not considered.

## D14. Relationship `startsNear` removed (2026-11-30)
User decision. `startsNear` (Route -> Transport, the stops near the start or end of a route) was planned for CQ10 and never computed. It is removed from the ER model and from the report.

**Why.** After D13 the same information is in the data, through the trailheads: Route -startsAt-> Trailhead -near-> Transport. A route endpoint with a stop within 300 m always becomes a trailhead, linked to that stop. Number of routes reachable by public transport:

| How | Routes |
|---|---|
| through the trailheads (in the data) | **662** |
| `startsNear` with the same distance (300 m) | 663 |
| `startsNear` with 500 m | 827 |
| `startsNear` with 1 km | 1078 |

At the same distance `startsNear` adds one route. A larger distance would call "reachable by public transport" a route with a stop 1 km away, against the 300 m chosen in D13. Removing it keeps one rule and a simpler model.

