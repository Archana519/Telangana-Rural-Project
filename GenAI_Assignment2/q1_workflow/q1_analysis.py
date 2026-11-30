#!/usr/bin/env python3
"""Q1 - synthetic student-performance dataset + the checks/analyses the LLM-agent workflow would trigger.

All data are SYNTHETIC (random numbers, no real students). Relationships are built into the generator,
so findings demonstrate that the pipeline works; they are NOT real-world claims.
Run:  python q1_analysis.py   -> writes raw/clean CSV, results.json and figure q1_eda.png
"""
import json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(42)

# ---------- 1. synthetic data (n=300) with deliberately injected quality problems ----------
n = 300
sec = rng.choice(["A", "B", "C"], n)
att = np.clip(rng.normal(77, 12, n), 35, 100)
asg = np.clip(0.55 * att + rng.normal(38, 14, n) - (sec == "C") * 5, 0, 100)
internal = np.clip(0.22 * att + 0.08 * asg + rng.normal(8, 4, n), 0, 40)
endsem = np.clip(0.55 * internal + 0.18 * att + 0.10 * asg + rng.normal(-6, 5, n), 0, 60)
df = pd.DataFrame({"student_id": [f"S{i:03d}" for i in range(1, n + 1)], "section": sec,
                   "attendance_pct": att.round(1), "internal_marks_40": internal.round(1),
                   "assignment_completion_pct": asg.round(1), "endsem_marks_60": endsem.round(1)})
df.loc[rng.choice(n, 12, replace=False), "attendance_pct"] = np.nan          # missing
df.loc[rng.choice(n, 8, replace=False), "endsem_marks_60"] = np.nan          # missing
df.loc[rng.choice(n, 5, replace=False), "attendance_pct"] = [105, 110, 120, 101, 108]   # impossible (>100)
df.loc[rng.choice(n, 4, replace=False), "internal_marks_40"] = [44, 47, 52, 41]          # > max marks
df = pd.concat([df, df.sample(6, random_state=1)], ignore_index=True)       # 6 duplicate rows
df.to_csv(f"{HERE}/students_synthetic_raw.csv", index=False)

# ---------- 2. data-quality checks (the 'tool call' an agent would run first) ----------
dq = {"rows_raw": len(df), "duplicate_rows": int(df.duplicated().sum()),
      "missing_per_column": {k: int(v) for k, v in df.isna().sum().items() if v},
      "attendance_gt_100": int((df.attendance_pct > 100).sum()),
      "internal_gt_40": int((df.internal_marks_40 > 40).sum())}
c = df.drop_duplicates().copy()
c.loc[c.attendance_pct > 100, "attendance_pct"] = np.nan   # impossible -> treat as missing (flagged, not silently fixed)
c.loc[c.internal_marks_40 > 40, "internal_marks_40"] = np.nan
c = c.dropna().reset_index(drop=True)                       # complete-case analysis (assumption stated in report)
dq["rows_clean"] = len(c)
c["total_100"] = c.internal_marks_40 + c.endsem_marks_60
c["pass"] = (c.endsem_marks_60 >= 24) & (c.total_100 >= 40)   # assumed rule: >=40% in end-sem and >=40/100 overall
c.to_csv(f"{HERE}/students_synthetic_clean.csv", index=False)
dq["overall_pass_rate"] = float(c["pass"].mean())

# ---------- 3. analytical questions ----------
res = {"data_quality": dq}
# Q-A trend: end-sem vs attendance band
c["att_band"] = pd.cut(c.attendance_pct, [0, 65, 75, 85, 100.01], labels=["<65", "65-75", "75-85", ">=85"], right=False)
g = c.groupby("att_band", observed=True).agg(n=("pass", "size"), mean_endsem=("endsem_marks_60", "mean"), pass_rate=("pass", "mean")).round(3)
res["QA_attendance_band"] = g.reset_index().astype({"att_band": str}).to_dict("records")
res["QA_spearman_att_vs_endsem"] = float(c.attendance_pct.rank().corr(c.endsem_marks_60.rank()))

