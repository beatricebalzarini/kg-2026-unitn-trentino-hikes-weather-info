### Dataset Metadata & Overview

* **Generator and Version**: Overpass API 0.7.62.4, OSM API version 0.6. The JSON root has `version`, `generator`, `osm3s` and `elements`; only `elements` holds data.


* **Query** (Overpass Turbo):
  ```
  [out:json][timeout:600][maxsize:2147483648];
  area["ISO3166-2"="IT-TN"]->.a;
  rel["route"~"^(foot|walking)$"](area.a);
  out geom;
  ```
  Walking routes that are not hiking routes (promenades, lakeside walks), considered for the stroller and wheelchair questions. Nothing in the query selects stroller-friendly routes.


* **Geographical Scope**: Stroller-friendly itineraries, mostly near Trento, Andalo and Imèr.


* **Data Structure**: 13 `relation` elements (`route=foot`), each with `bounds` and `members` with `geometry` on the ways. Members: 553 `way` (1 `forward`), 56 `node` (including 1 `start` and 1 `stop`).


* **Networks** (`network`): `lwn` 9 (the other 4 have none).


### Mandatory Fields & Explanation

* **`type`**, **`id`**, **`bounds`**, **`members`**: relation kind, OSM id, bounding box and members.


* **`tags`**: `route` ("foot") and `type` ("route") are always set.


### Optional Fields & Explanation

* **`name`**: 12 of 13.


* **Description**: `description` 2, `from` 2, `to` 2, `roundtrip` 1, `ref` 1 ("SAT O281"), `historic` 1.


* **Operators and links**: `operator` 2, `website` 3, `url` 1, `wikidata` 2, `wikipedia` 2, `network:type` 2.
