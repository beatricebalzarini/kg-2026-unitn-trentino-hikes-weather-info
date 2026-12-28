# ER model — Trentino hikes KG (Phase 1, Purpose Definition)

First (graphical) version of the KG structure: entity types (ETypes), their attributes and the relationships between them, derived from the personas, scenarios and competency questions in the project report (final list: 19 CQs, 18 after CQ12 was withdrawn in Phase 2, L4) and aligned with the data in `data/entities/` (2026-11-30).

**Diagram:** [`ER-diagram-phase1.mmd`](ER-diagram-phase1.mmd) (Mermaid). It is the only copy of the diagram code.

| Colour | Focus | ETypes |
|---|---|---|
| blue | Common | Landmark, Municipality, Province |
| green | Core | Route, Hospitality, Transport, WeatherObservation |
| red | Contextual | Segment, Facility, Trailhead, WeatherPoint |

The colours show the **focus** of an EType, as in the example of the course slides; the legend is drawn in the diagram. Keys, notes and provenance fields (`*_source`, `paved_tagged_pct`) are not written in the diagram, to keep it compact: all the attributes are listed below.

**Field names.** This document uses the names of Phase 1 (snake_case). In Phase 2 the fields were renamed as the terms of the vocabulary (camelCase) and some were removed: see `../Phase 2 - Language Definition/field_mapping.csv`.

Scope of this version:
- **weather** is in as two entity types, `WeatherPoint` and `WeatherObservation` (Open-Meteo, one point per municipality; see `data/entities/weather.md`);
- attributes that no competency question needs, or that are almost always empty, were removed in the field review (`decisions.md`);
- the derived Route attributes follow the decisions D7-D11 of the same document;
- the **focus** of each EType: Core = Route, Hospitality, Transport, WeatherObservation; Common = Landmark, Municipality, Province; Contextual = Segment, Facility, Trailhead, WeatherPoint (the classification of properties and relationships is in the project report, Concept Identification).

## Entity types (11)

| EType | What it is | `category` values | Data (`data/clean/`) |
|---|---|---|---|
| **Route** | a path that can be followed from start to end | `trail`, `mtb`, `bicycle`, `foot`, `via_ferrata` | trails, mtb, foot_routes, via_ferrata |
| **Segment** | one stretch of a route (an OSM way); shared by several routes | – (`highway` is an attribute) | ways |
| **Landmark** | a natural or cultural point of interest that a route reaches or passes by | natural: `peak`, `saddle`, `viewpoint`, `waterfall`, `cave_entrance`, `cliff`, `lake`, `glacier`; cultural: `wayside_shrine`, `wayside_cross`, `ruins`, `memorial`, `military_remains`, `castle`, `fort`, `archaeological_site`, `mine`, `monument`, `place_of_worship`, `attraction`, ... | landmarks, cultural_landmarks, lakes, glaciers |
| **Hospitality** | a place where one can eat and/or sleep | `alpine_hut`, `wilderness_hut`, `hotel`, `apartment`, `motel`, `guest_house`, `bed_and_breakfast`, `agritourism`, `camp_site`, `chalet`, `hostel`, `restaurant`, `bar`, `cafe`, `fast_food`, `pub` | huts (alpine and wilderness huts), accommodations, food_drink |
| **Facility** | a service along the way | `water_point`, `rest_area`, `guidepost`, `tourist_info`, `emergency_shelter`, `parking` | water_points, rest_areas, guideposts, tourist_info, huts (emergency shelters), parking |
| **Trailhead** | a starting point of routes that can be reached: route endpoints merged within 100 m, kept only near a car park, a stop, a hut, a municipality centre or an OSM trailhead | `trailhead` | – (derived from the routes, `cleaning/build_trailheads.py`) |
| **Transport** | where one boards a means of transport, or a lift line | stops: `bus_stop`, `bus_station`, `train_station`, `funicular_station`, `lift_station`; lift lines: `chair_lift`, `gondola`, `cable_car`, `lift_unknown` | transport_stops, aerialways |
| **Municipality** | a municipality (comune) of the province | – | municipalities |
| **Province** | the Autonomous Province of Trento | – | province |
| **WeatherPoint** | the point of a municipality for which the weather is downloaded (centre of the municipality, representative elevation) | `municipality_point` | – (`cleaning/fetch_weather.py`) |
| **WeatherObservation** | the weather of one municipality in one day (daily values + derived flags `dry`, `good_weather`, `snow`, `frost`) | `daily_observation` | – (Open-Meteo, `cleaning/build_weather.py`) |

