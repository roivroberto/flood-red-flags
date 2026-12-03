# Do red flags find the flood control projects that auditors named?

**No.** Neither simple flags nor fitted models beat a sort by contract size at finding flood control projects named in Commission on Audit (COA) reports. The test used 860 projects of one district office and 42 named groups.

![Dot plot of label groups found by each method in the top 50 and top 100 of 860 projects. The size sort finds 8.0 groups in the top 50. The best fitted model finds 5.0 and a random order finds 3.0.](assets/main.png)

In the top 50, the best fitted model finds 5.0 groups. A sort by contract size finds 8.0 and a random order finds 3.0. The paired difference is minus 3.0 groups, with a bootstrap interval of minus 9.0 to plus 3.0 and a one-sided p of 0.93. This repo accuses no one. A flag marks a candidate for review.

## What the study found

- **Rules.** Two award-time rules did no better than chance on 37 groups. Rule 1 finds 4.2 to 5.0 groups in the top 50, where random picks find 2.6 (range 0 to 6). The size sort finds 8.
- **Fitted models.** Logistic regression, boosted trees and a bagged positive-unlabeled model did not beat the size sort when tested on a contractor family they never trained on. The data could detect a gap of about 8 groups. A smaller gain stays possible.
- **More inputs.** Bid-stage flags from PhilGEPS and buyer-contractor network features made the models worse.
- **Leads.** Named projects differ from look-alikes of the same year and budget. They more often have a dominant winner and shared start dates. These leads are exploratory. They do not carry a named project into the top 50.

## Why the size sort wins

Audits and news coverage probably favor large contracts, so a label built from them inherits that tilt. The size sort likely tracks the tilt. It is no fraud detector. Matched controls remove size by design, and the simple flags then show some separation.

## Limits

- One office, 42 groups, and most groups come from three contractor families. A gap of a few groups is noise.
- The labels record who was named, not who is guilty. COA findings are audit allegations, not court rulings.
- Unlabeled projects are not clean. This repo says nothing about them.
- No labeled groups exist outside Bulacan 1st DEO, so leave-one-office-out and train-early, test-later splits are not possible.
- The rules and the feature list came after the author saw the answer key. The work was not blind.

## How the study works

The pool is the 860 flood control projects of the Bulacan 1st District Engineering Office in the COA audit window, July 2022 to May 2025. The answer key is 42 groups of candidate contracts named in news coverage of COA audit reports. The first 37 groups were built before any rule was scored, and five came later. A group counts as found if its best ranked candidate is in the top k.

Two rules, four baselines and three fitted models each rank every project. A model never ranks projects of a contractor family it trained on. The primary test was fixed in git before any model ran. It is the paired difference between the best fitted model and the size sort at the top 50. Everything else is exploratory. A negative control with 200 placebo label sets, a leakage check and matched controls with sensitivity bounds test the result.

![Groups found in the top 50 by contractor family held out of training. Most groups found sit in Contractor A and Contractor C.](assets/by_family.png)

## Read more

Start with [the full paper](docs/paper.md), or try [the interactive explorer](https://roivroberto.github.io/flood-red-flags/). The [plain explanations](docs/explain/) cover each part of the analysis, and [the methods page](docs/methods.md) defines every rule and baseline. The [answer key datasheet](docs/datasheet.md) and the [model card](docs/model-card.md) describe the data and the models. The plans written before the analysis are [the rule test plan](docs/rule-test-plan.md) and [the study plan](docs/plan.md). [The change log](results/change_log.md) lists every change made after seeing results.

## Run it

```
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
# download the parquet from https://data.bettergov.ph/datasets/19 to data/raw/dpwh.parquet
python -m flood.build data/raw/dpwh.parquet          # pool size and labels
python -m pytest
python -m flood.evaluate data/raw/dpwh.parquet       # rule test: results/results.md
python -m flood.run_benchmark data/raw/dpwh.parquet  # benchmark: results/benchmark.md (about 9 minutes)
python -m flood.make_figures                         # assets/main.png and the other figures
python -m flood.make_paper                           # docs/paper.md
```

The other analyses have one command each, listed in the last table of [the paper](docs/paper.md). Bid-stage flags and bounds also need the PhilGEPS extract in `data/raw/`. A full rerun on 3 December 2026 reproduced every committed result file exactly.

Contractors appear as codes. Contractor A holds the most named projects. The file that maps codes to names is not published. Without it, the commands use a local hashed key at `data/contractor_key.csv`, which is not in the repo. Build it with `python -m flood.contractor_key data/raw/dpwh.parquet`. It reproduces the family tables on the 860-project pool.

## Data, license and corrections

- **Projects:** DPWH transparency dataset, mirrored by BetterGov.ph (public domain), https://data.bettergov.ph/datasets/19. Downloaded 2026-12-02 (Asia/Manila). The parquet is not in this repo.
- **Answer key:** `data/coa_labels.csv`, `data/coa_labels_holdout.csv` and `data/coa_label_sources.md`. The first 38 projects are named in COA audit coverage. 30 matched one contract ID, 7 matched two or three candidates and 1 was not found.
- **License:** code under MIT. Label files and notes under CC BY 4.0 (`DATA_LICENSE.md`). Contractors are named by code in all files.
- **Corrections:** if a project, contractor or contract ID here is wrong, or you want an entry removed, open an issue. I will check it against the DPWH record and the COA coverage. Replies can be slow.

## Repository map

```
flood/      code: loader, pool, rules, baselines, models, analyses, figures
tests/      unit tests
results/    generated tables and the change log (see results/README.md)
data/       answer key, its sources, and build output
docs/       paper, plan, method definitions, datasheet, model card, explainers, explorer
assets/     figures
```

## Cite

See `CITATION.cff`.
