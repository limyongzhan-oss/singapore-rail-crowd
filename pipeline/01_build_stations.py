"""Build data/stations.csv: one row per LTA station node code with lat/lon.

Source: OpenStreetMap via the public Overpass API (no key needed).
OneMap was the first choice but its search API now requires a token.
Map data (c) OpenStreetMap contributors, ODbL.

Matching rule: an LTA node like "NE12/CC13" is split into its line codes;
every OSM station feature whose `ref` contains any of those codes is a
candidate. The station point is the median of candidate centres, and the
script fails loudly if candidates are spread more than MAX_SPREAD_M apart.
"""
import json
import math
import re
import sys

import pandas as pd
import requests

from config import MONTHS, SG_BBOX, STATIONS_CSV, LINE_NAMES, node_csv

OVERPASS = "https://overpass-api.de/api/interpreter"
QUERY = """
[out:json][timeout:120];
area["ISO3166-1"="SG"][admin_level=2]->.sg;
(
  nwr["railway"="station"](area.sg);
  nwr["public_transport"="station"](area.sg);
  nwr["railway"="stop"]["ref"](area.sg);
);
out tags center;
"""
MAX_SPREAD_M = 400


def metres(a, b):
    """Approximate distance in metres between (lat, lon) points (fine at this scale)."""
    dlat = (a[0] - b[0]) * 111_320
    dlon = (a[1] - b[1]) * 111_320 * math.cos(math.radians(a[0]))
    return math.hypot(dlat, dlon)


def fetch_osm() -> pd.DataFrame:
    r = requests.post(OVERPASS, data={"data": QUERY},
                      headers={"User-Agent": "sg-rail-portfolio/0.1"}, timeout=180)
    r.raise_for_status()
    rows = []
    for el in r.json()["elements"]:
        t = el.get("tags", {})
        lat = el.get("lat", el.get("center", {}).get("lat"))
        lon = el.get("lon", el.get("center", {}).get("lon"))
        if not t.get("ref") or lat is None:
            continue
        for code in re.split(r"[;/,]", t["ref"]):
            rows.append({"code": code.strip(), "name": t.get("name"), "lat": lat, "lon": lon})
    return pd.DataFrame(rows)


def main() -> int:
    codes = sorted(set().union(*(pd.read_csv(node_csv(m), usecols=["PT_CODE"]).PT_CODE for m in MONTHS)))
    osm = fetch_osm()
    out, problems = [], []
    for node in codes:
        parts = node.split("/")
        cand = osm[osm.code.isin(parts)]
        if cand.empty:
            problems.append(f"{node}: no OSM match")
            continue
        lat, lon = cand.lat.median(), cand.lon.median()
        spread = max(metres((lat, lon), (r.lat, r.lon)) for r in cand.itertuples())
        if spread > MAX_SPREAD_M:
            problems.append(f"{node}: candidates spread {spread:.0f} m ({sorted(set(cand.name))})")
        name = cand.name.mode().iloc[0]
        lines = sorted({re.match(r"[A-Z]+", p).group() for p in parts})
        out.append({
            "code": node, "name": name, "lat": round(lat, 6), "lon": round(lon, 6),
            "lines": "/".join(lines),
            "is_lrt": all(l in {"BP", "SE", "SW", "PE", "PW", "STC", "PTC"} for l in lines),
            "is_interchange": len(parts) > 1,
            "osm_spread_m": round(spread),
        })
    df = pd.DataFrame(out)
    bad_box = df[~df.lat.between(*SG_BBOX["lat"]) | ~df.lon.between(*SG_BBOX["lon"])]
    problems += [f"{r.code}: outside Singapore bbox" for r in bad_box.itertuples()]

    unknown = {l for ls in df.lines for l in ls.split("/")} - set(LINE_NAMES)
    if unknown:
        problems.append(f"unknown line prefixes {unknown}")

    print(f"stations in LTA data: {len(codes)} | matched: {len(df)} | problems: {len(problems)}")
    for p in problems:
        print("  !", p)
    df.to_csv(STATIONS_CSV, index=False)
    print(f"wrote {STATIONS_CSV}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
