"""Language Definition (Phase 2): filter and rename the fields of data/entities/ so that they match the vocabulary.

Reads the mapping `Phase 2 - Language Definition/field_mapping.csv` (the only source of truth: one row per file and
field, with the action `keep`, `rename`, `drop` or `derive`, see `Phase 2 - Language Definition/decisions.md`
L6, L7, L8, L11) and rewrites every entity file:
  - `drop`: the field is removed from the entity file (it stays in `data/clean/`);
  - `rename`: the field gets the camelCase name of the vocabulary; the keys `lat`/`lon` inside the objects
    `start` / `end` of the routes are renamed too;
  - `derive` (decision D4, L11): `routes.paved_tagged_pct` becomes `pavedSurfaceSource`: `tag` if 100 (the whole
    surface of the route is written in OSM), else `estimated`; `null` where `pavedSurfacePct` is `null`;
  - `keep`: unchanged.
The values of `segments.surface_source` are simplified in the same step: `inferred_highway` and
`inferred_tracktype` become `estimated` (the field is renamed `surfaceSource`, values `tag` / `estimated`).
`via_ferrata_scale` (routes and segments) loses the `+` / `-` modifiers and becomes an integer 0-6 (e.g. `3+` -> 3), as
`mtb_scale` already did in the cleaning (decision L12 in `Phase 2 - Language Definition/decisions.md`).
The order of the fields does not change. The script can be run again: a field already renamed or dropped is skipped.

It must be the LAST step that touches data/entities/ (run_all.py runs it after build_weather.py and before
schema_report.py): the previous steps read and write the Phase 1 names.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENT = HERE.parent / "data" / "entities"
MAPPING = HERE.parent.parent / "Phase 2 - Language Definition" / "field_mapping.csv"
NESTED = {"lat": "latitude", "lon": "longitude"}      # inside the objects start / end of the routes
NESTED_FIELDS = ("start", "end")
SURFACE_VALUES = {"inferred_highway": "estimated", "inferred_tracktype": "estimated"}   # D4, L11


def plain_scale(v):
    """`3+` / `3-` -> 3 (the modifiers of the via ferrata scale are dropped, L12); an integer is returned unchanged."""
    if isinstance(v, str):
        v = v.strip().rstrip("+-")
        return int(v) if v.isdigit() else None
    return v


def derive_paved_source(row, v):
    """paved_tagged_pct -> pavedSurfaceSource: `tag` only if the whole surface of the route is tagged (threshold 100)."""
    if row.get("pavedSurfacePct", row.get("paved_pct")) is None or v is None:
        return None
    return "tag" if v >= 100 else "estimated"


def load_mapping():
    by_file = defaultdict(dict)
    with open(MAPPING, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            by_file[r["file"]][r["old_name"]] = (r["new_name"], r["action"])
    return by_file


def convert(row, mapping):
    out = {}
    for k, v in row.items():
        new, action = mapping.get(k, (k, "keep"))
        if action == "drop":
            continue
        if k in NESTED_FIELDS and isinstance(v, dict):
            v = {NESTED.get(a, a): b for a, b in v.items()}
        if action == "derive":
            v = derive_paved_source(row, v)
        elif new == "surfaceSource":
            v = SURFACE_VALUES.get(v, v)
        elif new == "viaFerrataScale":
            v = plain_scale(v)
        out[new if action in ("rename", "derive") else k] = v
    return out


def main():
    by_file = load_mapping()
    for f, mapping in by_file.items():
        path = ENT / f"{f}.json"
        rows = json.load(open(path, encoding="utf-8"))
        before = len(rows[0])
        rows = [convert(r, mapping) for r in rows]
        json.dump(rows, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{f:22} {len(rows):7} entities, fields {before} -> {len(rows[0])}")


if __name__ == "__main__":
    main()
