"""Compute the derived attributes of the routes and add them to data/entities/routes.json.

Run by run_all.py after enrich_dem.py (it needs max_incline_pct and the filled ascent/descent).
Rules, options considered, reasons and limits: `Phase 1 - Purpose Definition/field-review.md`, decisions D7-D11.

  paved_pct, paved_tagged_pct          D7   share of asphalt / paved surface (CQ #6)
  stroller_suitable                    D8   (CQ #3), true / false / null = not verified
  wheelchair_suitable                  D9   (CQ #11), true / false / null = not verified
  duration_*_min (filled), *_source    D10  estimated walking time where OSM states none (CQ #7)
  municipalities_istat                 D11  municipalities crossed, longest stretch first (CQ #17, #18)

It also writes data/entities/derived_validation.json: the check of the duration formula on the trails with a declared
duration (for every option considered) and the counts of the results.
"""
import json
from collections import Counter
from statistics import mean, median

import numpy as np
import shapely
from shapely.geometry import shape

from dem_common import ascent_descent, profile, project
from fetch_dem import ENT

# ---------------- D7 ----------------
PAVED_MIN_KNOWN = 0.90                 # minimum share of the length with a known surface class

# ---------------- D8, D9 ----------------
STROLLER = {"max_incline_pct": 10, "worst_smoothness": 3, "min_width_m": 0.9, "max_sac": 1,
            "surfaces": ["asphalt", "paved", "concrete", "concrete:plates", "paving_stones", "compacted",
                         "fine_gravel"]}
WHEELCHAIR = {"max_incline_pct": 8, "worst_smoothness": 2, "min_width_m": 0.9, "max_sac": 1,
              "surfaces": ["asphalt", "paved", "concrete", "concrete:plates", "paving_stones", "compacted"]}

# ---------------- D10 ----------------
KMH, UP_MH, DOWN_MH = 4, 350, 500      # option B
OPTIONS = {"A": (4, 400, 600), "B": (4, 350, 500), "C": (4, 300, 500)}
ESTIMATED_CATEGORIES = ("trail", "foot")
WALKING = ("trail", "foot", "via_ferrata")


def paved(segs):
    total = sum(s["length_m"] for s in segs)
    if not total:
        return None, None
    known = [s for s in segs if s["surface_class"]]
    k = sum(s["length_m"] for s in known)
    tagged = sum(s["length_m"] for s in known if s["surface_source"] == "tag")
    pct = None
    if k / total >= PAVED_MIN_KNOWN:
        pct = round(100 * sum(s["length_m"] for s in known if s["surface_class"] == "paved") / k, 1)
    return pct, round(100 * tagged / total, 1)


def suitable(route, segs, rule, wheelchair=False):
    """three-valued: False = something known excludes it; True = nothing excludes it and slope and surface are
    known everywhere; None = not verified. smoothness and width exclude only when tagged."""
    incline = route["max_incline_pct"]
    unknown = incline is None
    if incline is not None and incline > rule["max_incline_pct"]:
        return False
    for s in segs:
        if (s["highway"] in ("steps", "via_ferrata") or s["via_ferrata_scale"] is not None
                or (s["sac_scale"] is not None and s["sac_scale"] > rule["max_sac"])
                or (s["smoothness"] is not None and s["smoothness"] > rule["worst_smoothness"])
                or (s["width_m"] is not None and s["width_m"] < rule["min_width_m"])):
            return False
        if wheelchair:
            if s["wheelchair"] == "no":
                return False
            if s["wheelchair"] == "limited":
                unknown = True
            if s["wheelchair"] == "yes":          # passes the surface check
                continue
        if s["surface"] is None:
            unknown = True
        elif s["surface"] not in rule["surfaces"]:
            return False
    return None if unknown else True


def minutes(length_km, up_m, down_m, kmh=KMH, up_mh=UP_MH, down_mh=DOWN_MH):
    """max(horizontal, vertical time) + half of the smaller one"""
    h = length_km / kmh * 60
    v = (up_m / up_mh + down_m / down_mh) * 60
    return max(h, v) + min(h, v) / 2


