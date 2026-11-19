"""Thresholds and rules of the derived weather flags ("R2" rule set). ONE place: change a value here, rerun
build_weather.py (or run_all.py) and the thresholds written in weather_manifest.json follow.

Every value below is a CHOICE of the project, not something that comes from the data: only DRY_MM / GOOD_PRECIP_MM
follow a convention (1 mm = WMO "wet day"). The reasons are in data/entities/weather.md.

Three-valued logic: when an input of a rule is missing the flag is None (= not verified), never silently False;
a rule that is already False/True from the inputs it has is not blocked by a missing one (`all_of` / `any_of`).
"""

# ---- thresholds (choices of the project) ----
DRY_MM = 1.0              # dry: less than 1 mm on the day and on each of the 3 previous days (sum) -- WMO wet-day convention
GOOD_PRECIP_MM = 1.0      # good weather: less than 1 mm of precipitation ...
GOOD_SUN_RATIO = 0.6      # ... and at least 60% of the daylight with sun (arbitrary)
SNOW_DEPTH_M = 0.02       # snow on the ground: at least 2 cm (arbitrary)
SNOWFALL_CM = 0.5         # snow: or at least 0.5 cm of snowfall in the day (arbitrary: filters model noise)
FROST_TMIN_C = 0.0        # frost: minimum temperature below 0 degrees C (physical limit of freezing)
PREV_DAYS = 3             # days before D considered for `dry` (D-3 .. D-1) (arbitrary)
# WMO weather codes that exclude `good_weather` even without rain: fog, thunderstorm, snow
BAD_CODES = {45, 48, 95, 96, 99, 71, 73, 75, 77, 85, 86}

THRESHOLDS = {
    "DRY_MM": DRY_MM, "GOOD_PRECIP_MM": GOOD_PRECIP_MM, "GOOD_SUN_RATIO": GOOD_SUN_RATIO,
    "SNOW_DEPTH_M": SNOW_DEPTH_M, "SNOWFALL_CM": SNOWFALL_CM, "FROST_TMIN_C": FROST_TMIN_C,
    "PREV_DAYS": PREV_DAYS, "BAD_CODES": sorted(BAD_CODES),
}


def all_of(*vals):
    """AND with None = unknown: any False -> False; else any None -> None; else True"""
    if any(v is False for v in vals):
        return False
    if any(v is None for v in vals):
        return None
    return True


def any_of(*vals):
    """OR with None = unknown: any True -> True; else any None -> None; else False"""
    if any(v is True for v in vals):
        return True
    if any(v is None for v in vals):
        return None
    return False


def lt(a, b):
    return None if a is None else a < b


def ge(a, b):
    return None if a is None else a >= b


def derive(day, precip_prev):
    """day: dict of the daily values (precipitation_mm, snowfall_cm, snow_depth_max_m, temp_min_c, sunshine_ratio,
    weather_code); precip_prev: sum of the precipitation of D-3..D-1 (None if one of them is missing).
    Returns dict(dry, good_weather, snow, frost)."""
    snow_on_ground = ge(day["snow_depth_max_m"], SNOW_DEPTH_M)
    snow = any_of(snow_on_ground, ge(day["snowfall_cm"], SNOWFALL_CM))
    dry = all_of(lt(day["precipitation_mm"], DRY_MM), lt(precip_prev, DRY_MM),
                 None if snow_on_ground is None else not snow_on_ground)
    code = day["weather_code"]
    good = all_of(lt(day["precipitation_mm"], GOOD_PRECIP_MM), ge(day["sunshine_ratio"], GOOD_SUN_RATIO),
                  None if code is None else int(code) not in BAD_CODES)
    frost = lt(day["temp_min_c"], FROST_TMIN_C)
    return {"dry": dry, "good_weather": good, "snow": snow, "frost": frost}
