"""Draw the study's figures from the committed result files. No raw data needed.

Reads results/benchmark.md and results/benchmark_groups.csv. Writes assets/main.png, assets/main.svg,
assets/by_family.png and assets/placebo.png. Every plotted number comes from those two files.

Usage: python -m flood.make_figures
"""

from __future__ import annotations

import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from flood.hand_groups import ROOT  # noqa: E402

INK, INK2, GRID, ACCENT, MUTE, FIT = "#191919", "#5f5f5f", "#e7e7e7", "#257de0", "#a8a8a8", "#4a4a4a"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "svg.fonttype": "none"})

SHOW = [  # (name in results file, label in figure, role)
    ("budget sort", "Sort by contract size", "accent"),
    ("rule 2 (within budget band)", "Rule 2", "plain"),
    ("logistic", "Logistic model", "fit"),
    ("rule 1 (award fields)", "Rule 1", "plain"),
    ("boosted trees", "Boosted trees", "fit"),
    ("PU bagging (logistic)", "PU bagging", "fit"),
    ("biggest contractor", "Biggest contractor first", "plain"),
    ("repeated budget", "Repeated budget", "plain"),
]
COLOR = {"accent": ACCENT, "fit": FIT, "plain": MUTE}


def groups() -> pd.DataFrame:
    return pd.read_csv(ROOT / "results" / "benchmark_groups.csv")


def primary() -> tuple[float, float, float]:
    """Best model minus budget sort at k=50, in groups, with its bootstrap interval (logistic row)."""
    text = (ROOT / "results" / "benchmark.md").read_text()
    m = re.search(r"\| logistic \| ([+-][\d.]+) \| ([+-][\d.]+) of (\d+) \| ([+-][\d.]+) to ([+-][\d.]+) \|", text)
    n = int(m.group(3))
    return float(m.group(2)), float(m.group(4)) * n, float(m.group(5)) * n


def p_value() -> float:
    return float(re.search(r"\*\*([\d.]+)\*\*", (ROOT / "results" / "benchmark.md").read_text()).group(1))


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, colors=INK2, labelsize=9)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def main_figure():
    g = groups()
    n = g[g.method == "random"].group_id.nunique()
    tot = {k: g.groupby("method")[f"found_k{k}"].sum() for k in (50, 100)}
    diff, lo, hi = primary()
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 5.4), sharey=True, facecolor="white")
    fig.subplots_adjust(left=0.25, right=0.97, top=0.74, bottom=0.2, wspace=0.08)
    ys = np.arange(len(SHOW))[::-1]
    for ax, k in zip(axes, (50, 100)):
        style(ax)
        rnd = tot[k]["random"]
        ax.axvline(rnd, color=INK2, lw=1, ls=(0, (4, 3)), zorder=2)
        ax.text(rnd + 0.15, -0.55, f"random order {rnd:.1f}", ha="left", va="bottom", fontsize=8.5, color=INK2)
        for y, (name, _, role) in zip(ys, SHOW):
            v = tot[k][name]
            ax.plot([0, v], [y, y], color=COLOR[role], lw=1.2, alpha=0.5, zorder=3)
            ax.plot(v, y, "o", ms=9, color=COLOR[role], mec="white", mew=1.8, zorder=4)
            ax.annotate(f"{v:.1f}", (v, y), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=9,
                        color=INK if role == "accent" else INK2, bbox=dict(fc="white", ec="none", pad=0.6), fontweight="bold" if role == "accent" else "normal")
        ax.set_xlim(-0.5, 22 if k == 100 else 11)
        ax.set_xticks(range(0, 21, 5) if k == 100 else range(0, 11, 2))
        ax.set_ylim(-0.7, len(SHOW) - 0.3)
        ax.set_title(f"Top {k} of 860 projects", loc="left", fontsize=10.5, color=INK, pad=6)
        ax.set_xlabel(f"label groups found, of {n}", fontsize=9, color=INK2)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([lab for _, lab, _ in SHOW], fontsize=10, color=INK)
    for t, (_, _, role) in zip(axes[0].get_yticklabels(), SHOW):
        if role == "accent":
            t.set_fontweight("bold")
    fig.text(0.02, 0.95, "No fitted model beat sorting by contract size at the top 50", fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.885, f"Audited flood control projects found by each method, 860 projects of one district office, {n} label groups.",
             fontsize=10, color=INK2, va="top")
    fig.text(0.02, 0.845, f"Best fitted model minus size sort at the top 50: {diff:+.1f} groups (95% interval {lo:+.1f} to {hi:+.1f}, one-sided p = {p_value():.2f}).",
             fontsize=10, color=INK2, va="top")
    fig.text(0.02, 0.075, f"At the top 100, PU bagging finds {tot[100]['PU bagging (logistic)']:.1f} against {tot[100]['budget sort']:.1f} for the size sort. The test was fixed at the top 50, so that gap is a lead.",
             fontsize=8.5, color=INK, fontweight="bold")
    fig.text(0.02, 0.035, "Expected groups found, averaged over 300 random tie-breaks, leaving one contractor family out of training. "
             "Models are ranked on projects they never trained on.", fontsize=8, color=INK2)
    fig.savefig(ROOT / "assets" / "main.png", dpi=200)
    fig.savefig(ROOT / "assets" / "main.svg")
    plt.close(fig)


