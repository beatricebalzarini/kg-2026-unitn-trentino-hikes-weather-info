### Dataset Metadata & Overview

* **Generator and Version**: Overpass API 0.7.62.4, OSM API version 0.6. The JSON root has `version`, `generator`, `osm3s` and `elements`; only `elements` holds data.


* **Query** (Overpass Turbo):
  ```
  [out:json][timeout:300][maxsize:1073741824];
  area["ISO3166-2"="IT-TN"]->.a;
  (
    nwr["tourism"~"^(alpine_hut|wilderness_hut|viewpoint)$"](area.a);
    nwr["amenity"="shelter"](area.a);
    nwr["natural"~"^(peak|saddle|cave_entrance)$"](area.a);
    nwr["waterway"="waterfall"](area.a);
  );
  out center;
  ```
  Huts, shelters, viewpoints, peaks, saddles, caves and waterfalls.


* **Geographical Scope**: Mountain huts, shelters and natural/cultural landmarks of Trentino.


* **Data Structure**: 5749 elements: 4674 `node` (with `lat`/`lon`), 1073 `way` (with `nodes` and `center`) and 2 `relation` (with `members` and `center`).


* **Categories** (which tag defines them): `natural` 3252 (peak 1982, saddle 723, cave_entrance 537, cliff 10), `tourism` 1352 (viewpoint 939, alpine_hut 235, wilderness_hut 161, attraction 9, information 6, picnic_site 2), `amenity` 1043 (shelter 971, restaurant 47, bench 19, ...), `waterway=waterfall` 244, `historic` 136 (bunker 80, ruins 25, ...), `man_made` 111.


### Mandatory Fields & Explanation

* **`type`**, **`id`**: element kind and OSM id.


* **`tags`**: present in every element. No single tag is guaranteed: each element has at least one of `natural`, `tourism`, `amenity`, `waterway`, `historic` or `man_made`.


* **Location**: `lat`/`lon` for nodes, `center` for ways and relations.


### Optional Fields & Explanation

* **`name`**: 3567 of 5749 (many caves and shelters are unnamed). `name:it` 119, `name:de` 110, `name:lld` 35, `alt_name` 206, `loc_name` 72.


* **`ele`**: elevation in metres, 2919 elements (mostly peaks and passes). `source:ele` 34 tells where the elevation comes from.


* **Hut details**: `shelter_type` 686, `operator` 120 (mostly SAT, with several spellings), `capacity` 94, `fireplace` 76, `winter_room` 35, `opening_hours` 44, `reservation` 37, `fee` 91, `access` 136, `website` 119, `phone` 88, `email` 64.


* **Peak details**: `summit:cross` 110, `summit:register` 44, `mountain_pass` 362 (on saddles), `height` 35, `start_date` 93 (mainly 1914 for WWI bunkers), `disused:military` 84.


* **Descriptions**: `description` 85, `description:it` 55, `note` 67, `direction` 137.


* **Links and metadata**: `wikidata` 744, `wikipedia` 221, `importance` 44, `source` 192.
