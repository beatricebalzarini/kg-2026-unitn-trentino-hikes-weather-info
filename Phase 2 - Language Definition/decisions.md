# Decision log (Phase 2, Language Definition)

Record of the decisions taken in Phase 2: open points, the options considered and the reason of each choice. Phase 1 decisions (D1-D14) are in `../Phase 1 - Purpose Definition/decisions.md`.

## Decided

### L3. `distance_km` and `distance_source` removed from Route (2026-12-10)
User decision. Route keeps only `length_km`.

**What they were.** `distance_km` = length declared by the OSM mapper (tag `distance`, in 2 cases `length`); `distance_source` = which of the two tags. `length_km` = length computed by us on the geometry (the ways of the route, `cleaning/route_common.py`).

| | `distance_km` | `length_km` |
|---|---|---|
| Source | tag written by hand | computed on the segments and points of the route |
| Routes with a value | 1184 of 1757 (67%): 1159 trails, 15 bicycle, 10 mtb, none for via ferrata and foot routes | 1757 (100%) |
| Range | 0.14 - 1850 km (the maximum is not plausible for a trail) | – |

Where both exist they agree: median relative difference 3.7%, 86% of the routes within 10%.

**Why remove it.**
- `length_km` exists for **every** route, `distance_km` only for two thirds: CQ13 (length X) can be asked on the whole set only with `length_km`;
- `length_km` is **more reliable**: it is computed on the segments and points of the route with one rule, while the tag is a free value written by hand, with no check (see the 1850 km);
- the two terms said the same thing: keeping both would put two near-synonyms in the vocabulary ("length" and "distance") and a rule would be needed to say which one answers CQ13;
- the comparison declared / computed was already made in Phase 1 (`clean_trails.py`, `clean_mtb.py` print the ratio), so keeping the field only for that check adds little.

**What is lost.** The declared value of the mapper, and the possibility to compare it with the computed one inside the entity files. It stays available in `data/clean/` (`trails.json`, `mtb.json`), which are not modified (D6 of Phase 1: the fields are dropped only in `build_entities.py`).

**Changes made.**
- `cleaning/build_entities.py`: `distance_km` and `distance_source` removed from `ROUTE_ORDER`, and the line that built `distance_source`;
- `data/entities/routes.json`: the two fields removed from the 1757 routes (48 -> 46 fields); no other value changed (checked: the file read and written back before the removal was byte-identical). The pipeline was not rerun from `build_entities.py`, to avoid downloading again new days of weather;
- `cleaning/schema_report.py` and `data/entities/SCHEMA.md` (regenerated; only the two rows and the field count changed);
- `ER-model.md` (Route attributes, CQ13 row) and `ER-diagram.mmd`.

**Report** (`PHASE2DOCS.tex`, done 2026-12-10): data properties 77 -> 76, provenance fields 17 -> 16, distinct fields 109 -> 107; the row `distance_km` / `length_km` was deleted from the table of conflicts resolved in Purpose Definition (this decision belongs to Phase 2). It must be reported in the Qualitative Evaluation, in "did you have to change something in the Purpose Definition phase". The Phase 1 report (`PDEF.tex`) does not mention `distance_km`.

## Decided (2026-12-15): consequences of the new vocabulary

Decisions taken by the team (user decisions) after the vocabulary of the new Phase 2 chapter was written. Status "to apply" = decided, the change is still to be made.

### L4. CQ12 withdrawn also from Purpose Definition (D1, option A)
CQ12 ("Which trails start near my location (within X km)?") is withdrawn. **The CQ ids stay stable**: the list goes from CQ1 to CQ19 without CQ12, with a note "withdrawn in Language Definition". Option B (renumber CQ13-CQ19 as CQ12-CQ18) was rejected: about 25 changes in two chapters and several `.md`, and the "CQ12" cited in the Phase 2 chapter would no longer be recognisable.

**Why withdrawn.** The vocabulary has no relation that supports it: `near` was removed, and a distance to the user's position is computed at query time, not stored (ER-model, CQ coverage row 12).

