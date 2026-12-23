"""Generate data/entities/SCHEMA.md from the entity files: for every entity type, every field with its type,
how often it is filled, its values (or an example) and its meaning. Run by run_all.py after build_entities.py,
so the document always matches the data. Descriptions are written by hand in DOCS below.
"""
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENT = HERE.parent / "data" / "entities"

ENTITIES = {  # file -> (EType, description, sources in data/clean)
    "routes": ("Route", "a path that can be followed from start to end",
               "trails, mtb, foot_routes, via_ferrata"),
    "segments": ("Segment", "one stretch of a route (an OSM way), shared by the routes it belongs to", "ways"),
    "landmarks": ("Landmark", "a natural or cultural point of interest that a route reaches or passes by",
                  "landmarks, lakes, glaciers, cultural_landmarks"),
    "hospitality": ("Hospitality", "a place where one can eat and/or sleep",
                    "huts (alpine and wilderness huts), accommodations, food_drink"),
    "facilities": ("Facility", "a service along the way",
                   "water_points, rest_areas, guideposts, tourist_info, huts (emergency shelters), parking (public car parks)"),
    "transport": ("Transport", "where one boards a means of transport, or a lift line",
                  "transport_stops, aerialways"),
    "trailheads": ("Trailhead", "a starting point of routes that can be reached: route endpoints merged within 100 m and kept only near a car park, a stop, a hut, a municipality centre or an OSM trailhead (decisions.md, D13)",
                   "derived from routes, facilities, transport, hospitality (build_trailheads.py)"),
    "municipalities": ("Municipality", "a municipality (comune) of the province", "municipalities"),
    "province": ("Province", "the Autonomous Province of Trento", "province"),
    "weather_points": ("WeatherPoint", "the point of a municipality for which the weather is downloaded (centre of the municipality, representative elevation)",
                       "municipalities + DEM (fetch_weather.py)"),
    "weather_observations": ("WeatherObservation", "the weather of one municipality in one day (daily values + derived flags), 2024-11-01 → day of the run",
                             "Open-Meteo Historical Forecast API (fetch_weather.py, build_weather.py)"),
}

