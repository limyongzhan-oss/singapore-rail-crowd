"""Pack processed outputs into docs/data/rail.json for the map (no server needed).

Layout: tap_in[m][d][s][h] and tap_out[m][d][s][h] are monthly totals as ints,
indexed by months[m], day_types[d], stations[s], hours[h]. Missing station-hours
(Bukit Panjang LRT has no 00:00 service) are 0.
"""
import json

import numpy as np
import pandas as pd

from config import DOCS_DATA, HOURS, MONTH_LABELS, MONTHS, PROCESSED, STATIONS_CSV

DAY_TYPES = ["WD", "WE"]


def main() -> None:
    st = pd.read_csv(STATIONS_CSV)
    cl = pd.read_csv(PROCESSED / "station_clusters.csv").set_index("code")
    clusters = json.loads((PROCESSED / "clusters.json").read_text())
    n = pd.read_csv(PROCESSED / "node_hourly.csv", dtype={"month": str})
    am = pd.read_csv(PROCESSED / "od_am_destinations.csv").set_index("dest")

    codes = st.code.tolist()
    shape = (len(MONTHS), len(DAY_TYPES), len(codes), len(HOURS))
    tin, tout = np.zeros(shape, dtype=np.int64), np.zeros(shape, dtype=np.int64)
    mi = {m: i for i, m in enumerate(MONTHS)}
    di = {d: i for i, d in enumerate(DAY_TYPES)}
    si = {c: i for i, c in enumerate(codes)}
    hi = {h: i for i, h in enumerate(HOURS)}
    for r in n.itertuples():
        idx = (mi[r.month], di[r.day_type], si[r.code], hi[r.hour])
        tin[idx], tout[idx] = r.tap_in, r.tap_out
    assert tin.sum() == n.tap_in.sum() and tout.sum() == n.tap_out.sum()

    stations = [{
        "code": r.code, "name": r.name, "lat": r.lat, "lon": r.lon, "lines": r.lines,
        "lrt": bool(r.is_lrt), "cluster": int(cl.cluster[r.code]),
        "am_origins_80": int(am.origins_for_80pct.get(r.code, 0)),
        "am_top_origin": am.top_origin.get(r.code),
    } for r in st.itertuples()]

    out = {
        "source": "LTA DataMall Passenger Volume by Train Stations / Origin-Destination, Aug-Oct 2026",
        "months": [{"id": m, "label": MONTH_LABELS[m]} for m in MONTHS],
        "day_types": [{"id": "WD", "label": "Weekday"}, {"id": "WE", "label": "Weekend / holiday"}],
        "hours": HOURS,
        "stations": stations,
        "clusters": [{k: c[k] for k in ("id", "name", "n_stations", "share_in", "share_out")}
                     for c in clusters["clusters"]],
        "tap_in": tin.tolist(),
        "tap_out": tout.tolist(),
    }
    DOCS_DATA.mkdir(parents=True, exist_ok=True)
    path = DOCS_DATA / "rail.json"
    path.write_text(json.dumps(out, separators=(",", ":")))
    print(f"wrote {path} ({path.stat().st_size/1024:.0f} KB), tap_in total {tin.sum():,}")


if __name__ == "__main__":
    main()