**Applied 2026-12-15** (status: done):
- `PHASE1DOCS.tex`: remove the row of CQ12 in the table of the CQs (final list: 18 CQs); text "19 competency questions" -> 18 and "23 at the beginning and 19 at the end: 3 merged pairs and 1 removed" -> 2 removed; the scenario of persona 5 ("start within 2 km of his position"); the etypes table (Trailhead: CQ10, CQ12 -> CQ10; Route: CQ1-CQ11, CQ13-CQ18); the property tables (CQ12 removed from location, start/end and `startsAt`); the coverage table (row CQ12); the evolution table (CQ12: "kept" -> "removed", with the reason); also a bullet in "How the CQ list evolved", the scenario and persona evolution tables (5: "kept, modified") and the persona 5 differentiator ("starting close to where he is" removed).
- `ER-model.md` (rows `start, end`, `route_ids`, `location`, `startsAt`, CQ coverage 12), `data/clean/trails.md`, `mtb.md`, `via_ferrata.md`, `foot_routes.md` ("CQ10, CQ12" -> "CQ10"), `decisions.md` of Phase 1 (D13: note that CQ12 was withdrawn later, the history is not rewritten), `unused_sources.md` (same note), `parking.md`, `municipalities.md` and the "19 CQs" of `README.md`, `ER-model.md` and `decisions.md` of Phase 1.

### L5. Baseline of the term counts (D2, option A)
"Initial" terms are those of the **ER diagram**: 11 etypes, 10 object properties, **54 data properties** (distinct attribute names, shared ones counted once; 53 after the removal of `distance_km`, L3). The recap subsection of the Phase 2 chapter had 76 (fields of the datasets): it is changed to 54, and keeps the sentence on the 79 descriptive fields of the datasets (3 identifiers included) so that the two numbers are not confused. The 26 fields of the datasets that are not in the ER diagram are in L6.

**Applied 2026-12-15:** `PHASE2DOCS.tex`, table `tab:terms-recap` (54) and the paragraph below it (79 describing fields = the 53 attributes of the diagram, after L3, + 26 fields that the diagram does not show).

### L6. Filtering of the 26 fields outside the vocabulary (D3, option A)
The descriptive fields of the datasets that are not terms of the vocabulary are **removed from `data/entities/`** (they stay in `data/clean/`, D6 of Phase 1), except the ones marked "kept".

| Group | Fields (fill rate) | Decision | Reason |
|---|---|---|---|
| Route labels | `ref` 87%, `reg_ref` 62%, `from` 74%, `to` 74%, `operator` 78% | removed | no CQ |
| Route difficulty, almost empty | `ferrata_grade` 4%, `cai_scale_mtb` 1%, `sac_scale_max` 1% | removed | no CQ; CQ14 uses `cai_scale` and `via_ferrata_scale` |
| Route elevations | `ele_from_m`, `ele_to_m` 100% | removed | CQ8 uses the maximum (`ele_max_m`) |
| Extras of landmark, facility, transport | `mountain_pass` 4%, `area_inside_pct` 2%, `subtype` 71%, `on_kept_route` 12%, `duration_min` 2% | removed | no CQ |
| Hospitality contacts | `cuisine` 19%, `phone` 34%, `email` 18%, `website` 29% | **kept** (new terms) | useful to a hiker (call the hut); alignable to Schema.org |
| Identifiers | `wikidata`, `osm_id` | **kept** (new terms) | Common property and secondary identifier in the Concept Identification of Phase 1 (Municipality, Province) |
| Bounding boxes | `bounds` (municipality, province) 100% | removed | the geometry is in the GeoJSON files |
| Weather | `weather_code`, `sunshine_h`, `sunshine_ratio`, **and** the flags `good_weather`, `frost` | removed (D3b, option A) | no CQ (the CQ on good weather was removed in Phase 1); same rule as D1-D6 of Phase 1. The two flags were already in the vocabulary: `hasGoodWeather` and `hasFrost` come out |