COMMON = {
    "id": "identifying attribute: `{osm type}/{osm id}` (e.g. `way/123`); ISTAT code for municipalities and the province; `via_ferrata/<slug>` for via ferrata rebuilt from several ways. It becomes the entity URI",
    "name": "label; unnamed objects get a generated label `{type} – {municipality}`",
    "name_source": "where `name` comes from: `name` (OSM name), `name_stage` (OSM name + stage), `name_disambiguated` (OSM name + basin/part/municipality to make it unique), `ref_from_to` / `ref` / `from_to` (built from the trail number and places), `generated`",
    "name_osm": "the OSM `name` tag, when there is one",
    "category": "the subtype of the entity (see the values)",
    "ele_m": "elevation in metres",
    "ele_source": "`tag` (OSM), `dem` (Copernicus DEM GLO-30, see `dem.md`); routes: `tag+dem` when some of the ele_* fields are tags and the others DEM",
    "lat": "latitude (WGS84) of the representative point",
    "lon": "longitude (WGS84) of the representative point",
    "municipality_istat": "ISTAT code of the municipality containing the point (→ municipalities.id)",
    "wikidata": "Wikidata QID, for external linking",
    "source_dataset": "the raw OSM export the entity comes from (in `data/`)",
    "operator": "list of operators, normalized (SAT, CAI, AVS, Trentino Trasporti, ...)",
    "wheelchair": "`yes` / `limited` / `no` (OSM tag)",
    "subtype": "finer type inside the category",
}
DOCS = {
    "routes": {
        "ref": "trail number (e.g. SAT number)", "reg_ref": "SAT cadastre code (E/O + number)",
        "from": "start place (text)", "to": "end place (text)",
        "cai_scale": "CAI hiking difficulty: T, E, EE, EEA", "ferrata_grade": "grade of an EEA trail: F, PD, MD, D",
        "via_ferrata_scale": "via ferrata difficulty (integer 0–6; the +/- modifiers were dropped in Phase 2, L12)", "via_ferrata_scale_source": "`relation` or `ways_max`",
        "mtb_scale": "MTB difficulty 0–6", "cai_scale_mtb": "CAI MTB difficulty (MC, OC, ...)",
        "sac_scale_max": "highest SAC difficulty of the segments (via ferrata, 0–6)",
        "length_km": "length computed from the geometry",
        "duration_forward_min": "walking time, forward (OSM tag, else estimated for `trail` and `foot`)",
        "duration_backward_min": "walking time, backward (OSM tag, else estimated for `trail` and `foot`)",
        "duration_forward_source": "`tag` or `estimated` (D10 in `decisions.md`)", "duration_backward_source": "`tag` or `estimated`",
        "paved_pct": "derived: % of the length that is paved, over the segments with a known surface class (tagged or inferred); null if known on < 90% of the length",
        "paved_tagged_pct": "derived: % of the length whose surface class comes from the `surface` tag (how much `paved_pct` rests on tags)",
        "stroller_suitable": "derived (D8): false = something known excludes it; true = nothing excludes it, slope <= 10% and surface tagged and suitable everywhere; null = not verified",
        "wheelchair_suitable": "derived (D9): as `stroller_suitable`, with slope <= 8% and stricter criteria; null = not verified",
        "municipalities_istat": "ISTAT codes of the municipalities crossed by the route, longest stretch first (→ municipalities.id)", "ascent_m": "ascent (OSM tag, else DEM; DEM values measured from `start` to `end`)",
        "descent_m": "descent (OSM tag, else DEM; DEM values measured from `start` to `end`)", "ascent_source": "`tag` or `dem`", "descent_source": "`tag` or `dem`",
        "max_incline_pct": "slope of the steepest stretches: 95th percentile of the slope over 100 m windows (DEM, see `dem.md`)",
        "max_incline_source": "`dem`", "ele_from_m": "elevation of the start (tag, else DEM)", "ele_to_m": "elevation of the end (tag, else DEM)",
        "ele_max_m": "highest elevation", "ele_min_m": "lowest elevation", "roundtrip": "loop route",
        "roundtrip_source": "`tag`, or `geometry` (start and end within 50 m)", "start": "start point {lat, lon}",
        "end": "end point {lat, lon}", "segment_ids": "ids of the segments, in order (→ segments.id): relation hasSegment",
        "province_rule": "why it is in Trentino: `endpoint` (starts/ends inside) or `length_50` (≥ 50% inside)",
    },
    "segments": {
        "highway": "OSM way type (path, track, residential, steps, via_ferrata, ...)", "length_m": "length computed from the geometry",
        "surface": "OSM surface (only from the tag)", "surface_class": "`paved` / `unpaved`",
        "surface_source": "`tag`, `inferred_highway`, `inferred_tracktype`", "smoothness": "1 (excellent) – 8 (impassable)", "width_m": "width in metres",
        "sac_scale": "SAC hiking difficulty 0–6", "mtb_scale": "MTB difficulty 0–6",
        "bicycle_allowed": "bicycles allowed",
        "via_ferrata_scale": "via ferrata difficulty (integer 0–6; the +/- modifiers were dropped in Phase 2, L12)",
    },
    "landmarks": {
        "landmark_type": "`natural` or `cultural`", "mountain_pass": "the saddle is a mountain pass",
        "area_km2": "area (lakes, glaciers)", "area_inside_pct": "% of the area inside Trentino (lakes, glaciers)",
        "municipalities_istat": "ISTAT codes of the Trentino municipalities touched (→ municipalities.id); a lake can touch several",
    },
    "hospitality": {
        "overnight": "one can sleep there (huts, bivouacs, accommodations)",
        "food_service": "one can eat there: true only if stated (restaurant category or a tag), else null = not verified",
        "food_service_source": "`category`, `tag`, `duplicate_food_drink`", "cuisine": "list of cuisines",
        "phone": "list of phone numbers (+39...)", "email": "e-mail", "website": "website",
    },
    "facilities": {
        "drinking": "drinkable water (water points)", "on_kept_route": "the guidepost belongs to a route of routes.json",
        "subtype": "finer type: water point kind, rest area kind, tourist info kind, car park kind (`parking` tag: surface, underground, ...)",
    },
    "transport": {
        "mode": "`bus`, `train`, `funicular`, `aerialway`", "has_shelter": "the stop has a shelter",
        "has_shelter_source": "`tag` or `pending_bus_shelter` (matched shelter within 30 m)", "duration_min": "lift ride time (lift lines)",
    },
    "trailheads": {
        "id": "identifying attribute: `trailhead/{lat}_{lon}` of its position (5 decimals)",
        "name": "label: the name of an OSM trailhead, else `Partenza – ` + the name of the nearest named stop, hut or car park, else `Partenza sentieri – {municipality}`",
        "name_source": "`osm_trailhead`, `near_stop`, `near_hut`, `near_parking`, `generated`",
        "category": "always `trailhead`",
        "route_ids": "routes that start or end here (→ routes.id): relation startsAt",
        "parking_ids": "public car parks within 300 m, nearest first (→ facilities.id)",
        "stop_ids": "stops and stations within 300 m, nearest first (→ transport.id)",
        "hut_ids": "alpine and wilderness huts within 300 m, nearest first (→ hospitality.id)",
        "near_municipality_centre": "within 500 m of the centre of a municipality",
        "osm_trailhead_ids": "OSM `highway=trailhead` nodes merged here (within 200 m)",
        "ele_source": "`dem`", "source_dataset": "derived from the route endpoints",
    },
    "municipalities": {
        "osm_id": "OSM relation", "province_id": "→ province.id: relation partOf", "postal_code": "postal code (CAP)",
        "centre_source": "`admin_centre` or `polygon_centroid`", "bounds": "bounding box",
    },
    "weather_points": {
        "id": "identifying attribute: `weather_point/{municipality ISTAT code}` (one point per municipality)",
        "ele_m": "elevation passed to the API = median of the Copernicus DEM inside the municipality (it corrects the temperature only; source and licence of the weather values are in `weather_manifest.json`, not repeated in every row)",
    },
    "weather_observations": {
        "id": "identifying attribute: `weather_obs/{municipality ISTAT code}_{date}`",
        "weather_point_id": "→ weather_points.id", "date": "day (Europe/Rome), `YYYY-MM-DD`",
        "weather_code": "WMO code of the day (the most severe weather of the day)",
        "temp_max_c": "maximum temperature (°C), at the point elevation", "temp_min_c": "minimum temperature (°C), at the point elevation",
        "precipitation_mm": "precipitation of the day (rain + melted snow), mm", "snowfall_cm": "snowfall of the day, cm",
        "sunshine_h": "hours of sun", "sunshine_ratio": "sunshine / daylight duration (0–1)",
        "snow_depth_max_m": "maximum snow depth of the day (m) -- of the model grid cell, not corrected for the elevation",
        "precip_prev3_mm": "precipitation of the 3 previous days D-3..D-1 (mm)",
        "dry": "derived: < 1 mm today and in the 3 previous days, and no snow on the ground; null if an input is missing",
        "good_weather": "derived: < 1 mm, sun ≥ 60% of the daylight and no fog/thunderstorm/snow (WMO code); null if an input is missing",
        "snow": "derived: snow on the ground ≥ 2 cm or snowfall ≥ 0.5 cm; null if an input is missing",
        "frost": "derived: minimum temperature < 0 °C; null if an input is missing",
    },
    "province": {
        "osm_id": "OSM relation", "iso3166_2": "ISO code", "admin_centre_osm_id": "OSM node of Trento",
        "municipality_ids": "ISTAT codes of its municipalities (→ municipalities.id)", "bounds": "bounding box",
    },
}
REFERENCES = [
    ("routes.segment_ids", "segments.id", "hasSegment (in the data)"),
    ("landmarks.municipalities_istat", "municipalities.id", "locatedIn"),
    ("hospitality / facilities / transport.municipality_istat", "municipalities.id", "locatedIn"),
    ("municipalities.province_id", "province.id", "partOf"),
    ("weather_points.municipality_istat / weather_observations.municipality_istat", "municipalities.id", "the weather of a municipality"),
    ("weather_observations.weather_point_id", "weather_points.id", "observed at"),
    ("routes.municipalities_istat", "municipalities.id", "municipalities crossed (in the data)"),
    ("routes ↔ weather", "–", "via `routes.municipalities_istat` and the date; relation to be built (Phase 4)"),
    ("trailheads.route_ids", "routes.id", "startsAt (in the data)"),
    ("trailheads.parking_ids / stop_ids / hut_ids", "facilities.id / transport.id / hospitality.id", "nearTo (in the data, within 300 m)"),
    ("trailheads.municipality_istat", "municipalities.id", "locatedIn"),
    ("routes ↔ landmarks / facilities / hospitality / transport", "–",
     "passesBy (route → landmark, facility, hospitality): spatial join, to be computed (Phase 4); route → stop goes through the trailheads (startsAt, nearTo)"),
]
# ---- Language Definition (Phase 2): the fields were filtered and renamed by rename_fields.py. The descriptions above are
# written with the Phase 1 names: keys and `backticked` names are translated with field_mapping.csv.
import csv
import re
MAPPING = HERE.parent.parent / "Phase 2 - Language Definition" / "field_mapping.csv"
RENAMED, FIELDMAP = {}, {}
for r in csv.DictReader(open(MAPPING, encoding="utf-8", newline="")):
    FIELDMAP.setdefault(r["file"], {})[r["old_name"]] = r["new_name"] if r["action"] in ("rename", "derive") else r["old_name"]
    if r["action"] == "rename":
        RENAMED[r["old_name"]] = r["new_name"]