def validate_duration(routes, geoms):
    """compare the formula, fed with the DEM ascent/descent, with the declared durations of the trails"""
    rows = []
    for r in routes:
        if r["category"] != "trail" or (r["duration_forward_min"] is None and r["duration_backward_min"] is None):
            continue
        g = geoms[r["id"]]
        up = down = 0.0
        for part in (g.geoms if g.geom_type == "MultiLineString" else [g]):
            _, z = profile(part)
            z = np.where(np.isnan(z), np.nanmean(z), z)
            a, b = ascent_descent(z)
            up, down = up + a, down + b
        rows.append((r, up, down))
    out = {}
    for name, (kmh, up_mh, down_mh) in OPTIONS.items():
        out[name] = {"km_h": kmh, "ascent_m_h": up_mh, "descent_m_h": down_mh}
        for direction in ("forward", "backward"):
            err = []
            for r, up, down in rows:
                declared = r[f"duration_{direction}_min"]
                if not declared:
                    continue
                a, b = (up, down) if direction == "forward" else (down, up)
                err.append((minutes(r["length_km"], a, b, kmh, up_mh, down_mh) - declared) / declared)
            out[name][direction] = {
                "n": len(err), "median_error_pct": round(100 * median(err), 1),
                "median_abs_error_pct": round(100 * median(map(abs, err)), 1),
                "within_20pct": round(100 * sum(abs(e) <= 0.2 for e in err) / len(err), 1),
                "under_by_more_than_20pct": round(100 * sum(e < -0.2 for e in err) / len(err), 1)}
    return out


def main():
    routes = json.load(open(ENT / "routes.json", encoding="utf-8"))
    if "paved_pct" in routes[0]:
        raise SystemExit("routes.json already has the derived attributes: run build_entities.py first (or run_all.py)")
    segments = {s["id"]: s for s in json.load(open(ENT / "segments.json", encoding="utf-8"))}
    geoms = {f["properties"]["id"]: shape(f["geometry"])
             for f in json.load(open(ENT / "routes_geometry.geojson", encoding="utf-8"))["features"]}
    munis = [(f["properties"]["id"], project(shape(f["geometry"])))
             for f in json.load(open(ENT / "municipalities_boundaries.geojson", encoding="utf-8"))["features"]]
    tree = shapely.STRtree([g for _, g in munis])

    validation = validate_duration(routes, geoms)          # before filling: declared values only

    out = []
    for r in routes:
        segs = [segments[i] for i in r["segment_ids"]]
        paved_pct, tagged_pct = paved(segs)
        new = {"paved_pct": paved_pct, "paved_tagged_pct": tagged_pct,
               "stroller_suitable": suitable(r, segs, STROLLER),
               "wheelchair_suitable": suitable(r, segs, WHEELCHAIR, wheelchair=True)}
        for direction in ("forward", "backward"):
            key, src = f"duration_{direction}_min", None
            if r[key] is not None:
                src = "tag"
            elif r["category"] in ESTIMATED_CATEGORIES:
                up, down = r["ascent_m"], r["descent_m"]
                if direction == "backward":
                    up, down = down, up
                r[key], src = int(round(minutes(r["length_km"], up, down))), "estimated"
            new[f"duration_{direction}_source"] = src
        line = project(geoms[r["id"]])
        lengths = [(munis[i][0], line.intersection(munis[i][1]).length) for i in tree.query(line, predicate="intersects")]
        new["municipalities_istat"] = [i for i, n in sorted(lengths, key=lambda x: (-x[1], x[0])) if n > 0]

        row = {}                                             # same field order in every row
        for k, v in r.items():
            if k == "wikidata":
                row["municipalities_istat"] = new["municipalities_istat"]
            row[k] = v
            if k in ("duration_forward_min", "duration_backward_min"):
                s = k.replace("_min", "_source")
                row[s] = new[s]
            if k == "max_incline_source":
                for n in ("paved_pct", "paved_tagged_pct", "stroller_suitable", "wheelchair_suitable"):
                    row[n] = new[n]
        out.append(row)

    walking = [r for r in out if r["category"] in WALKING]
    counts = {"routes": len(out), "paved_pct_filled": sum(r["paved_pct"] is not None for r in out),
              "walking_routes": len(walking),
              "with_municipality": sum(bool(r["municipalities_istat"]) for r in out),
              "municipalities_per_route_mean": round(mean(len(r["municipalities_istat"]) for r in out), 2)}
    for k in ("stroller_suitable", "wheelchair_suitable"):
        c = Counter(r[k] for r in out)
        counts[k] = {"true": c[True], "false": c[False], "null": c[None]}
    for d in ("forward", "backward"):
        counts[f"walking_duration_{d}_source"] = {str(k): v for k, v in
                                                  Counter(r[f"duration_{d}_source"] for r in walking).items()}
    report = {"rules": "Phase 1 - Purpose Definition/field-review.md, D7-D11",
              "parameters": {"paved_min_known_share": PAVED_MIN_KNOWN, "stroller": STROLLER, "wheelchair": WHEELCHAIR,
                             "duration": {"km_h": KMH, "ascent_m_h": UP_MH, "descent_m_h": DOWN_MH,
                                          "categories": ESTIMATED_CATEGORIES}},
              "duration_validation": validation, "counts": counts}
    json.dump(out, open(ENT / "routes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(report, open(ENT / "derived_validation.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps({"counts": counts, "duration_validation": validation}, indent=1))


if __name__ == "__main__":
    main()