# Q-B group comparison: section means + permutation test (no scipy needed)
means = c.groupby("section").endsem_marks_60.agg(["count", "mean", "std"]).round(2)
res["QB_section_means"] = means.reset_index().to_dict("records")
def perm_p(x, y, B=10000):
    obs = abs(x.mean() - y.mean()); pooled = np.concatenate([x, y]); r = np.random.default_rng(0); k = 0
    for _ in range(B):
        r.shuffle(pooled); k += abs(pooled[:len(x)].mean() - pooled[len(x):].mean()) >= obs
    return (k + 1) / (B + 1)
ab = c[c.section.isin(["A", "B"])]; ac = c[c.section.isin(["A", "C"])]
res["QB_perm_p_A_vs_B"] = perm_p(c[c.section == "A"].endsem_marks_60.values, c[c.section == "B"].endsem_marks_60.values)
res["QB_perm_p_A_vs_C"] = perm_p(c[c.section == "A"].endsem_marks_60.values, c[c.section == "C"].endsem_marks_60.values)

# Q-C factors: correlations + standardised OLS
cols = ["attendance_pct", "internal_marks_40", "assignment_completion_pct"]
res["QC_pearson_with_endsem"] = {k: round(float(c[k].corr(c.endsem_marks_60)), 3) for k in cols}
X = ((c[cols] - c[cols].mean()) / c[cols].std()).values; y = ((c.endsem_marks_60 - c.endsem_marks_60.mean()) / c.endsem_marks_60.std()).values
Xd = np.c_[np.ones(len(X)), X]; beta, *_ = np.linalg.lstsq(Xd, y, rcond=None)
r2 = 1 - ((y - Xd @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
res["QC_standardised_beta"] = {k: round(float(b), 3) for k, b in zip(cols, beta[1:])}; res["QC_R2"] = round(float(r2), 3)
json.dump(res, open(f"{HERE}/results.json", "w"), indent=1, default=str)

# ---------- 4. figure ----------
fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
ax[0].bar(g.index.astype(str), g.pass_rate * 100, color="#2b6cb0"); ax[0].set_ylim(0, 105)
for i, (v, k) in enumerate(zip(g.pass_rate * 100, g.n)): ax[0].text(i, v + 2, f"{v:.0f}%\n(n={k})", ha="center", fontsize=8)
ax[0].set_xlabel("attendance band (%)"); ax[0].set_ylabel("pass rate (%)"); ax[0].set_title("Q-A: pass rate by attendance band", fontsize=9)
for s, col in zip("ABC", ["#2b6cb0", "#dd6b20", "#2f855a"]):
    d = c[c.section == s]; ax[1].scatter(d.internal_marks_40, d.endsem_marks_60, s=9, alpha=.6, label=f"Sec {s}", color=col)
ax[1].set_xlabel("internal marks (/40)"); ax[1].set_ylabel("end-sem marks (/60)"); ax[1].legend(fontsize=7); ax[1].set_title("Q-B: sections compared (synthetic)", fontsize=9)
cm = c[cols + ["endsem_marks_60"]].corr().values; lab = ["attend.", "internal", "assign.", "end-sem"]
im = ax[2].imshow(cm, vmin=-1, vmax=1, cmap="RdBu_r"); ax[2].set_xticks(range(4)); ax[2].set_xticklabels(lab, fontsize=7); ax[2].set_yticks(range(4)); ax[2].set_yticklabels(lab, fontsize=7)
for i in range(4):
    for j in range(4): ax[2].text(j, i, f"{cm[i, j]:.2f}", ha="center", va="center", fontsize=7)
ax[2].set_title("Q-C: correlation matrix", fontsize=9)
fig.tight_layout(); fig.savefig(f"{HERE}/q1_eda.png", dpi=170)
print(json.dumps(res, indent=1, default=str))
