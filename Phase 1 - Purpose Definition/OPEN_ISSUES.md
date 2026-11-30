# Open issues (Phase 1)

Questions still open. The solved ones, and every decision taken, are in `decisions.md`. Issue numbers are kept from the first version of this list.

| # | Issue | File | Status | Possible fix |
|---|---|---|---|---|
| 6 | **Trailheads** (earlier decision: no trailhead entity, option C) | `data/clean/unused_sources.md` | **decision changed**: option B/T2 — a `Trailhead` entity derived from the start and end points of the routes (merged within a radius), linked to the routes, to the public car parks within 300 m and (radii to be fixed) to the nearest stops and huts. The 3 OSM `highway=trailhead` nodes are merged in. Plan to be approved | plan to be approved |
| 8 | **Car parks**: `data/raw/parking.json` (10,857) exported and described (`data/raw/parking.md`), **not cleaned yet** | `data/raw/parking.md` | **decided** (to be implemented): keep only the public ones (`access` = yes / permissive / not stated: 7,024) as Facility `category = parking`; those within 300 m of the start or end of a route are the parking of the trailheads (issue 6). Open sub-choices: which fields (`fee`, `capacity`) and whether to exclude street-side/lane parking (−1,466) | cleaning plan to be approved |
| 10 | **Remaining field choices** | `data/entities/SCHEMA.md` | open | `routes.mtb_scale`: derivation rule from the segments (options A/B/C in `decisions.md`, "Open"); `facilities.on_kept_route`: keep or drop | rules to agree with the team |
