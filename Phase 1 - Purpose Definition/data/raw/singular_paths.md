### Dataset Metadata & Overview

* **Generator and Version**: Overpass API 0.7.62.4, OSM API version 0.6. The JSON root has `version`, `generator`, `osm3s` and `elements`; only `elements` holds data.


* **Query** (Overpass Turbo):
  ```
  [out:json][timeout:600][maxsize:2147483648];
  area["ISO3166-2"="IT-TN"]->.a;
  (
    way["highway"="cycleway"](area.a);
    way["highway"~"^(footway|path|pedestrian|track)$"]["wheelchair"~"^(yes|designated|limited)$"](area.a);
    way["highway"~"^(footway|path|pedestrian|track|cycleway)$"]["stroller"="yes"](area.a);
    way["highway"~"^(path|track|cycleway)$"]["mtb:scale"](area.a);
  );
  out tags geom;
  ```
  Single ways that may not belong to any route (cycleways, wheelchair, stroller and MTB paths).


* **Geographical Scope**: Single path/track/cycleway segments of Trentino, as OSM `way` objects.


* **Data Structure**: 11954 `way` elements, each with `bounds` and a `geometry` array of `lat`/`lon` points (on average 25.6 points per way). There are no `nodes` and no `center`.


* **Types** (`highway`): `path` 5357, `track` 3691, `cycleway` 2612, `footway` 276, `pedestrian` 18.


### Mandatory Fields & Explanation

* **`type`**, **`id`**, **`bounds`**, **`geometry`**: element kind, OSM id, bounding box and line geometry.


* **`tags`**: always present, with `highway` always set.


### Optional Fields & Explanation

* **Surface and quality**: `surface` 9224 (ground 2408, asphalt 2329, gravel 1240, compacted 757, dirt 749, ...), `tracktype` 3517, `smoothness` 1856, `width` 2002, `incline` 1711, `trail_visibility` 2378.


* **Hiking difficulty**: `sac_scale` 4429 (hiking 2303, mountain_hiking 1992, demanding_mountain_hiking 104, alpine_hiking 16, ...).


* **Biking**: `mtb:scale` 9024, `mtb:scale:uphill` 2156, `mtb:scale:imba` 174, `bicycle` 5451, `cycleway` 521.


* **Access**: `foot` 5699, `horse` 1714, `motor_vehicle` 1497, `access` 849, `forestry` 866, `emergency` 857, `designation` 774 (forest road types).


* **Names**: `name` 2381 of 11954, `name:de`, `name:it`.


* **Urban tags**: `lit` 2483, `segregated` 1864, `crossing`, `footway=sidewalk|crossing`, `layer`, `bridge` 484, `tunnel` 133, `wheelchair` 644.
