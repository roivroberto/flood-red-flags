"""Stage 4: do buyer-contractor network features help? Usage: python -m flood.stage4 data/raw/dpwh.parquet

Exploratory, family split only. A feature built from a contractor's history can memorize contractor
identity under other splits. Writes results/stage4.md.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

from flood import bench
from flood.features import FEATURES, build_features
from flood.labels_v2 import load_hand_groups
from flood.loader import load_dpwh
from flood.matched import build_sets, permutation_p
from flood.network import NET_COLS, network_features
from flood.pool import scoring_pool
from flood.stage2 import K_MAIN, ROOT, at, bootstrap, label_free, model_fns, sign_flip_p

warnings.filterwarnings("ignore")


def main(path: str) -> None:
    df = load_dpwh(path)
    pool = scoring_pool(df).sort_values("contractId").reset_index(drop=True)
    N = network_features(pool, df)
    F = pd.concat([build_features(pool), N], axis=1)
    groups = load_hand_groups()
    B = bench.Bench(pool, groups)
    lf = label_free(pool)
    keep = {k: lf[k] for k in ("random", "budget sort", "rule 1 (award fields)")}
    keep["office dependence on contractor"] = N["net_office_dependence"].fillna(0)
    keep["contractor concentration across offices"] = N["net_c_concentration"].fillna(0)
    keep["contractor k-core"] = N["net_c_kcore"].fillna(0)
    models = {f"{k} + network": v for k, v in model_fns(F, FEATURES + NET_COLS).items()}
    models |= model_fns(F, FEATURES)
    res = B.run(keep, models, T=300, seed=1)
    base = at(res, "budget sort", K_MAIN)
    rng = np.random.default_rng(4)
    out = [
        "# Stage 4: network features (exploratory)",
        "",
        "Flags are candidates for review, not findings. Graph built from all 248,220 DPWH projects. Each project's features use only projects that started before its start month. "
        "Contractor-family split only, because these features can memorize contractor identity under other splits.",
        "",
        "| method | k=43 | k=50 | k=100 | average precision | difference from budget sort at k=50 | one-sided p |",
        "|---|---|---|---|---|---|---|",
    ]
    for n in res:
        d = at(res, n, K_MAIN) - base
        p = "" if n in ("random", "budget sort") else f"{sign_flip_p(d[:, None], rng):.3f}"
        row = " | ".join(f"{at(res, n, k).mean():.3f}" for k in (43, 50, 100))
        out.append(f"| {n} | {row} | {res[n]['ap']:.3f} | {d.mean():+.3f} | {p} |")
    out += ["", "p-values are not adjusted for the number of rows. Treat them as descriptive.", ""]
    nm = {k: v for k, v in models.items() if "network" in k}
    boot = bootstrap(B, {"budget sort": keep["budget sort"]}, nm, 200, 13)
    out += ["## Bootstrap, models with network inputs (200 draws, models refit)", "", "| model | 95% interval for difference from budget sort |", "|---|---|"]
    out += [f"| {k} | {boot[k][0]:+.3f} to {boot[k][1]:+.3f} |" for k in nm]
    sets = build_sets(pool, groups[groups["contract_id"].isin(set(pool["contractId"]))], np.random.default_rng(11), tol=0.03)
    out += ["", f"## Matched controls ({len(sets)} sets, budget within 3%)", "", "| feature | mean labeled minus controls | one-sided p |", "|---|---|---|"]
    for c in NET_COLS:
        o, p = permutation_p(N[c].fillna(N[c].median()).to_numpy(float), sets, rng)
        out.append(f"| {c} | {o:+.4g} | {p:.3f} |")
    (ROOT / "results" / "stage4.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
