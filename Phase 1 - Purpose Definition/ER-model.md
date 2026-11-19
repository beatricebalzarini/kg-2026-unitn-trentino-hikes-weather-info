# ER model — Trentino hikes KG (Phase 1, Purpose Definition)

First (graphical) version of the KG structure: entity types (ETypes), their attributes and the relationships between them, derived from the personas, scenarios and competency questions in `initial-proposals.md` and checked against the cleaned data in `data/clean/`.

Scope of this version:
- **weather** is in as two entity types, `WeatherPoint` and `WeatherObservation` (Open-Meteo, one point per municipality; see `data/entities/weather.md`);
- attributes that no competency question needs, or that are almost always empty, were removed in the field review (`Phase 2 - Language Definition/field-review.md`);
- the **focus** of each EType (Common / Core / Contextual) is not assigned yet (team decision).

## Entity types (10)

| EType | What it is | `category` values | Data (`data/clean/`) |
|---|---|---|---|
| **Route** | a path that can be followed from start to end | `trail`, `mtb`, `bicycle`, `foot`, `via_ferrata` | trails, mtb, foot_routes, via_ferrata |
| **Segment** | one stretch of a route (an OSM way); shared by several routes | – (`highway` is an attribute) | ways |
| **Landmark** | a natural or cultural point of interest that a route reaches or passes by | natural: `peak`, `saddle`, `viewpoint`, `waterfall`, `cave_entrance`, `cliff`, `lake`, `glacier`; cultural: `wayside_shrine`, `wayside_cross`, `ruins`, `memorial`, `military_remains`, `castle`, `fort`, `archaeological_site`, `mine`, `monument`, `place_of_worship`, `attraction`, ... | landmarks, cultural_landmarks, lakes, glaciers |
| **Hospitality** | a place where one can eat and/or sleep | `alpine_hut`, `wilderness_hut`, `hotel`, `apartment`, `motel`, `guest_house`, `bed_and_breakfast`, `agritourism`, `camp_site`, `chalet`, `hostel`, `restaurant`, `bar`, `cafe`, `fast_food`, `pub` | huts (alpine and wilderness huts), accommodations, food_drink |
| **Facility** | a service along the way | `water_point`, `rest_area`, `guidepost`, `tourist_info`, `emergency_shelter` | water_points, rest_areas, guideposts, tourist_info, huts (emergency shelters) |
| **Transport** | where one boards a means of transport, or a lift line | stops: `bus_stop`, `bus_station`, `train_station`, `funicular_station`, `lift_station`; lift lines: `chair_lift`, `gondola`, `cable_car` | transport_stops, aerialways |
| **Municipality** | a municipality (comune) of the province | – | municipalities |
| **Province** | the Autonomous Province of Trento | – | province |
| **WeatherPoint** | the point of a municipality for which the weather is downloaded (centre of the municipality, representative elevation) | `municipality_point` | – (`cleaning/fetch_weather.py`) |
| **WeatherObservation** | the weather of one municipality in one day (daily values + derived flags `dry`, `good_weather`, `snow`, `frost`) | `daily_observation` | – (Open-Meteo, `cleaning/build_weather.py`) |

