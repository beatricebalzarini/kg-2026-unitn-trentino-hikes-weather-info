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
- `ER-model.md` (Route attributes, CQ13 row) and `ER-diagram-phase1.mmd`.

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
| Hospitality contacts | `cuisine` 19%, `phone` 34%, `email` 18%, `website` 29% | ~~kept (new terms)~~ **removed later, see L13** | useful to a hiker (call the hut); alignable to Schema.org |
| Identifiers | `wikidata`, `osm_id` | **kept** (new terms) | Common property and secondary identifier in the Concept Identification of Phase 1 (Municipality, Province) |
| Bounding boxes | `bounds` (municipality, province) 100% | removed | the geometry is in the GeoJSON files |
| Weather | `weather_code`, `sunshine_h`, `sunshine_ratio`, **and** the flags `good_weather`, `frost` | removed (D3b, option A) | no CQ (the CQ on good weather was removed in Phase 1); same rule as D1-D6 of Phase 1. The two flags were already in the vocabulary: `hasGoodWeather` and `hasFrost` come out |

**Applied 2026-12-15** (status: done). The vocabulary of the chapter has **57 data properties**: 53 of the diagram, minus `hasGoodWeather` and `hasFrost`, plus 6 new terms (`cuisine`, `phone`, `email`, `website`, `wikidataId`, `osmId`). The datasets go from 107 to **83 distinct fields**: 24 removed, the others renamed or kept (details in `field_mapping.csv`). `paved_tagged_pct` and the provenance fields were not touched until D4 (done in L11). The Schema.org alignment of the 6 new terms (`schema:servesCuisine`, `schema:telephone`, `schema:email`, `schema:url`) is not verified yet: it belongs to the alignment, nothing is claimed in the chapter.

### L7. Where the camelCase rename is applied (D6, option A)
The rename is made **in the files of `data/entities/`**, by the script `cleaning/rename_fields.py`, the **last step of `run_all.py` that changes the data** (before `schema_report.py`). The earlier steps (cleaning, `build_entities.py`, DEM, derived attributes, trailheads, weather) keep the snake_case names, so nothing else had to change. Reason: the Data Layer of this phase asks for field labels that match the vocabulary, and the mapping to RDF in Entity Definition then reads the final names.

**Applied 2026-12-15** (status: done):
- `Phase 2 - Language Definition/field_mapping.csv`: the **only source of truth**, one row per file and field (195 rows): `keep` (35), `rename` (92), `drop` (25), `pending-D4` (43: provenance fields and `paved_tagged_pct`, same name until D4; **resolved by L11**). Every field of the files is in it (checked).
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

### L9. Project identifiers: format `THW-xx` for every term (D7, option B, 2026-12-22)
Team decision (meeting of the user with the teammate). One format for all the project terms: `THW-xx`, a progressive number, for etypes, object properties and data properties (about 62 ids for the properties, plus those of the etypes without a match). It replaces the two formats found in the chapter (`THW-ET-01` in the text, `THW-01` in the etype table). Rejected: A (`THW-ET-xx` for the etypes, IRI for the properties) and C (`THW-ET/OP/DP-xx`). **Not yet applied** to `PHASE2DOCS.tex` (the example in the text and the id column of the tables): to be done after D4, because D4 changes the number of terms.

### L10. A route always has at least one segment (checked 2026-12-22)
Question of the user: can a route exist without segments? Answer: **no, in the current data and in the model.** Checked on `data/entities/`: 1757 routes, 26047 segments; every route has a non-empty `segment_ids` (min 1; 163 routes have exactly 1 segment, the others 2 or more); every id exists in `segments.json`; no segment is without a route (26047 of 26047 are used). A segment can belong to more than one route (7040 of 26047 do: 4595 to 2 routes, up to 7). Consequence for the vocabulary: `hasSegment` Route -> Segment has cardinality **1..N** from the route, and **1..N** from the segment (at least one route, possibly several). Reason: length, surface, climb and geometry of a route are computed on its segments, so a route without segments would have none of them.

### L11. Provenance fields: only 4 kept, with values `tag` / `estimated` (D4, 2026-12-22)
User decision (after discussing with the teammate).

**Principle.** The graph answers the competency questions with the value it has: an estimated value is not discarded (the estimates are the result of our work and are justified: the duration formula was validated on the declared durations, Phase 1 D10). The provenance is kept **only where the value is a model of ours and can carry an error**, so that an answer can say "estimated, indicative" next to the value. Where the value is read from OSM or from the DEM (a measure) there is no caveat to give. Reason given by the user: the answer must be complete but not wrong: a route must not be presented as without asphalt when its surface is only inferred.