**Applied 2026-12-15** (status: done). The vocabulary of the chapter has **57 data properties**: 53 of the diagram, minus `hasGoodWeather` and `hasFrost`, plus 6 new terms (`cuisine`, `phone`, `email`, `website`, `wikidataId`, `osmId`). The datasets go from 107 to **83 distinct fields**: 24 removed, the others renamed or kept (details in `field_mapping.csv`). `paved_tagged_pct` and the provenance fields are not touched until D4. The Schema.org alignment of the 6 new terms (`schema:servesCuisine`, `schema:telephone`, `schema:email`, `schema:url`) is not verified yet: it belongs to the alignment, nothing is claimed in the chapter.

### L7. Where the camelCase rename is applied (D6, option A)
The rename is made **in the files of `data/entities/`**, by the script `cleaning/rename_fields.py`, the **last step of `run_all.py` that changes the data** (before `schema_report.py`). The earlier steps (cleaning, `build_entities.py`, DEM, derived attributes, trailheads, weather) keep the snake_case names, so nothing else had to change. Reason: the Data Layer of this phase asks for field labels that match the vocabulary, and the mapping to RDF in Entity Definition then reads the final names.

**Applied 2026-12-15** (status: done):
- `Phase 2 - Language Definition/field_mapping.csv`: the **only source of truth**, one row per file and field (195 rows): `keep` (35), `rename` (92), `drop` (25), `pending-D4` (43: provenance fields and `paved_tagged_pct`, same name until D4). Every field of the files is in it (checked).
- `rename_fields.py` can be run again (a field already renamed or dropped is skipped); it also renames `lat`/`lon` inside `start` / `end` of the routes (`latitude`, `longitude`).
- **Check:** values compared field by field with a copy made before the change: 0 differences; entities per file unchanged (186,128 in total); no field with an old name left; every term of the table of the chapter is in the data, and every field of the data is a term, a reference field or a pending provenance field.
- Reference fields renamed in camelCase without claiming a direction (`segmentIds`, `municipalitiesIstat`, `municipalityIstat`, `routeIds`, `parkingIds`, `stopIds`, `hutIds`, `weatherPointId`, `provinceId`): `routeIds` is the inverse of `startsAt`.
- `schema_report.py` translates its descriptions with the mapping (`SCHEMA.md` regenerated: all the fields have a description); `data/entities/README.md` and `ER-model.md` say that the Phase 1 documents use the old names.
- `run_all.py`: new step `rename_fields.py` before `schema_report.py`. **The full pipeline was not rerun** (it would download again the weather of the days after 2026-11-30): the script was run on the existing files.

### L8. Reference fields and the relations `nearTo` / `passesBy` (D5 closed, 2026-12-15)
User decision. The reference fields map to the relations as in the table of D5; `parking_ids` and `hut_ids` are **kept** and become `nearTo`; `municipality_ids`, `admin_centre_osm_id` and `osm_trailhead_ids` are removed.

**Rule for the relations (by the kind of subject).**
- `passesBy`: the subject is a **route** (a line): Route -> Landmark, Facility, Hospitality, when a point of the route goes by the POI. In Phase 1 CQ4 and CQ5 used `nearTo` Route -> Hospitality: now they use `passesBy`.
- `nearTo`: the subject is a **point** (a trailhead): Trailhead -> Transport, Facility (car park), Hospitality (hut). `near` is merged into it (L2 closed: no more two near-synonym names).
- The domain of `nearTo` stays Trailhead: nothing in the data links two other POIs and no CQ needs it.
- The distances (what "passes by" and "close" mean for each target type) are to be defined in Entity Definition.

**Why.** It is the rule the chapter already used for `passesBy`; only the range of `nearTo` grows, and the links trailhead -> car park (1918 of the 5556 car parks, 729 trailheads) and trailhead -> hut (193 huts, 227 trailheads) were already in the data. Limit: 3638 car parks have no trailhead near them, so they have no link (a trailhead exists only where a route starts).

**Applied** in `PHASE2DOCS.tex` (bullet on `near`, row of `nearTo`, evaluation table) and in `field_mapping.csv`.

## Open decisions (2026-12-15)

