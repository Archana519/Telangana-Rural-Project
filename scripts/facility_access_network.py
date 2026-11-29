"""Network access of households to the nearest verified facility BEFORE and AFTER the Stage B feeder routes, and a check that existing roads are left untouched.

    python scripts/facility_access_network.py [--windows damarakunta adilabad aswaraopeta alampur]

Needs, per window, data/villages/<id>/state_segmentation.pkl (the StrongDINOv2Seg run: footprints, road-gap targets, verified facilities) and the Stage A/B routes
(clearance_network_v1.pkl, recomputed from the state if absent). Windows whose state is not on this machine are skipped with a message; run the script where they are.
Results of several runs are merged into the same CSV (one row per window).

Definitions (all distances in metres, EPSG:32644):
  network BEFORE = the existing road lines of the window (clipped, as in the planner).   network AFTER = existing roads UNION the Stage B routes (houses and facilities).
  access distance of a household = off-network leg (point to the nearest network line) + shortest path along the network + the facility's own off-network leg,
  minimised over the verified facilities. Lines are densified to 5 m and joined where a route end lies within 6 m of a road vertex (distances good to about +/- 5 m).
  A household HAS ACCESS if it has such a path (the road layer is fragmented by the window clip, so a household on a road fragment may have none).
  BEFORE: only households within the road-gap distance (30 m) of a road count as served; road-gap households have NO access by definition (the problem the plan solves).
  AFTER : every household that received a Stage B route is served as well. Mean access distances are over the households that have access.
  'optimistic' columns give the distance a road-gap household would walk straight across country to the nearest road and then along the roads: an optimistic
  lower bound that is not a usable path, reported only to show that planned routes (least cost, not shortest) are longer than that straight line.
Existing-road preservation: the share of the proposed route length that lies within 1 m of an existing road line (routes stop at the first road cell, so it should be ~0),
  and the existing road length used (unchanged: the road layer is only read; nothing in the planner adds, removes or re-routes road).
No population or demand data exist in the repository: 'households' are footprints used by the planner (area >= 30 m2), unweighted.
Output: DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE/validation/facility_access_network.csv
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from shapely import segmentize
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.multivillage import clearance as CL, grid_graph as GG  # noqa: E402

DENSIFY_M, LINK_M = 5.0, 6.0


def lines_of(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "LineString" and p.length > 0]


def build_graph(layers: dict):
    """layers: name -> list of LineStrings. Returns (graph, nodes array, KD-tree, union geometry). Layers are joined where their vertices lie within LINK_M."""
    G, owner = nx.Graph(), {}
    for name, lines in layers.items():
        for ln in lines:
            pts = list(segmentize(ln, DENSIFY_M).coords)
            for a, b in zip(pts, pts[1:]):
                ka, kb = (round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))
                if ka != kb:
                    G.add_edge(ka, kb, weight=math.dist(a, b))
                    owner.setdefault(ka, name); owner.setdefault(kb, name)
    nodes = np.array(list(G.nodes))
    tree = cKDTree(nodes)
    for i, j in tree.query_pairs(LINK_M):
        a, b = tuple(nodes[i]), tuple(nodes[j])
        if owner[a] != owner[b] and not G.has_edge(a, b):
            G.add_edge(a, b, weight=float(np.hypot(*(nodes[i] - nodes[j]))))
    return G, nodes, tree, unary_union([l for ls in layers.values() for l in ls])


def _near(tree, nodes, p, r):
    """(node key, euclidean distance) for every graph node within r metres of p."""
    idx = tree.query_ball_point([p.x, p.y], r=r)
    return [(tuple(nodes[i]), float(np.hypot(nodes[i][0] - p.x, nodes[i][1] - p.y))) for i in idx]


def search_radius(road_tree, p, extra=25.0):
    """Radius fixed from the ROAD-ONLY network (nearest road vertex + 25 m) and reused for the network with feeders, so the second candidate set contains the first."""
    return float(road_tree.query([p.x, p.y])[0]) + extra


def access(G, nodes, tree, houses, facs, rh, rf):
    """Per household: min over the access nodes within its radius of (leg + path to the nearest facility); np.inf if there is no network path.
    The same radii are used before and after, so adding roads can only shorten or create paths."""
    src = "__facilities__"
    H = G.copy()
    for p, r in zip(facs, rf):
        for key, d in _near(tree, nodes, p, r):
            H.add_edge(src, key, weight=d)
    dist = nx.single_source_dijkstra_path_length(H, src, weight="weight")
    return np.array([min((d + dist[key] for key, d in _near(tree, nodes, h, r) if key in dist), default=np.inf) for h, r in zip(houses, rh)])


def one(key: str, log=print):
    L = GG.load_window(key)
    if L is None:
        log(f"[{key}] SKIPPED: data/villages/{GG.WINDOWS[key]}/state_segmentation.pkl is not on this machine (run this script where the StrongDINOv2Seg state is)")
        return None
    cfg, S, ddir, vid = L
    C = CL.compute_clearance(cfg, S, ddir, cache_path=ddir / "clearance_network_v1.pkl", log=lambda *a: None)
    cell = S["cell"]
    roads = [l for g in S["layers"]["roads"].geometry.intersection(cell) for l in lines_of(g)]
    roads_u = unary_union(roads)
    hr, fr = C["houses"]["shared"], C["facilities"]["shared"]
    prop_h, prop_f = [r["geom"] for r in hr], [r["geom"] for r in fr]
    prop_all = unary_union(prop_h + prop_f)
    near_road = prop_all.intersection(roads_u.buffer(1.0))
    houses = [g.representative_point() for g in S["houses_all"].geometry]
    gaps = {int(h) for h in S["gap"].hid}
    is_gap = np.array([int(h) in gaps for h in S["houses_all"].hid])
    routed_hids = {int(r["target"][1:]) for r in hr if str(r["target"]).startswith("H")}
    is_routed = np.array([int(h) in routed_hids for h in S["houses_all"].hid])
    facs = list(S["fac"].geometry)
    Gb, nb, tb, ub = build_graph({"road": roads})
    Ga, na, ta, ua = build_graph({"road": roads, "proposed": [l for g in prop_h + prop_f for l in lines_of(g)]})
    rh, rf = [search_radius(tb, h) for h in houses], [search_radius(tb, f) for f in facs]
    d0, d1 = access(Gb, nb, tb, houses, facs, rh, rf), access(Ga, na, ta, houses, facs, rh, rf)
    fin = np.isfinite(d0)
    assert (d1[fin] <= d0[fin] + 1e-6).all(), "adding roads must not lengthen an existing path"
    served_before = ~is_gap
    access_before = served_before & np.isfinite(d0)                      # already-served households with a path to a facility
    access_after = (served_before | is_routed) & np.isfinite(d1)         # served + newly connected households with a path to a facility
    new = is_routed & is_gap & np.isfinite(d1)
    optimistic = is_gap & np.isfinite(d0)
    m = lambda x: round(float(np.mean(x)), 1) if len(x) else float("nan")
    md = lambda x: round(float(np.median(x)), 1) if len(x) else float("nan")
    row = dict(window=key, households=len(houses), road_gap_households=int(is_gap.sum()), routed_gap_households=int((is_routed & is_gap).sum()), verified_facilities=len(facs),
               proposed_len_houses_m=round(sum(g.length for g in prop_h), 1), proposed_len_facilities_m=round(sum(g.length for g in prop_f), 1),
               proposed_len_on_existing_road_m=round(near_road.length, 1), proposed_on_existing_road_pct=round(100 * near_road.length / max(prop_all.length, 1e-9), 2),
               existing_road_km_unchanged=round(roads_u.length / 1000, 3),
               served_before=int(served_before.sum()), access_before=int(access_before.sum()), access_before_pct=round(100 * access_before.sum() / len(houses), 1),
               served_after=int((served_before | is_routed).sum()), access_after=int(access_after.sum()), access_after_pct=round(100 * access_after.sum() / len(houses), 1),
               newly_connected_with_access=int(new.sum()),
               mean_access_before_m=m(d0[access_before]), mean_access_after_m=m(d1[access_after]), median_access_before_m=md(d0[access_before]), median_access_after_m=md(d1[access_after]),
               mean_access_already_served_after_m=m(d1[access_before & np.isfinite(d1)]), mean_access_newly_connected_after_m=m(d1[new]),
               optimistic_gap_before_mean_m=m(d0[optimistic]), optimistic_gap_count=int(optimistic.sum()))
    log(f"[{key}] households {row['households']} (gap {row['road_gap_households']}), facilities {row['verified_facilities']}: with a path to a facility {row['access_before']} -> {row['access_after']}; "
        f"mean access {row['mean_access_before_m']} -> {row['mean_access_after_m']} m; proposed length on existing road {row['proposed_on_existing_road_pct']} %")
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--windows", nargs="+", default=list(GG.WINDOWS), choices=list(GG.WINDOWS))
    a = ap.parse_args()
    out = GG.OUT / "facility_access_network.csv"
    old = pd.read_csv(out) if out.exists() else pd.DataFrame()
    rows = [r for r in (one(k) for k in a.windows) if r]
    if not rows:
        raise SystemExit("no window had its state_segmentation.pkl on this machine")
    new = pd.DataFrame(rows)
    if len(old):
        old = old[~old.window.isin(new.window)]
    df = pd.concat([old, new]).sort_values("window", key=lambda s: s.map({k: i for i, k in enumerate(GG.WINDOWS)})).reset_index(drop=True)
    GG.OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, lineterminator="\n")
    print(df.T.to_string(header=False))


if __name__ == "__main__":
    main()
