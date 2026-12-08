"""Group stations by the *shape* of their weekday 24-hour profile (k-means).

Features (40 per station): for each of the 20 service hours, that hour's share of
the station's weekday tap-ins, and of its tap-outs (3 months pooled). Shares, not
counts, so a huge station and a tiny one with the same rhythm land together.

k: silhouette is printed for k = 3..8. k=3 (0.366) and k=5 (0.358) are effectively
tied; K = 5 is used because it splits out two real station types that k=3 merges
(Tuas industrial shift stations; city-centre all-day stations). Names come from
rules on the centroids (see name_cluster), not from hand-labelling stations.
"""
import json

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from config import AM_PEAK, HOURS, PM_PEAK, PROCESSED, STATIONS_CSV

SEED = 42
K = 5


def load_features() -> pd.DataFrame:
    f = pd.read_csv(PROCESSED / "cluster_features.csv")
    X = f.pivot_table(index="code", columns="hour", values=["share_in", "share_out"], fill_value=0.0)
    X = X.reindex(columns=pd.MultiIndex.from_product([["share_in", "share_out"], HOURS]), fill_value=0.0)
    return X


def name_cluster(c: pd.Series) -> str:
    """Rule-based label from a centroid. All inputs are shares of the weekday total:
    am_out / am_in = tap-outs / tap-ins 07:00-08:59; pm_in / pm_out = 17:00-19:59;
    mid_out = tap-outs 11:00-15:59; late_in = tap-ins 21:00-23:59."""
    am_out = c["share_out"][list(AM_PEAK)].sum()
    am_in = c["share_in"][list(AM_PEAK)].sum()
    pm_in = c["share_in"][list(PM_PEAK)].sum()
    pm_out = c["share_out"][list(PM_PEAK)].sum()
    mid_out = c["share_out"][[11, 12, 13, 14, 15]].sum()
    late_in = c["share_in"][[21, 22, 23]].sum()
    if am_out > 0.45:
        return "Industrial shift hub"
    if am_out > 0.28 and pm_in > 0.45:
        return "Office hub"
    if am_in > 0.25 and pm_out > 0.30:
        return "Residential"
    if mid_out > 0.25 or late_in > 0.12:
        return "City centre, all-day"
    return "Balanced mixed-use"


def main() -> None:
    X = load_features()
    scores = {}
    for k in range(3, 9):
        km = KMeans(n_clusters=k, n_init=50, random_state=SEED).fit(X)
        scores[k] = {"silhouette": silhouette_score(X, km.labels_), "inertia": km.inertia_}
    best_k = K
    print("k  silhouette  inertia")
    for k, s in scores.items():
        print(f"{k}  {s['silhouette']:.3f}       {s['inertia']:.4f}{'  <- chosen' if k == best_k else ''}")

    km = KMeans(n_clusters=best_k, n_init=50, random_state=SEED).fit(X)
    centroids = pd.DataFrame(km.cluster_centers_, columns=X.columns)
    names = [name_cluster(centroids.loc[i]) for i in range(best_k)]
    assert len(set(names)) == best_k, f"naming rules gave duplicate labels: {names}"

    st = pd.read_csv(STATIONS_CSV).set_index("code")
    out = pd.DataFrame({"code": X.index, "cluster": km.labels_})
    out["cluster_name"] = out.cluster.map(dict(enumerate(names)))
    out["name"] = out.code.map(st.name)
    out.to_csv(PROCESSED / "station_clusters.csv", index=False)

    summary = []
    for i in range(best_k):
        members = out[out.cluster == i]
        summary.append({
            "id": i, "name": names[i], "n_stations": len(members),
            "examples": members.name.head(6).tolist(),
            "share_in": [round(v, 4) for v in centroids.loc[i, "share_in"]],
            "share_out": [round(v, 4) for v in centroids.loc[i, "share_out"]],
        })
        print(f"\n[{i}] {names[i]}  n={len(members)}  e.g. {', '.join(members.name.head(8))}")
    (PROCESSED / "clusters.json").write_text(json.dumps(
        {"k": best_k, "hours": HOURS, "scores": scores, "clusters": summary}, indent=1))


if __name__ == "__main__":
    main()
