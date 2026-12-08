"""Shared paths and constants for the pipeline."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MONTHS = ["202608", "202609", "202610"]
MONTH_LABELS = {"202608": "Aug 2026", "202609": "Sep 2026", "202610": "Oct 2026"}

# Raw LTA DataMall extracts (gitignored). Each lives in a folder of the same name.
def node_csv(m: str) -> Path:
    return ROOT / f"transport_node_train_{m}" / f"transport_node_train_{m}.csv"

def od_csv(m: str) -> Path:
    return ROOT / f"origin_destination_train_{m}" / f"origin_destination_train_{m}.csv"

STATIONS_CSV = ROOT / "data" / "stations.csv"
PROCESSED = ROOT / "data" / "processed"
DOCS_DATA = ROOT / "docs" / "data"
SQL_DIR = Path(__file__).resolve().parent / "sql"

# Singapore bounding box, used as a sanity check on coordinates.
SG_BBOX = {"lat": (1.15, 1.48), "lon": (103.59, 104.10)}

HOURS = [0] + list(range(5, 24))       # hours present in the data (no service 01:00-04:59)
AM_PEAK = (7, 8)                        # 07:00-08:59
PM_PEAK = (17, 18, 19)                  # 17:00-19:59

LINE_NAMES = {
    "NS": "North-South", "EW": "East-West", "CG": "Changi Airport branch",
    "NE": "North-East", "CC": "Circle", "CE": "Circle ext.", "DT": "Downtown",
    "TE": "Thomson-East Coast", "BP": "Bukit Panjang LRT", "SE": "Sengkang LRT (E)",
    "SW": "Sengkang LRT (W)", "PE": "Punggol LRT (E)", "PW": "Punggol LRT (W)",
    "STC": "Sengkang LRT", "PTC": "Punggol LRT",
}
