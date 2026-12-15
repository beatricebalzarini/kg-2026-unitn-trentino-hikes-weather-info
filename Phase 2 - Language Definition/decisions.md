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

## Open: first steps of Phase 2

### L1. Naming convention of the field labels
**Problem.** The fields of `data/entities/` are in snake_case with the unit in the name (`ele_m`, `food_service`, `duration_forward_min`). The course example ("Partita IVA → vatID") uses camelCase, and the labels must match the terms of the final vocabulary.

**To decide.** snake_case or camelCase; whether the unit stays in the label (`ele_m`) or moves to the datatype and the gloss (`elevation`); whether the change is made in the data files or with a mapping table.

**Status.** Open, to be decided together with the vocabulary.

### L2. `near` vs `nearTo`
**Problem.** Two object properties with almost the same name and different meanings:
- `nearTo`: Route → Hospitality (spatial join, CQ4, CQ5);
- `near`: Trailhead → Facility (car park), Transport (stop), Hospitality (hut), within 300 m (D13, CQ10).

**To decide.** Unify them into one property (same meaning: "within a distance"), or give them clearly different names.

**Status.** Open. Not in the Phase 2 report table of the similar-term conflicts until decided.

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
