# Flood control red flags, tested against Philippine audit findings

**Do simple red flags catch the flood control projects that Philippine auditors found to be ghost or relocated?**

No difference found for version 2. On 42 named project groups among 860 flood control projects of one district office, the better fitted model finds 5.0 groups in the top 50. A sort by contract size finds 8.0, and a random order finds 3.0. The paired difference is minus 3.0 groups, with a bootstrap interval of minus 9.0 to plus 3.0 (one-sided p = 0.93). This repo accuses no one. Anything a rule flags is a candidate for review.

Limits, in short: one office, 42 groups, most from three contractor families. The labels record who was named, not who is guilty. The data could detect a gap of about 8 groups, so a smaller gain stays possible. No labeled groups exist outside Bulacan 1st DEO, so leave-one-office-out and train-early, test-later splits are infeasible.

Next steps: read [`docs/paper.md`](docs/paper.md), then open the [explorer](docs/explorer/index.html) in a browser. To rerun the numbers, see "Run it" below. A rerun on 3 December 2026 reproduced every committed result file exactly.

- Plain explanation of each stage: [`docs/explain/`](docs/explain/)
- Plan, fixed in git before the work: [`docs/plan-v2.md`](docs/plan-v2.md)
- Answer key datasheet: [`docs/datasheet.md`](docs/datasheet.md). Model cards: [`docs/model-cards/`](docs/model-cards/)
- Results: `results/stage2.md` to `results/stage5.md`. Bid-stage flags and network features did not improve the models.

## Version 1 result (37 groups)

Not in this test. On 37 audited projects from one district office, the flags did no better than random picks. Sorting projects by contract size did better, which likely reflects how auditors chose what to examine. This repo measures that. It does not accuse anyone. Anything a rule flags is a candidate for review.

![Dot plot of audited projects found out of 37 for each method, at the top 50 and top 100 of 860 projects. Only the budget sort sits clearly outside the grey band of random results. The red-flag rule and the other baselines sit inside it.](assets/results.png)

## Why test this

