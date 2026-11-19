"""Download the daily weather of every municipality from Open-Meteo, from 2024-11-01 to today (the day of the run).

Source: Open-Meteo Historical Forecast API (https://open-meteo.com, CC BY 4.0), archived runs of the weather models.
One source for the whole period, taken as true (no reanalysis, no merging of sources): it is a model product, not
a measurement (see data/entities/weather.md). No API key; free for non-commercial use.

One point per municipality: the centre of the municipality (`lat`/`lon` of municipalities.json) at a representative
elevation = median of the Copernicus DEM inside the municipality polygon (passed as `elevation`: Open-Meteo corrects only
the temperature with it; precipitation and snow depth stay those of the model grid cell).

Incremental and resumable: the raw series are cached in data/weather/raw/<istat>.json (compact, one file per
municipality). A run downloads only the days that are missing (plus the last REFRESH_DAYS already stored, which are
refreshed) and saves after every batch, so it can be interrupted and restarted. The cache is in .gitignore
(re-downloadable); the entity files built from it are in data/entities/.

Usage:  fetch_weather.py [--end YYYY-MM-DD] [--only Name1,Name2]   (--only is for tests: build_weather.py needs all 166)
"""
import datetime as dt
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import rasterio
import shapely
from rasterio.merge import merge
from shapely.geometry import shape

from fetch_dem import ENT, tile_paths

HERE = Path(__file__).resolve().parent
WX = HERE.parent / "data" / "weather"
RAW = WX / "raw"

START = "2024-11-01"            # first day of the dataset
PRELOAD_DAYS = 3                # extra days before START, only to compute `dry` (precipitation of D-3..D-1)
REFRESH_DAYS = 3                # days already stored that are downloaded again at every run
URL = "https://historical-forecast-api.open-meteo.com/v1/forecast"
TIMEZONE = "Europe/Rome"
DAILY = ["weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_sum", "snowfall_sum",
         "sunshine_duration", "daylight_duration"]
HOURLY = ["snow_depth"]         # not available as daily value: the daily maximum is computed here
BATCH = 10                      # municipalities per request
CHUNK_DAYS = 400                # days per request
USER_AGENT = "kg-trentino-hikes-university-project"


def municipality_elevations():
    """representative elevation (m) of every municipality: median of the DEM over a regular grid inside the polygon"""
    srcs = [rasterio.open(p) for p in tile_paths()]
    dem, tr = merge(srcs)
    dem = dem[0]
    for s in srcs:
        s.close()
    x0, y0, res = tr.c, tr.f, tr.a
    out = {}
    for ft in json.load(open(ENT / "municipalities_boundaries.geojson", encoding="utf-8"))["features"]:
        g = shape(ft["geometry"])
        minx, miny, maxx, maxy = g.bounds
        step = min(0.002, math.sqrt(g.area / 400))              # about 200 m, finer for tiny municipalities
        xs, ys = np.meshgrid(np.arange(minx + step / 2, maxx, step), np.arange(miny + step / 2, maxy, step))
        xs, ys = xs.ravel(), ys.ravel()
        keep = shapely.contains_xy(g, xs, ys)
        xs, ys = xs[keep], ys[keep]
        if len(xs) == 0:
            c = g.representative_point()
            xs, ys = np.array([c.x]), np.array([c.y])
        col = np.clip(np.floor((xs - x0) / res).astype(int), 0, dem.shape[1] - 1)
        row = np.clip(np.floor((y0 - ys) / res).astype(int), 0, dem.shape[0] - 1)
        z = dem[row, col].astype("float64")
        z = z[z > -1000]
        out[ft["properties"]["id"]] = int(round(float(np.median(z)))) if len(z) else None
    return out


