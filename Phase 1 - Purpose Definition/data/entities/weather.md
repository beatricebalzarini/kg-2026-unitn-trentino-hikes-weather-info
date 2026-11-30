# Weather data (Open-Meteo, one point per municipality)

- **Scripts**: `cleaning/fetch_weather.py` (download, incremental), `cleaning/build_weather.py` (entity files and derived flags), `cleaning/weather_rules.py` (all thresholds). Steps of `run_all.py` after `enrich_dem.py`.
- **Source**: Open-Meteo **Historical Forecast API** (`historical-forecast-api.open-meteo.com`), CC BY 4.0, no key, free for non-commercial use. Attribution: "Weather data by Open-Meteo.com".
- **Files**: `weather_points.json` (one row per municipality), `weather_observations.json` (one row per municipality and day), `weather_manifest.json` (period, source, run date, thresholds, counts). Fields in `SCHEMA.md`.
- **Period**: 2024-11-01 → the day the script is run (end date and run date in the manifest). The 3 days before the start are downloaded only to compute `precip_prev3_mm` and are not in the output.
- **Raw cache**: `data/weather/raw/<istat>.json` (in `.gitignore`: it can be downloaded again).

## Why
CQ17 (not wet), CQ18 (snow) and CQ19 (temperature of an area in a past period; the persona who asks for January 2026) need weather values by place and day (final numbering of the report; the question on good weather on a given day was removed, since it needs a forecast). Weather was left out of the first ER model (see `ER-model.md`); it enters as two entity types, `WeatherPoint` and `WeatherObservation`, linked to the `Municipality`.

## Decisions (with the reasons)
| # | Decision | Reason / alternative discarded |
|---|---|---|
| 1 | **Source: Historical Forecast API alone**, the data are taken as true | It covers the whole period with **no missing value** (749 days × 3 test municipalities, every variable, today included) and no merging of sources. Discarded: ERA5/ERA5-Land reanalysis (stops about 6 days before today: the last days would be empty, `era5_land` has no daily precipitation or sunshine); `ecmwf_ifs` alone (temperature missing until 2025-09-29, snow depth until 2025-10-03); ERA5 + `ecmwf_ifs` to fill the last days (two sources in one series) |
| 2 | **One point per municipality**: the centre (`lat`/`lon` of `municipalities.json`) | The Province has 166 municipalities and the ER model has `Municipality`: weather is reached through the municipality of a route. Discarded: a grid with elevation bands (498 series, fake data where the band does not exist) |
| 3 | **Elevation of the point = median of the Copernicus DEM inside the municipality polygon** (sampled on a ~200 m grid), passed to the API as `elevation` | A municipality can span 1000 m or more of elevation. Examples: Trento 552 m (the town is at ~200 m), Ala 955 m, Canazei 2147 m (the village is at ~1450 m): the value represents the territory (where the routes are), not the village |
| 4 | **Daily values**; snow depth = **maximum of the 24 hourly values** of the day (the API has no daily snow depth) | The CQs ask for a day |
| 5 | **Wind left out** | Decision of the project (not needed by the CQs now) |
| 6 | **Rule set "R2"**: the three flags of the first script, corrected, plus `frost` | See below |
| 7 | Source, licence and elevation source written **once** in `weather_manifest.json`, not in every row | They are the same for every row |
| 8 | `null` = a rule input is missing; never replaced with `false` | Same principle as the other entities (null = not verified) |

## Derived flags (rules in `cleaning/weather_rules.py`)
Daily rules. A flag is `null` if an input is missing and the rule cannot be decided from the others.

| Flag | CQ | Rule |
|---|---|---|
| `dry` | 17 | `precipitation_mm` < 1 **and** `precip_prev3_mm` (D-3..D-1) < 1 **and** no snow on the ground (`snow_depth_max_m` < 2 cm) |
| `good_weather` | – | `precipitation_mm` < 1 **and** `sunshine_ratio` ≥ 0.6 **and** `weather_code` not in {45, 48 fog; 95, 96, 99 thunderstorm; 71, 73, 75, 77, 85, 86 snow} |
| `snow` | 18 | `snow_depth_max_m` ≥ 2 cm **or** `snowfall_cm` ≥ 0.5 |
| `frost` | – | `temp_min_c` < 0 °C (ice on the trail) |

### Where each threshold comes from
**Only the first two come from a convention; all the others are arbitrary choices of the project, not derived from the data.** They can be changed in one place (`weather_rules.py`) and the manifest records the values used.

