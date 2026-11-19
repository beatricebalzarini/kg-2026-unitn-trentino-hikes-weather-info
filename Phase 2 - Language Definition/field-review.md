# Field review: which attributes the entity files keep (issue #10, "too many `null` values")

Phase 2 (Language Definition) decision record. It decides **which attributes of the entity files are part of the language of the KG**, using the competency questions (CQs) of `Phase 1 - Purpose Definition/initial-proposals.md` and the ER model (`Phase 1 - Purpose Definition/ER-model.md`) as the criterion. Date: 2026-11-19. Open issue #10 of `Phase 1 - Purpose Definition/data/clean/OPEN_ISSUES.md`.

## Why
After the integration, many fields of `data/entities/` were mostly `null` (see the *Filled* column of `data/entities/SCHEMA.md`). A field that is empty and that no CQ asks for does not produce answers: it only makes the files and, later, the graph heavier. The review decides, field by field, whether to drop it, keep it, or keep it and document its limit.

## Method
1. For every field, the share of non-null values was computed **overall** and **inside each category** of the entity. This separates two kinds of sparse fields:
   - **structural**: empty only because the field exists for one category (e.g. `area_km2` is 2% of `landmarks`, but 100% of the lakes; `tents` is 1% of `hospitality`, 85% of the camp sites). These are **not** a problem: they stay, and `SCHEMA.md` says to which category they apply;
   - **truly sparse**: low in every category (e.g. `segments.incline_pct`, `hospitality.rooms`). These are the object of the decisions.
2. Each truly sparse field was matched against the CQ table of `initial-proposals.md`: needed by a CQ, or not.

## Decisions
Taken by the team (user decisions), with the reason.

### Fields removed from the entity files
| Entity | Removed fields | Reason |
|---|---|---|
| Route | `merged_osm_ids`, `name_variants`, `osm_relation_id`, `description` | traceability or label details; no CQ; `description` 5% |
| Route | **`guidepost_ids`** (decision D1) | the links route → guidepost were present on 12% of the routes only; guideposts are Facilities, not landmarks, so they are not needed for CQ #21. The relation `passesBy` Route → Facility will be a spatial join |
| Segment | `aerialway`, `stroller` | 0% and 0.2% |
| Segment | **`incline_pct`** (D2) | 1.6% filled; every route has `max_incline_pct` from the DEM (`data/entities/dem.md`), which answers CQ #2 and #3 |
| Landmark | `swimming`, `fishing`, `boat`, `subtype`, `merged_osm_ids` | ≤ 0.5%; no CQ |
| Hospitality | `diet_vegetarian`, `diet_vegan`, `diet_gluten_free`, `takeaway`, `outdoor_seating`, `internet_access`, `dog`, `fee`, `operator`, `merged_osm_ids` | 0.5–6% (`operator` 4%); no CQ |
| Hospitality | `capacity`, `capacity_source`, `winter_room`, `rooms` | CQ #5 asks *whether* one can sleep there, not how many places: `overnight` is enough |
| Hospitality | `opening_hours`, `wheelchair`, `stars` | no CQ (`wheelchair` of the CQ #15 refers to routes) |
| Hospitality | **`capacity_pitches`, `tents`, `caravans`, `motorhome`** (D3) | details of the camp sites; no CQ |
| Facility | `capacity`, `operator`, `merged_osm_ids` | 0–0.2% |
| Transport | `summer_access`, `operator`, `merged_osm_ids` | 3%, 13%; see "Consequences" for `summer_access` |

### Fields kept
| Fields | Why they stay | Limit to document |
|---|---|---|
| `segments.surface`, `smoothness`, `width_m`, `wheelchair` | input of the derived Route attributes `paved_pct`, `stroller_suitable`, `wheelchair_suitable` (CQ #3, #7, #15, #16) | `smoothness` 9%, `width_m` 8%, `wheelchair` 1%: the derived attributes use a **three-valued logic**: `true` only if every segment is known and suitable; `false` if at least one is known to be unsuitable; `null` (= not verified) otherwise. No value is guessed. The rules and thresholds are still to be agreed |
| `wikidata` on every entity | external linking | sparse by nature |
| the structural fields (`area_km2`, `area_inside_pct`, `cuisine`, `duration_min`, `via_ferrata_scale`, ...) | empty only outside their category | the category is written in `SCHEMA.md` |
| `facilities.on_kept_route` | the guideposts on a kept route | see "Open"; it no longer has the link to the route |

### Where the change is made (decision D6)
The fields are removed **only in `Phase 1 - Purpose Definition/cleaning/build_entities.py`**, the script that builds `data/entities/` (the `*_ORDER` lists). The cleaned files in `data/clean/` and their `.md` documents are **not modified**: they keep every field extracted from OSM, including the trace of the OSM objects merged into one entity (`merged_osm_ids`, `duplicates`; described in `data/clean/cross_file_duplicates.md`, decision D5). Reason: the cleaning is the record of what the source contains; deciding which attributes belong to the language of the KG is a Phase 2 choice, and it is made in a single place and can be changed without redoing the cleaning. The raw exports in `data/` are never modified.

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
- **CQ #11 and lifts**: `transport.summer_access` ("lift usable in summer") was the only field that supported the sub-question "reachable by a lift that works in summer". Without it, lifts are in the graph but their summer use is not.
- **Hospitality**: only `overnight` and `food_service` answer CQ #4 and #5; there is no capacity, opening hours, stars or wheelchair information any more.
- **Guideposts**: the route → guidepost link is gone from the routes; guideposts remain Facilities.

## Open
- **D4, `routes.mtb_scale`** (8 of 85 MTB routes, from the OSM tag): derive it from the segments (decided in principle; the rule is still to be chosen). On the 85 MTB routes the maximum of the segment values gives a value for 67 routes, but where the route has its own tag the two agree in only 2 of 8 cases, and only 19 routes have the tagged segments on ≥ 50% of the length. Options: A (maximum, any coverage), B (maximum only if ≥ 50% of the length is tagged; 19 routes + the 8 with the tag), C (do not derive). The OSM tag always wins and a `mtb_scale_source` field (`tag` / `segments_max`) says where the value comes from.
- **`facilities.on_kept_route`** is kept for now; to be confirmed.
- **Derived Route attributes** (`paved_pct`, `stroller_suitable`, `wheelchair_suitable`): rules and thresholds still to be agreed.
