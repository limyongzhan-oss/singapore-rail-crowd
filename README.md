# Singapore MRT Crowd

**Where does majortiy of people go to work in Singapore, and where does the majority come home?** This is an hour-by-hour analysis of ~270 million MRT/LRT tap-ins of all 185 MRT and LRT stations, with data taken from August–October 2026, built from LTA DataMall data with SQL (DuckDB) and Python and shown on an interactive map.

**▶ Live map:** `https://limyongzhan-oss.github.io/singapore-rail-crowd/`  ·  **Analysis:** [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb)

| 08:00 weekday: red = people arriving (workplaces) | 18:00 weekday: the city flips |
|---|---|
| ![8am](docs/img/flow_8h.png) | ![6pm](docs/img/flow_18h.png) |

## Key findings

1. **Workplaces are concentrated, homes are spread out everywhere.** 10 of 185 stations (5%) receive **23.3%** of all weekday morning (07–09) exits. At Shenton Way, Raffles Place and Downtown, over 95% of morning taps are arrivals (net flow > +0.90).
2. **The evening is the morning in reverse.** Across stations, morning and evening net flow correlate at **r = −0.90**.
3. **Office hubs draw from the whole island.** The median office-hub station needs **48.5** origin stations to supply 80% of its morning arrivals; a residential station needs **23.5**. Raffles Place takes trips from 180 of 184 other stations.
4. **Stations are clustered into 5 types by daily rhythm ** (k-means on 24-hour profiles): 92 residential, 41 balanced mixed-use, 32 city-centre/all-day, 16 office hubs, 4 Tuas industrial shift stations.
5. **A calendar trap:** September weekend ridership is 30% below August as a monthly total. This is not a demand drop: September has 8 weekend/holiday days, August has 11.

## The map

- **Hour slider + play:** step through 00:00–23:00 and watch flows move.
- **Month and day type:** Aug / Sep / Oct 2026, weekday vs weekend/holiday.
- **MRT map:** every MRT/LRT line in its LTA system-map colour, with station codes and names as you zoom in. The other layers can show the lines underneath.
- **Three data layers:**
  - **Crowd:** circle area = taps this hour.
  - **Home vs work:** colour = net flow = (out − in)/(out + in).
  - **Station types:** colour = k-means cluster.
- **Click a station:** its 24-hour tap-in/tap-out curve, weekday-vs-weekend rhythm, and morning catchment.
- The URL holds the current view, so you can link it directly, e.g. `#layer=flow&h=18&s=EW14/NS26`.

## How it's built

```
LTA CSVs ──► pipeline/sql/*.sql (DuckDB) ──► data/processed/*.csv ──► notebooks/analysis.ipynb
                                                    │
OpenStreetMap ──► 01_build_stations.py ──► data/stations.csv
                                                    │
                       03_cluster.py (scikit-learn k-means) ──► 04_export_web.py ──► docs/data/rail.json ──► docs/index.html (Leaflet)
```

| Step | File | What it does |
|---|---|---|
| 1 | `pipeline/01_build_stations.py` | Matches each LTA station code (e.g. `NE12/CC13`) to OpenStreetMap coordinates. 185/185 matched; worst spread between duplicate OSM features is 217 m. |
| 2 | `pipeline/02_build.py` + `pipeline/sql/` | Loads ~2.7M OD rows and 22k node rows into DuckDB, runs data checks, writes the aggregates. All the analysis logic lives in readable `.sql` files. |
| 3 | `pipeline/03_cluster.py` | k-means on 40 features per station (each hour's share of weekday tap-ins and tap-outs). |
| 4 | `pipeline/04_export_web.py` | Packs everything the map needs into one 254 KB JSON. |

**Data checks** (`01_data_checks.sql`, `02_data_quality.sql`): OD trips are 98.4–98.8% of tap-ins in every month and day type; there are no nulls, negatives or duplicate keys. The 65 missing station-hours are all at 00:00/05:00, when those stations have no service.

## Method notes and caveats

- **Monthly totals, not daily averages.** LTA publishes each day type's month as one total. Raw volumes are labelled as monthly totals everywhere. Comparisons across months or day types use ratios (net flow, % of day), which the day count cancels out of.
- **Interchanges are single nodes.** Transfers inside the fare gates generate no taps. **Newton is an exception:** changing between the North South and Downtown lines means tapping out and in again. Newton's counts therefore include transfers, and one journey through it can appear as two trips (Bukit Panjang → Newton: 80,968 weekday 07–09 trips; Bukit Panjang → Novena: 42).
- **Entry/exit ≠ true origin/destination.** A bus leg before or after the train is invisible.
- **Clustering:** silhouette is 0.366 at k = 3 and 0.358 at k = 5, effectively tied. I chose k = 5 because it separates real station types that k = 3 merges. A silhouette of ~0.36 means the groups overlap: stations sit on a continuum.

## Reproduce

```bash
python -m venv .venv && .venv/Scripts/activate      # or source .venv/bin/activate
pip install -r requirements.txt
# Download from LTA DataMall (Dynamic Datasets > Passenger Volume) the train
# station and train OD files for 202608-202610; unzip each into the repo root.
cd pipeline
python 01_build_stations.py   # needs internet (OpenStreetMap Overpass API)
python 02_build.py            # prints checks, ends with ALL CHECKS PASSED
python 03_cluster.py
python 04_export_web.py
python 05_build_lines.py       # needs internet; track shapes for the map
cd .. && python -m http.server -d docs 8000   # open http://localhost:8000
```

## APIs and external services

With thanks to the services this project calls. None of them needs an API key.

| Service | Called by | When | Used for |
|---|---|---|---|
| [Overpass API](https://overpass-api.de/) (OpenStreetMap data) | `pipeline/01_build_stations.py`, `pipeline/05_build_lines.py` | Building the data | Station coordinates and track shapes |
| [maps.mail.ru Overpass instance](https://maps.mail.ru/osm/tools/overpass/) | `pipeline/05_build_lines.py` | Only if the main Overpass server fails | Backup source for track shapes |
| [OpenStreetMap tile server](https://operations.osmfoundation.org/policies/tiles/) | `docs/index.html` | Each time the map is viewed | Basemap images |
| [cdnjs](https://cdnjs.com/) | `docs/index.html` | Each time the map is viewed | Serves the Leaflet library |

Ridership data is **not** fetched by API: the CSV files are downloaded by hand from LTA DataMall (see [Reproduce](#reproduce)).

## Sources and licences

- Ridership: [LTA DataMall](https://datamall.lta.gov.sg/), Singapore Open Data Licence.
- Station locations and basemap: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL.
- Line colours: read from the LTA MRT/LRT system map. Track shapes: OpenStreetMap.
- Map library: [Leaflet](https://leafletjs.com/) 1.9.4.
