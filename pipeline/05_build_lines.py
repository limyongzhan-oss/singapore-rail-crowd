"""Build docs/data/lines.json: MRT/LRT track shapes and line colours for the map.

Shapes: OpenStreetMap route relations via the Overpass API (ODbL).
Colours: stroke colours read from LTA's official system map PDF
(SM_EN_(Ver210726)_CCL6.pdf on lta.gov.sg).

Usage: python 05_build_lines.py [saved_overpass_response.json]
"""
import json
import sys

import requests

from config import DOCS_DATA

# OSM route `ref` -> (id, name, LTA map colour, station-code prefixes). Draw order: LRT first.
LINES = {
    "BPLRT": ("BP", "Bukit Panjang LRT", "#718473", ["BP"]),
    "SKLRT": ("SK", "Sengkang LRT", "#718473", ["SE", "SW", "STC"]),
    "PGLRT": ("PG", "Punggol LRT", "#718473", ["PE", "PW", "PTC"]),
    "NSL": ("NS", "North-South Line", "#e1261c", ["NS"]),
    "EWL": ("EW", "East-West Line", "#00953b", ["EW", "CG"]),
    "NEL": ("NE", "North East Line", "#9e28b5", ["NE"]),
    "CCL": ("CC", "Circle Line", "#ff9f19", ["CC", "CE"]),
    "DTL": ("DT", "Downtown Line", "#0056b8", ["DT"]),
    "TEL": ("TE", "Thomson-East Coast Line", "#9d5a18", ["TE"]),
}
SERVERS = ["https://overpass-api.de/api/interpreter",
           "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
QUERY = """
[out:json][timeout:150];
area["ISO3166-1"="SG"][admin_level=2]->.sg;
relation["route"~"^(subway|light_rail|monorail)$"](area.sg);
out geom;
"""


def fetch() -> dict:
    for url in SERVERS * 2:
        try:
            r = requests.post(url, data={"data": QUERY},
                              headers={"User-Agent": "sg-rail-portfolio/0.1"}, timeout=170)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            print(f"  ! {url}: {type(e).__name__}")
    sys.exit("all Overpass servers failed")


def main() -> None:
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            osm = json.load(f)
    else:
        osm = fetch()
    ways = {ref: {} for ref in LINES}
    for rel in osm["elements"]:
        ref = rel.get("tags", {}).get("ref")
        if ref not in LINES:        # Sentosa Express, Skytrain, unopened Jurong Region Line
            continue
        for m in rel["members"]:    # track ways only; platforms and stops carry a role
            if m["type"] == "way" and not m.get("role") and m.get("geometry"):
                ways[ref][m["ref"]] = [[round(p["lat"], 5), round(p["lon"], 5)] for p in m["geometry"]]
    missing = [ref for ref, w in ways.items() if not w]
    if missing:
        sys.exit(f"no track geometry for {missing}")
    out = [{"id": i, "name": n, "color": c, "prefixes": p, "paths": list(ways[ref].values())}
           for ref, (i, n, c, p) in LINES.items()]
    path = DOCS_DATA / "lines.json"
    path.write_text(json.dumps({"lines": out}, separators=(",", ":")))
    for ref, w in ways.items():
        print(f"{ref:6s} {len(w):4d} track segments")
    print(f"wrote {path} ({path.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
