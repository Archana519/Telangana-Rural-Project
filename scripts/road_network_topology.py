"""Road-network topology of each study window: disconnected components, dead ends and gaps in the EXISTING road layer (read-only, all four windows).

    python scripts/road_network_topology.py [--windows damarakunta adilabad aswaraopeta alampur]

Input : data/villages/<id>/roads.gpkg (Overture transportation segments, as cached by the pipeline) and boundary.gpkg (the study polygon).
        The roads are clipped to the window exactly as the planner does (`layers['roads'].geometry.intersection(cell)`); the clipped length equals `roads_km` of the results tables.
Method: two segments are connected if their distance is <= tol (1 m: digitising noise; 10 m: the tolerance used by src/validation/connectivity_resolution.py).
        Components = connected sets of segments (union-find over an STRtree). A DEAD END is a segment end point with no other segment within 1 m; dead ends within 15 m of
        the window boundary are counted separately as boundary stubs, because the window clips the roads and every clipped road leaves an open end there.
        A GAP is the shortest distance from a minor component to the main (longest) component.
Output: DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE/validation/road_network_topology.csv
This script only DESCRIBES the existing roads; nothing here (or anywhere in the planner) edits, bridges or re-routes them.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import STRtree
from shapely.geometry import Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.multivillage import grid_graph as GG  # noqa: E402

BOUNDARY_M = 15.0          # dead ends this close to the window edge are clipping artefacts, not gaps in the network


def components(lines, tol):
    tree = STRtree(lines)
    parent = list(range(len(lines)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i, g in enumerate(lines):
        for j in tree.query(g, predicate="dwithin", distance=tol):
            j = int(j)
            if j > i:
                a, b = find(i), find(j)
                if a != b:
                    parent[a] = b
    lab = np.array([find(i) for i in range(len(lines))])
    return lab


def one(key: str):
    vid = GG.WINDOWS[key]
    d = Path(__file__).resolve().parents[1] / "data" / "villages" / vid
    cell = gpd.read_file(d / "boundary.gpkg").to_crs(32644).geometry.union_all()
    roads = gpd.read_file(d / "roads.gpkg").to_crs(32644)
    segs = []
    for g in roads.geometry.intersection(cell):
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "LineString" and p.length > 0:
                segs.append(p)
    L = np.array([s.length for s in segs])
    edge = cell.boundary
    row = dict(window=key, segments=len(segs), road_km=round(L.sum() / 1000, 3))
    tree = STRtree(segs)
    for tol in (1.0, 10.0):
        lab = components(segs, tol)
        ids, inv = np.unique(lab, return_inverse=True)
        comp_len = np.bincount(inv, weights=L)
        main = int(np.argmax(comp_len))
        main_geom = unary_union([segs[i] for i in np.nonzero(inv == main)[0]])
        gaps, touching = [], 0
        for c in range(len(ids)):
            if c == main:
                continue
            g = unary_union([segs[i] for i in np.nonzero(inv == c)[0]])
            gaps.append(g.distance(main_geom))
            touching += int(g.distance(edge) <= BOUNDARY_M)
        t = f"tol{int(tol)}"
        row.update({f"components_{t}": len(ids), f"main_component_km_{t}": round(comp_len[main] / 1000, 3), f"main_component_share_pct_{t}": round(100 * comp_len[main] / L.sum(), 1),
                    f"km_outside_main_{t}": round((L.sum() - comp_len[main]) / 1000, 3), f"minor_components_touching_window_edge_{t}": touching,
                    f"minor_components_inside_window_{t}": len(ids) - 1 - touching,
                    f"gap_median_m_{t}": round(float(np.median(gaps)), 1) if gaps else 0.0, f"gap_max_m_{t}": round(float(np.max(gaps)), 1) if gaps else 0.0,
                    f"minor_components_within_30m_of_main_{t}": int(sum(g <= 30 for g in gaps))})
    # dead ends: end points with no other segment within 1 m
    interior = stub = 0
    for i, s in enumerate(segs):
        for end in (Point(s.coords[0]), Point(s.coords[-1])):
            hit = [int(j) for j in tree.query(end, predicate="dwithin", distance=1.0) if int(j) != i]
            if not hit:
                if end.distance(edge) <= BOUNDARY_M:
                    stub += 1
                else:
                    interior += 1
    row.update(dead_ends_interior=interior, dead_ends_at_window_edge=stub)
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--windows", nargs="+", default=list(GG.WINDOWS), choices=list(GG.WINDOWS))
    a = ap.parse_args()
    rows = []
    for k in a.windows:
        r = one(k)
        rows.append(r)
        print(f"[{k}] {r['segments']} segments, {r['road_km']} km; components tol1/tol10 {r['components_tol1']}/{r['components_tol10']}, main share {r['main_component_share_pct_tol1']}% , dead ends {r['dead_ends_interior']} interior / {r['dead_ends_at_window_edge']} at window edge")
    GG.OUT.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(GG.OUT / "road_network_topology.csv", index=False, lineterminator="\n")
    print(df.T.to_string(header=False))


if __name__ == "__main__":
    main()
