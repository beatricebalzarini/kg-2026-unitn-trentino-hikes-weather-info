# Trentino hikes and weather – Knowledge Graph

Knowledge Graph project (Knowledge Graphs course, University of Trento, 2026), built with the iTelos methodology. It helps people choose a hike in Trentino: routes with their difficulty, elevation, surface and accessibility, what is found along them (landmarks, huts and restaurants, public transport), and the weather of the area on a given day.

**Sources**: OpenStreetMap (ODbL), Open-Meteo Historical Forecast API (CC BY 4.0), Copernicus DEM GLO-30.

## Repository structure
The structure follows the course template: one folder per iTelos phase, plus metadata, evaluation and documentation.

| Folder | Content |
|---|---|
| `Phase 1 - Purpose Definition/` | data gathering and cleaning: raw exports, scripts, cleaned data, the entity files of the KG, ER model, decision log. Start from its `README.md` |
| `Phase 2 - Language Definition/` | Phase 2 material (not started) |
| `Phase 3 - Knowledge Definition/` | Phase 3 material (not started) |
| `Phase 4 - Entity Definition/` | Phase 4 material (not started) |
| `Metadata/` | metadata of the resources, for the data catalogues |
| `Evaluation/` | material of the evaluation of the results |
| `Documentation/` | report template; the report and the slides |

Inside Phase 1:

| What | Where |
|---|---|
| Guide to the folder | `README.md` |
| Raw OSM exports and their descriptions | `data/raw/` |
| Scripts (entry point `run_all.py`) | `cleaning/` |
| Cleaned files, one `.md` each | `data/clean/` |
| **Entity files of the KG** (one per entity type) and their schema | `data/entities/`, `data/entities/SCHEMA.md` |
| ER model | `ER-model.md`, `ER-diagram.mmd` |
| Decisions and open questions | `decisions.md`, `OPEN_ISSUES.md` |

## How to rebuild the data
From the repository root:

```
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python "Phase 1 - Purpose Definition/cleaning/run_all.py"
```

The first run downloads the elevation model (about 250 MB) and the weather data (slow, because of the limits of the free API); both are cached and not stored in git.

## Licence
Code: Apache License 2.0 (`LICENSE`). Data: OSM data © OpenStreetMap contributors (ODbL); weather data by Open-Meteo.com (CC BY 4.0); elevation from the Copernicus DEM GLO-30 (© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA).