Design choices:
- **Landmark** includes lakes and glaciers (they are reached or seen along a route, like a peak or a waterfall). Water points, rest areas, guideposts and tourist offices are **not** landmarks: they are services (**Facility**). Otherwise "passes by landmark X" (CQ #21) and "at least 3 landmarks" (student persona) would be flooded by ~4000 fountains.
- **Hospitality** merges huts, accommodations and food & drink places. CQ #4 (food) and CQ #5 (overnight stay) become two attributes of the same EType, `food_service` and `overnight`, and objects that are both (a hut with a kitchen, a hotel with a restaurant) are one entity.
- **Emergency shelters** (lean-to, basic huts, rock shelters) are not hospitality: they are a **Facility**.
- **Transport** merges stops/stations and lift lines. The line–station link is a relationship of Transport with itself (`hasStation`).
- **Municipality** and **Province** are separate ETypes, so that the `partOf` relationship between them is explicit.
- **Weather** has no coordinates of its own for a route: a route is linked to the weather of its municipality (see Relationships). `WeatherPoint` is separate from `WeatherObservation` so that the point (and its elevation) is stored once and the ~125,000 daily rows only refer to it.

## Attributes
Identifying attributes (they uniquely identify an instance) are marked **(id)**. Derived attributes (computed from other data in the integration step, not read from a tag) are marked *(derived)*. Every EType also has the common attributes `name: string`, `name_source: string`, `wikidata: string` (where present).

### Route
| Attribute | Type | CQ / persona |
|---|---|---|
| **osm_id (id)** | string (`relation/{id}`, `via_ferrata/{slug}`) | – |
| ref | string (trail number) | label |
| category | string | #10 (bike), #19 (equipped) |
| from, to | string | label |
| cai_scale | string (T, E, EE, EEA) | difficulty, #19 |
| via_ferrata_scale | string (1 … 6, with +/-) | #19 |
| mtb_scale | int (0–6) | #10, MTB persona |
| distance_km | float (declared) | #18 |
| length_km | float (computed from geometry) | #18 |
| duration_min | int | #8, student persona |
| ascent_m, descent_m | int | #1, #6 |
| ele_max_m, ele_min_m | int | #9, alpinist persona |
| roundtrip | boolean | #20, alpinist persona |
| start, end | point (lat, lon) | #11, #17, elderly persona |
| operator | string list | – |
| paved_pct *(derived)* | float | #7, #16, couple persona |
| max_incline_pct *(derived)* | float | #2, MTB persona |
| stroller_suitable *(derived)* | boolean | #3, family persona |
| wheelchair_suitable *(derived)* | boolean | #15, elderly persona |

### Segment
| Attribute | Type |
|---|---|
| **osm_id (id)** | string (`way/{id}`) |
| highway | string (path, track, residential, steps, via_ferrata, ...) |
| length_m | float |
| surface | string |
| surface_class | string (paved / unpaved) |
| smoothness | int (1–8) |
| width_m | float |
| sac_scale | int (0–6) |
| mtb_scale | int (0–6) |
| bicycle_allowed | boolean |
| wheelchair | string (yes / limited / no) |

Segments are the input of the derived Route attributes (`paved_pct`, `stroller_suitable`, `wheelchair_suitable`); `max_incline_pct` comes from the DEM, so there is no per-segment slope.

### Landmark
| Attribute | Type | CQ / persona |
|---|---|---|
| **osm_id (id)** | string | – |
| category | string | #21 |
| landmark_type | string (natural / cultural) | #21 |
| ele_m | int | #9 |
| location | point (lat, lon) | spatial joins |
| area_km2 | float (lakes and glaciers only) | – |
| mountain_pass | boolean (saddles) | – |

### Hospitality
| Attribute | Type | CQ / persona |
|---|---|---|
| **osm_id (id)** | string | – |
| category | string | – |
| food_service | boolean (true only if stated by a tag) | #4, family persona |
| overnight | boolean | #5, alpinist persona |
| cuisine | string list | #4 |
| ele_m | int | – |
| location | point (lat, lon) | spatial joins |
| phone, email, website | string list / string / string | – |

`overnight` = true for huts, bivouacs and accommodations; false for restaurants, bars, cafes, fast food and pubs.

### Facility
| Attribute | Type |
|---|---|
| **osm_id (id)** | string |
| category | string (water_point, rest_area, guidepost, tourist_info, emergency_shelter) |
| drinking | boolean (water points) |
| ele_m | int |
| location | point (lat, lon) |

### Transport
| Attribute | Type | CQ / persona |
|---|---|---|
| **osm_id (id)** | string | – |
| category | string | #11 |
| mode | string (bus, train, funicular, aerialway) | #11, student persona |
| has_shelter | boolean (stops) | – |
| wheelchair | string (yes / limited / no) | elderly persona |
| duration_min | float (lift lines) | – |
| location | point (lat, lon) | #11 |

### Municipality
| Attribute | Type |
|---|---|
| **istat (id)** | string (6 digits) |
| osm_id | string (`relation/{id}`) |
| postal_code | string |
| location | point (lat, lon of the administrative centre) |

### WeatherPoint
| Attribute | Type |
|---|---|
| **id (id)** | string (`weather_point/{istat}`) |
| municipality_istat | string (→ Municipality) |
| location | point (lat, lon of the centre of the municipality) |
| ele_m | int (median of the DEM inside the municipality: the elevation of the point) |

### WeatherObservation
| Attribute | Type | CQ / persona |
|---|---|---|
| **id (id)** | string (`weather_obs/{istat}_{date}`) | – |
| date | date | #12–14, #22 |
| temp_max_c, temp_min_c | float | #22, "temperature in January 2026" persona |
| precipitation_mm, snowfall_cm | float | #13, #14, #22 |
| sunshine_h, sunshine_ratio | float | #12 |
| snow_depth_max_m | float | #14 |
| weather_code | int (WMO) | #12 |
| precip_prev3_mm | float (precipitation of D-3..D-1) | #13 |
| dry *(derived)* | boolean | #13 |
| good_weather *(derived)* | boolean | #12 |
| snow *(derived)* | boolean | #14 |
| frost *(derived)* | boolean | – |

Rules and thresholds of the derived flags: `cleaning/weather_rules.py`, described in `data/entities/weather.md`. `null` = an input is missing.

### Province
| Attribute | Type |
|---|---|
| **istat (id)** | string ("022") |
| osm_id | string (`relation/45756`) |
| iso3166_2 | string ("IT-TN") |

## Relationships

| Relationship | From → To | Cardinality | Source | CQ / persona |
|---|---|---|---|---|
| hasSegment | Route → Segment | N : M (a segment can belong to several routes) | in the data (`main_way_ids`) | #2, #3, #7, #15, #16 (via derived attributes) |
| passesBy | Route → Landmark | N : M | spatial join (to compute) | #21, student persona (≥ 3 landmarks), couple persona |
| passesBy | Route → Facility | N : M | spatial join (to compute) | water points / rest areas along the way |
| nearTo | Route → Hospitality | N : M | spatial join (to compute) | #4, #5, alpinist persona (bivouacs) |
| startsNear | Route → Transport | N : M | spatial join on `start`/`end` (to compute) | #11, student persona |
| crosses | Route → Municipality | N : M (≥ 1) | spatial join (to compute) | zone queries |
| hasStation | Transport (lift line) → Transport (station) | N : M | spatial join (to compute) | #11 |
| locatedIn | Landmark → Municipality | N : M (a lake can touch several municipalities) | in the data (`municipality_istat`, `municipalities_istat`) | zone queries |
| locatedIn | Hospitality, Facility, Transport → Municipality | N : 1 | in the data (`municipality_istat`) | zone queries |
| partOf | Municipality → Province | N : 1 | in the data (`province_istat`) | – |
| locatedIn | WeatherPoint → Municipality | 1 : 1 | in the data (`municipality_istat`) | #22 |
| observedAt | WeatherObservation → WeatherPoint | N : 1 | in the data (`weather_point_id`) | #12, #13, #14, #22 |
| hasWeather | Route → WeatherObservation | N : M | via the municipality of the route (`start`/`end` or the municipalities it crosses) and the date; to compute (Phase 4) | #12, #13, #14, persona "January 2026" |

```mermaid
erDiagram
    ROUTE }o--o{ SEGMENT : hasSegment
    ROUTE }o--o{ LANDMARK : passesBy
    ROUTE }o--o{ FACILITY : passesBy
    ROUTE }o--o{ HOSPITALITY : nearTo
    ROUTE }o--o{ TRANSPORT : startsNear
    ROUTE }o--o{ MUNICIPALITY : crosses
    TRANSPORT }o--o{ TRANSPORT : hasStation
    LANDMARK }o--o{ MUNICIPALITY : locatedIn
    HOSPITALITY }o--|| MUNICIPALITY : locatedIn
    FACILITY }o--|| MUNICIPALITY : locatedIn
    TRANSPORT }o--|| MUNICIPALITY : locatedIn
    MUNICIPALITY }o--|| PROVINCE : partOf
    WEATHERPOINT ||--|| MUNICIPALITY : locatedIn
    WEATHEROBSERVATION }o--|| WEATHERPOINT : observedAt
    ROUTE }o--o{ WEATHEROBSERVATION : hasWeather

    ROUTE {
        string osm_id
        string name
        string category
        string cai_scale
        string via_ferrata_scale
        int mtb_scale
        float length_km
        int duration_min
        int ascent_m
        int descent_m
        int ele_max_m
        boolean roundtrip
        float paved_pct
        float max_incline_pct
        boolean stroller_suitable
        boolean wheelchair_suitable
    }
    SEGMENT {
        string osm_id
        string highway
        float length_m
        string surface_class
        int smoothness
        float width_m
        int sac_scale
        string wheelchair
    }
    LANDMARK {
        string osm_id
        string name
        string category
        string landmark_type
        int ele_m
        float area_km2
    }
    HOSPITALITY {
        string osm_id
        string name
        string category
        boolean food_service
        boolean overnight
    }
    FACILITY {
        string osm_id
        string name
        string category
        boolean drinking
    }
    TRANSPORT {
        string osm_id
        string name
        string category
        string mode
        boolean has_shelter
        string wheelchair
    }
    MUNICIPALITY {
        string istat
        string name
        string postal_code
    }
    PROVINCE {
        string istat
        string name
    }
    WEATHERPOINT {
        string id
        float lat
        float lon
        int ele_m
    }
    WEATHEROBSERVATION {
        string id
        date date
        float temp_max_c
        float temp_min_c
        float precipitation_mm
        float snowfall_cm
        float snow_depth_max_m
        boolean dry
        boolean good_weather
        boolean snow
        boolean frost
    }
```

## CQ coverage
| # | CQ | Path in the model |
|---|---|---|
| 1, 6 | height difference less than / equal to X | Route.ascent_m, descent_m (OSM tag, else DEM) |
| 2 | maximum slope X | Route.max_incline_pct *(from the DEM, `data/entities/dem.md`)* |
| 3 | stroller | Route.stroller_suitable *(derived from Segments)* |
| 4 | food points | Route –nearTo→ Hospitality [food_service = true] |
| 5 | overnight stay | Route –nearTo→ Hospitality [overnight = true] |
| 7, 16 | no asphalt / totally asphalted | Route.paved_pct *(derived)*; Segment.surface |
| 8 | less than X hours | Route.duration_min |
| 9 | reach X m a.s.l. | Route.ele_max_m (OSM tag, else DEM); Landmark.ele_m of the landmarks it passes by |
| 10 | by bike | Route.category ∈ {mtb, bicycle}; Segment.bicycle_allowed |
| 11 | reachable by public transport | Route –startsNear→ Transport |
| 15 | wheelchair | Route.wheelchair_suitable *(derived)* |
| 17 | near me | Route.start / end (distance at query time) |
| 18 | length X | Route.length_km / distance_km |
| 19 | equipped | Route.category = via_ferrata, or via_ferrata_scale set, or cai_scale = EEA |
| 20 | loop | Route.roundtrip |
| 21 | passes by landmark X | Route –passesBy→ Landmark |
| 12 | good weather in a day | Route –hasWeather→ WeatherObservation [`good_weather` = true, `date`] |
| 13 | not wet | Route –hasWeather→ WeatherObservation [`dry` = true] |
| 14 | not snowy | Route –hasWeather→ WeatherObservation [`snow` = false] |
| 22 | weather for zone X | Municipality ← WeatherPoint ← WeatherObservation (temperature, precipitation) |
| persona "January 2026" | temperature in January 2026 | WeatherObservation.`temp_max_c`, `temp_min_c` by `date` (the data start in 2024-11) |

## From the model to the data files
The data follows this model in `data/entities/`: **one file per EType** (`routes`, `segments`, `landmarks`, `hospitality`, `facilities`, `transport`, `municipalities`, `province`, `weather_points`, `weather_observations`), with a uniform schema, built from the cleaned files in `data/clean/` by `cleaning/build_entities.py`. Every field is described in `data/entities/SCHEMA.md` (generated from the data). The derived Route attributes and the relationships marked "to compute" will be produced in the integration step (spatial joins).
