"""Language Definition (Phase 2): translate into English the names that WE generated for unnamed objects.

The cleaning scripts build a label for the objects that have no name in OSM, in the form "<Label> – <municipality>"
(e.g. "Punto panoramico – Pergine Valsugana", "Parcheggio – Arco"); the trailheads are "Partenza – <place>" or
"Partenza sentieri – <municipality>". This step translates the label (decision L15 in
`Phase 2 - Language Definition/decisions.md`): "Viewpoint – Pergine Valsugana", "Car park – Arco", "Trailhead – <place>".

Only the generated names are touched. The field `name_source` is no longer in `data/entities/`, so a generated name is
recognised by its form: exactly "<Italian label> – <right part>", where the label is one of the labels of the cleaning
scripts and the right part is the name of a municipality (or "Trentino"). The real names (OSM) are kept as they are:
they are names of the instances, not terms of the language. The check on the previous files found no real name with that
form (see `decisions.md`).

The script can be run again (an English label is not in the table). Run by run_all.py just before rename_fields.py.
"""
import json
from pathlib import Path

ENT = Path(__file__).resolve().parent.parent / "data" / "entities"

LABELS = {  # Italian label of the cleaning scripts -> English
    # huts and natural landmarks (clean_huts_landmarks.py)
    "Rifugio": "Alpine hut", "Bivacco": "Bivouac", "Riparo": "Emergency shelter", "Cima senza nome": "Unnamed peak",
    "Sella": "Saddle", "Punto panoramico": "Viewpoint", "Cascata": "Waterfall", "Grotta": "Cave entrance",
    "Parete rocciosa": "Cliff", "Attrazione": "Attraction",
    # services and historic points (clean_mixed_pois.py)
    "Fontanella": "Drinking water point", "Fontana": "Fountain", "Cartello": "Guidepost", "Ufficio turistico": "Tourist office",
    "Area di sosta": "Rest area", "Capitello": "Wayside shrine", "Croce": "Wayside cross", "Memoriale": "Memorial",
    "Monumento": "Monument", "Rudere": "Ruins", "Castello": "Castle", "Forte": "Fort", "Sito archeologico": "Archaeological site",
    "Miniera": "Mine", "Resto militare": "Military remains", "Cippo di confine": "Boundary stone",
    "Luogo di culto": "Place of worship", "Cimitero": "Cemetery", "Opera d'arte": "Artwork", "Museo": "Museum",
    "Calchera": "Lime kiln", "Pietra miliare": "Milestone", "Tomba": "Tomb", "Punto storico": "Historic site",
    # accommodations (clean_accommodations.py)
    "Affittacamere": "Guest house", "Agriturismo": "Farm stay", "Appartamenti": "Apartments", "Campeggio": "Campsite",
    "Ostello": "Hostel",
    # food and drink (clean_amenities.py): Bar, Fast food, Pub, Hotel, Chalet, Motel, B&B are the same in English
    "Ristorante": "Restaurant", "Caffè": "Café",
    # public transport and car parks (clean_public_transport.py, clean_parking.py)
    "Fermata bus": "Bus stop", "Autostazione": "Bus station", "Stazione": "Station", "Funicolare": "Funicular station",
    "Stazione impianto": "Lift station", "Impianto": "Lift", "Parcheggio": "Car park",
}
TRAILHEAD_PREFIXES = {"Partenza sentieri": "Trailhead", "Partenza": "Trailhead"}   # build_trailheads.py
SEP = " – "


def translate(name, municipalities, table):
    parts = name.split(SEP, 1)
    if len(parts) == 2 and parts[0] in table and (table is TRAILHEAD_PREFIXES or parts[1] in municipalities):
        return table[parts[0]] + SEP + parts[1]
    return name


def main():
    municipalities = {m["name"] for m in json.load(open(ENT / "municipalities.json", encoding="utf-8"))} | {"Trentino"}
    for f in ("landmarks", "hospitality", "facilities", "transport", "trailheads"):
        path = ENT / f"{f}.json"
        rows = json.load(open(path, encoding="utf-8"))
        table = TRAILHEAD_PREFIXES if f == "trailheads" else LABELS
        n = 0
        for r in rows:
            new = translate(r["name"], municipalities, table)
            if new != r["name"]:
                r["name"], n = new, n + 1
        json.dump(rows, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{f:14} {len(rows):6} entities, names translated: {n}")


if __name__ == "__main__":
    main()