### D4. The 16 provenance fields (on hold, 2026-12-15)
These fields do not describe the hike: they say **where a value comes from**. Example (route *Mesotrekking*, `relation/144769`): `duration_forward_min` = 1174 with `duration_forward_source` = `estimated` (computed by our formula, not written in OSM); `ele_max_m` = 2072 with `ele_source` = `dem` (from the elevation model); a name not in OSM has `name_source` = `generated`. The 16: `name_source`, `name_osm`, `source_dataset`, `province_rule`, `centre_source`, `ele_source`, `ascent_source`, `descent_source`, `max_incline_source`, `duration_forward_source`, `duration_backward_source`, `surface_source`, `roundtrip_source`, `has_shelter_source`, `food_service_source`, `via_ferrata_scale_source`.

| Option | What happens | For | Against |
|---|---|---|---|
| **A (proposed)** | the 12 that qualify a value become terms of the vocabulary (e.g. `elevationSource`), together with `paved_tagged_pct`; the 4 that only trace the OSM object (`name_osm`, `source_dataset`, `province_rule`, `centre_source`) are removed | in the graph one can tell an estimated duration (462 routes) from a declared one (1135); consistent with the missing values table ("value and its source") | +13 terms to define and gloss |
| B | all removed from `data/entities/` | simpler vocabulary | the graph no longer says what is estimated or inferred; the missing values table of the recap must be rewritten |
| C | kept in the data, not terms of the vocabulary | no new terms | data that the vocabulary does not define, against the filtering rule of the phase |

### D5. The 12 reference fields (closed: see L8)
These fields are the lists of ids that link one entity to another; in the graph they become **relations** (object properties). Example: a route has `segment_ids` = `["way/1095387671", "way/40484478", ...]`, which becomes the relation `hasSegment` (Route -> Segment). Proposed mapping:

| Field | Becomes |
|---|---|
| `segment_ids` | `hasSegment` |
| `municipalities_istat` (Route) | `crosses` |
| `municipality_istat`, `municipalities_istat` (other entities) | `locatedIn` |
| `route_ids` (Trailhead) | `startsAt` (inverse) |
| `stop_ids` | `nearTo` |
| `weather_point_id` | `observedAt` |
| `province_id` | `partOf` |
| `municipality_ids` (Province), `admin_centre_osm_id`, `osm_trailhead_ids` | removed: nothing in the vocabulary needs them (`municipality_ids` is the inverse of `partOf`) |
| **`parking_ids`, `hut_ids`** (Trailhead) | **the real choice, below** |

The real choice: the trailheads have links to car parks (729 of 1043 trailheads) and to huts (227): e.g. *Partenza - Pian di Fedaia Rifugio Marmolada* is near the car park `way/231083096` and the hut `way/107176085`. After the removal of `near`, **the vocabulary has no relation for them**.
- **A:** remove `parking_ids` and `hut_ids`. Consistent with the vocabulary; the graph no longer says that a trailhead has a car park or a hut near it (CQ10 only needs the stops).
- **B:** keep them, and add a relation (e.g. `nearTo` Trailhead -> Facility, Hospitality). Keeps the information built in Phase 1 (D13) and brings back a use of the removed `near`.

**Proposal of the team on `nearTo` and `passesBy` (2026-12-15), to be confirmed.** The rule is by the **subject** of the relation: when the subject is a **route** (a line), `passesBy`: Route -> Landmark, Facility, Hospitality (any point of the route goes by a POI); when the subject is a **point** (a trailhead), `nearTo`: Trailhead -> Transport, Facility (car park), Hospitality (hut). This is what the chapter already says for `passesBy`; the only change is the range of `nearTo`, which grows from Transport to Transport, Facility and Hospitality. In Phase 1 the CQ4 and CQ5 used `nearTo` Route -> Hospitality: with this rule they use `passesBy` (the evaluation table of the chapter records it). The domain of `nearTo` stays Trailhead: nothing in the data links two other POIs, and no CQ needs it. The proximity distances (what "passes by" means for a landmark, a facility, a hospitality place) are to be defined in Entity Definition. Not applied yet to `PHASE2DOCS.tex` (the bullet on `near`, the row of `nearTo` in the object property table, the row of the evaluation table). Data today: 1918 of the 5556 car parks and 193 huts are linked to at least one trailhead (`parking_ids`, `hut_ids`); without a relation the 5556 car parks would have only `locatedIn`.