def _text(t):
    return re.sub(r"`([a-z_0-9]+)`", lambda m: "`" + RENAMED.get(m.group(1), m.group(1)) + "`", t)


COMMON = {RENAMED.get(k, k): _text(v) for k, v in COMMON.items()}
DOCS = {f: {FIELDMAP.get(f, {}).get(k, k): _text(v) for k, v in d.items()} for f, d in DOCS.items()}
# provenance fields kept in Phase 2 (decision D4, L11): values simplified to `tag` / `estimated`
DOCS["routes"].update({
    "forwardDurationSource": "`tag` (declared in OSM) or `estimated` (our formula, D10 in Phase 1 `decisions.md`)",
    "backwardDurationSource": "`tag` or `estimated`",
    "pavedSurfaceSource": "`tag` if the surface of the whole route is written in OSM (`pavedTaggedPct` was 100), else `estimated` (D4, L11 in Phase 2 `decisions.md`)",
})
DOCS["segments"]["surfaceSource"] = "`tag` (surface written in OSM) or `estimated` (inferred from the highway type or the tracktype)"
REFERENCES = [tuple(re.sub(r"\b([a-z]+_[a-z_0-9]+)\b", lambda m: RENAMED.get(m.group(1), m.group(1)), x) for x in ref) for ref in REFERENCES]

