# Results files

Each file comes from one command. Rebuild commands are in [docs/methods.md](../docs/methods.md) and the last table of [docs/paper.md](../docs/paper.md).

| File | What it holds |
|---|---|
| `results.md` | Rule test tables fixed in advance, with a single seed-0 tie-break. |
| `results_posthoc.md` | Rule test averages over 1,000 tie-breaks, the chance of a random ranking matching each method, and per-family counts. |
| `bands.md` | The within-price-band test of the rules. |
| `holdout.md` | Scoring on 5 audited projects found after the rules were frozen. |
| `benchmark.md` | The primary endpoint, all methods, folds, negative control and leakage check. |
| `benchmark_groups.csv` | Expected groups found per method and group. The figures read this file. |
| `matched_controls.md` | Named projects against look-alikes of the same year and budget. |
| `bounds.md` | Rosenbaum bounds on the matched-control result. |
| `bid_stage.md` | Bid-stage flags from PhilGEPS. |
| `network.md` | Buyer-contractor network features. |
| `label_pipeline.md`, `extractor_check.md`, `philgeps_pilot.md` | Label pipeline and join checks. |
| `change_log.md` | Every change made after seeing results. |
