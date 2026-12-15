"""Language Definition (Phase 2): filter and rename the fields of data/entities/ so that they match the vocabulary.

Reads the mapping `Phase 2 - Language Definition/field_mapping.csv` (the only source of truth: one row per file and
field, with the action `keep`, `rename`, `drop` or `pending-D4`, see `Phase 2 - Language Definition/decisions.md`
L6, L7, D5) and rewrites every entity file:
  - `drop`: the field is removed from the entity file (it stays in `data/clean/`);
  - `rename`: the field gets the camelCase name of the vocabulary; the keys `lat`/`lon` inside the objects
    `start` / `end` of the routes are renamed too;
  - `keep`, `pending-D4`: unchanged (the provenance fields keep their name until decision D4).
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
        out[new if action == "rename" else k] = v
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