**Kept (4 new terms, `THW-xx` ids to be assigned, L9; data properties 57 -> 61):**

| Term | Entity | Values | Source field | CQ |
|---|---|---|---|---|
| `forwardDurationSource` | Route | `tag` 1135, `estimated` 462 | `duration_forward_source` (renamed) | CQ7 |
| `backwardDurationSource` | Route | `tag` 1092, `estimated` 505 | `duration_backward_source` (renamed) | CQ7 |
| `pavedSurfaceSource` | Route | `tag` 281, `estimated` 1472 (null 4) | **derived** from `paved_tagged_pct` | CQ6 |
| `surfaceSource` | Segment | `tag` 16297, `estimated` 9671 (null 79) | `surface_source` (renamed) | CQ6 |

- `pavedSurfaceSource` = `tag` **only if the whole surface of the route is written in OSM** (`paved_tagged_pct` = 100), otherwise `estimated`; null where `pavedSurfacePct` is null. **Threshold 100%, chosen on purpose** (the alternative 50% was proposed: 878 tag / 879 estimated): with 100% the signal is on for 84% of the routes, but a route is never presented as certain when even a part of its surface is inferred. The share is no longer in the data: the exact figure (`paved_tagged_pct`) stays documented in Phase 1 D7.
- `surfaceSource`: the two values `inferred_highway` (6888) and `inferred_tracktype` (2783) are merged into `estimated`, for coherence with the other three fields (the distinction stays in `data/clean/` and in Phase 1).
- All four have the same meaning: `tag` = value declared in OSM; `estimated` = value computed or inferred by us.

**Removed (13 distinct fields, 39 columns in the files):** `name_source`, `name_osm`, `source_dataset`, `province_rule`, `centre_source` (trace of how the entity was built, no CQ); `ele_source`, `ascent_source`, `descent_source`, `max_incline_source` (`tag` or `dem`: both are measures; `max_incline_source` is always `dem`); `roundtrip_source`, `via_ferrata_scale_source` (do not change how CQ15, CQ14 are read); `food_service_source` (`category` 2957, `tag` 166, `duplicate_food_drink` 41: the category is the definition, not an estimate); `has_shelter_source` (`tag` 1717, `pending_bus_shelter` 41: only 41 cases, no CQ). They stay in `data/clean/` and in the Phase 1 documents.

**Option C rejected** (keep in the data outside the vocabulary): against the filtering rule of L6.

**Phase 1 is not changed.** `derive_routes.py` and the Phase 1 documents keep `paved_tagged_pct`, `surface_source` and the other fields as built; the threshold and the merge of the values are applied in Phase 2, by `rename_fields.py` (action `derive` and value map `surfaceSource`). In the report these are Phase 2 choices: "we thought about this and decided these changes for these reasons".

**Applied 2026-12-22:**
- `field_mapping.csv`: the 43 `pending-D4` rows are now 3 `rename`, 1 `derive` (`paved_tagged_pct` -> `pavedSurfaceSource`) and 39 `drop` (no more `pending-D4`).
- `rename_fields.py`: action `derive`, value map of `surfaceSource`; still idempotent. `schema_report.py`: descriptions of the 4 fields.
- **Check:** all values of the other fields compared with a copy made before the change: 0 differences; entities per file unchanged; distinct fields in `data/entities/` **83 -> 70**; `SCHEMA.md` regenerated, "fields without a description: none".
- The full pipeline was **not rerun** (see L7).
- Not yet applied: `PHASE2DOCS.tex` (table of the data properties 57 -> 61, Data Layer 83 -> 70 fields, the row "value and its source" of the missing values table in the recap, evaluation table 57 -> 61), and the ids `THW-xx` of the 4 terms.

### L12. `via_ferrata_scale` without the `+` / `-` modifiers (2026-12-23)
User decision, same rule already applied to `mtb_scale` in the cleaning (the modifiers of OSM are dropped). The field becomes an **integer 0-6** in routes and segments (`3+` and `3-` -> 3).

**Why.** Simpler: the field is an ordinal number like `mtbScale` and `sacScale`, "difficulty <= 3" is a direct comparison, and the report no longer needs the "kept as text, ordered by rule" explanation. No CQ needs the modifier: CQ14 (equipped) only uses whether the scale is set. The route value (maximum over its ways) stays consistent. **Loss:** `3-`, `3`, `3+` are now the same value (routes with a modifier: 7 of 44 with a scale; segments: 39 of 181).

**Applied 2026-12-23:** `rename_fields.py` (function `plain_scale`, applied to `viaFerrataScale`, idempotent) and `schema_report.py` (descriptions); `routes.json` and `segments.json` rewritten (values of all other fields unchanged); `SCHEMA.md` regenerated (type `int`). The Phase 1 documents (`data/clean/via_ferrata.md`, D-notes) keep the text values: they describe the cleaning. Not yet applied: row of the scale in `tab:scales` of `PHASE2DOCS.tex`.