def family_figure():
    g = groups()
    big = ["Contractor A", "Contractor B", "Contractor C"]
    g["fold"] = np.where(g.family.isin(big), g.family, "All smaller families")
    folds = big + ["All smaller families"]
    rows = [("random", "Random order", MUTE), ("budget sort", "Sort by contract size", ACCENT),
            ("rule 1 (award fields)", "Rule 1", MUTE), ("logistic", "Logistic model", FIT), ("boosted trees", "Boosted trees", FIT)]
    fig, axes = plt.subplots(1, 4, figsize=(10, 3.9), facecolor="white", gridspec_kw={"width_ratios": [16, 11, 6, 9]})
    fig.subplots_adjust(left=0.2, right=0.985, top=0.68, bottom=0.18, wspace=0.12)
    ys = np.arange(len(rows))[::-1]
    for i, (ax, f) in enumerate(zip(axes, folds)):
        style(ax)
        sub = g[g.fold == f]
        size = sub[sub.method == "random"].group_id.nunique()
        for y, (name, _, col) in zip(ys, rows):
            v = sub[sub.method == name].found_k50.sum()
            ax.plot([0, v], [y, y], color=col, lw=1.2, alpha=0.5)
            ax.plot(v, y, "o", ms=8, color=col, mec="white", mew=1.6, zorder=4)
            ax.annotate(f"{v:.1f}", (v, y), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8.5, color=INK2)
        ax.set_xlim(-0.4, size + 0.4)
        ax.set_ylim(-0.6, len(rows) - 0.3)
        ax.set_title(f"{f}\n{size} groups", loc="left", fontsize=9.5, color=INK, pad=6)
        ax.set_xticks(range(0, size + 1, 5 if size > 9 else 3))
        ax.set_yticks(ys if i == 0 else [])
        if i == 0:
            ax.set_yticklabels([r[1] for r in rows], fontsize=9.5, color=INK)
    fig.text(0.015, 0.95, "Where each method finds groups", fontsize=15, fontweight="bold", color=INK, va="top")
    fig.text(0.015, 0.875, "Groups found in the top 50, split by the contractor family held out of training. Most of the signal sits in one or two families.",
             fontsize=9.5, color=INK2, va="top")
    fig.text(0.015, 0.03, "Source: results/benchmark_groups.csv. Each panel ranks its own fold of the pool.", fontsize=8, color=INK2)
    fig.savefig(ROOT / "assets" / "by_family.png", dpi=200)
    plt.close(fig)


def placebo_figure():
    text = (ROOT / "results" / "benchmark.md").read_text()
    n = 42
    rows = []
    for m in ("logistic", "boosted trees"):
        r = re.search(rf"\| {m} \| ([+-][\d.]+) \| ([+-][\d.]+) to ([+-][\d.]+) \| ([+-][\d.]+) \| [\d.]+ \|", text)
        pm, plo, phi, real = (float(r.group(i)) * n for i in (1, 2, 3, 4))
        b = re.search(rf"\| {m} \| [+-][\d.]+ \| [+-][\d.]+ of \d+ \| ([+-][\d.]+) to ([+-][\d.]+) \|", text)
        rows.append((m, pm, plo, phi, real, float(b.group(1)) * n, float(b.group(2)) * n))
    fig, ax = plt.subplots(figsize=(8.6, 3.4), facecolor="white")
    fig.subplots_adjust(left=0.2, right=0.97, top=0.66, bottom=0.2)
    style(ax)
    ax.axvline(0, color=INK2, lw=1)
    for y, (m, pm, plo, phi, real, blo, bhi) in zip((1, 0), rows):
        ax.plot([plo, phi], [y + 0.18, y + 0.18], color=MUTE, lw=9, solid_capstyle="butt", alpha=0.55)
        ax.plot([blo, bhi], [y - 0.12, y - 0.12], color=ACCENT, lw=2, solid_capstyle="round")
        ax.plot(real, y - 0.12, "o", ms=9, color=ACCENT, mec="white", mew=1.8, zorder=4)
        ax.annotate(f"{real:+.1f}", (real, y - 0.12), xytext=(0, -16), textcoords="offset points", ha="center", fontsize=9, color=INK)
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["Logistic model", "Boosted trees"], fontsize=10, color=INK)
    ax.set_ylim(-0.6, 1.5)
    ax.set_xlabel("groups found at the top 50, model minus sort by contract size (negative: model finds fewer)", fontsize=9, color=INK2)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=MUTE, alpha=0.55, label="200 placebo label sets, 2.5th to 97.5th percentile"),
                       Line2D([0], [0], color=ACCENT, marker="o", lw=2, label="real labels, 95% bootstrap interval")],
              loc="upper center", bbox_to_anchor=(0.45, 1.34), ncol=2, frameon=False, fontsize=8.5)
    fig.text(0.015, 0.97, "The real result sits inside the placebo range", fontsize=14, fontweight="bold", color=INK, va="top")
    fig.savefig(ROOT / "assets" / "placebo.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    (ROOT / "assets").mkdir(exist_ok=True)
    main_figure()
    family_figure()
    placebo_figure()
