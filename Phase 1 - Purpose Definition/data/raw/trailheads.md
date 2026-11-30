### Dataset Metadata & Overview

* **Generator and Version**: Overpass API 0.7.62.4, OSM API version 0.6. The JSON root has `version`, `generator`, `osm3s` and `elements`; only `elements` holds data.


* **Query** (Overpass Turbo):
  ```
  [out:json][timeout:600][maxsize:2147483648];
  area["ISO3166-2"="IT-TN"]->.a;
  nwr["highway"="trailhead"](area.a);
  out center;
  ```
  Trailheads tagged in OSM.


* **Geographical Scope**: Starting points of trails in Trentino (latitude about 46.01-46.44, longitude about 10.87-11.84).


* **Data Structure**: 3 `node` elements, with `lat`/`lon` and `tags`. It is the smallest dataset.


* **Type**: all have `highway=trailhead`.


### Mandatory Fields & Explanation

* **`type`**, **`id`**, **`lat`**, **`lon`**: always "node", OSM id and coordinates.


* **`tags`**: only `highway=trailhead` is always present.


### Optional Fields & Explanation

* **`name`**: 2 of 3 ("Salita al Maso di Agriconda", "punto di partenza del percorso dei mulini altolinor").


* There are no other tags: no `ele`, `operator`, `ref`, parking or route information.
