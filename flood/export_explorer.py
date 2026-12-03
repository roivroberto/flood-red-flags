"""Compute results/explorer_curves.json, then render docs/explorer/index.html (see flood/render_explorer.py).

Usage: python -m flood.export_explorer data/raw/dpwh.parquet
Same primary run as the benchmark (contractor-family split, 300 tie-breaks). One self-contained page, no network calls.
"""

from __future__ import annotations

import json
import sys
import warnings

import numpy as np

from flood import bench
from flood.features import FEATURES, build_features
from flood.hand_groups import load_hand_groups
from flood.loader import load_dpwh
from flood.pool import scoring_pool
from flood.render_explorer import render
from flood.run_benchmark import ROOT, at, label_free, model_fns

warnings.filterwarnings("ignore")

def main(path: str) -> None:
    pool = scoring_pool(load_dpwh(path)).sort_values("contractId").reset_index(drop=True)
    F = build_features(pool)
    B = bench.Bench(pool, load_hand_groups())
    models = model_fns(F, FEATURES)
    lf = label_free(pool)
    res = B.run(lf, models, T=300, seed=1)
    X = F[FEATURES].to_numpy(float)
    better = "logistic" if at(res, "logistic", 50).mean() >= at(res, "boosted trees", 50).mean() else "boosted trees"
    maker = bench.make_lr if better == "logistic" else bench.make_gbt
    res |= B.run({}, {f"PU bagging ({better})": lambda tm: bench.pu_bag_score(maker, X, tm.astype(int), 50, 0.3, 0)}, T=300, seed=2)
    ks = list(res["random"]["ks"])
    curves = {n: [round(float(v), 4) for v in r["found"].mean(axis=0)[: bench.KGRID.max()]] for n, r in res.items()}
    assert ks[:5] == [1, 2, 3, 4, 5]
    data = {"groups": len(B.gids), "curves": curves}
    (ROOT / "results" / "explorer_curves.json").write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", render(), {n: round(c[49], 3) for n, c in curves.items()})


if __name__ == "__main__":
    main(sys.argv[1])
