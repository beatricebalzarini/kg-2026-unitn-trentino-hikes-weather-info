### Dataset Metadata & Overview

* **Generator and Version**: Overpass API 0.7.62.4, OSM API version 0.6. The JSON root has `version`, `generator`, `osm3s` and `elements`; only `elements` holds data.


* **Query** (Overpass Turbo):
  ```
  [out:json][timeout:600][maxsize:2147483648];
  area["ISO3166-2"="IT-TN"]->.a;
  rel["route"="hiking"](area.a);
  way(r);
  out tags;
  ```
  Segments of the hiking routes, with their tags (surface, smoothness, sac_scale, incline). Tags only: the geometry is in the route relations of `trails.json`, joined by way id.


* **Geographical Scope**: General set of paths, tracks and roads of Trentino used for hiking, as OSM `way` objects.


* **Data Structure**: 26507 `way` elements, only `id`, `type` and `tags` (no `geometry`, `bounds`, `center` or `nodes`). One way has no tags.


* **Types** (`highway`): `path` 9806, `track` 7390, `unclassified` 2568, `residential` 2237, `tertiary` 1006, `footway` 855, `service` 746, `secondary` 554, `cycleway` 349, `primary` 319, `steps` 312, `pedestrian` 158, `via_ferrata` 148, none 21.


### Mandatory Fields & Explanation

* **`type`**, **`id`**: element kind and OSM id.


* **`tags`**: present in all but one element; `highway` is set in 26486.


### Optional Fields & Explanation

* **Surface and quality**: `surface` 15922, `tracktype` 6304, `smoothness` 2131, `width` 2133, `incline` 2017, `trail_visibility` 3987.


* **Hiking difficulty**: `sac_scale` 8398 (mountain_hiking 4442, hiking 2717, demanding_mountain_hiking 854, alpine_hiking 234, ...).


* **Access**: `bicycle` 5173, `foot` 5033, `horse` 1958, `motor_vehicle` 2228, `mtb:scale` 4565, `mtb:scale:uphill` 1594, `emergency` 950, `forestry` 941, `designation` (forest road types).


* **Roads**: `ref` 1627 (SP31, SS241, ...), `maxspeed` 1051, `lanes` 1349, `oneway` 1022, `lit` 3063, `bridge` 1351, `tunnel` 235, `sidewalk`, `service`.


* **Winter**: `piste:type` (nordic 116, downhill 39, hike 20, sled 11, ...).


* **Names and sources**: `name` 8318 (many repeated, "Ciclovia della Valsugana" 64), `source` 1629 ("SAT;survey:CAI", "www.sat.tn.it", ...).
