"""Figures and generated tables for Unified_Mini_Major_Project_Guide_Review (docs/guide_review/).

Every number comes from a file in one of the two repositories:
  * mini project  : smart_village_infrastructure/final_MPS_project.ipynb  (hard-coded training logs in cell 16, printed outputs of cells 11/18/21)
  * major project : paper/erl/supplementary/loveda_epoch4_confusion_matrix.csv, DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE/validation/*.csv,
                    src.multivillage.pipeline_summary, the Damarakunta state/clearance pickles in data/villages/damarakunta_open (git-ignored, local)
Run:  python docs/guide_review/build_figures.py [path/to/final_MPS_project.ipynb]
"""
from __future__ import annotations

import json
import math
import re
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
NB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/user/archana519/smart_village_infrastructure/final_MPS_project.ipynb")
(H / "figs").mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight"})
BLUE, GREEN, RED, GOLD, GREY = "#1f5fa8", "#2a7f3f", "#b3261e", "#b8860b", "#777777"

nb = json.load(open(NB, encoding="utf-8"))
src = lambda i: "".join(nb["cells"][i]["source"])
out = lambda i: "".join("".join(o.get("text", "")) for o in nb["cells"][i].get("outputs", []) if o.get("output_type") == "stream")

# --------------------------------------------------------------------------- 1. training logs (notebook cell 16, "from your logs")
c16 = src(16)
arr = lambda name: [float(x) for x in re.search(name + r"\s*=\s*\[(.*?)\]", c16, re.S).group(1).split(",")]
loss, miou, mdice, acc, prec, rec, lr_enc = (arr(n) for n in ("loss", "miou", "mdice", "acc", "prec", "rec", "lr_enc"))
ep = np.arange(1, len(loss) + 1)
fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.2))
ax[0].plot(ep, loss, "o-", color=RED, ms=3); ax[0].set_title("Training loss"); ax[0].set_xlabel("epoch")
ax[1].plot(ep, miou, "o-", color=BLUE, ms=3, label="mIoU"); ax[1].plot(ep, mdice, "s-", color=GREEN, ms=3, label="mDice")
ax[1].axvline(4, color=GREY, ls="--", lw=0.8); ax[1].annotate("best: epoch 4\nmIoU 0.5380", (4, miou[3]), (5.2, 0.60), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
ax[1].set_title("Validation (LoveDA, 1,669 images)"); ax[1].set_xlabel("epoch"); ax[1].legend(frameon=False, loc="lower right")
ax[2].plot(ep, [x * 1e6 for x in lr_enc], "o-", color=GOLD, ms=3); ax[2].set_title(r"Encoder LR ($\times10^{-6}$, cosine)"); ax[2].set_xlabel("epoch")
fig.tight_layout(); fig.savefig(H / "figs/fig_training.pdf"); plt.close(fig)

# --------------------------------------------------------------------------- 2. confusion matrix -> corrected per-class metrics
cmdf = pd.read_csv(REPO / "paper/erl/supplementary/loveda_epoch4_confusion_matrix.csv", index_col=0)
names = list(cmdf.index)                      # Background, Building, Road, Water, Barren, Forest, Agricultural  (LoveDA ids 1..7)
cm = cmdf.values.astype(float)
tp = np.diag(cm); fp = cm.sum(0) - tp; fn = cm.sum(1) - tp
iou, dice, P, R = tp / (tp + fp + fn), 2 * tp / (2 * tp + fp + fn), tp / (tp + fp), tp / (tp + fn)
assert abs(iou.mean() - 0.5380) < 5e-4 and abs(dice.mean() - 0.6891) < 5e-4          # reproduces the checkpoint's reported mIoU / mDice
pix_acc = tp.sum() / cm.sum()
# the labels used in notebook cell 22 / inputs/segmentation_validation_loveda.json / the manuscripts (shifted by one class)
nb_names = ["Building", "Road", "Water", "Barren", "Forest", "Agriculture", "Other"]
rows = []
for i, n in enumerate(names):
    rows.append(f"{n.replace('Agricultural', 'Agriculture')} & {iou[i]*100:.2f} & {dice[i]*100:.2f} & {P[i]*100:.2f} & {R[i]*100:.2f} & {nb_names[i]}\\\\")
tab = ("\\begin{tabular}{lrrrrl}\n\\toprule\nLoveDA class (id order of the training code) & IoU (\\%) & Dice = F1 (\\%) & Precision (\\%) & Recall (\\%) & Label used in notebook cell 22\\\\\n\\midrule\n"
       + "\n".join(rows) + f"\n\\midrule\nMacro mean & {iou.mean()*100:.2f} & {dice.mean()*100:.2f} & {P.mean()*100:.2f} & {R.mean()*100:.2f} & \\\\\n\\bottomrule\n\\end{{tabular}}\n")
(H / "tab_perclass.tex").write_text(tab, encoding="utf-8")
fig, ax = plt.subplots(figsize=(3.6, 2.4))
x = np.arange(7); w = 0.38
ax.bar(x - w / 2, iou * 100, w, color=BLUE, label="IoU"); ax.bar(x + w / 2, dice * 100, w, color=GREEN, label="Dice / F1")
ax.set_xticks(x); ax.set_xticklabels([n[:5] + "." if len(n) > 6 else n for n in names], rotation=35, ha="right"); ax.set_ylabel("%"); ax.legend(frameon=False, ncol=2, loc="upper center")
ax.set_ylim(0, 105); ax.set_title("Per-class scores, epoch 4")
fig.tight_layout(); fig.savefig(H / "figs/fig_perclass.pdf"); plt.close(fig)
fig, ax = plt.subplots(figsize=(3.6, 3.0))
nrm = cm / cm.sum(1, keepdims=True) * 100
im = ax.imshow(nrm, cmap="Blues", vmin=0, vmax=100)
ax.set_xticks(range(7)); ax.set_yticks(range(7)); ax.set_xticklabels([n[:4] + "." for n in names], rotation=45, ha="right"); ax.set_yticklabels(names)
for i in range(7):
    for j in range(7):
        ax.text(j, i, f"{nrm[i, j]:.0f}", ha="center", va="center", fontsize=6, color="white" if nrm[i, j] > 55 else "black")
ax.set_xlabel("predicted"); ax.set_ylabel("ground truth (row-normalised, %)"); ax.set_title("Confusion matrix, epoch 4")
fig.tight_layout(); fig.savefig(H / "figs/fig_cm.pdf"); plt.close(fig)
facts = dict(bld_iou=iou[1] * 100, bld_dice=dice[1] * 100, bld_p=P[1] * 100, bld_r=R[1] * 100, bg_iou=iou[0] * 100, bg_dice=dice[0] * 100, bg_p=P[0] * 100, bg_r=R[0] * 100,
             miou=iou.mean() * 100, mdice=dice.mean() * 100, pix_acc=pix_acc * 100, total_px=cm.sum(), n_names=names)

# --------------------------------------------------------------------------- 3. mini-project outputs (notebook cells 10, 11, 18, 21)
sens = re.search(r"FINAL SENSITIVITY SUMMARY.*?-{10,}\n(.*?)\n\n", out(11) + "\n\n", re.S).group(1).strip().split("\n")
S = [l.split() for l in sens]                       # radius, before, after, proposed, length, efficiency
S = [[float(v) for v in r] for r in S]
fig, ax = plt.subplots(1, 2, figsize=(5.6, 2.0))
ax[0].plot([r[0] for r in S], [r[1] for r in S], "o-", color=RED, ms=3, label="connected before (%)"); ax[0].set_xlabel("connectivity radius r (px)"); ax[0].set_ylabel("%"); ax[0].legend(frameon=False)
ax[1].plot([r[0] for r in S], [r[3] for r in S], "s-", color=BLUE, ms=3, label="proposed links"); ax[1].set_xlabel("connectivity radius r (px)"); ax[1].legend(frameon=False)
fig.tight_layout(); fig.savefig(H / "figs/fig_mini_sensitivity.pdf"); plt.close(fig)
tab = "\\begin{tabular}{rrrrrr}\n\\toprule\n$r$ (px) & Connected before (\\%) & Connected after (\\%) & Proposed links & Total new road (px) & Mean path efficiency\\\\\n\\midrule\n"
tab += "\n".join(f"{int(r[0])} & {r[1]:.2f} & {r[2]:.2f} & {int(r[3])} & {r[4]:.2f} & {r[5]:.4f}\\\\" for r in S) + "\n\\bottomrule\n\\end{tabular}\n"
(H / "tab_mini_sensitivity.tex").write_text(tab, encoding="utf-8")
imgs = re.findall(r"Processing (\S+(?: \(1\))?\.png) \.\.\.\n\s+Buildings: (\d+) \| Before: ([\d.]+)% \| After: ([\d.]+)% \| Proposed: (\d+) \| Efficiency: ([\d.]+)", out(18))
tab = "\\begin{tabular}{lrrrrr}\n\\toprule\nLoveDA Test/Rural image & Buildings & Connected before (\\%) & Connected after (\\%) & Proposed links & Path efficiency\\\\\n\\midrule\n"
tab += "\n".join(f"{n.replace(' (1)', '')} & {b} & {bf} & {af} & {p} & {e}\\\\" for n, b, bf, af, p, e in imgs) + "\n\\bottomrule\n\\end{tabular}\n"
(H / "tab_mini_images.tex").write_text(tab, encoding="utf-8")
c21 = out(21)
g = lambda pat: re.search(pat, c21).group(1).strip()
mini = dict(images=len(imgs), total=g(r"Total buildings\s*:\s*(\d+)"), before=g(r"Connected before planning\s*:\s*(\d+)"), iso=g(r"Isolated before planning\s*:\s*(\d+)"),
            after=g(r"Connected after planning\s*:\s*(\d+)"), pb=g(r"Pooled connectivity before \(%\)\s*:\s*([\d.]+)"), pa=g(r"Pooled connectivity after \(%\)\s*:\s*([\d.]+)"),
            gain=g(r"improvement \(pp\)\s*:\s*([\d.]+)"), links=g(r"Total proposed connections\s*:\s*(\d+)"), length=g(r"Total proposed road length \(px\)\s*:\s*([\d.]+)"),
            eff=g(r"Path efficiency\s*:\s*([\d.]+ ± [\d.]+)"), single=out(10))
met = dict(re.findall(r"(\w+): ([\d.]+)", out(10)))

# --------------------------------------------------------------------------- 4. major project: four-window results + validation tables (all from CSV / modules)
from src.multivillage import pipeline_summary as PS, validation_tables as VT  # noqa: E402

M = {k: PS.collect(k) for k in PS.ORDER}
rows = []
for k in PS.ORDER:
    m = M[k]
    rows.append(f"{VT.NAME[k]} & {m['window_km2']:.3f} & {m['roads_km']:.1f} & {m['slope_mean_pct']:.2f} & {VT.n(m['buildings'])} & {VT.n(m['gap_targets'])} / {VT.n(m['routed'])} & {VT.n(sum(m['facilities'].values()))} & "
                f"{m['stageA_m']/1000:.2f} & {m['stageB_m']/1000:.2f} & {m['saving_pct']:.1f} & {VT.n(m['cost_lakh'])} & {m['crossings']}\\\\")
tab = ("\\begin{tabular}{lrrrrrrrrrrr}\n\\toprule\nWindow & Area (km$^2$) & Roads (km) & Mean slope (\\%) & Footprints & Targets / routed & Facilities & Stage A (km) & Stage B (km) & Saving (\\%) & Cost (Rs lakh) & Crossings\\\\\n\\midrule\n"
       + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
(H / "tab_windows.tex").write_text(tab, encoding="utf-8")
for name, fn in (("tab_footprint", VT.tab_footprint), ("tab_graphbase", VT.tab_steiner), ("tab_access", VT.tab_access), ("tab_omit", VT.tab_omission), ("tab_penalty", VT.tab_penalty)):
    (H / f"{name}.tex").write_text(fn(), encoding="utf-8")
fac = pd.read_csv(REPO / "DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE/validation/accessibility_facilities.csv")
rows = []
for w in PS.ORDER:
    for r in fac[fac.window == w].itertuples():
        rows.append(f"{VT.NAME[w] if r.Index == fac[fac.window == w].index[0] else ''} & {r.facility_type} & {r.facilities} & {r.reached_baseline} & {r.reached_stage_A} & {r.reached_stage_B}\\\\")
(H / "tab_facilities.tex").write_text("\\begin{tabular}{llrrrr}\n\\toprule\nWindow & Facility type & Verified & Within 30 m of a road (before) & Reached, Stage A & Reached, Stage B\\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n", encoding="utf-8")
funnel = []
for v, nm in (("damarakunta_open", "Damarakunta"), ("adilabad_urban_updated", "Adilabad"), ("aswaraopeta", "Aswaraopeta"), ("alampur", "Alampur")):
    d = REPO / "DELIVERABLES_CONTRIBUTION_3_MULTI_VILLAGE/facility_audit" / v
    p1, p2, p3 = (len(pd.read_csv(d / f)) for f in ("pass1_candidates.csv", "pass2_clusters.csv", "pass3_snapping.csv"))
    ver = pd.read_csv(d / "pass4_verified_facilities.csv")
    ex = len(pd.read_csv(d / "pass4_exclusions.csv"))
    funnel.append(f"{nm} & {p1} & {ex} & {p2} & {p3} & {len(ver)} & {int(ver.use_in_analysis.sum())} & {int((ver.confidence == 'high').sum())} / {int((ver.confidence == 'medium').sum())} / {int((ver.confidence == 'low').sum())}\\\\")
(H / "tab_funnel.tex").write_text("\\begin{tabular}{lrrrrrrr}\n\\toprule\nWindow & Harvested & Removed (logged) & Clusters after cleaning & Snapped to a footprint & Verified table & Used in analysis & Confidence high / medium / low\\\\\n\\midrule\n"
                                  + "\n".join(funnel) + "\n\\bottomrule\n\\end{tabular}\n", encoding="utf-8")

# --------------------------------------------------------------------------- 5. worked example (Damarakunta, 5 m clearance grid): g, h, f along one Stage A route
from src.multivillage import clearance as CL, grid_graph as GG, prepare as P  # noqa: E402
from shapely.geometry import Point  # noqa: E402

cfg, S0, ddir, vid = GG.load_window("damarakunta")
C = CL.compute_clearance(cfg, S0, ddir, cache_path=ddir / "clearance_network_v1.pkl", log=lambda *a: None)
world, fp = GG.build_world(cfg, S0, ddir)
grid = world.grid
prep = P.prepare_rasters(cfg, S0["cell"], ddir, log=lambda *a: None)
cs = cfg["cost_surface"]; base = {int(k): float(v) for k, v in cs["worldcover_cost"].items()}
fin = np.array([c for c in grid.cost if np.isfinite(c)]); cmin = float(fin.min())
ind = {r["target"]: r for r in C["houses"]["indep"]}; shr = {r["target"]: r for r in C["houses"]["shared"]}
r = ind["H0047"]
s0 = grid.idx_of(*r["net_geom"].coords[0]); path = [s0]; used = set(); cur = s0
for _ in range(len(r["edges"])):
    for i, e in enumerate(r["edges"]):
        if i in used:
            continue
        if cur in (e[0], e[1]):
            nxt = e[1] if cur == e[0] else e[0]; used.add(i); path.append(nxt); cur = nxt; break
roads_u = world.road_union
ex_rows, G_, Hh, F_ = [], [], [], []
cum = 0.0
for k, c in enumerate(path):
    x, y = grid.xy(c); rr, cc = divmod(c, grid.W2)
    code = int(prep["landcover"][(rr - 1) // 2, (cc - 1) // 2]); sl = float(prep["slope"][(rr - 1) // 2, (cc - 1) // 2])
    if k:
        a = path[k - 1]; step = grid.res * (1 if abs(a - c) in (1, grid.W2) else math.sqrt(2)); w = 0.5 * (grid.cost[a] + grid.cost[c]) * step; cum += w
    else:
        step, w = 0.0, 0.0
    d = Point(x, y).distance(roads_u)
    h = 0.0 if k == len(path) - 1 else cmin * d
    G_.append(cum); Hh.append(h); F_.append(cum + h)
    comp = f"{base[code]:.0f} + {cs['slope_weight']:.0f}\\cdot\\min({sl:.2f},10)/10"
    ex_rows.append(f"{k} & ({x:.1f}, {y:.1f}) & {code} & {sl:.2f} & {grid.cost[c]:.3f} & {step:.2f} & {w:.3f} & {cum:.2f} & {h:.2f} & {cum + h:.2f}\\\\")
tab = ("\\begin{tabular}{rlrrrrrrrr}\n\\toprule\n$n$ & UTM 44N $(x,y)$ (m) & WC & slope ($^\\circ$) & $c(n)$ & $s$ (m) & $w(n_{k-1},n_k)$ & $g(n)$ & $h(n)$ & $f(n)$\\\\\n\\midrule\n" + "\n".join(ex_rows) + "\n\\bottomrule\n\\end{tabular}\n")
(H / "tab_astar_example.tex").write_text(tab, encoding="utf-8")
fig, ax = plt.subplots(figsize=(3.6, 2.2))
ax.plot(range(len(path)), G_, "o-", color=BLUE, ms=3, label=r"$g(n)$"); ax.plot(range(len(path)), Hh, "s-", color=GREEN, ms=3, label=r"$h(n)=c_{\min}\,d(n,\mathrm{road})$")
ax.plot(range(len(path)), F_, "^-", color=RED, ms=3, label=r"$f(n)=g+h$"); ax.axhline(G_[-1], color=GREY, ls="--", lw=0.8); ax.text(0.2, G_[-1] + 3, f"optimal cost {G_[-1]:.1f}", fontsize=7)
ax.set_xlabel("node index along the route (5 m cells)"); ax.set_ylabel("cost-surface units"); ax.legend(frameon=False, fontsize=6.5, loc="center left")
fig.tight_layout(); fig.savefig(H / "figs/fig_astar_example.pdf"); plt.close(fig)
share = []
for t in shr:
    share.append((ind[t]["cost"] - shr[t]["cost"], t, ind[t]["cost"], sum(e[2] for e in ind[t]["edges"]), shr[t]["cost"], sum(e[2] for e in shr[t]["edges"])))
share.sort(reverse=True)
ex2 = dict(t=share[0][1], a_cost=share[0][2], a_len=share[0][3], b_cost=share[0][4], b_len=share[0][5], n_short=sum(1 for s in share if s[0] > 1e-6), n=len(share),
           sum_a=sum(ind[t]["cost"] for t in shr), sum_b=sum(shr[t]["cost"] for t in shr),
           u_a=sum(e[2] for e in {tuple(e[:2]): e for q in C["houses"]["indep"] for e in q["edges"]}.values()),
           u_b=sum(e[2] for e in {tuple(e[:2]): e for q in C["houses"]["shared"] for e in q["edges"]}.values()))
from pyproj import Transformer  # noqa: E402
x0, y0 = grid.xy(path[0]); lon, lat = Transformer.from_crs(32644, 4326, always_xy=True).transform(x0, y0)
facts.update(mini=mini, met=met, ex2=ex2, cmin=cmin, ex_target="H0047", ex_edges=len(r["edges"]), ex_cost=G_[-1], ex_lat=lat, ex_lon=lon, ex_x=x0, ex_y=y0, ex_len=r["own_len_m"], ex_lane=r["lane_m"], ex_snap=r["end_snap_m"],
             ex_cells=int(np.isfinite(np.array(grid.cost)).sum()), grid_hw=(grid.H, grid.W))
# TikZ-friendly macro file with the scalar facts quoted in the text
mac = []
def macro(name, val):
    mac.append(f"\\newcommand{{\\{name}}}{{{val}}}")
for k, v in dict(BldIoU=f"{facts['bld_iou']:.2f}", BldDice=f"{facts['bld_dice']:.2f}", BldP=f"{facts['bld_p']:.2f}", BldR=f"{facts['bld_r']:.2f}", BgIoU=f"{facts['bg_iou']:.2f}", BgDice=f"{facts['bg_dice']:.2f}",
                 BgP=f"{facts['bg_p']:.2f}", BgR=f"{facts['bg_r']:.2f}", MIoU=f"{facts['miou']:.2f}", MDice=f"{facts['mdice']:.2f}", PixAcc=f"{facts['pix_acc']:.2f}",
                 MiniTotal=mini["total"], MiniBefore=mini["before"], MiniIso=mini["iso"], MiniAfter=mini["after"], MiniPB=mini["pb"], MiniPA=mini["pa"], MiniGain=mini["gain"], MiniLinks=mini["links"],
                 MiniLen=mini["length"], MiniEff=mini["eff"].replace("±", "$\\pm$"), CMin=f"{cmin:.3f}", ExCost=f"{G_[-1]:.1f}", ExLat=f"{lat:.5f}", ExLon=f"{lon:.5f}", ExX=f"{x0:.1f}", ExY=f"{y0:.1f}",
                 ExLen=f"{r['own_len_m']:.1f}", ExLane=f"{r['lane_m']:.1f}", ExSnap=f"{r['end_snap_m']:.2f}", ExNedge=len(r["edges"]),
                 ExT=ex2["t"], ExAcost=f"{ex2['a_cost']:.1f}", ExAlen=f"{ex2['a_len']:.1f}", ExBcost=f"{ex2['b_cost']:.1f}", ExBlen=f"{ex2['b_len']:.1f}", ExNshort=ex2["n_short"], ExN=ex2["n"],
                 ExSumA=f"{ex2['sum_a']:,.1f}".replace(",", "{,}"), ExSumB=f"{ex2['sum_b']:,.1f}".replace(",", "{,}"), ExUa=f"{ex2['u_a']:,.1f}".replace(",", "{,}"), ExUb=f"{ex2['u_b']:,.1f}".replace(",", "{,}"),
                 GridH=grid.H, GridW=grid.W, GridCells=f"{int(np.isfinite(np.array(grid.cost)).sum()):,}".replace(",", "{,}")).items():
    macro(k, v)
(H / "macros.tex").write_text("\n".join(mac) + "\n", encoding="utf-8")
print("figures/tables written to", H)
print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in facts.items() if k in ("bld_iou", "bld_dice", "bld_p", "bld_r", "bg_iou", "miou", "mdice", "pix_acc", "cmin")})
print(mini)

# --------------------------------------------------------------------------- 6. guide's problem formulation across the four villages
import runpy  # noqa: E402
runpy.run_path(str(H / 'build_problem.py'))