Design choices:
- **Landmark** includes lakes and glaciers (they are reached or seen along a route, like a peak or a waterfall). Water points, rest areas, guideposts and tourist offices are **not** landmarks: they are services (**Facility**). Otherwise "passes by landmark X" (CQ #16) and "at least 3 landmarks" (student persona) would be flooded by ~4000 fountains.
- **Hospitality** merges huts, accommodations and food & drink places. CQ #4 (food) and CQ #5 (overnight stay) become two attributes of the same EType, `food_service` and `overnight`, and objects that are both (a hut with a kitchen, a hotel with a restaurant) are one entity.
- **Emergency shelters** (lean-to, basic huts, rock shelters) are not hospitality: they are a **Facility**.
- **Transport** merges stops/stations and lift lines. Lines and stations are not linked to each other (`decisions.md`, D12).
- **Municipality** and **Province** are separate ETypes, so that the `partOf` relationship between them is explicit.
- **Trailhead** is derived from the route endpoints and kept only where a route can actually be started (near a car park, a stop, a hut or a village centre): many routes start or end at a junction in the woods. Car parks are Facilities (`category = parking`), used only to place the trailheads (`decisions.md`, D13).
- **Weather**: a route has no weather of its own: it is linked to the weather of the municipalities it crosses (see Relationships). `WeatherPoint` is separate from `WeatherObservation` so that the point (and its elevation) is stored once and the ~126,000 daily rows only refer to it.

## Attributes
Identifying attributes (they uniquely identify an instance) are marked **(id)**. Derived attributes (computed from other data, not read from a source) are marked *(derived)*. The OSM entities and the administrative units also have `name_source`, `name_osm` and `wikidata` (where present), except Segment, which has no name; the weather entities have a generated `name`. The tables list the attributes of the model: provenance fields (`*_source`, `source_dataset`) and the references between files are described in `data/entities/SCHEMA.md`.

### Route
| Attribute | Type | CQ / persona |
|---|---|---|
| **id (id)** | string (`relation/{id}`, `via_ferrata/{slug}`) | – |
| name | string | label |
| ref, reg_ref | string (trail number, cadastre code) | label |
| category | string | #9 (bike), #14 (equipped) |
| from, to | string | label |
| operator | string list | – |
| cai_scale | string (T, E, EE, EEA) | difficulty, #14 |
| via_ferrata_scale, ferrata_grade | string | #14 |
| mtb_scale, cai_scale_mtb | int (0–6), string | #9, MTB persona |
| sac_scale_max | int (0–6) | difficulty |
| length_km | float (computed from the geometry of the segments) | #13 |
| duration_forward_min, duration_backward_min | int; estimated where missing on `trail` and `foot` (D10) | #7, student persona |
| duration_forward_source, duration_backward_source | string (`tag` / `estimated`) | #7 |
| ascent_m, descent_m | int (tag, else DEM) | #1 |
| ele_max_m, ele_min_m, ele_from_m, ele_to_m | int | #8, alpinist persona |
| roundtrip | boolean | #15, alpinist persona |
| start, end | point (lat, lon) | #10, elderly persona |
| max_incline_pct *(derived)* | float | #2, MTB persona |
| paved_pct *(derived, D7)* | float | #6, couple persona |
| paved_tagged_pct *(derived, D7)* | float: share of the length with a tagged surface | #6 |
| stroller_suitable *(derived, D8)* | boolean, empty = not verified | #3, family persona |
| wheelchair_suitable *(derived, D9)* | boolean, empty = not verified | #11, elderly persona |

### Segment
| Attribute | Type |
|---|---|
| **id (id)** | string (`way/{id}`) |
| highway | string (path, track, residential, steps, via_ferrata, ...) |
| length_m | float |
| surface | string |
| surface_class | string (paved / unpaved) |
| smoothness | int (1–8) |
| width_m | float |
| sac_scale | int (0–6) |
| mtb_scale | int (0–6) |
| via_ferrata_scale | string |
| bicycle_allowed | boolean |
| wheelchair | string (yes / limited / no) |

Segments are the input of the derived Route attributes (`paved_pct`, `stroller_suitable`, `wheelchair_suitable`); `max_incline_pct` comes from the DEM, so there is no per-segment slope.

### Landmark
| Attribute | Type | CQ / persona |
|---|---|---|
| **id (id)** | string | – |
| name | string | #16 |
| category | string | #16 |
| landmark_type | string (natural / cultural) | #16 |
| ele_m | int | #8 |
| location | point (lat, lon) | spatial joins |
| area_km2, area_inside_pct | float (lakes and glaciers only) | – |
| mountain_pass | boolean (saddles) | – |

### Hospitality
| Attribute | Type | CQ / persona |
|---|---|---|
| **id (id)** | string | – |
| name | string | – |
| category | string | – |
| food_service | boolean (true only if stated by the category or a tag) | #4, family persona |
| overnight | boolean | #5, alpinist persona |
| cuisine | string list | #4 |
| ele_m | int | – |
| location | point (lat, lon) | spatial joins |
| phone, email, website | string list / string / string | – |

`overnight` = true for huts, bivouacs and accommodations; false for restaurants, bars, cafes, fast food and pubs.

### Facility
| Attribute | Type |
|---|---|
| **id (id)** | string |
| name | string |
| category | string (water_point, rest_area, guidepost, tourist_info, emergency_shelter, parking) |
| subtype | string |
| drinking | boolean (water points) |
| on_kept_route | boolean (guideposts) |
| ele_m | int |
| location | point (lat, lon) |

### Transport
| Attribute | Type | CQ / persona |
|---|---|---|
| **id (id)** | string | – |
| name | string | – |
| category | string | #10 |
| mode | string (bus, train, funicular, aerialway) | #10, student persona |
| has_shelter | boolean (stops) | – |
| wheelchair | string (yes / limited / no) | elderly persona |
| duration_min | float (lift lines) | – |
| ele_m | int | – |
| location | point (lat, lon) | #10 |

### Trailhead
| Attribute | Type | CQ / persona |
|---|---|---|
| **id (id)** | string (`trailhead/{lat}_{lon}`) | – |
| name | string (from an OSM trailhead or the nearest named stop, hut or car park, else generated) | label |
| route_ids | string list (→ Route) | #10 |
| parking_ids, stop_ids, hut_ids | string lists (→ Facility, Transport, Hospitality; within 300 m) | #10, student and elderly personas |
| near_municipality_centre | boolean (within 500 m) | – |
| osm_trailhead_ids | string list (OSM `highway=trailhead` nodes merged) | – |
| ele_m | int (DEM) | – |
| location | point (lat, lon) | – |

### Municipality
| Attribute | Type |
|---|---|
| **id (id)** | string (ISTAT code, 6 digits) |
| name | string |
| osm_id | string (`relation/{id}`) |
| postal_code | string |
| location | point (lat, lon of the centre) |
| bounds | bounding box |

### Province
| Attribute | Type |
|---|---|
| **id (id)** | string (ISTAT code, "022") |
| name | string |
| osm_id | string (`relation/45756`) |
| iso3166_2 | string ("IT-TN") |
| location | point (lat, lon) |
| bounds | bounding box |

### WeatherPoint
| Attribute | Type |
|---|---|
| **id (id)** | string (`weather_point/{istat}`) |
| location | point (lat, lon of the centre of the municipality) |
| ele_m | int (median of the DEM inside the municipality: the elevation of the point) |

### WeatherObservation
| Attribute | Type | CQ / persona |
|---|---|---|
| **id (id)** | string (`weather_obs/{istat}_{date}`) | – |
| date | date | #17, #18, #19 |
| temp_max_c, temp_min_c | float | #19, "temperature in January 2026" persona |
| precipitation_mm, snowfall_cm | float | #17, #18 |
| sunshine_h, sunshine_ratio | float | – |
| snow_depth_max_m | float | #18 |
| weather_code | int (WMO) | – |
| precip_prev3_mm | float (precipitation of D-3..D-1) | #17 |
| dry *(derived)* | boolean | #17 |
| good_weather *(derived)* | boolean | – |
| snow *(derived)* | boolean | #18 |
| frost *(derived)* | boolean | – |

Rules and thresholds of the derived flags: `cleaning/weather_rules.py`, described in `data/entities/weather.md`. `null` = an input is missing.

## Relationships

| Relationship | From → To | Cardinality | Source | CQ / persona |
|---|---|---|---|---|
| hasSegment | Route → Segment | N : M (a segment can belong to several routes) | in the data (`routes.segment_ids`) | #3, #6, #9, #11 (via the segments) |
| passesBy | Route → Landmark | N : M | spatial join (to compute) | #8, #16, student persona (≥ 3 landmarks), couple persona |
| passesBy | Route → Facility | N : M | spatial join (to compute) | water points / rest areas along the way |
| nearTo | Route → Hospitality | N : M | spatial join (to compute) | #4, #5, alpinist persona (bivouacs) |
| startsAt | Route → Trailhead | N : M (a route has 0, 1 or 2 trailheads) | in the data (`trailheads.route_ids`, D13) | #10 |
| near | Trailhead → Facility (car park), Transport (stop), Hospitality (hut) | N : M | in the data (`parking_ids`, `stop_ids`, `hut_ids`, within 300 m, D13) | #10, student and elderly personas |
| locatedIn | Trailhead → Municipality | N : 1 | in the data (`municipality_istat`) | zone queries |
| crosses | Route → Municipality | N : M (≥ 1) | in the data (`routes.municipalities_istat`, D11) | #17, #18, zone queries |
| locatedIn | Landmark → Municipality | N : M (a lake can touch several municipalities) | in the data (`municipalities_istat`) | zone queries |
| locatedIn | Hospitality, Facility, Transport → Municipality | N : 1 | in the data (`municipality_istat`) | zone queries |
| partOf | Municipality → Province | N : 1 | in the data (`province_id`) | – |
| locatedIn | WeatherPoint → Municipality | 1 : 1 | in the data (`municipality_istat`) | #19 |
| observedAt | WeatherObservation → WeatherPoint | N : 1 | in the data (`weather_point_id`) | #17, #18, #19 |
| hasWeather | Route → WeatherObservation | N : M | via the municipalities the route crosses and the date; to build (Phase 4) | #17, #18 |

## CQ coverage
Numbering of the CQs of the project report (CQ12 was withdrawn in Phase 2, L4: 18 CQs, ids unchanged).

| # | CQ | Path in the model |
|---|---|---|
| 1 | elevation gain of a trail / of about X m | Route.ascent_m, descent_m (OSM tag, else DEM) |
| 2 | maximum slope X | Route.max_incline_pct *(from the DEM, `data/entities/dem.md`)* |
| 3 | stroller | Route.stroller_suitable *(derived, D8)* |
| 4 | food points | Route –nearTo→ Hospitality [food_service = true] |
| 5 | overnight stay | Route –nearTo→ Hospitality [overnight = true] |
| 6 | share of asphalt / no asphalt / mostly asphalted | Route.paved_pct *(derived, D7)*; Segment.surface |
| 7 | less than X hours | Route.duration_forward_min, duration_backward_min |
| 8 | reach X m a.s.l. | Route.ele_max_m (OSM tag, else DEM); Landmark.ele_m of the landmarks it passes by |
| 9 | by bike | Route.category ∈ {mtb, bicycle}; Segment.bicycle_allowed |
| 10 | reachable by public transport | Route –startsAt→ Trailhead –near→ Transport (in the data; `startsNear` was removed, D14) |
| 11 | wheelchair | Route.wheelchair_suitable *(derived, D9)* |
| 12 | *(withdrawn in Phase 2, L4)* | no relation of the vocabulary supports it; the distance from the position of the user is computed at query time |
| 13 | length X | Route.length_km (computed; the declared `distance_km` was removed in Phase 2, L3) |
| 14 | equipped | Route.category = via_ferrata, or via_ferrata_scale set, or cai_scale = EEA |
| 15 | loop | Route.roundtrip |
| 16 | passes by landmark X / number of landmarks | Route –passesBy→ Landmark |
| 17 | not wet | Route –hasWeather→ WeatherObservation: `dry` true in all the municipalities crossed |
| 18 | snow | Route –hasWeather→ WeatherObservation: `snow` true in at least one municipality crossed |
| 19 | temperature in area X in the past | Municipality ← WeatherPoint ← WeatherObservation (`temp_max_c`, `temp_min_c`, by `date`; the data start in 2024-11) |

The weather attributes `good_weather`, `sunshine_*` and `weather_code` no longer serve a CQ (the "good weather on a given day" question was removed: it needs a forecast).

## From the model to the data files
The data follows this model in `data/entities/`: **one file per EType** (`routes`, `segments`, `landmarks`, `hospitality`, `facilities`, `transport`, `trailheads`, `municipalities`, `province`, `weather_points`, `weather_observations`), with a uniform schema, built from the cleaned files in `data/clean/` by `cleaning/build_entities.py`; elevations, derived attributes and trailheads are added by `enrich_dem.py`, `derive_routes.py` and `build_trailheads.py`. Every field is described in `data/entities/SCHEMA.md` (generated from the data). The relationships marked "to compute" or "to build" will be produced in the later phases.
