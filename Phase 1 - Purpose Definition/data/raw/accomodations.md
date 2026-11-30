### Dataset Metadata & Overview

* **Generator and Version**: Overpass API 0.7.62.4, OSM API version 0.6. The JSON root has `version`, `generator`, `osm3s` and `elements`; only `elements` holds data.


* **Query** (Overpass Turbo):
  ```
  [out:json][timeout:600][maxsize:2147483648];
  area["ISO3166-2"="IT-TN"]->.a;
  nwr["tourism"~"^(camp_site|hostel|guest_house|chalet)$"](area.a);
  out center;
  ```
  Accommodation other than huts (hotels were exported later, `hotels.json`).


* **Geographical Scope**: Accommodation facilities (`tourism=*`) across Trentino; some of them sit on the Lake Garda shore (e.g. Camping Garda, Camping Brione, Punta Lago).


* **Data Structure**: 617 elements of three kinds: 248 `node` (with top-level `lat`/`lon`), 363 `way` (with `nodes`, the list of node ids, and `center`) and 6 `relation` (with `members` and `center`). No `bounds` or full geometry.


* **Types** (`tourism`): `guest_house` 407, `camp_site` 99, `chalet` 94, `hostel` 17. Within `guest_house`, the `guest_house=*` tag gives the subtype (bed_and_breakfast 58, agritourism 35, guest_house 3, hotel 2, apartment 2).


### Mandatory Fields & Explanation

* **`type`**, **`id`**: element kind and OSM id (unique only together with `type`).


* **`tags`**: present in every element. The only tag that is always there is **`tourism`** (the accommodation type).


* **Location**: `lat`/`lon` for nodes; `center.lat`/`center.lon` for ways and relations. A way's `nodes` array only contains ids, not coordinates, so `center` is the only usable position for ways and relations.


### Optional Fields & Explanation

* **`name`**: 567 of 617 (50 elements are unnamed). Some names repeat, e.g. 9 elements called "villaggio - bungalow val Molini".


* **Address** (`addr:street` 309, `addr:housenumber` 304, `addr:city` 283, `addr:postcode` 271, `addr:country` 107, `addr:province` 22, `addr:place`, `addr:hamlet`): partial and inconsistent (province appears both as "TN" and "Trento").


* **Contacts**: `website` 241 and `contact:website` 77, `phone` 202 and `contact:phone` 73, `email` 145 and `contact:email` 73, plus `contact:mobile`, `contact:facebook`, `contact:whatsapp`, `fax`. The same information is split between the plain and the `contact:` keys.


* **Camping services**: `caravans` 87, `tents` 84, `motorhome` 69, `power_supply` 94, `sanitary_dump_station` 37, `shower` 36, `toilets` 34, `drinking_water` 30, `capacity:pitches` 24, `static_caravans`, `cabins`.


* **Rooms and quality**: `stars` 34 (1-5), `rooms` 27, `internet_access` 124, `wheelchair` 56, `dog` 61, `fee` 74, `operator` 55, `ele` 18, `opening_hours` 9.


* **Administrative / noisy tags**: `ref:vatin` 47, `ref:cin` 40 (national accommodation id), `check_date` 40, `source` 27, `building*` (276 elements have `building`, mostly "yes"), plus a few restaurants/hotels with `amenity` (27) and `cuisine` 14.
