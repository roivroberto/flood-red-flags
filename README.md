# flood-red-flags

Do red flags on Philippine flood control projects catch the projects that auditors already found to be ghost or relocated? This repo measures that. It does not accuse anyone. Anything it flags is a candidate for review.

## Result

Simple red flags did not find the flood control projects that COA named better than chance. A plain sort by contract size did better, which fits what COA chose to audit.

Setup: 860 DPWH flood control projects of the Bulacan 1st District Engineering Office in the COA audit window. 37 label groups, each a project named in news coverage of COA fraud audit reports. A group counts as found at k if its best ranked candidate contract is in the top k. Random is the mean of 10,000 shuffles.

| Method | Found at k=50 | Found at k=100 |
|---|---|---|
| Random | 2.6 of 37 (95% range 0 to 6) | 5.1 of 37 (range 2 to 9) |
| Rule 1, award fields only | 4.2 | 7.2 |
| Rule 1, plus status and progress fields | 5.0 | 8.2 |
| Sort by budget | 8 | 13 |
| Exact repeated budget | 2.0 | 4.6 |
| Biggest contractors first | 2.9 | 4.6 |

![Dot plot of groups found out of 37 for each method at k=50 and k=100. The budget sort is the only method clearly outside the grey random band. Rule 1 and the other baselines have averages inside it.](assets/results.png)

Figure: found groups per method with the random range. Rebuild with `python -m flood.figure data/raw/dpwh.parquet`.

Rule 1 and the contractor baselines are averages over 1,000 tie-break seeds, because their scores have few distinct values. At k=100 the chance of a random ranking finding as many as the budget sort is 0.001. For rule 1 it is 0.24 (award fields) and 0.13 (with status and progress fields). The full tables are in `results/results_posthoc.md`. The seed-0 tables are in `results/results.md`.

On five groups found after the rules were frozen, every method found 0 or 1, inside the random range of 0 to 2. That check cannot confirm or reject anything (`results/holdout.md`).

## Quick start

```
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
# download the parquet from https://data.bettergov.ph/datasets/19 to data/raw/dpwh.parquet
python -m flood.build data/raw/dpwh.parquet     # pool size and labels inside it
python -m pytest
```

Contractors appear as codes (Contractor A has the most label groups). The file that maps codes to names, `data/private/contractor_codes.csv`, is not published. Without it the commands below still run. Names in the DPWH data are then not merged into families, so family rows and rule 1's contractor indicator will not match the published tables.

Each results file is rebuilt by one command:

```
python -m flood.evaluate data/raw/dpwh.parquet   # results/results.md
python -m flood.posthoc data/raw/dpwh.parquet    # results/results_posthoc.md
python -m flood.bands data/raw/dpwh.parquet      # results/bands.md
python -m flood.holdout data/raw/dpwh.parquet    # results/holdout.md
python -m flood.figure data/raw/dpwh.parquet     # assets/results.png and assets/results.svg
python -m flood.social_card data/raw/dpwh.parquet # assets/social-card.png
```

## What the rules and baselines are

Every method gives each pool project a score. Higher scores rank first. Ties are broken by a seeded shuffle.

- Rule 1, award fields only (`flood/rules.py`, variant A). One point for each indicator that fires:
  - The exact budget, rounded to 100,000 PHP, appears on at least 3 other pool projects.
  - The contractor family holds over 10 percent of the pool.
  - At least 3 other projects of the same family share the exact start date.
  - The start date is missing.
- Rule 1, variant B. Variant A plus one point for each of these:
  - Status On-Going with progress 100 or more.
  - Status Completed with no completion date.
  - Status On-Going with progress 0 and a start more than 180 days before 2025-05-30.
- Rule 2 (`flood/rule2.py`). Rule 1 variant A as a percentile within the pool's own budget quartiles.
- Baselines (`flood/baselines.py`): random; sort by budget; exact repeated budget; biggest contractor families first.

The indicators come from general procurement red flag practice (repeated amounts, supplier concentration, batch awards, status and progress inconsistency). I wrote them after the label file existed, before scoring anything.

## What was fixed before scoring, and what was not

- I fixed k (50 and 100), the group counting rule, the baselines and the evaluation plan below before scoring any rule. I committed rule 1 before scoring it.
- Not blind. I had seen the label file when I wrote rule 1's indicators and when I merged contractor names into families.
- Post hoc. I changed the pool rule to keep projects with no start date (792 to 860 projects) after one label fell outside it. On the old pool, rule 1 found 3.6 and 7.8 at k=50 and k=100 for award fields only, so the conclusion does not change.
- `results/change_log.md` lists every change I made after seeing results.

## Limits

- COA chose what to audit, so these labels measure agreement with that choice, not fraud in general.
- The budget sort cannot be told apart from audit selection with these labels.
- Rule 1 ranks labeled projects above unlabeled ones in the upper price bands (p 0.016 to 0.052, 10 tests, no correction). It does not do so within the largest contractor family (p 0.44). I did not test why.
- 37 groups from one district office, most from three contractors. Differences of a few groups are not meaningful. Per-family counts are in `results/results_posthoc.md`.
- Unlabeled projects are not clean. This repo says nothing about them.
- `amountPaid` is 0 on every record seen, so rules cannot use payments.
- Status and progress fields come from a 2026 snapshot. Someone may have edited them after the audits.
- COA findings are allegations in audit reports, not court rulings.