Several public tools flag flood control projects as suspicious. The UP NCPAG GRIT Laboratory ran its FAIL Checker over nearly 10,000 DPWH flood control projects. It reports potential anomalies in about 9 in 10 ([Zenodo record, 27 Oct 2025](https://zenodo.org/records/17515640)). A flag list that long is hard to check against anything. The useful question is whether flags land on projects an auditor has already examined and named. I did not find a public tool that reports that, as of 2 Dec 2026.

Terms used here: COA is the Commission on Audit. DPWH is the Department of Public Works and Highways. In September and October 2025, news outlets reported COA fraud audit findings on flood control projects of the DPWH Bulacan 1st District Engineering Office.

## How the test works

1. **Pool.** 860 flood control projects of that office in the COA audit window, July 2022 to May 2025.
2. **Answer key.** 37 projects named in news coverage of COA audit reports. Some names match two or three contracts, so each project is a group of candidate contracts.
3. **Ranking.** Each method gives every project in the pool a score and ranks them.
4. **Counting.** Look at the top 50 and the top 100. A project counts as found if its best-ranked candidate contract is in that top list.
5. **Reference.** Repeat with 10,000 random shuffles to see what luck alone produces.

## What came out

- Random picks find 2.6 of the 37 on average in the top 50. Luck alone gives anywhere from 0 to 6.
- The red-flag rule finds 4.2 to 5.0 of 37. That is inside the range luck gives.
- Sorting by budget finds 8 of 37 in the top 50 and 13 in the top 100. A random ranking matches 13 about once in 1,000 tries.
- The two other baselines, repeated budgets and biggest contractors first, also stay inside the luck range.

<details>
<summary>Full table</summary>

| Method | Found in top 50 | Found in top 100 |
|---|---|---|
| Random | 2.6 of 37 (95% range 0 to 6) | 5.1 of 37 (range 2 to 9) |
| Rule 1, award fields only | 4.2 | 7.2 |
| Rule 1, plus status and progress fields | 5.0 | 8.2 |
| Sort by budget | 8 | 13 |
| Exact repeated budget | 2.0 | 4.6 |
| Biggest contractors first | 2.9 | 4.6 |

Rule 1 and the contractor baselines have many tied scores, so their numbers are averages over 1,000 random tie-breaks. For the chance of a random ranking matching each method, see `results/results_posthoc.md`.

</details>

## What this does and does not show

- It measures agreement with COA's choice of what to audit. It does not measure fraud in general. Large contracts draw audits and news coverage, and these labels cannot separate that from a real signal. This is the likely reason the budget sort wins.
- It covers one office and 37 projects, most from three contractors. A gap of a few projects is not meaningful.
- Projects that are not in the answer key are not clean. This repo says nothing about them.
- COA findings are allegations in audit reports, not court rulings.
- After the rules were frozen I found 5 more audited projects. Every method found 0 or 1 of them, which is too few to confirm or reject anything (`results/holdout.md`).

## The methods

| Method | What it does |
|---|---|
| Rule 1 | Gives one point for each of four warning signs known at award time. The exact budget repeats on at least 3 other projects. The contractor family holds over 10% of the pool. At least 3 same-family projects share the start date. The start date is missing. Variant B adds three status and progress inconsistencies. |
| Rule 2 | Rule 1 scored within budget bands, to test whether it adds anything beyond price. |
| Budget sort | Largest budget first. |
| Repeated budget | Projects whose exact budget repeats most often first. |
| Biggest contractors | Projects of the largest contractor families first. |
| Random | A shuffle. |

Full definitions: [docs/methods.md](docs/methods.md).

## What was fixed in advance, and what was not

- Before scoring any rule, I fixed the top-50 and top-100 cut-offs, the counting rule, the baselines and the evaluation plan. I also committed rule 1 before scoring it. The plans are in [docs/preregistration.md](docs/preregistration.md).
- The work was not blind. I had seen the answer key when I wrote rule 1's indicators and when I merged contractor names into families.
- One pool rule changed after I saw results: projects with no start date were kept (792 to 860 projects). On the old pool, rule 1 found 3.6 and 7.8 at the top 50 and top 100 (award fields only), so the conclusion holds.
- `results/change_log.md` lists every change made after seeing results.

## Run it

```
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
# download the parquet from https://data.bettergov.ph/datasets/19 to data/raw/dpwh.parquet
python -m flood.build data/raw/dpwh.parquet     # pool size and labels inside it
python -m pytest
python -m flood.evaluate data/raw/dpwh.parquet  # version 1: writes results/results.md
python -m flood.stage2 data/raw/dpwh.parquet    # version 2: writes results/stage2.md (about 9 minutes)
python -m flood.make_paper                      # rebuilds docs/paper.md
```

The other version 2 stages have one command each, listed in the table at the end of [docs/paper.md](docs/paper.md). Stages 3 and 5 also need the PhilGEPS extract in `data/raw/`.

Contractors appear as codes, with Contractor A holding the most audited projects. The file that maps codes to names is not published. Without it the commands use a local hashed key, `data/contractor_key.csv`, which is not in the repo. Build it with `python -m flood.contractor_key data/raw/dpwh.parquet`. It reproduces the family tables on the 860-project pool. Version 1 tables may differ for families the key does not cover. The other result files and figures each have one command, listed in [docs/methods.md](docs/methods.md).

## Data, license and corrections

- **Projects:** DPWH transparency dataset, mirrored by BetterGov.ph (public domain), https://data.bettergov.ph/datasets/19. Downloaded 2026-12-02 (Asia/Manila). The parquet is not in this repo.
- **Answer key:** 38 projects named in COA audit coverage, 30 matched to one contract ID, 7 to two or three candidates, 1 not found. See `data/coa_labels.csv` and `data/coa_label_sources.md`.
- **License:** code under MIT. Label files and notes under CC BY 4.0 (`DATA_LICENSE.md`). Contractors are named by code in all files.
- **Corrections:** if a project, contractor or contract ID here is wrong, or you want an entry removed, open an issue. I will check it against the DPWH record and the COA coverage. Replies can be slow.

## Repository map

```
flood/      code: loader, pool, rules, baselines, evaluation, figure
tests/      unit tests for pool, labels, rules and baselines
results/    generated tables, change log and holdout check (see results/README.md)
data/       answer key (CSV), its sources, and build_output.txt (output of flood.build)
docs/       methods and pre-registered plans
assets/     figure and social card
```

## Cite

See `CITATION.cff`.
