### Dataset Metadata & Overview

* **Generator and Version**: Overpass API 0.7.62.4, OSM API version 0.6. The JSON root has `version`, `generator`, `osm3s` and `elements`; only `elements` holds data.


* **Query** (Overpass Turbo):
  ```
  [out:json][timeout:600][maxsize:2147483648];
  area["ISO3166-2"="IT-TN"]->.a;
  (
    node["highway"="bus_stop"](area.a);
    node["public_transport"="platform"](area.a);
    nwr["railway"~"^(station|halt)$"](area.a);
    nwr["public_transport"="station"](area.a);
    nwr["aerialway"="station"](area.a);
    way["aerialway"~"^(cable_car|gondola|chair_lift|mixed_lift)$"](area.a);
  );
  out center;
  ```
  Bus stops, platforms, stations and lifts.


* **Geographical Scope**: Public transport of Trentino: bus stops, railway stations, bus stations and cable cars/lifts, around Trento, the valleys (Val di Fassa, Val di Non) and the Garda area.


* **Data Structure**: 4948 elements: 4624 `node` (with `lat`/`lon`), 322 `way` (with `nodes` and `center`) and 2 `relation` (with `members` and `center`: Rovereto, a `stop_area`, and Cles - Piazza Fiera, a multipolygon).


* **Categories** (`public_transport`): `platform` 4021, `station` 408, `stop_position` 32, `stop_area` 1; 486 elements have none.


* **Bus**: `highway=bus_stop` 4032, `bus=yes` 3266, `amenity=bus_station` 19.


* **Rail**: `railway=station` 54, `railway=halt` 17, `train` 61, network "Ferrovia Trento-Malé-Mezzana" 37.


* **Lifts**: `aerialway` is set on 794 elements: `station` 582, `chair_lift` 139, `gondola` 55, `cable_car` 15.


### Mandatory Fields & Explanation

* **`type`**, **`id`**: element kind and OSM id.


* **`tags`**: always present.


* **Location**: `lat`/`lon` for nodes, `center` for ways and relations.


### Optional Fields & Explanation

* **`name`**: 4470 of 4948 (478 without name, mainly platforms).


* **Operator and network**: `operator` 661 (Trentino Trasporti with many spellings, RFI, ATV, DolomitiBus), `network` 141, `ref` 394, `route_ref` 38.


* **Services at the stop**: `shelter` 2324, `bench` 1620, `bin` 1209, `lit` 1003, `tactile_paving` 1223, `wheelchair` 408, `departures_board` 239, `internet_access` 32.


* **Lifts**: `aerialway:capacity` 153, `aerialway:occupancy` 191, `aerialway:duration` 124, `aerialway:bubble` 68, `aerialway:heating` 49, `aerialway:access` 99, `aerialway:summer:access` 128, `aerialway:station` 65.


* **Other**: `ele` 90, `wikidata` 68, `wikipedia` 55, `building` 93, `oneway` 39, `bicycle` 35, `source` 105, `note` 36, `name:it` 35, `alt_name` 32, `check_date:shelter` 128.
