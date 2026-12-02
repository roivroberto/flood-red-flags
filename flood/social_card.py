"""Social preview card (1280x640): the finding as a headline, plus the k=100 dot plot.

Same numbers as the results figure. Contains no contractor names.

Usage: python -m flood.social_card data/raw/dpwh.parquet
"""

from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from flood.evaluate import ROOT  # noqa: E402
from flood.figure import ROWS, compute  # noqa: E402

K = 100


def draw(res, n_groups, png_path):
    ink, ink2, band, accent, mute = "#191919", "#666666", "#e3e3e3", "#257de0", "#8a8a8a"
    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"]})
    fig = plt.figure(figsize=(12.8, 6.4), dpi=100, facecolor="white")
    fig.text(0.05, 0.86, "flood-red-flags", fontsize=15, color=ink2)
    fig.text(0.05, 0.74, "Simple red flags did not\nfind COA-named flood\ncontrol projects better\nthan chance", fontsize=30,
             fontweight="bold", color=ink, va="top", linespacing=1.2)
    fig.text(0.05, 0.22, f"860 DPWH projects, {n_groups} projects named in COA audit news.\nOnly a sort by contract size did better.\n"
             "A measurement, not an accusation.", fontsize=14, color=ink2, va="top", linespacing=1.5)
    ax = fig.add_axes([0.62, 0.17, 0.34, 0.62], facecolor="white")
    mean, lo, hi = res[K]["random"]
    ax.axvspan(lo, hi, color=band, lw=0, zorder=1)
    ax.axvline(mean, color=ink2, lw=1.2, zorder=2)
    ys = np.arange(len(ROWS))[::-1]
    for y, (name, label) in zip(ys, ROWS):
        m, a, b = res[K][name]
        c = accent if name == "budget" else mute
        if b > a:
            ax.plot([a, b], [y, y], color=c, lw=3, solid_capstyle="round", zorder=3)
        ax.plot(m, y, "o", ms=12, color=c, mec="white", mew=2, zorder=4)
    ax.set_yticks(ys)
    ax.set_yticklabels([label for _n, label in ROWS], fontsize=11.5, color=ink)
    ax.set_xlim(0, 15)
    ax.set_xticks([0, 5, 10, 15])
    ax.set_ylim(-0.6, len(ROWS) - 0.4)
    ax.grid(axis="x", color="#e7e7e7", lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(length=0, labelsize=11.5, labelcolor=ink2)
    ax.set_title(f"Groups found in the top {K} (of {n_groups}). Grey band: random range", loc="left", fontsize=11.5,
                 color=ink2, pad=10)
    fig.savefig(png_path, facecolor="white")
    plt.close(fig)


def main(path):
    res, n = compute(path)
    out = ROOT / "assets" / "social-card.png"
    draw(res, n, out)
    print(out, out.stat().st_size)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
