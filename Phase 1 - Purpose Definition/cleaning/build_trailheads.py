"""Build data/entities/trailheads.json: the starting points of the routes that are useful to reach them.

Run by run_all.py after derive_routes.py. Rules, options and reasons: decisions.md, D13 (OPEN_ISSUES #6 closed).

  1. candidates: the `start` and `end` points of the routes inside the province, merged when they are linked by
     distances up to MERGE_M (single linkage); the trailhead is at the mean position of its points;
  2. a candidate becomes a trailhead only if something useful is near it: a public car park (PARKING_M), a stop
     or station (STOP_M), an alpine or wilderness hut (HUT_M), the centre of a municipality (CENTRE_M), or one of
     the 3 OSM `highway=trailhead` nodes (OSM_TRAILHEAD_M). Otherwise it is a junction in the woods and is dropped;
  3. the trailhead stores the routes that start or end there and the car parks, stops and huts within the radii
     (the links are the reason why the trailhead exists).
Distances in metres, computed in UTM 32N. The elevation comes from the DEM.
"""
import json
from collections import defaultdict

import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry import Point, shape

from dem_common import sample
from fetch_dem import ENT
from route_common import BASE

MERGE_M = 100
PARKING_M = 300
STOP_M = 300
HUT_M = 300
CENTRE_M = 500
OSM_TRAILHEAD_M = 200
STOP_CATEGORIES = ("bus_stop", "bus_station", "train_station", "funicular_station", "lift_station")
HUT_CATEGORIES = ("alpine_hut", "wilderness_hut")

utm = Transformer.from_crs(4326, 32632, always_xy=True).transform
wgs = Transformer.from_crs(32632, 4326, always_xy=True).transform


def load(name):
    return json.load(open(ENT / f"{name}.json", encoding="utf-8"))


def xy(lon, lat):
    return np.array(utm(lon, lat))


class Near:
    """ids of the objects within a distance of a point"""

    def __init__(self, rows):
        self.rows = rows
        self.pts = [Point(*xy(r["lon"], r["lat"])) for r in rows]
        self.tree = shapely.STRtree(self.pts)

    def within(self, p, d):
        idx = self.tree.query(Point(*p), predicate="dwithin", distance=d)
        return sorted(idx, key=lambda i: self.pts[i].distance(Point(*p)))


routes = load("routes")
province = shapely.transform(
    shape(json.load(open(ENT / "province_boundary.geojson", encoding="utf-8"))["features"][0]["geometry"]),
    lambda c: np.column_stack(utm(c[:, 0], c[:, 1])))
muni_feats = json.load(open(ENT / "municipalities_boundaries.geojson", encoding="utf-8"))["features"]
muni_geoms = [shapely.transform(shape(f["geometry"]), lambda c: np.column_stack(utm(c[:, 0], c[:, 1])))
              for f in muni_feats]
muni_ids = [f["properties"]["id"] for f in muni_feats]
muni_name = {m["id"]: m["name"] for m in load("municipalities")}

# 1. candidates
ends = []
for r in routes:
    for k in ("start", "end"):
        p = xy(r[k]["lon"], r[k]["lat"])
        if province.contains(Point(*p)):
            ends.append((p, r["id"]))
pts = np.array([p for p, _ in ends])
tree = shapely.STRtree([Point(*p) for p in pts])
parent = list(range(len(ends)))


