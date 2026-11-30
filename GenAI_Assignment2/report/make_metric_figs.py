#!/usr/bin/env python3
"""Figures from the MEASURED Q3 results (metrics.json): metric comparison + training curves."""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f"{H}/../q3_prototype/results/metrics.json")); OUT = f"{H}/../figures"
M = R["metrics"]; ref = R["reference_synthetic_val_set"]
rows = [("Random", M["Random"]), ("Bigram", M["Bigram T=1.0"]), ("LSTM", M["LSTM T=1.0"]), ("LSTM+beat", M["LSTM+beat T=1.0"])]
keys = [("in_scale_fraction", "notes in best-fit key"), ("final_note_is_tonic", "final note = tonic"), ("complete_bars", "complete bars"), ("motif_repetition", "motif repeated")]
fig, ax = plt.subplots(1, 4, figsize=(11.5, 2.9), sharey=True)
cols = ["#9ca3af", "#f59e0b", "#2b6cb0", "#16a34a"]
for a, (k, t) in zip(ax, keys):
    v = [d[k][0] for _, d in rows]; e = [d[k][1] for _, d in rows]
    a.bar([n for n, _ in rows], v, yerr=e, color=cols, capsize=2)
    a.axhline(ref[k], color="k", ls="--", lw=1); a.set_title(t, fontsize=9); a.set_ylim(0, 1.08); a.tick_params(axis="x", labelsize=7, rotation=25)
    for i, x in enumerate(v): a.text(i, x + .03, f"{x:.2f}", ha="center", fontsize=7)
ax[0].set_ylabel("fraction of melodies / notes"); fig.suptitle("Fig. 4  Measured results (T = 1.0, 200 melodies x seeds; dashed line = synthetic reference set)", fontsize=9, y=1.02)
fig.tight_layout(); fig.savefig(f"{OUT}/q3_metrics.png", dpi=200, bbox_inches="tight"); plt.close(fig)
fig, ax = plt.subplots(figsize=(4.6, 2.8))
for s, h in R["curves"].items():
    h = np.array(h); ax.plot(h[:, 0], h[:, 2], label=f"val, seed {s}"); ax.plot(h[:, 0], h[:, 1], ls=":", color=ax.lines[-1].get_color())
ax.set_xlabel("epoch"); ax.set_ylabel("perplexity"); ax.set_ylim(8, 40); ax.legend(fontsize=7); ax.set_title("LSTM training (solid = val, dotted = train)", fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/q3_training.png", dpi=200); plt.close(fig)
print("ok")
