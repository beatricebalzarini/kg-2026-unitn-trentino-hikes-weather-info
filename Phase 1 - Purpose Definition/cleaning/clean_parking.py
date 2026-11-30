"""Clean parking.json -> public car parks (Facility, category `parking`).

Input:  data/raw/parking.json (Overpass export, 10,857 nodes/ways/relations, position from `center`)
Output: data/clean/parking.json

Rules (decisions.md, D13, OPEN_ISSUES #8 closed):
  - inside the province polygon;
  - public: `access` = yes, permissive or not stated (private, customers, permit, no, ... are dropped);
  - not along a street: `parking` = street_side and lane are dropped (urban street parking);
  - kept fields: name (generated "Parcheggio – {municipality}" if missing), type (`parking` tag), position,
    municipality, wikidata. `fee` and `capacity` are not kept: no CQ needs them.
They are used to place the trailheads (build_trailheads.py): a car park within 300 m of a route endpoint.
"""
import json
from collections import Counter

from poi_common import CLEAN, Municipalities, osm_key, position
from route_common import BASE

SRC = BASE / "data" / "raw" / "parking.json"
PUBLIC_ACCESS = (None, "yes", "permissive")
STREET_TYPES = ("street_side", "lane")
LABEL = "Parcheggio"

munis = Municipalities()
rows, stats = [], Counter()
for el in json.load(open(SRC, encoding="utf-8"))["elements"]:
    t = el.get("tags", {})
    pos = position(el)
    muni = munis.find(*pos) if pos else None
    if muni is None:
        stats["dropped: outside the province"] += 1
        continue
    if t.get("access") not in PUBLIC_ACCESS:
        stats[f"dropped: access={t.get('access')}"] += 1
        continue
    if t.get("parking") in STREET_TYPES:
        stats[f"dropped: parking={t.get('parking')}"] += 1
        continue
    name = (t.get("name") or "").strip()
    rows.append({"osm_id": osm_key(el), "name": name or f"{LABEL} – {muni['name']}",
                 "name_source": "name" if name else "generated", "type": t.get("parking"),
                 "lat": round(pos[0], 7), "lon": round(pos[1], 7), "municipality_istat": muni["istat"],
                 "wikidata": t.get("wikidata")})
    stats["kept"] += 1

rows.sort(key=lambda r: r["osm_id"])
assert len({r["osm_id"] for r in rows}) == len(rows)
json.dump(rows, open(CLEAN / "parking.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in sorted(stats.items(), key=lambda x: -x[1]):
    print(f"  {k:40} {v}")
print("types:", dict(Counter(r["type"] for r in rows).most_common()))
