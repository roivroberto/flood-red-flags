# Analysis plan

This page shows what was fixed before each analysis ran, so a reader can tell planned tests from exploratory ones. It covers two plans: the rule test and the benchmark.

## The benchmark plan

The benchmark plan was committed to git before any benchmark code. Check the order with `git log`:

| Step | Commit | What it fixed |
|---|---|---|
| Plan | `e855c6c` | Question, pool, primary endpoint, split and baselines |
| Revision after review | `06ecabd` | Status and progress excluded as predictors, pool kept to the 860 audited projects, PU limits stated |
| First benchmark code | `fd4491e` | Benchmark, matched controls and tests |
| Bid-stage flag definitions | `e02cdf7` | Six flags, fixed before any flag was scored |
| Bid-stage scoring | `8629d51` | First scoring of those flags |

What the plan fixed:

- **Pool.** The 860 flood control projects of the Bulacan 1st District Engineering Office in the COA audit window. Scoring all 34,079 projects nationwide would let an office or year feature find the labels.
- **Primary endpoint.** The paired difference in tie-aware recall at k = 50 between the best fitted model and the size sort, under the contractor-family split. The test is one-sided over label groups.
- **Everything else is exploratory.** Every other cell in every table is labeled that way.
- **Predictors.** Only fields known at award. Status and progress appear only in one leakage check.
- **Baselines and models.** Random, size sort, repeated budget and biggest contractor, rules 1 and 2, logistic regression, boosted trees and one positive-unlabeled variant.
- **Checks.** A bootstrap that refits models, a negative control with placebo labels, matched controls and Rosenbaum bounds.

Some choices came after the plan and before the full run: the fold layout, model settings, tie-break count and bootstrap size. [The change log](../results/change_log.md) lists them, along with every change made after seeing results.

## The rule test plan

The history of this repository begins after the rule test. Git cannot confirm when the plan below was written. It is the original text, copied word for word from the first README. The final paragraph, Outcome, was added afterwards.

### Evaluation plan

- k is 50 and 100 over the scoring pool.
- A label group is found at k if its best ranked candidate contract is in the top k. Report also a strict version using the worst ranked candidate. Groups with one candidate are unaffected.
- Random baseline is computed with the same group rule by simulation (10,000 shuffles of the pool), not assumed.
- Main metric is lift over random, plus recall at k, reported per contractor family (not one pooled number). Exact (Clopper-Pearson) 95 percent intervals for each family count. Families with fewer than 3 groups are shown as counts only.
- Precision is reported only as a lower bound, because unlabeled projects are not clean.
- Baselines: random; sort by budget; budget repeated exactly within the office (replaces "near 77.2M"); contractor name list. The first rule is committed to git before any rule is scored against labels.
- Fields: main rules use only fields known at award time (not status or progress). The "[REVOKED]" tag in contractor names is stripped in the loader before any rule sees it.
- Limits: labels reflect what COA chose to audit, so recall measures agreement with COA selection, not fraud in general.

### Within-price-band test

Budget alone ranks well because COA-named projects cluster at certain budgets. This test asks whether rule 1 adds anything inside a price band.

- Strata: the four budget quartiles of the 860 scoring pool projects (cut points are the 25th, 50th and 75th percentiles of pool budget, computed without labels; a project at a cut point goes in the lower band), plus a second stratum: pool projects of contractor family Contractor A only.
- Within each stratum, rank the pool projects by rule 1 A and by rule 1 B (higher score first, ties broken by a seeded shuffle, seed 0).
- Labeled projects are all candidate contracts of the label groups that fall in the stratum (ambiguous groups contribute every candidate).
- Statistic: the mean rank percentile of the labeled projects, where percentile = 1 - (rank - 1) / n so that rank 1 is 1.0. A random ranking averages about 0.5.
- Test: one-sided permutation p value, from 10,000 permutations of which projects in the stratum are labeled (same number labeled), for labeled projects ranking higher than unlabeled ones. p = (count of permutations with mean percentile at least the observed + 1) / (10,000 + 1).
- Cell sizes (labeled and pool projects) are reported so that small cells are visible. Nothing is tuned after seeing results.

### Rule 2 and the new-label test

- Rule 2 (flood/rule2.py) is rule 1 variant A, expressed as a percentile within the pool's own budget quartiles. It is not tuned. It was motivated by the within-band test on the first 37 label groups, so those groups cannot confirm it.
- New labels: projects named in COA audit reports or news coverage for flood control projects outside Bulacan 1st DEO, or later reports on other DEOs, matched to DPWH contract IDs. Same rules as the first label set: one group per named project, every candidate contract kept, not_found rows kept as counts.
- For each office with new labels, the pool is that office's flood control projects in the COA audit window, built with the same rule as flood/pool.py. Quartile cut points come from that pool.
- Evaluation follows the Evaluation plan above, including k, the group rule, the random reference by simulation and per-family counts. Baselines are the same. Results are reported per office, with the number of label groups.

Outcome. Only Bulacan 1st DEO has enough named projects. A search found 7 more Bulacan 1st DEO projects from earlier batches and one project outside it. Five became new groups after two were excluded as duplicates. Rule 2 was scored once on those five, with the other methods ([holdout results](../results/holdout.md)). Every method found 0 or 1 of 5. That is too few to test rule 2.