GEOMETRY = {
    "routes_geometry.geojson": "line of every route (property `id` → routes.id)",
    "landmarks_geometry.geojson": "polygon of every lake and glacier (property `id` → landmarks.id)",
    "municipalities_boundaries.geojson": "polygon of every municipality (property `id` → municipalities.id)",
    "province_boundary.geojson": "polygon of the province (property `id` → province.id)",
}


def type_of(values):
    t = Counter("null" if v is None else type(v).__name__.replace("str", "string").replace("bool", "boolean")
                .replace("dict", "object").replace("list", "list") for v in values)
    return " / ".join(k for k in t if k != "null") or "null"


def values_of(vals):
    filled = [v for v in vals if v is not None]
    if not filled:
        return "–"
    if isinstance(filled[0], (dict, list)):
        ex = json.dumps(filled[0], ensure_ascii=False)
        return f"e.g. `{ex[:60]}{'…' if len(ex) > 60 else ''}`"
    c = Counter(filled)
    if len(c) <= 12 and not isinstance(filled[0], float):
        return ", ".join(f"`{k}` {n}" for k, n in c.most_common())
    if isinstance(filled[0], (int, float)) and not isinstance(filled[0], bool):
        return f"{min(filled)} – {max(filled)}"
    return f"e.g. `{str(filled[0])[:50]}`"


