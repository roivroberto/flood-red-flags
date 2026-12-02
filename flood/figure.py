"""Results figure: groups found per method at k=50 and k=100, with the random range.

Reuses the post-hoc functions, so the numbers match results/results_posthoc.md.
Writes assets/results.svg and assets/results.png.

Usage: python -m flood.figure data/raw/dpwh.parquet
"""

from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from flood.evaluate import KS, LABELS, ROOT, group_idx, positions  # noqa: E402
from flood.labels import load_labels  # noqa: E402
from flood.loader import load_dpwh  # noqa: E402
from flood.pool import scoring_pool  # noqa: E402
from flood.posthoc import METHODS, N_TIE, best_worst, random_matrix  # noqa: E402

# Rows from top to bottom, with the names used in README.md.
ROWS = [
    ("budget", "Sort by budget"),
    ("rule 1 B", "Rule 1, plus status and progress"),
    ("rule 1 A", "Rule 1, award fields only"),
    ("contractor list", "Biggest contractors first"),
    ("repeat budget (exact)", "Exact repeated budget"),
]


def compute(path):
    """Return {k: {"random": (mean, lo, hi), method: (mean, lo, hi)}} and the group count."""
    df = load_dpwh(path)
    pool = scoring_pool(df).sort_values("contractId").reset_index(drop=True)
    _, members, _, _ = group_idx(pool, load_labels(LABELS))
    rb, _ = random_matrix(len(pool), members, np.random.default_rng(777))
    out = {k: {} for k in KS}
    for k in KS:
        tot = (rb <= k).sum(axis=1)
        out[k]["random"] = (tot.mean(), np.percentile(tot, 2.5), np.percentile(tot, 97.5))
    for name, _label in ROWS:
        score = METHODS[name](pool)
        per_seed = {k: [] for k in KS}
        for seed in range(N_TIE):
            best, _ = best_worst(positions(score, seed), members)
            for k in KS:
                per_seed[k].append((best <= k).sum())
        for k in KS:
            v = np.array(per_seed[k])
            out[k][name] = (v.mean(), np.percentile(v, 2.5), np.percentile(v, 97.5))
    return out, len(members)


def draw(res, n_groups, svg_path, png_path):
    """Emphasis form: one accent for the budget sort, grey for the rest, random range as a band."""
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    ink, ink2, grid, base = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
    accent, mute, band = "#257de0", "#8a8a8a", "#e3e3e3"
    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "svg.fonttype": "none"})
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.7), sharey=True, facecolor="white")
    fig.subplots_adjust(left=0.27, right=0.975, top=0.70, bottom=0.23, wspace=0.08)
    ys = np.arange(len(ROWS))[::-1]
    for ax, k in zip(axes, KS):
        mean, lo, hi = res[k]["random"]
        ax.axvspan(lo, hi, color=band, lw=0, zorder=1)
        ax.axvline(mean, color=ink2, lw=1, zorder=2)
        for y, (name, _label) in zip(ys, ROWS):
            m, a, b = res[k][name]
            c = accent if name == "budget" else mute
            if b > a:
                ax.plot([a, b], [y, y], color=c, lw=2, solid_capstyle="round", zorder=3)
            ax.plot(m, y, "o", ms=8, color=c, mec="white", mew=2, zorder=4)
            text = f"{m:.0f}" if name == "budget" else f"{m:.1f}"
            ax.annotate(text, (m, y), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=9.5,
                        color=ink if name == "budget" else ink2, fontweight="bold" if name == "budget" else "normal",
                        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8), zorder=5)
        top = max(res[k]["budget"][0], hi)
        ax.set_xlim(0, 10 if top <= 8 else 15)
        ax.set_xticks(range(0, 11, 2) if top <= 8 else range(0, 16, 5))
        ax.set_ylim(-0.6, len(ROWS) - 0.4)
        ax.grid(axis="x", color=grid, lw=1)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(base)
        ax.tick_params(axis="both", length=0, labelsize=9.5, labelcolor=ink2)
        ax.set_title(f"Top {k} of 860 projects", loc="left", fontsize=11, color=ink, fontweight="bold", pad=8)
        ax.set_xlabel(f"Label groups found (of {n_groups})", fontsize=9.5, color=ink2, labelpad=6)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([label for _n, label in ROWS], color=ink, fontsize=10)
    for t in axes[0].get_yticklabels():
        if t.get_text() == ROWS[0][1]:
            t.set_fontweight("bold")
    fig.text(0.02, 0.945, "Only sorting by budget lands clearly outside the random range",
             fontsize=13.5, fontweight="bold", color=ink, va="top")
    fig.text(0.02, 0.885, f"A group is found if its best-ranked contract is in the top k. Other methods: mean over 1,000 tie-break\n"
             "seeds, whiskers show the 2.5th to 97.5th percentile. Flags are candidates for review, not findings.",
             fontsize=9.5, color=ink2, va="top", linespacing=1.4)
    handles = [
        Line2D([0], [0], marker="o", color=mute, lw=2, ms=8, mec="white", mew=2, label="Method: mean, with 2.5th to 97.5th percentile range"),
        Patch(color=band, label="Random: 95% range of 10,000 shuffles"),
        Line2D([0], [0], color=ink2, lw=1, label="Random: mean"),
        Line2D([0], [0], marker="o", color=accent, lw=0, ms=8, label="Sort by budget (no tie-break spread)"),
    ]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.02, 0.005), ncol=2, frameon=False,
               fontsize=9, labelcolor=ink2, handlelength=1.6, columnspacing=1.6)
    svg_path.parent.mkdir(exist_ok=True)
    fig.savefig(svg_path, facecolor="white")
    fig.savefig(png_path, dpi=200, facecolor="white")
    plt.close(fig)


def main(path):
    res, n = compute(path)
    draw(res, n, ROOT / "assets" / "results.svg", ROOT / "assets" / "results.png")
    for k in KS:
        print(k, {name: tuple(round(float(x), 2) for x in v) for name, v in res[k].items()})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