def api(params):
    """GET with retries; a rate-limit answer waits and retries, the daily limit stops the run (the cache is kept)"""
    waits = [70, 300, 900, 1800, 3700]
    for attempt in range(len(waits) + 1):
        req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(params), headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.load(r)
            return data if isinstance(data, list) else [data]
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429:
                if "daily" in body.lower():
                    sys.exit(f"Open-Meteo daily limit reached: rerun tomorrow (the cache is kept). {body[:200]}")
                if attempt < len(waits):
                    print(f"  rate limit ({body[:80]}), waiting {waits[attempt]} s", flush=True)
                    time.sleep(waits[attempt])
                    continue
            sys.exit(f"Open-Meteo error {e.code}: {body[:300]}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(10 * (attempt + 1))
                continue
            sys.exit(f"network error: {e}")
    sys.exit("too many failed attempts")


def parse(res):
    """one location of the answer -> {date: {values}}; snow depth = maximum of the hours of the day"""
    d, h = res["daily"], res["hourly"]
    snow = {}
    for t, v in zip(h["time"], h["snow_depth"]):
        if v is not None:
            snow[t[:10]] = max(snow.get(t[:10], v), v)
    out = {}
    for i, day in enumerate(d["time"]):
        out[day] = {k: d[k][i] for k in DAILY}
        out[day]["snow_depth_max"] = snow.get(day)
    return out


def load_cache(istat):
    p = RAW / f"{istat}.json"
    return json.load(open(p, encoding="utf-8")) if p.exists() else None


def save_cache(c):
    RAW.mkdir(parents=True, exist_ok=True)
    json.dump(c, open(RAW / f"{c['istat']}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def main():
    args = sys.argv[1:]
    end = dt.date.fromisoformat(args[args.index("--end") + 1]) if "--end" in args else dt.date.today()
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    first = dt.date.fromisoformat(START) - dt.timedelta(days=PRELOAD_DAYS)

    muni = json.load(open(ENT / "municipalities.json", encoding="utf-8"))
    elev = municipality_elevations()
    todo = {}                                           # download start date -> list of caches
    caches = {}
    for m in muni:
        if only and m["name"] not in only:
            continue
        c = load_cache(m["id"])
        point = {"lat": m["lat"], "lon": m["lon"], "elevation_m": elev[m["id"]]}
        if c is None or any(c[k] != v for k, v in point.items()):   # new municipality, or its point changed
            c = {"istat": m["id"], "name": m["name"], **point, "daily": {}}
        caches[m["id"]] = c
        last = max(c["daily"]) if c["daily"] else None
        if last is not None and dt.date.fromisoformat(last) >= end:
            continue
        s = first if last is None else max(first, dt.date.fromisoformat(last) - dt.timedelta(days=REFRESH_DAYS))
        todo.setdefault(s, []).append(c)

    n_req = 0
    for s, group in sorted(todo.items()):
        for b in range(0, len(group), BATCH):
            batch = group[b:b + BATCH]
            d0 = s
            while d0 <= end:
                d1 = min(d0 + dt.timedelta(days=CHUNK_DAYS - 1), end)
                res = api({"latitude": ",".join(f"{c['lat']:.5f}" for c in batch),
                           "longitude": ",".join(f"{c['lon']:.5f}" for c in batch),
                           "elevation": ",".join(str(c["elevation_m"]) for c in batch),
                           "start_date": d0.isoformat(), "end_date": d1.isoformat(),
                           "daily": ",".join(DAILY), "hourly": ",".join(HOURLY), "timezone": TIMEZONE})
                if len(res) != len(batch):
                    sys.exit(f"answer has {len(res)} locations, expected {len(batch)}")
                for c, r in zip(batch, res):
                    c["daily"].update(parse(r))
                n_req += 1
                print(f"  {d0} .. {d1}: {len(batch)} municipalities ({batch[0]['name']} ...)", flush=True)
                d0 = d1 + dt.timedelta(days=1)
                time.sleep(1)
            for c in batch:
                save_cache(c)
    for c in caches.values():                           # municipalities already complete are saved too (new point data)
        if not (RAW / f"{c['istat']}.json").exists():
            save_cache(c)

    nulls = {}
    for c in caches.values():
        for v in c["daily"].values():
            for k, x in v.items():
                nulls[k] = nulls.get(k, 0) + (x is None)
    WX.mkdir(parents=True, exist_ok=True)
    log = {"run_date": dt.date.today().isoformat(), "end_requested": end.isoformat(), "requests": n_req,
           "municipalities": len(caches)}
    json.dump(log, open(WX / "fetch_log.json", "w"), indent=1)
    print(f"{len(caches)} municipalities, {n_req} requests, missing values per variable: {nulls}")


if __name__ == "__main__":
    main()