lines = ["# Entity files — schema", "",
         "Generated by `cleaning/schema_report.py` from the files in this folder (do not edit by hand: rerun "
         "`cleaning/run_all.py`). One file per entity type of `Phase 1 - Purpose Definition/ER-model.md`. "
         "OSM data © OpenStreetMap contributors, ODbL.", "",
         "The field names are the camelCase terms of the vocabulary of Language Definition (Phase 2); the fields that no term defines were removed. "
         "Mapping old name → new name → action: `Phase 2 - Language Definition/field_mapping.csv`. Of the provenance fields only four are kept (`forwardDurationSource`, `backwardDurationSource`, `pavedSurfaceSource`, `surfaceSource`, values `tag` / `estimated`): decision D4, L11.", "",
         "Every row of a file has the same fields in the same order; `null` = not applicable or not known "
         "(an inferred or estimated value is declared by a `*_source` field or by the description of the field). The derived Route "
         "attributes follow the rules D7-D11 of `Phase 1 - Purpose Definition/decisions.md` (`derive_routes.py`, check in "
         "`derived_validation.json`); `max_incline_pct` and the missing elevations come from the DEM (`dem.md`).",
         "", "## Overview", "",
         "| File | EType | Entities | Fields | Built from (`data/clean/`) |", "|---|---|---|---|---|"]
data = {f: json.load(open(ENT / f"{f}.json", encoding="utf-8")) for f in ENTITIES}
for f, (et, _, src) in ENTITIES.items():
    lines.append(f"| `{f}.json` | {et} | {len(data[f])} | {len(data[f][0])} | {src} |")
lines += [f"| **total** | | **{sum(len(v) for v in data.values())}** | | |", "",
          "## References between files", "", "| From | To | Relationship |", "|---|---|---|"]
lines += [f"| `{a}` | `{b}` | {c} |" for a, b, c in REFERENCES]
lines += ["", "Geometry files:", ""] + [f"- `{k}`: {v}" for k, v in GEOMETRY.items()]

for f, (et, desc, src) in ENTITIES.items():
    rows = data[f]
    lines += ["", f"## {et} — `{f}.json` ({len(rows)})", "", f"{desc[0].upper() + desc[1:]}. Built from: {src}.", "",
              "| Field | Type | Filled | Values | Meaning |", "|---|---|---|---|---|"]
    for k in rows[0]:
        vals = [r[k] for r in rows]
        filled = sum(v is not None for v in vals)
        meaning = DOCS[f].get(k) or COMMON.get(k, "")
        lines.append(f"| `{k}` | {type_of(vals)} | {100 * filled / len(rows):.0f}% | {values_of(vals)} | {meaning} |")

(ENT / "SCHEMA.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
missing = [(f, k) for f in ENTITIES for k in data[f][0] if not (DOCS[f].get(k) or COMMON.get(k))]
print("SCHEMA.md written;", "fields without a description:", missing or "none")