### D7. Project identifiers (open, put on hold by the team)
Format of the project ids: `THW-ET-01` (example in the text) vs `THW-01` (table of the etypes), and whether the properties get a numeric id or the IRI of the namespace is enough (e.g. `thw:caiScale`). Options: A `THW-ET-xx` for the etypes and the IRI for the properties; B `THW-xx` for everything (about 62 ids); C `THW-ET/OP/DP-xx`. To be decided with the alignment.

## Report (`PHASE2DOCS.tex`)

### 2026-12-02. Labels added to `PDEF.tex`
User decision. Three labels added so that the Phase 2 section can refer back to Phase 1 instead of repeating it:
- `\label{sec:concept-id}` on the Concept Identification subsection;
- `\label{sec:cleaning}` on the Dataset cleaning subsubsection;
- `\label{sec:standardisation}` on the Dataset standardisation subsubsection.

No other change to `PDEF.tex`.

### 2026-12-02. Recap subsection written
"Starting point: what comes from Purpose Definition", inserted before the "Qualitative Evaluation" block of the template. Tables: `tab:terms-recap`, `tab:term-conflicts`, `tab:formats`, `tab:scales`, `tab:missing`; paragraph on the language of the sources.

User decisions on the content:
- terms: one compact table with counts (11 etypes, 10 object properties, 77 data properties), not the full Phase 1 lists. The 109 distinct fields of `data/entities/` = 77 descriptive + 3 identifiers (`id`, `osm_id`, `wikidata`) + 12 reference fields + 17 provenance fields (counted from the files on 2026-12-02);
- the `near` / `nearTo` conflict is not in the conflict table (open, L2);
- **codes of the scales are not translated** in the data (they are the OSM / CAI standard values); their meaning is given in English in `tab:scales`, and later as label and gloss in the ontology;
- meanings of the scales: `sac_scale`, `smoothness`, `mtb_scale`, `via_ferrata_scale`, `cai_scale` (English names) and `weather_code` from the OSM wiki (Key:sac_scale, Key:smoothness, Key:mtb:scale, Key:via_ferrata_scale, Key:cai_scale) and the Open-Meteo docs (WMO codes), read on 2026-12-02. `ferrata_grade` (F Facile, PD Poco Difficile, D Difficile, MD Molto Difficile) and `cai_scale_mtb` (MC media, OC ottima capacità tecnica) were confirmed by the team (no web source found), and translated into English;
- two facts found while checking, written in the table: `medium` (read as smoothness 3) is not a documented OSM value; the `+`/`-` modifiers of `mtb:scale` are documented by OSM but dropped by the cleaning;
- booleans and lists were already converted in Phase 1 (`poi_common.py`, `clean_ways.py`, `clean_public_transport.py`, `clean_mixed_pois.py`, `route_common.py`, `normalize.py`): no change, only reported. `food_service` and `mountain_pass` are only `true` or `null`, never `false`.

Checked: compiles with no errors and no overfull lines (test build with `article` and the 2 cm margins of the template, since the `knowdive` class needs the Arial font, not installed here).

### 2026-12-15. Closed in the new chapter
Closed by the team in the new chapter: L1 (camelCase with the unit as suffix: `elevationM`, `lengthKm`, `maxTemperatureC`); L2 (`near` removed, `nearTo` = Trailhead -> Transport, `passesBy` covers Landmark, Facility and Hospitality); CQ12 withdrawn.

### 2026-12-15. Phase 2 chapter updated with L6, L7, L8
`PHASE2DOCS.tex`: relation `nearTo` (bullet, table of the object properties, evaluation table: 10 -> 9 object properties), data property table (-2 flags, +6 terms: 57 final; evaluation table: 54 -> 57), Data Layer (placeholder `[CHECK-LANGUAGE-DATA]` replaced with what was done: 107 -> 83 fields), purpose definition paragraph (scenario and persona 5, ids not renumbered), recap (107 fields at the end of Phase 1). Still open in the chapter: the placeholder `[CHECK-CRS]` (WGS84 of the weather points: the Phase 1 data are in WGS84, `SCHEMA.md`), the ids of the project concepts (D7), the treatment of the provenance fields (D4), the figure `protege-example.png`, the bib entries, and the questionnaire of the appendix.