## Data

- Projects: DPWH transparency dataset, mirrored by BetterGov.ph (public domain), https://data.bettergov.ph/datasets/19. Downloaded 2026-12-02 (Asia/Manila). The parquet is not in this repo.
- Labels: projects named in COA fraud audit news coverage, Bulacan 1st District Engineering Office, July 2022 to May 2025 audit period. 38 projects, 30 matched to one contract ID, 7 with two or three candidate IDs, 1 not found. See `data/coa_labels.csv` and `data/coa_label_sources.md`. A holdout of 5 more groups, found later, is in `data/coa_labels_holdout.csv`.
- License: code under MIT. The label files and notes (`data/coa_labels*.csv`, `data/coa_label_sources.md`) are under CC BY 4.0, see `DATA_LICENSE.md`. Contractors are named by code in all files.
- Scoring pool: all labels sit in one office. I rank rules only over flood control projects of Bulacan 1st DEO in the audit window (`flood/pool.py`).

## Corrections and removal requests

If a project, contractor or contract ID here is wrong, or you want an entry removed, open an issue in this repository. I will check it against the DPWH record and the COA coverage and fix or remove it. Replies can be slow.

## License

Code: MIT, see `LICENSE`. Data: CC BY 4.0, see `DATA_LICENSE.md`.

## Evaluation plan (fixed before any rule is scored)

- k is 50 and 100 over the scoring pool.
- A label group is found at k if its best ranked candidate contract is in the top k. Report also a strict version using the worst ranked candidate. Groups with one candidate are unaffected.
- Random baseline is computed with the same group rule by simulation (10,000 shuffles of the pool), not assumed.
- Main metric is lift over random, plus recall at k, reported per contractor family (not one pooled number). Exact (Clopper-Pearson) 95 percent intervals for each family count. Families with fewer than 3 groups are shown as counts only.
- Precision is reported only as a lower bound, because unlabeled projects are not clean.
- Baselines: random; sort by budget; budget repeated exactly within the office (replaces "near 77.2M"); contractor name list. The first rule is committed to git before any rule is scored against labels.
- Fields: main rules use only fields known at award time (not status or progress). The "[REVOKED]" tag in contractor names is stripped in the loader before any rule sees it.
- Limits: labels reflect what COA chose to audit, so recall measures agreement with COA selection, not fraud in general.

## Within-price-band test (fixed before it is run)

Budget alone ranks well because COA-named projects cluster at certain budgets. This test asks whether rule 1 adds anything inside a price band.

- Strata: the four budget quartiles of the 860 scoring pool projects (cut points are the 25th, 50th and 75th percentiles of pool budget, computed without labels; a project at a cut point goes in the lower band), plus a second stratum: pool projects of contractor family Contractor A only.
- Within each stratum, rank the pool projects by rule 1 A and by rule 1 B (higher score first, ties broken by a seeded shuffle, seed 0).
- Labeled projects are all candidate contracts of the label groups that fall in the stratum (ambiguous groups contribute every candidate).
- Statistic: the mean rank percentile of the labeled projects, where percentile = 1 - (rank - 1) / n so that rank 1 is 1.0. A random ranking averages about 0.5.
- Test: one-sided permutation p value, from 10,000 permutations of which projects in the stratum are labeled (same number labeled), for labeled projects ranking higher than unlabeled ones. p = (count of permutations with mean percentile at least the observed + 1) / (10,000 + 1).
- Cell sizes (labeled and pool projects) are reported so that small cells are visible. Nothing is tuned after seeing results.

## Rule 2 and the new-label test (fixed before any new label is collected)

- Rule 2 (flood/rule2.py) is rule 1 variant A, expressed as a percentile within the pool's own budget quartiles. It is not tuned. It was motivated by the within-band test on the first 37 label groups, so those groups cannot confirm it.
- New labels: projects named in COA audit reports or news coverage for flood control projects outside Bulacan 1st DEO, or later reports on other DEOs, matched to DPWH contract IDs. Same rules as the first label set: one group per named project, every candidate contract kept, not_found rows kept as counts.
- For each office with new labels, the pool is that office's flood control projects in the COA audit window, built with the same rule as flood/pool.py. Quartile cut points come from that pool.
- Evaluation follows the Evaluation plan above, including k, the group rule, the random reference by simulation and per-family counts. Baselines are the same. Results are reported per office, with the number of label groups.

Outcome. Only Bulacan 1st DEO has enough named projects. A search found 7 more Bulacan 1st DEO projects from earlier batches and one project outside it. Five became new groups after two were excluded as duplicates. Rule 2 was scored once on those five, with the other methods (`results/holdout.md`). Every method found 0 or 1 of 5. That is too few to test rule 2.
