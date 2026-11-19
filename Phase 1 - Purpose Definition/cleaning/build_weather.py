"""Build the weather entity files from the cache of fetch_weather.py:

  data/entities/weather_points.json        one row per municipality: the point (centre + representative elevation)
  data/entities/weather_observations.json  one row per municipality and day (daily values + derived flags)
  data/entities/weather_manifest.json      period, source, run date, thresholds, counts

Derived flags (dry, good_weather, snow, frost): rules and thresholds in weather_rules.py, documented in
data/entities/weather.md. `null` = an input of the rule is missing. The first PRELOAD_DAYS days of the cache are used only
for `precip_prev3_mm` and are not in the output.

Checks (the script stops if one fails): all municipalities present with the same, gap-free period.
Usage: build_weather.py [--partial] [--out DIR]   (--partial/--out are for tests on a few municipalities)
"""
import datetime as dt
import json
import sys
from pathlib import Path

import weather_rules as R
from fetch_dem import ENT
from fetch_weather import PRELOAD_DAYS, RAW, START, URL, WX, load_cache

SOURCE = "Open-Meteo Historical Forecast API (CC BY 4.0), https://open-meteo.com"


def num(x, nd=3):
    return None if x is None else round(x, nd)


def main():
    args = sys.argv[1:]
    partial = "--partial" in args
    out = Path(args[args.index("--out") + 1]) if "--out" in args else ENT
    out.mkdir(parents=True, exist_ok=True)

    muni = json.load(open(ENT / "municipalities.json", encoding="utf-8"))
    points, obs = [], []
    period = None
    for m in muni:
        c = load_cache(m["id"])
        if c is None:
            if partial:
                continue
            sys.exit(f"no weather cache for {m['name']} ({m['id']}): run fetch_weather.py")
        days = sorted(c["daily"])
        d0, d1 = dt.date.fromisoformat(days[0]), dt.date.fromisoformat(days[-1])
        if (d1 - d0).days + 1 != len(days):
            sys.exit(f"{m['name']}: gaps in the daily series")
        if period is None:
            period = (days[0], days[-1])
        elif period != (days[0], days[-1]):
            sys.exit(f"{m['name']}: period {days[0]}..{days[-1]} differs from the others {period}")
        pid = f"weather_point/{m['id']}"
        points.append({
            "id": pid, "name": f"Weather point – {m['name']}", "category": "municipality_point",
            "municipality_istat": m["id"], "lat": c["lat"], "lon": c["lon"],
            "ele_m": c["elevation_m"],
        })
        for i, day in enumerate(days):
            if day < START:
                continue
            v = c["daily"][day]
            prev = [c["daily"][days[i - k]]["precipitation_sum"] if i - k >= 0 else None
                    for k in range(1, R.PREV_DAYS + 1)]
            prev3 = None if any(p is None for p in prev) else sum(prev)
            sun = v["sunshine_duration"]
            ratio = None if sun is None or not v["daylight_duration"] else sun / v["daylight_duration"]
            row = {
                "weather_code": v["weather_code"], "temp_max_c": v["temperature_2m_max"],
                "temp_min_c": v["temperature_2m_min"], "precipitation_mm": v["precipitation_sum"],
                "snowfall_cm": v["snowfall_sum"], "snow_depth_max_m": v["snow_depth_max"],
                "sunshine_ratio": num(ratio),
            }
            flags = R.derive(row, prev3)
            obs.append({
                "id": f"weather_obs/{m['id']}_{day}", "name": f"Weather – {m['name']} – {day}",
                "category": "daily_observation", "weather_point_id": pid, "municipality_istat": m["id"], "date": day,
                "weather_code": v["weather_code"], "temp_max_c": v["temperature_2m_max"],
                "temp_min_c": v["temperature_2m_min"], "precipitation_mm": v["precipitation_sum"],
                "snowfall_cm": v["snowfall_sum"], "sunshine_h": num(None if sun is None else sun / 3600, 2),
                "sunshine_ratio": num(ratio), "snow_depth_max_m": num(v["snow_depth_max"]),
                "precip_prev3_mm": num(prev3, 1), **flags,
            })

    if not partial and len(points) != len(muni):
        sys.exit("not all the municipalities have weather points")
    ids = [o["id"] for o in obs]
    if len(ids) != len(set(ids)):
        sys.exit("duplicate observation ids")

    json.dump(points, open(out / "weather_points.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(out / "weather_observations.json", "w", encoding="utf-8") as f:   # one row per line: compact, diff-friendly
        f.write("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in obs) + "\n]\n")

    log = json.load(open(WX / "fetch_log.json")) if (WX / "fetch_log.json").exists() else {}
    flag_stats = {k: {"true": sum(o[k] is True for o in obs), "false": sum(o[k] is False for o in obs),
                      "null": sum(o[k] is None for o in obs)} for k in ("dry", "good_weather", "snow", "frost")}
    manifest = {
        "source": SOURCE, "api": URL, "api_note": "archived model runs (historical forecast), taken as true; Open-Meteo "
        "chooses the model by date (best_match); not a measurement, not a reanalysis",
        "timezone": "Europe/Rome", "period_start": START, "period_end": period[1] if period else None,
        "preload_days_for_prev3": PRELOAD_DAYS, "fetched_on": log.get("run_date"),
        "weather_points": len(points), "observations": len(obs), "flags": flag_stats,
        "rules": "weather_rules.py (R2)", "thresholds": R.THRESHOLDS,
        "elevation_source": "dem_median_polygon: `ele_m` of weather_points = median of the Copernicus DEM GLO-30 inside the municipality; "
        "passed to the API as `elevation`, it corrects the temperature only (not precipitation or snow depth)",
        "note": "source, elevation source and licence are the same for every row of weather_points / weather_observations, "
        "so they are written here once instead of in every row",
    }
    json.dump(manifest, open(out / "weather_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"weather_points {len(points)}, weather_observations {len(obs)}, period {START}..{period[1] if period else None}")
    print("flags:", flag_stats)


if __name__ == "__main__":
    main()