### L13. `cuisine`, `phone`, `email`, `website` removed (2026-12-23)
User decision, reversing the keep decided in L6 (D3). **Why:** no CQ asks for them, and the rule applied to the provenance fields (L11) is "keep only what a CQ needs or what flags an indicative answer"; they were kept in L6 only because they are useful to a hiker and alignable to Schema.org. The identifiers `wikidata` and `osm_id` stay (they link the entities to external sources).

**Effect:** `hospitality.json` 14 -> 10 fields; distinct fields of `data/entities/` 70 -> **66**; data properties of the vocabulary 61 -> **57** (54 of the ER diagram, minus `distanceKm`, `hasGoodWeather`, `hasFrost`, plus `wikidataId`, `osmId` and the 4 provenance terms of L11). The 4 fields stay in `data/clean/`. The OWL file must not get these 4 terms.

**Applied 2026-12-23:** `field_mapping.csv` (4 rows `keep` -> `drop`), `rename_fields.py` run (values of all other fields unchanged), `schema_report.py` (descriptions removed), `SCHEMA.md` regenerated. `PHASE2DOCS.tex`: 4 rows removed from the data property table; Data Layer (two fields that the diagram does not show: `wikidata`, `osm_id`; `phone` added to the removed examples); evaluation table 61 -> 57; the examples of the formats table (multiple values: `segment_ids` instead of `cuisine`) and of the missing values table (a bus stop with no `has_shelter` information) rewritten. The Data Layer text of the chapter no longer states the number of fields (107 -> 70 was removed by the team), so there is no count to update there. L6 and L9 mention the "6 new terms" and the keep of the contacts: superseded by this decision.

### L15. Generated names translated into English (2026-12-27)
User decision. The names that **we generated** for unnamed objects were in Italian ("Punto panoramico - Pergine Valsugana", "Parcheggio - Arco", "Partenza sentieri - Ala"): they are now in English ("Viewpoint - Pergine Valsugana", "Car park - Arco", "Trailhead - Ala"). The names that come from OSM (e.g. "Rifugio Roda di Vael", "Bar Centrale") stay as they are: they are names of the instances, not terms of the language. The names of the routes built from the tags (`ref_from_to`, 745 routes, e.g. "541: Rifugio Roda di Vael - ...") also stay: they contain Italian place names.

**How.** New step `cleaning/translate_generated_names.py` (in `run_all.py` before `rename_fields.py`), with a table of 50 labels (48, plus 2 prefixes of the trailheads) (e.g. Capitello -> Wayside shrine, Cippo di confine -> Boundary stone, Resto militare -> Military remains, Cima senza nome -> Unnamed peak, Fontanella -> Drinking water point, Cartello -> Guidepost, Fermata bus -> Bus stop, Stazione impianto -> Lift station, Impianto -> Lift, Affittacamere -> Guest house, Agriturismo -> Farm stay). The scripts of the cleaning and `data/clean/` are **not** changed (they stay as built in Phase 1).

**Why a step on the data and not a change of the cleaning scripts:** it keeps Phase 1 as it was and avoids re-running the whole pipeline (weather download). **Why a rule by form:** `name_source` is no longer in `data/entities/` (L11), so a generated name is recognised by its form, "<label of the scripts> - <municipality or Trentino>"; `Partenza - <place>` and `Partenza sentieri - <municipality>` for the trailheads (the first has a real place name on the right).

**Check.** On the files of before the removal of `name_source`: the rule matches **all** the generated names that are not already English (landmarks 4379 of 4379, facilities 9776 of 9776, transport 478 of 478 with "Impianto", trailheads 1042 of 1042) and **no** real name (0 names with `name_source` = name matched). Hospitality: 171 of the 312 generated names changed; the other 141 ("Bar", "Hotel", "Chalet", "Pub", "Fast food", "B&B") are the same in English. After the step: only the field `name` changed (0 differences in the other fields); a second run changes nothing.

**Applied 2026-12-27:** `routes.json` unchanged; names translated: landmarks 4379, hospitality 171, facilities 9776, transport 478, trailheads 1042 (of which 258 generated and 784 "Partenza - <place>"). `SCHEMA.md` regenerated. `PHASE2DOCS.tex`: the "Language of the sources" paragraph now says that Italian remains in two places (names of the entities and codes of the scales), and the example of the missing values table is "Viewpoint -- Pergine Valsugana". The full pipeline was not rerun.

