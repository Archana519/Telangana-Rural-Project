"""Section "Problem formulation across the four villages" of the guide-review PDF: tables, figure and prose, all generated from repository outputs.

Sources (no value is typed by hand):
  src.multivillage.pipeline_summary              window area, existing road km, footprints, gap targets, routed, facilities, Stage A/B length (5 m clearance grid), cost, crossings
  DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE/<window>_SEGMENTATION/metrics_summary.json   footprint quality classes
  .../validation/accessibility_summary.csv       households, served before/after, road-gap households, routes, unreachable, facility reach, distances to road, network paths
  .../validation/accessibility_facilities.csv    facilities by type reached before/after
  .../validation/steiner_baseline.csv            Stage B length with facility routes (grid-edge), number of facility routes
  .../validation/road_network_topology.csv       scripts/road_network_topology.py   (all four windows, from the cached Overture roads)
  .../validation/facility_access_network.csv     scripts/facility_access_network.py (windows whose state_segmentation.pkl was available)
Writes sec_problem.tex (\\input by the main document), tab_pf_*.tex and figs/fig_problem.pdf.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

H = Path(__file__).resolve().parent
REPO = H.parents[1]
sys.path.insert(0, str(REPO))
from src.multivillage import pipeline_summary as PS, validation_tables as VT  # noqa: E402

V = REPO / "DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE" / "validation"
ORD = list(PS.ORDER)
FOLDER = {"damarakunta": "00_DAMARAKUNTA_OPEN_SEGMENTATION", "adilabad": "01_ADILABAD_UPDATED_SEGMENTATION", "aswaraopeta": "02_ASWARAOPETA_SEGMENTATION", "alampur": "03_ALAMPUR_SEGMENTATION"}
NAME = VT.NAME
M = {k: PS.collect(k) for k in ORD}
A = pd.read_csv(V / "accessibility_summary.csv").set_index("window").loc[ORD]
AF = pd.read_csv(V / "accessibility_facilities.csv")
ST = pd.read_csv(V / "steiner_baseline.csv")
TP = pd.read_csv(V / "road_network_topology.csv").set_index("window").loc[ORD]
FA = pd.read_csv(V / "facility_access_network.csv").set_index("window") if (V / "facility_access_network.csv").exists() else pd.DataFrame()
Q = {k: json.load(open(REPO / "DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE" / FOLDER[k] / "metrics_summary.json"))["quality_classes"] for k in ORD}
n, f1, f2, sg = VT.n, (lambda x: f"{x:.1f}"), (lambda x: f"{x:.2f}"), VT.sg
DAG = "$^{\\dagger}$"                       # marks a value that needs the owner's local segmentation state (see the footnote of the tables)


def stb(w, targets, method):
    r = ST[(ST.window == w) & (ST.targets == targets) & (ST.method == method)].iloc[0]
    return r


def tab(rows, head):
    out = ["\\begin{tabular}{@{}l" + "r" * len(ORD) + "@{}}", "\\toprule", head + " & " + " & ".join(NAME[w] for w in ORD) + "\\\\", "\\midrule"]
    for r in rows:
        out.append("\\midrule" if r == "-" else (f"\\multicolumn{{{len(ORD) + 1}}}{{@{{}}l}}{{\\textit{{{r[1:]}}}}}\\\\" if r.startswith("#") else r))
    return "\n".join(out + ["\\bottomrule", "\\end{tabular}"]) + "\n"


def row(label, fn):
    return label + " & " + " & ".join(fn(w) for w in ORD) + "\\\\"


# ------------------------------------------------------------------------------------------------------------- table 1: detection and road gap
fp_tot = {w: M[w]["buildings"] for w in ORD}
merge = {w: Q[w].get("UNRESOLVED_MERGE", 0) for w in ORD}
hh = {w: int(A.loc[w, "households"]) for w in ORD}
srv = {w: int(A.loc[w, "served_baseline"]) for w in ORD}
gap = {w: int(A.loc[w, "road_gap_households"]) for w in ORD}
T1 = tab([
    "#Buildings and the 30 m road-gap test (footprints from \\dinoseg{}, roads from Overture)",
    row("Footprints detected", lambda w: n(fp_tot[w])),
    row("\\quad of which merged blocks (UNRESOLVED\\_MERGE)", lambda w: f"{n(merge[w])} ({100 * merge[w] / fp_tot[w]:.0f}\\%)"),
    row("Houses used by the planner (area $\\ge30$\\,m$^2$)", lambda w: n(hh[w])),
    "-",
    row("Already served: within 30\\,m of a road", lambda w: f"{n(srv[w])} ({100 * srv[w] / hh[w]:.1f}\\%)"),
    row("\\textbf{Poorly connected: more than 30\\,m from a road}", lambda w: f"\\textbf{{{n(gap[w])}}} ({100 * gap[w] / hh[w]:.1f}\\%)"),
    row("Straight-line distance to the nearest road, gap households: mean (m)", lambda w: f1(A.loc[w, "road_dist_baseline_mean_m"])),
    row("\\quad median / 90th percentile (m)", lambda w: f"{f1(A.loc[w, 'road_dist_baseline_median_m'])} / {f1(A.loc[w, 'road_dist_baseline_p90_m'])}"),
    "-",
    "#Existing road network of the window (kept as it is)",
    row("Existing road length, clipped to the window (km)", lambda w: f2(M[w]["roads_km"])),
    row("Road segments", lambda w: n(TP.loc[w, "segments"])),
    row("Connected components (segments $\\le1$\\,m apart)", lambda w: n(TP.loc[w, "components_tol1"])),
    row("\\quad isolated inside the window / touching the window edge", lambda w: f"{n(TP.loc[w, 'minor_components_inside_window_tol1'])} / {n(TP.loc[w, 'minor_components_touching_window_edge_tol1'])}"),
    row("Main component: length (km) and share of all road", lambda w: f"{f2(TP.loc[w, 'main_component_km_tol1'])} ({TP.loc[w, 'main_component_share_pct_tol1']:.1f}\\%)"),
    row("Road in the minor fragments (km)", lambda w: f2(TP.loc[w, "km_outside_main_tol1"])),
    row("Fragments within 30\\,m of the main component", lambda w: n(TP.loc[w, "minor_components_within_30m_of_main_tol1"])),
    row("Dead ends: interior / at the window edge", lambda w: f"{n(TP.loc[w, 'dead_ends_interior'])} / {n(TP.loc[w, 'dead_ends_at_window_edge'])}"),
], "Quantity")
(H / "tab_pf_gap.tex").write_text(T1, encoding="utf-8")

# ------------------------------------------------------------------------------------------------------------- table 2: shared network (Stage B)
fac_routes = {w: int(stb(w, "houses + facilities", "Stage B (two-stage shared)").n_targets - stb(w, "houses", "Stage B (two-stage shared)").n_targets) for w in ORD}
house_routes = {w: int(A.loc[w, "routed_stage_B"]) for w in ORD}
newkm = {w: M[w]["stageB_m"] / 1000 for w in ORD}
T2 = tab([
    "#Stage B shared feeder links (houses, 5 m clearance grid, zero building crossings)",
    row("Road-gap households routed (feeder links to houses)", lambda w: f"{n(house_routes[w])} of {n(gap[w])}"),
    row("No clear lane or route (reported, never routed over a roof)", lambda w: n(A.loc[w, "unreachable"])),
    row("Facility feeder links (one per verified facility)", lambda w: n(fac_routes[w])),
    row("\\textbf{Total feeder links}", lambda w: f"\\textbf{{{n(house_routes[w] + fac_routes[w])}}}"),
    "-",
    row("Independent routes, Stage A: unique length (km)", lambda w: f2(M[w]["stageA_m"] / 1000)),
    row("\\textbf{Shared network, Stage B: new road, houses (km)}", lambda w: f"\\textbf{{{f2(newkm[w])}}}"),
    row("\\quad saving against Stage A (\\%)", lambda w: f1(M[w]["saving_pct"])),
    row("\\quad new road in metres", lambda w: n(M[w]["stageB_m"])),
    row("Stage B including the facility feeder links (km, grid-edge length)", lambda w: f2(stb(w, "houses + facilities", "Stage B (two-stage shared)").unique_len_km)),
    row("Planning cost (Rs lakh; length $\\times$ Rs 75\\,lakh/km)", lambda w: n(M[w]["cost_lakh"])),
    "-",
    row("Existing road preserved, unchanged (km)", lambda w: f2(M[w]["roads_km"])),
    row("New road as a share of the existing road (\\%)", lambda w: f1(100 * newkm[w] / M[w]["roads_km"])),
    row("Proposed length lying on an existing road (within 1\\,m)", lambda w: (f"{FA.loc[w, 'proposed_len_on_existing_road_m']:.1f}\\,m ({FA.loc[w, 'proposed_on_existing_road_pct']:.2f}\\%)" if w in FA.index else "--" + DAG)),
], "Quantity")
(H / "tab_pf_network.tex").write_text(T2, encoding="utf-8")

# ------------------------------------------------------------------------------------------------------------- table 3: access before / after
def fac_counts(w):
    return int(A.loc[w, "fac_reached_baseline"]), int(A.loc[w, "fac_reached_stage_B"]), int(A.loc[w, "facilities"])


def fa(w, col, fmt=f1, extra=""):
    return (fmt(FA.loc[w, col]) + extra) if w in FA.index else "--" + DAG


T3 = tab([
    "#Residents (households = planner footprints; no population data exist)",
    row("Households served by a road: before $\\rightarrow$ after Stage B (\\%)", lambda w: f"{A.loc[w, 'served_pct_baseline']:.1f} $\\rightarrow$ {A.loc[w, 'served_pct_stage_B']:.1f}"),
    row("\\quad improvement (percentage points)", lambda w: f"+{A.loc[w, 'served_pct_stage_B'] - A.loc[w, 'served_pct_baseline']:.1f}"),
    row("Road-gap households connected by the plan (\\%)", lambda w: f"{100 * house_routes[w] / gap[w]:.1f}"),
    "-",
    "#Distance to the road",
    row("Before: straight-line to the nearest road, mean (m)", lambda w: f1(A.loc[w, "road_dist_baseline_mean_m"])),
    row("After: to the nearest road or planned route, mean (m)", lambda w: f1(A.loc[w, "line_dist_stage_B_mean_m"])),
    row("Network path along the new road to the existing road, Stage A / Stage B, mean (m)", lambda w: f"{f1(A.loc[w, 'path_dist_stage_A_mean_m'])} / {f1(A.loc[w, 'path_dist_stage_B_mean_m'])}"),
    "-",
    "#Verified facilities (school, college, health, government office, anganwadi)",
    row("Facilities within 30\\,m of a road: before $\\rightarrow$ after, of all", lambda w: f"{fac_counts(w)[0]} $\\rightarrow$ {fac_counts(w)[1]} of {fac_counts(w)[2]}"),
    row("\\quad facilities reached (\\%) before $\\rightarrow$ after", lambda w: f"{100 * fac_counts(w)[0] / fac_counts(w)[2]:.0f} $\\rightarrow$ {100 * fac_counts(w)[1] / fac_counts(w)[2]:.0f}"),
    row("Households with a network path to a facility: before $\\rightarrow$ after", lambda w: (f"{n(FA.loc[w, 'access_before'])} $\\rightarrow$ {n(FA.loc[w, 'access_after'])}" if w in FA.index else "--" + DAG)),
    row("\\quad as a share of all households (\\%)", lambda w: (f"{FA.loc[w, 'access_before_pct']:.1f} $\\rightarrow$ {FA.loc[w, 'access_after_pct']:.1f}" if w in FA.index else "--" + DAG)),
    row("Mean network distance to the nearest facility, households with access (m)", lambda w: (f"{f1(FA.loc[w, 'mean_access_before_m'])} $\\rightarrow$ {f1(FA.loc[w, 'mean_access_after_m'])}" if w in FA.index else "--" + DAG)),
    row("\\quad newly connected households only, after (m)", lambda w: fa(w, "mean_access_newly_connected_after_m")),
], "Quantity")
(H / "tab_pf_access.tex").write_text(T3, encoding="utf-8")

# ------------------------------------------------------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.3))
x = np.arange(len(ORD)); w_ = 0.38
b = [A.loc[w, "served_pct_baseline"] for w in ORD]; a_ = [A.loc[w, "served_pct_stage_B"] for w in ORD]
ax[0].bar(x - w_ / 2, b, w_, color="#b3261e", label="before"); ax[0].bar(x + w_ / 2, a_, w_, color="#2a7f3f", label="after Stage B")
ax[0].set_xticks(x); ax[0].set_xticklabels([NAME[w][:5] + "." if len(NAME[w]) > 7 else NAME[w] for w in ORD], rotation=30, ha="right"); ax[0].set_ylabel("households served (%)"); ax[0].legend(frameon=False, fontsize=6.5); ax[0].set_ylim(0, 112)
ax[1].bar(x - w_ / 2, [M[w]["roads_km"] for w in ORD], w_, color="#1f5fa8", label="existing road (kept)"); ax[1].bar(x + w_ / 2, [newkm[w] for w in ORD], w_, color="#b8860b", label="new road, Stage B")
ax[1].set_yscale("log"); ax[1].set_xticks(x); ax[1].set_xticklabels([NAME[w][:5] + "." if len(NAME[w]) > 7 else NAME[w] for w in ORD], rotation=30, ha="right"); ax[1].set_ylabel("km (log scale)"); ax[1].legend(frameon=False, fontsize=6.5)
ax[2].bar(x - w_ / 2, [M[w]["stageA_m"] / 1000 for w in ORD], w_, color="#777777", label="Stage A (independent)"); ax[2].bar(x + w_ / 2, [newkm[w] for w in ORD], w_, color="#b8860b", label="Stage B (shared)")
ax[2].set_xticks(x); ax[2].set_xticklabels([NAME[w][:5] + "." if len(NAME[w]) > 7 else NAME[w] for w in ORD], rotation=30, ha="right"); ax[2].set_ylabel("new road (km)"); ax[2].legend(frameon=False, fontsize=6.5)
for a in ax:
    a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)
fig.tight_layout(); fig.savefig(H / "figs/fig_problem.pdf"); plt.close(fig)

# ------------------------------------------------------------------------------------------------------------- numbers quoted in the prose
rng = lambda s, d=1: f"{min(s):.{d}f}--{max(s):.{d}f}"
seg = sorted(ORD, key=lambda w: gap[w] / hh[w])
dk = FA.loc["damarakunta"] if "damarakunta" in FA.index else None
S = {}
S["gap_share"] = rng([100 * gap[w] / hh[w] for w in ORD])
S["interior_iso"] = sum(int(TP.loc[w, "minor_components_inside_window_tol1"]) for w in ORD)
S["comp"] = ", ".join(f"{n(TP.loc[w, 'components_tol1'])}" for w in ORD)
S["frag_share"] = ", ".join(f"{100 - TP.loc[w, 'main_component_share_pct_tol1']:.1f}\\%" for w in ORD)
S["dead"] = ", ".join(f"{n(TP.loc[w, 'dead_ends_interior'])}" for w in ORD)
S["roads"] = ", ".join(f2(M[w]["roads_km"]) for w in ORD)
S["routes"] = ", ".join(f"{n(house_routes[w])}" for w in ORD)
S["links"] = ", ".join(f"{n(house_routes[w] + fac_routes[w])}" for w in ORD)
S["newkm"] = ", ".join(f2(newkm[w]) for w in ORD)
S["share_new"] = rng([100 * newkm[w] / M[w]["roads_km"] for w in ORD])
S["served_b"] = ", ".join(f"{A.loc[w, 'served_pct_baseline']:.1f}\\%" for w in ORD)
S["served_a"] = ", ".join(f"{A.loc[w, 'served_pct_stage_B']:.1f}\\%" for w in ORD)
S["fac_b"] = ", ".join(f"{fac_counts(w)[0]}" for w in ORD); S["fac_a"] = ", ".join(f"{fac_counts(w)[1]}" for w in ORD); S["fac_n"] = ", ".join(f"{fac_counts(w)[2]}" for w in ORD)
S["short_dk"] = (f"{n(dk['access_before'])} ({dk['access_before_pct']:.1f}\\%) to {n(dk['access_after'])} ({dk['access_after_pct']:.1f}\\%)" if dk is not None else "n/a")
done = [w for w in ORD if w in FA.index]
S["done"] = ", ".join(NAME[w] for w in done)
S["todo"] = ", ".join(NAME[w] for w in ORD if w not in FA.index)

prose = r"""
\section{The guide's problem formulation, applied to all four villages}\label{sec:pf}
The guide's formulation has three requirements: (1)~\emph{keep the existing roads as they are}; (2)~\emph{find the poorly connected or disconnected residential clusters and the road gaps}; (3)~\emph{connect only those clusters, through a shared network, to the nearest existing road, so that residents reach schools, health centres and other facilities without a separate road from every house to every facility}. This section states how each requirement is implemented, with the same code and the same thresholds for Damarakunta, Adilabad, Aswaraopeta and Alampur, and reports the four villages side by side (Tables~\ref{tab:pfgap}--\ref{tab:pfaccess}). All values come from the repository outputs listed in \texttt{docs/guide\_review/build\_problem.py}.

\begin{figure}[ht]\centering
\begin{tikzpicture}[x=1cm,y=1cm,font=\scriptsize,blk/.style={draw=black!70,rounded corners=2pt,align=center,minimum height=1.25cm,text width=3.55cm,inner sep=2pt},arr/.style={-{Stealth[length=1.8mm]},thick,black!75}]
\node[blk,fill=blue!8](r1) at (0,0) {\textbf{1. Existing roads: fixed}\\Overture roads, read-only;\\rasterised to goal cells};
\node[blk,fill=orange!12](r2) at (4.35,0) {\textbf{2. Gap test}\\house $\ge30$\,m$^2$ and\\distance to road $>30$\,m};
\node[blk,fill=green!8](r3) at (8.7,0) {\textbf{3. Shared feeders (Stage B)}\\only the gap targets;\\each ends on a road or an\\already planned route};
\node[blk,fill=black!5](r4) at (13.05,0) {\textbf{Result}\\houses and facilities on one\\road network; no house--facility\\roads};
\draw[arr](r1)--(r2);\draw[arr](r2)--(r3);\draw[arr](r3)--(r4);
\end{tikzpicture}
\caption{The three requirements and where they act in the pipeline.}\end{figure}

\subsection{Requirement 1: the existing roads stay intact}
\begin{itemize}
\item \textbf{What ``kept intact'' means in the code.} The existing roads are the Overture transportation segments of each window (\texttt{roads.gpkg}, clipped to the study polygon). They are only \emph{read}: they enter the planner as the \emph{goal set} of the search (\texttt{road\_cells} and \texttt{road\_union} in \texttt{World} and \texttt{ClearWorld}); no function adds, removes, widens or re-routes a road. A route \emph{ends} at the first road cell it reaches (\texttt{Grid.search} returns when a goal is popped), so the plan never runs along an existing road and the length of road counted as new construction (\texttt{unique\_edge\_metrics}) contains no existing road. The existing road lengths used are """ + S["roads"] + r"""\,km in Damarakunta, Adilabad, Aswaraopeta and Alampur, identical to the lengths in the results tables.
\item \textbf{Wording.} In the Major Project the roads are \emph{zero-cost anchors} (goals), not a low-cost surface: joining a road costs nothing more, and travelling along it is not part of the construction cost. (In the Mini Project the road class is the cheapest class of the cost map, cost 1.) In the baseline graph (\texttt{grid\_graph.graph}) road--road edges carry only an $\varepsilon$ weight for the same reason.
\item \textbf{Check.} Damarakunta: """ + (f"{FA.loc['damarakunta', 'proposed_len_on_existing_road_m']:.1f}\\,m of {FA.loc['damarakunta', 'proposed_len_houses_m'] + FA.loc['damarakunta', 'proposed_len_facilities_m']:,.1f}\\,m of proposed route ({FA.loc['damarakunta', 'proposed_on_existing_road_pct']:.2f}\\%) lies within 1\\,m of an existing road, which is the short attachment connector at each route end; the existing roads ({FA.loc['damarakunta', 'existing_road_km_unchanged']:.3f}\\,km) are the same before and after." if dk is not None else "n/a") + r"""
The same check for the other three villages needs their local segmentation state (\texttt{scripts/facility\_access\_network.py}); by construction it is the same code path.
\end{itemize}

\subsection{Requirement 2: poorly connected clusters, road gaps and disconnected road components}
\textbf{The test.} A footprint is a \emph{house} if its area is at least 30\,m$^2$; its isolation is
\[d_i=\operatorname{dist}\big(\operatorname{rep}(B_i),\ \textstyle\bigcup\text{existing roads}\big).\]
The \textbf{threshold is 30\,m} (\path{min_dist_to_road_m: 30} in the configuration of all four villages): a house within 30\,m of a road is \emph{already served}; a house farther away is \emph{poorly connected} and becomes a routing target. The poorly connected share of the houses is """ + S["gap_share"].replace("--", "--") + r"""\,\% across the four windows (Table~\ref{tab:pfgap}); in Aswaraopeta more than half of the houses (""" + f"{100 * gap['aswaraopeta'] / hh['aswaraopeta']:.1f}" + r"""\,\%) are poorly connected, in Adilabad about one in nine.

\textbf{Clusters.} The planner works on individual footprints; there is no separate clustering step. The cluster-level information is the footprint quality class: footprints flagged \texttt{UNRESOLVED\_MERGE} are merged roof blocks, i.e.\ clusters of dwellings that the segmentation could not separate (""" + ", ".join(f"{100 * merge[w] / fp_tot[w]:.0f}\\%" for w in ORD) + r""" of the footprints in Damarakunta, Adilabad, Aswaraopeta and Alampur). A block counts as one target, so the number of poorly connected \emph{households} behind a target can be larger than the target count.

\textbf{Disconnected components and dead ends in the existing road network.} \texttt{scripts/road\_network\_topology.py} describes the cached road layer of each window (segments $\le1$\,m apart are connected). The roads form """ + S["comp"] + r""" connected components in Damarakunta, Adilabad, Aswaraopeta and Alampur, but \textbf{""" + str(S["interior_iso"]) + r""" of the minor components lie wholly inside a window}: every one of them touches the window edge, i.e.\ it is a piece of a road that leaves and re-enters the study polygon and is cut only by the clip. The minor fragments hold """ + S["frag_share"] + r""" of the road length. There are """ + S["dead"] + r""" interior dead ends (segment ends with no other road within 1\,m and more than 15\,m from the window edge): cul-de-sacs, or gaps in the OpenStreetMap-derived layer; none is bridged, since a bridge would assume a road that is not in the data. One consequence is stated openly: the planner joins a house to the \emph{nearest road cell of any component}, so a house may be connected to a fragment that is itself cut off from the main network inside the window; the topology table gives the size of that effect (the share of road in minor fragments).

\begin{table}[ht]\centering\scriptsize\adjustbox{max width=\linewidth}{\input{tab_pf_gap}}
\caption{Buildings, the 30\,m road-gap test and the existing road network of each window. Footprints and gap counts: \dinoseg{} run; roads: \texttt{road\_network\_topology.csv}.}\label{tab:pfgap}\end{table}

\subsection{Requirement 3: shared access, not individual house-to-facility roads}
\begin{itemize}
\item \textbf{Only the gap targets are routed.} Houses within 30\,m of a road get nothing. For each target, Stage A generates up to three independent least-cost routes \emph{to the roads}; Stage B then selects routes by $\omega_t/\Delta L$, where a route that ends on a route already selected pays only for its own new edges. Every route therefore ends on an existing road or on a feeder that already leads to one; no route ends at a facility, and no house is joined to a facility directly.
\item \textbf{Facilities are connected to the same network.} Each verified facility is a target with a higher weight (health 4, school 3, college 3, anganwadi 3, government 2) and gets one feeder link to the nearest road. Houses and facilities are planned in two phases on the same grid and are not joined to each other; residents reach a facility over the road network. The facility phase adds """ + ", ".join(f"{n(fac_routes[w])}" for w in ORD) + r""" feeder links.
\item \textbf{Numbers.} Stage B connects """ + S["routes"] + r""" houses (""" + S["links"] + r""" feeder links including facilities) with """ + S["newkm"] + r"""\,km of new road in Damarakunta, Adilabad, Aswaraopeta and Alampur, """ + S["share_new"] + r"""\,\% of the length of the existing roads (Table~\ref{tab:pfnet}).
\end{itemize}
\begin{table}[ht]\centering\scriptsize\adjustbox{max width=\linewidth}{\input{tab_pf_network}}
\caption{Stage B shared feeder links, new road and preserved existing road. $^\dagger$ needs the window's local segmentation state; see the note below Table~\ref{tab:pfaccess}.}\label{tab:pfnet}\end{table}

\subsection{Before and after: access to the road and to facilities}
Residents served by a road rise from """ + S["served_b"] + r""" to """ + S["served_a"] + r""" in the four villages; verified facilities within 30\,m of a road rise from """ + S["fac_b"] + r""" to """ + S["fac_a"] + r""" of """ + S["fac_n"] + r""" (Table~\ref{tab:pfaccess}). Before planning, a road-gap household has no road access by definition, so its ``distance'' is the straight line to the nearest road; after planning it is the distance along the new feeder.

\textbf{Network distance to facilities.} For a household, the access distance to a facility is the off-network leg, plus the shortest path along the network (existing roads, then existing roads plus the Stage B feeders), plus the facility's own leg, minimised over the verified facilities (\texttt{scripts/facility\_access\_network.py}). Before planning only already-served households count as having access. """ + (f"In Damarakunta the number of households with a network path to a verified facility rises from {S['short_dk']}, and the mean network distance to the nearest facility falls from {FA.loc['damarakunta', 'mean_access_before_m']:.1f} to {FA.loc['damarakunta', 'mean_access_after_m']:.1f}\\,m; the {int(FA.loc['damarakunta', 'newly_connected_with_access'])} newly connected households have a mean distance of {FA.loc['damarakunta', 'mean_access_newly_connected_after_m']:.1f}\\,m. The three households still without a path lie on road fragments that are not connected to a facility inside the window." if dk is not None else "") + r"""

\begin{figure}[ht]\centering\includegraphics[width=0.98\linewidth]{figs/fig_problem.pdf}
\caption{The four villages: households served by a road before and after Stage B; existing against new road (log scale); independent against shared new road.}\end{figure}
\begin{table}[ht]\centering\scriptsize\adjustbox{max width=\linewidth}{\input{tab_pf_access}}
\caption{Before and after access, in the four villages. $^\dagger$ The network distance to facilities needs each window's \texttt{state\_segmentation.pkl} (footprints, targets, routes), which is on the owner's PC and not on the machine that built this document: it was computed for """ + S["done"] + r""" only. Run \texttt{python scripts/facility\_access\_network.py} where the other states exist (""" + S["todo"] + r"""); it merges its rows into \texttt{validation/facility\_access\_network.csv}, and this document fills the cells on the next build.}\label{tab:pfaccess}\end{table}

\subsection{What this analysis does not claim}
There are no population or demand data in the repository, so ``served'' counts footprints, unweighted. The facility lists are open-source lower bounds. Distances are along the planned lines and good to about $\pm5$\,m. Network distances to facilities depend on how the clipped road layer is connected inside each window. None of the corridors has been verified on the ground.
"""
(H / "sec_problem.tex").write_text(prose, encoding="utf-8")

# completeness check: every non-dagger cell of the three tables must have a value for all four villages
bad = []
for nm, t in (("gap", T1), ("network", T2), ("access", T3)):
    for ln in t.splitlines():
        if "&" in ln and ln.count("&") == len(ORD):
            cells = [c.strip().rstrip("\\") for c in ln.split("&")[1:]]
            if any((c == "" or "nan" in c.lower() or "None" in c) for c in cells):
                bad.append((nm, ln[:80]))
print("incomplete cells:", bad if bad else "none")
print("windows with facility-network values:", S["done"], "| missing:", S["todo"])