def root(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for i, p in enumerate(pts):
    for j in tree.query(Point(*p), predicate="dwithin", distance=MERGE_M):
        if j > i:
            parent[root(i)] = root(j)
groups = defaultdict(list)
for i in range(len(ends)):
    groups[root(i)].append(i)
candidates = [(pts[v].mean(axis=0), sorted({ends[i][1] for i in v})) for v in groups.values()]

# 2. what is near
facilities = load("facilities")
parking = Near([f for f in facilities if f["category"] == "parking"])
stops = Near([t for t in load("transport") if t["category"] in STOP_CATEGORIES])
huts = Near([h for h in load("hospitality") if h["category"] in HUT_CATEGORIES])
centres = Near([{"id": m["id"], "lat": m["lat"], "lon": m["lon"]} for m in load("municipalities")])
osm_th = json.load(open(BASE / "data" / "raw" / "trailheads.json", encoding="utf-8"))["elements"]
osm_pts = [(f"node/{e['id']}", (e.get("tags") or {}).get("name"), xy(e["lon"], e["lat"])) for e in osm_th]
osm_of = defaultdict(list)                       # each OSM trailhead goes to its nearest candidate, if close enough
for oid, oname, op in osm_pts:
    d = [np.hypot(*(c - op)) for c, _ in candidates]
    k = int(np.argmin(d))
    if d[k] <= OSM_TRAILHEAD_M:
        osm_of[k].append((oid, oname))

rows = []
for k, (c, route_ids) in enumerate(candidates):
    near = {"parking": parking.within(c, PARKING_M), "stop": stops.within(c, STOP_M), "hut": huts.within(c, HUT_M)}
    centre = bool(centres.within(c, CENTRE_M))
    if not (any(near.values()) or centre or osm_of.get(k)):
        continue
    lon, lat = wgs(*c)
    muni = next((muni_ids[i] for i, g in enumerate(muni_geoms) if g.covers(Point(*c))), None)
    if muni is None:                             # mean position just outside: nearest municipality
        muni = muni_ids[int(np.argmin([g.distance(Point(*c)) for g in muni_geoms]))]
    named_osm = [n for _, n in osm_of.get(k, []) if n]
    if named_osm:
        name, src = named_osm[0], "osm_trailhead"
    else:
        name, src = None, None
        for kind, finder in (("stop", stops), ("hut", huts), ("parking", parking)):
            named = [finder.rows[i] for i in near[kind] if finder.rows[i]["name_source"] == "name"]
            if named:
                name, src = f"Partenza – {named[0]['name']}", f"near_{kind}"
                break
        if name is None:
            name, src = f"Partenza sentieri – {muni_name[muni]}", "generated"
    rows.append({
        "id": f"trailhead/{lat:.5f}_{lon:.5f}", "name": name, "name_source": src, "category": "trailhead",
        "route_ids": route_ids,
        "parking_ids": [parking.rows[i]["id"] for i in near["parking"]],
        "stop_ids": [stops.rows[i]["id"] for i in near["stop"]],
        "hut_ids": [huts.rows[i]["id"] for i in near["hut"]],
        "near_municipality_centre": centre,
        "osm_trailhead_ids": [o for o, _ in osm_of.get(k, [])],
        "ele_m": None, "ele_source": None, "lat": round(lat, 7), "lon": round(lon, 7),
        "municipality_istat": muni, "source_dataset": "derived: route endpoints",
    })

z = sample([r["lon"] for r in rows], [r["lat"] for r in rows])
for r, v in zip(rows, z):
    if not np.isnan(v):
        r["ele_m"], r["ele_source"] = int(round(float(v))), "dem"
rows.sort(key=lambda r: r["id"])
assert len({r["id"] for r in rows}) == len(rows), "duplicate trailhead ids"
json.dump(rows, open(ENT / "trailheads.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

covered = {i for r in rows for i in r["route_ids"]}
print(f"endpoints inside the province {len(ends)}, candidates {len(candidates)}, trailheads {len(rows)}")
print(f"routes with at least one trailhead: {len(covered)} of {len(routes)}")
print("near: parking", sum(bool(r["parking_ids"]) for r in rows), "stop", sum(bool(r["stop_ids"]) for r in rows),
      "hut", sum(bool(r["hut_ids"]) for r in rows), "centre", sum(r["near_municipality_centre"] for r in rows),
      "osm trailhead", sum(bool(r["osm_trailhead_ids"]) for r in rows))
print("name_source:", {s: sum(r["name_source"] == s for r in rows) for s in sorted({r["name_source"] for r in rows})})