### L16. Names aligned with the chapter revised by the teammate (2026-12-28)
The teammate revised the chapter and renamed some terms. User decision: the data follow the chapter.
- **Route fields:** `maximumElevationM` -> `maxElevationM`, `minimumElevationM` -> `minElevationM`, `slope95thPercentilePercent` -> `slopePct` (same meaning: 95th percentile of the slope, stated in the gloss). `field_mapping.csv` updated, with three alias rows for the previous names (as in L14); `rename_fields.py` run, `SCHEMA.md` regenerated. **Check:** `routes.json` identical to the previous file apart from the three names.
- **EType:** `Facility` is now `TrailFacility` in both chapters (Phase 1 included, so it is not reported as a change of Phase 2). The files (`facilities.json`) and the `.md` documents of the repository keep the old name. Both diagrams were updated: `ER-diagram-phase2.mmd` (`TRAILFACILITY` and the three new field names) and `Phase 1 - Purpose Definition/ER-diagram-phase1.mmd` (`TRAILFACILITY`; `distance_km` put back, since the diagram shows the state at the end of Phase 1 and the removal is a Phase 2 decision, L3: 54 attributes, the baseline of L5). The PNG files of the report must be exported again.
- **`PHASE2DOCS.tex`:** the edits of L15 had been lost when the chapter was replaced, and were made again on the new version: "Language of the sources" (Italian labels translated in this phase), example of the missing values table, and a new bullet in the Data Layer with the translation and its reason. Also: `maxElevationM` in the bullet on elevations, the example of the wheelchair criteria (Phase 1 D9), the initial counts of the recap table (10 object properties, 54 data properties, L5; the chapter had 9 and 58), the reason of the removal of `distanceKm` (duplicate of `lengthKm`, L3: it was wrongly linked to CQ12), and five typos.

## Open decisions (2026-12-15)

### D4. The 16 provenance fields (closed: see L11)
Options considered: A keep the 12 that qualify a value (+ `paved_tagged_pct`); B remove all; C keep in the data but not in the vocabulary. Closed with a selective variant of A: L11.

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

### D7. Project identifiers (closed: see L9)
Options considered: A `THW-ET-xx` for the etypes and the IRI for the properties; B `THW-xx` for everything; C `THW-ET/OP/DP-xx`. B chosen (L9).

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

### 2026-12-22. Phase 2 chapter updated with L9, L11 (approved by the user)
`PHASE2DOCS.tex`: 4 rows added to the data property table (`forwardDurationSource`, `backwardDurationSource`, `pavedSurfaceSource`, `surfaceSource`); missing values table (rows with `ele_source`, `surface_source`, `name_source` rewritten, new row "Route surface only partly declared"); Data Layer (107 -> 70 fields, the bullet on the 16 provenance fields replaced by two: 4 kept, 13 removed); evaluation table (data properties 54 -> 61); example of project id `THW-ET-01` -> `THW-01`. Not compiled after this change (the `knowdive` class is not buildable here). The properties get **no numeric id**: the chapter states that object and data properties use project terminology with no external alignment, identified by the term (see the discussion of D7).

### 2026-12-23. LLM remarks and final ER diagram
- `PHASE2DOCS.tex`, paragraph "Remarks on LLM usage": added (approved by the user) that an LLM-based coding assistant (Claude Code) wrote the first draft of the documentation, later reviewed and rewritten by the team, and helped to identify the fields to filter or rename and to modify the cleaning scripts; the design decisions are the team's.
- `ER-diagram-phase2.mmd` (new, Mermaid): final ER model with the terms of the vocabulary (camelCase), for the Qualitative Evaluation of the report. Differences from `Phase 1 - Purpose Definition/ER-diagram-phase1.mmd`: `distanceKm`, `hasGoodWeather`, `hasFrost` removed; `near` merged into `nearTo`; `passesBy` also towards Hospitality; new terms `wikidataId`, `osmId` and the 4 provenance terms; `viaFerrataScale` integer. The 57 distinct attribute names of the diagram are the 57 data properties of the chapter (checked against the data property table). Not rendered here (no Mermaid CLI): to be checked in the Mermaid editor.
- **Mismatch found and closed (L14):** the report's data property table named two terms differently from the data: `previousPrecipitationMm` (data: `previousThreeDaysPrecipitationMm`) and `subdivisionCode` (data: `iso3166SubdivisionCode`). The data were renamed to the names of the report (user decision, 2026-12-23): `field_mapping.csv` updated (new names, plus two alias rows with the previous names so that `rename_fields.py` stays idempotent), script run, `SCHEMA.md` regenerated. **Check:** the 57 terms of the table are all fields of the data; values unchanged (precipitation compared with a copy made before); 66 distinct fields. The diagram uses the same names.