| Threshold | Value | Origin |
|---|---|---|
| `DRY_MM`, `GOOD_PRECIP_MM` | 1 mm | **convention**: WMO "wet day" |
| `FROST_TMIN_C` | 0 °C | **physical limit** (water freezes) |
| `GOOD_SUN_RATIO` | 60% of the daylight | **arbitrary** |
| `SNOW_DEPTH_M` | 2 cm | **arbitrary** |
| `SNOWFALL_CM` | 0.5 cm | **arbitrary**; filters the noise of the model (the first script counted any snowfall > 0) |
| `PREV_DAYS` | 3 days (D-3..D-1) | **arbitrary** (inherited from the first script) |
| `BAD_CODES` | fog, thunderstorm, snow (WMO codes above) | **choice**: weather that is not "good" even without rain |

### What changed from the first script (`new_script.py`, now removed: it is in the git history)
- missing values are `null`, not `false` (before, a missing `snow_depth` became "no snow");
- `snow` no longer fires on any snowfall > 0;
- `dry` also requires no snow on the ground;
- `good_weather` excludes fog, thunderstorms and snow with the WMO code;
- new `frost`.
Discarded alternatives: ordinal levels (dry/damp/wet, none/patchy/covered: the CQs ask yes/no); raw values only, with the rules in the queries (the thresholds would not be visible in the data).

## Limits (to be read before using the data)
1. **Model data, not measurements.** The Historical Forecast API archives the runs of the weather models; Open-Meteo chooses the model by date (`best_match`), so the model can change inside the period. Compared with the ERA5 reanalysis on 3 municipalities (317 days of 2026), the `wet` flag (≥ 1 mm) differs on about 17–21% of the days, and the temperature maximum by 1–2 °C on average.
2. **The elevation corrects the temperature only.** Precipitation, sunshine and snow depth are those of the model grid cell: `snow` is reliable as a trend, not for a specific elevation. For example, Trento (point at 552 m) has snow on almost no day, Canazei (2147 m) on more than half.
3. **The centre of the municipality and the representative elevation are different places** (the village is lower than the median of the territory).
4. **Daily values of today** come from the model run of the day and may change on the next run: the last `REFRESH_DAYS` (3) stored days are downloaded again at every run.
5. **Sunshine** is computed by the model without the shadow of the terrain: `good_weather` is optimistic in narrow valleys.
6. **A route has no weather of its own**: it is linked to the municipalities it crosses (`routes.municipalities_istat`). Agreed query rules (`decisions.md` D11): not wet = `dry` true in all of them; snowy = `snow` true in at least one. The relation `hasWeather` is built in Phase 4.

## How it is run
- `run_all.py` runs `fetch_weather.py` and `build_weather.py` before `schema_report.py`.
- **Incremental**: if the cache is complete up to today the script makes no request; otherwise it downloads the missing days (plus the last 3). Resumable: the cache is saved after every batch.
- **Request limits** of the free API (10,000 weighted calls per day, 5,000 per hour): the script waits and retries on a rate-limit answer, and stops without losing the cache if the daily limit is reached (rerun the day after). Requests: 10 municipalities × up to 400 days each.
- **The output changes with the date of the run** (new days are added): `last_run_hashes.json` for the weather files is not comparable between two runs on different days.
- The two big files: `weather_observations.json` has one row per line (compact, easier to compare in git); it is about 60 MB.

## Result (run of 2026-11-30)
| | |
|---|---|
| Period | 2024-11-01 → 2026-11-30 (760 days) |
| `weather_points.json` | 166 rows (one per municipality), `ele_m` from 188 to 2426 m |
| `weather_observations.json` | 126,160 rows (166 × 760), 61 MB |
| Missing values | **none**: every variable is filled on every day for every municipality (so no flag is `null`) |
| API requests | first download (2026-11-19): 34; extension to 2026-11-30: 17 |

Days with each flag, over all the rows:

| Flag | true | false |
|---|---|---|
| `dry` | 37,180 (29%) | 88,980 |
| `good_weather` | 72,665 (58%) | 53,495 |
| `snow` | 28,063 (22%) | 98,097 |
| `frost` | 30,620 (24%) | 95,540 |

Two examples that show the effect of the elevation of the point (limit 2 above): **Canazei** (point at 2147 m): `snow` on 432 days of 760, `frost` on 390; **Trento** (point at 552 m): `snow` on 1 day, `frost` on 98.

The extension to 2026-11-30 added 1826 rows and changed 86 rows of 2026-11-19 (the last day of the previous run, downloaded again as in limit 4); no earlier day changed. The values of 2026-11-30, the day of the run, may change at the next one.

Checked: 166 municipalities with the same period and no gaps; ids unique; no `dry` day with rain or snow on the ground; no `good_weather` day with fog, thunderstorm or snow (WMO code).

## Exception to the uniform schema
`weather_points.json` and `weather_observations.json` have no `name_source`, `name_osm`, `wikidata` and `source_dataset` (the labels are generated, there is no OSM object; the source is the same for every row and is in `weather_manifest.json`).
