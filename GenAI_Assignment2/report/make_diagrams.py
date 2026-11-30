#!/usr/bin/env python3
"""Draws the three block diagrams (Q1 workflow, Q2 architecture, Q3 prototype) used in the report."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(OUT, exist_ok=True)
PAL = {"data": "#dbeafe", "llm": "#fde68a", "tool": "#d1fae5", "human": "#fecaca", "out": "#e9d5ff", "ops": "#e5e7eb"}


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, kind="data", fs=8, bold_first=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=PAL[kind], ec="#374151", lw=1))
    lines = text.split("\n")
    if bold_first and len(lines) > 1:
        ax.text(x + w / 2, y + h - 0.13, lines[0], ha="center", va="top", fontsize=fs, fontweight="bold")
        ax.text(x + w / 2, y + h - 0.13 - 0.2, "\n".join(lines[1:]), ha="center", va="top", fontsize=fs - 1.2, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold_first else None)
    return (x, y, w, h)


def arrow(ax, p, q, label="", style="-|>", ls="-", rad=0.0, color="#111827", fs=7, lo=(0, 0.08)):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=11, lw=1.2, ls=ls, color=color, connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text((p[0] + q[0]) / 2 + lo[0], (p[1] + q[1]) / 2 + lo[1], label, ha="center", va="bottom", fontsize=fs, color="#374151", style="italic")


def q1():
    fig, ax = canvas(11.5, 5.3)
    ax.text(5.75, 5.1, "Fig. 1  LLM-assisted data-science workflow (student-performance dataset)", ha="center", fontsize=10, fontweight="bold")
    W, H = 2.55, 1.35
    b1 = box(ax, 0.25, 3.0, W, H, "1  Data input\nCSV/LMS export: attendance,\ninternal marks, assignments,\nend-sem result. IDs anonymised", "data")
    b2 = box(ax, 4.45, 3.0, W, H, "2  Data-quality checks\nschema/types, missing values,\nrange (0-100, 0-40), duplicates,\noutliers -> quality report", "tool")
    b3 = box(ax, 8.65, 3.0, W, H, "3  Exploratory analysis\nsummary stats, distributions,\ngroup tables, correlations\n(code run on the data)", "tool")
    b4 = box(ax, 8.65, 0.55, W, H, "4  LLM / agent\nreads question + schema only,\nplans steps, writes pandas code,\nexplains tool output", "llm")
    b5 = box(ax, 4.45, 0.55, W, H, "5  Tool / code execution\nsandboxed Python (pandas, stats);\nreturns tables, plots, errors\n(logged and re-runnable)", "tool")
    b6 = box(ax, 0.25, 0.55, W, H, "6  Human check + results\nanalyst verifies code, re-runs,\nchecks claims vs. numbers;\n-> report, charts, caveats", "human")
    arrow(ax, (0.25 + W, 3.68), (4.45, 3.68)); arrow(ax, (4.45 + W, 3.68), (8.65, 3.68))
    arrow(ax, (4.45, 3.35), (0.25 + W, 3.35), "fail: fix / flag to analyst", ls="--", lo=(0, -0.3))
    arrow(ax, (8.65 + W / 2, 3.0), (8.65 + W / 2, 0.55 + H), "schema + findings\n(no raw student rows)", lo=(0.95, -0.1))
    arrow(ax, (8.65, 1.4), (4.45 + W, 1.4), "code request", lo=(0, 0.05))
    arrow(ax, (4.45 + W, 0.85), (8.65, 0.85), "results / errors", lo=(0, -0.28))
    arrow(ax, (4.45, 1.2), (0.25 + W, 1.2), "outputs for review")
    ax.text(5.75, 2.45, "analyst question (natural language) -> step 4;  data flows 1 -> 2 -> 3;  step 5 reads the cleaned data",
            ha="center", fontsize=7.5, color="#374151")
    ax.text(5.75, 0.12, "Colour key:  blue = data   green = tool/code   yellow = LLM   red = human checkpoint", ha="center", fontsize=7.5, color="#374151")
    fig.savefig(f"{OUT}/q1_workflow.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def poly(ax, pts, label="", lpos=None, fs=7, color="#111827", ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1], ys[:-1], color=color, lw=1.2, ls=ls)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=11, lw=1.2, color=color, ls=ls))
    if label:
        ax.text(*lpos, label, ha="center", va="bottom", fontsize=fs, style="italic", color="#374151")


def q2():
    fig, ax = canvas(12.4, 6.6)
    ax.text(6.2, 6.4, "Fig. 2  Production architecture for the course-notes Q&A assistant", ha="center", fontsize=10, fontweight="bold")
    box(ax, 0.2, 4.2, 1.7, 1.0, "Student\nweb / LMS chat UI\nSSO login", "data")
    box(ax, 2.35, 4.2, 1.9, 1.0, "API gateway\nauth, rate limit,\nPII / secret scrub", "ops")
    box(ax, 4.7, 4.2, 2.1, 1.0, "Orchestrator\nsystem prompt + question\n+ retrieved notes", "llm")
    box(ax, 7.25, 4.2, 2.0, 1.0, "LLM endpoint\n(hosted / self-hosted)\ntemp 0, max tokens", "llm")
    box(ax, 9.6, 4.2, 2.0, 1.0, "Output guardrails\ncitation + groundedness\ncheck, safety filter", "tool")
    box(ax, 4.7, 2.55, 2.1, 1.0, "Retriever\nhybrid (BM25 + vectors)\ntop-k note chunks", "tool")
    box(ax, 7.25, 2.55, 2.0, 1.0, "Notes store\nfaculty-approved,\nversioned chunks", "data")
    box(ax, 9.6, 2.55, 2.0, 1.0, "Ingestion\nfaculty approval ->\nchunk -> embed -> index", "data")
    for p, q in [((1.9, 4.7), (2.35, 4.7)), ((4.25, 4.7), (4.7, 4.7)), ((6.8, 4.7), (7.25, 4.7)), ((9.25, 4.7), (9.6, 4.7))]:
        arrow(ax, p, q)
    arrow(ax, (5.75, 4.2), (5.75, 3.55)); arrow(ax, (6.8, 3.05), (7.25, 3.05)); arrow(ax, (9.6, 3.05), (9.25, 3.05))
    poly(ax, [(10.6, 5.2), (10.6, 5.75), (1.05, 5.75), (1.05, 5.2)], "answer + sources (or 'not in the notes')", (5.8, 5.78))
    box(ax, 0.2, 0.35, 3.7, 1.5, "Feedback loop\nthumbs up/down + 'wrong' flag -> faculty\nreview queue -> new test cases, note fixes;\nweekly regression run on the golden test set", "human")
    box(ax, 4.15, 0.35, 3.7, 1.5, "Monitoring / observability\nlogs w/o PII: latency p50/p95, tokens & cost,\nerror rate, abstain rate, retrieval score,\nsampled groundedness; dashboards + alerts", "ops")
    box(ax, 8.1, 0.35, 3.5, 1.5, "Failure handling\ntimeouts + retry/backoff, circuit breaker;\nfallback = show top note passages only;\nstatus banner; kill-switch / prompt rollback", "ops")
    arrow(ax, (1.05, 4.2), (1.05, 1.85), ls="--", color="#6b7280")
    arrow(ax, (3.3, 4.2), (4.6, 1.85), ls="--", color="#6b7280")
    poly(ax, [(11.6, 4.45), (12.15, 4.45), (12.15, 1.1), (11.6, 1.1)], "errors /\ntimeouts", (12.15, 2.9), color="#6b7280", ls="--")
    ax.text(6.2, 0.08, "Privacy/security: SSO, encrypted transit + storage, only the question (no student records) goes to the model, log retention limit, "
            "prompt-injection filtering of retrieved text", ha="center", fontsize=7, color="#374151")
    fig.savefig(f"{OUT}/q2_architecture.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def q3():
    fig, ax = canvas(11.8, 4.4)
    ax.text(5.9, 4.2, "Fig. 3  Prototype workflow: LSTM melody generator (training, generation, evaluation)", ha="center", fontsize=10, fontweight="bold")
    y, h, w = 2.1, 1.3, 1.95
    xs = [0.15, 2.3, 4.45, 6.6, 8.75]
    box(ax, xs[0], y, w, h, "1  Corpus\n836 melodies: synthetic\n8-bar rule generator +\n3 public-domain tunes x12 keys", "data")
    box(ax, xs[1], y, w, h, "2  Tokeniser\nnote = (MIDI pitch, duration)\n225-token vocab + BOS/EOS", "tool")
    box(ax, xs[2], y, w, h, "3  LSTM model\nembedding(64) -> 2 x LSTM(192)\n-> softmax; next-note loss", "llm")
    box(ax, xs[3], y, w, h, "4  Sampler\ntemperature sampling;\noptional user 'prime'\n(first notes) ; stop at EOS", "llm")
    box(ax, xs[4], y, w, h, "5  Output\nMIDI + WAV + piano roll\n(new melody)", "out")
    for i in range(4):
        arrow(ax, (xs[i] + w, y + h / 2), (xs[i + 1], y + h / 2))
    ax.text(0.15 + 0.5, 3.55, "INPUT (training): note sequences", fontsize=7.5, color="#374151")
    ax.text(8.75, 3.55, "OUTPUT: generated melody", fontsize=7.5, color="#374151")
    box(ax, 2.3, 0.2, 4.3, 1.1, "6  Evaluation (measured)\nperplexity (val + held-out tunes); in-key rate, tonic ending,\nbar completion, interval stats, motif repetition, n-gram novelty", "human")
    box(ax, 6.95, 0.2, 3.75, 1.1, "Baselines for comparison\nuniform-random notes; bigram Markov chain;\nLSTM + beat-position input (ablation)", "ops")
    arrow(ax, (xs[3] + w / 2, y), (4.6, 1.3), ls="--"); arrow(ax, (6.95, 0.75), (6.6, 0.75), ls="--")
    arrow(ax, (xs[4] + w / 2, y), (9.6, 1.3), ls="--")
    fig.savefig(f"{OUT}/q3_workflow.png", dpi=200, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    q1(); q2(); q3(); print("diagrams written to", os.path.abspath(OUT))
