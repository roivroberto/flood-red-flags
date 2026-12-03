# Do simple red flags find the flood control projects that auditors named?

## Abstract

No difference found. Philippine auditors named a set of flood control projects as ghost, missing or substandard. We test whether red flags built from public contract data land on them. The pool is 860 flood control projects of one district office, with 42 named project groups. In the top 50, the better fitted model finds 5.0 groups and a sort by contract size finds 8.0. The paired difference is minus 3.0 groups, with a bootstrap interval of minus 9.0 to plus 3.0 and a one-sided p of 0.93. A random order finds 3.0. The data could detect a gap of about 8 groups, so a smaller gain stays possible. Bid-stage flags from PhilGEPS and buyer-contractor network features did not improve the models. Named projects do differ from look-alikes of the same year and budget, mainly through a dominant winner and shared start dates. Those leads are exploratory and do not rank named projects near the top. Flags are candidates for review. This work accuses no one.

## 1. Question

Public tools flag many flood control projects as suspicious. A long flag list is hard to check against anything. A better question is whether flags land on projects that auditors have already examined and named. The study answers it in three steps. First, two simple rules were written down before scoring and tested on the first 37 groups. They did no better than random picks, and a sort by contract size did better. Second, a benchmark on all 42 groups, the 37 plus five found later, tests fitted models on a fair split. Third, matched controls, bid-stage flags and network features look for any signal and ask how projects came to be named.

Terms. COA is the Commission on Audit. DPWH is the Department of Public Works and Highways. A COA finding is an allegation in an audit report, not a court ruling. Contractors appear as codes.

## 2. Data and labels

**Pool.** The 860 Bulacan 1st District Engineering Office flood control projects in the COA audit window, 1 July 2022 to 30 May 2025. Every label sits in this office. Scoring all 34,079 flood control projects would let an office or year feature find the labels, so the pool stays this one.

**Labels.** 42 groups of candidate contracts, built by hand from news coverage of COA fraud audit reports. A name can match two or three contracts, so each group has up to three candidates. A group counts as found at k if its best ranked candidate is in the top k. Three families of contractors hold most groups. The labels measure who was named, not who is guilty.

**Label pipeline.** A frozen extraction prompt turned 14 articles into 54 rows, each with a quote that must appear in the source. A rule-based matcher linked rows to contract IDs. It recovered 35 of 37 original groups and 5 of 5 later groups. The extractor was written after the hand labels, so this checks consistency and does not validate it. The pipeline found no labeled groups outside this office, so leave-one-office-out is infeasible.

**Features.** Only fields known at award are used. They are budget, budget relative to the year, year, start month and contractor share. Counts of earlier projects with the same budget, start date or coordinates are also used. Status and progress are excluded because COA findings cite them. The DPWH file is a snapshot taken after the scandal, so some fields could have changed.

## 3. Methods

Baselines: random order, budget sort, repeated budget, biggest contractor, and two simple rules fixed before the models. Fitted models: logistic regression with an L2 penalty, small boosted trees, and a bagged positive-unlabeled variant. The positive-unlabeled variant lowers variance. It does not correct for how projects were named, because the labels are not a random sample of positives.

**Split.** Contractor family. Folds are families A, B and C and one fold of all smaller families. A model never trains on the family it ranks. Training labels are removed from the ranking pool, and every method ranks the same fold pool.

**Metrics.** Recall at k of 43 (5% of the pool), 50 and 100, with ties broken at random and averaged over 300 tie-breaks. Average precision is reported against the random level.

**Primary endpoint, fixed in git before any model ran** (commits in [the analysis plan](../docs/analysis-plan.md)). The endpoint is a paired difference in recall at k = 50. It compares the better fitted model with budget sort under the family split. The test flips the sign of each group's paired difference. It accounts for choosing the better of two models. A bootstrap resamples label groups and refits each model on every draw.

**Chosen after the plan, before the full run.** [The analysis plan](../docs/analysis-plan.md) did not fix the fold layout, model settings, tie-break count or bootstrap size. They were set in code before the full benchmark ran, after a three-method smoke run with the same settings. [The change log](../results/change_log.md) records this.

**Everything else is exploratory.** That includes every other row of every table.

**Matched controls.** Each named contract is paired with up to five unnamed pool projects of the same year and a budget within 3%. A permutation test inside each matched set asks whether the named project scores higher than its pairs. Rosenbaum bounds then ask how strong a hidden factor would need to be to explain the result away. The bound uses the odds ratio Gamma. A Gamma near 1 means a small hidden bias would erase the result.

**Bid-stage flags.** Six flags were defined in a file committed before any scoring. They are non-competitive mode, short advertisement, award near budget, dominant winner, award batch and late award publication. The index is the sum. It is adapted from the IMF working paper cited in the related work and is not a replication. The mirror has no bidder counts, so a single-bidder flag is not possible.

**Network features.** The graph links offices and contractors, and joint ventures link their members. A project's features use only projects that started before its start month. A test checks this rule on a small graph.

## 4. Results

### 4.1 Primary endpoint

Paired difference in recall at k=50, better fitted model minus budget sort. The better fitted model is logistic (the larger mean difference of the two, and the test accounts for that choice).

| model | mean difference | groups | bootstrap 95% interval | 
|---|---|---|---|
| logistic | -0.071 | -3.0 of 42 | -0.214 to +0.071 |
| boosted trees | -0.095 | -4.0 of 42 | -0.238 to +0.048 |

One-sided sign-flip p-value over label groups: **0.932**. The bootstrap resamples label groups and refits each model on every draw (500 draws).
Smallest difference this data could detect (80% power, one-sided 5%, groups treated as independent): about +0.197, or 8.3 groups of 42. Groups in one contractor family are not independent, so the true threshold is larger.

The better fitted model finds three groups fewer than budget sort. The data could detect only a gap of about 8 groups. A smaller real gain would be invisible.

### 4.2 All methods

| method | k=43 (5%) | k=50 | k=100 | average precision |
|---|---|---|---|---|
| random | 0.061 | 0.071 | 0.136 | 0.024 |
| budget sort | 0.190 | 0.190 | 0.333 | 0.046 |
| repeated budget | 0.010 | 0.010 | 0.022 | 0.022 |
| biggest contractor | 0.071 | 0.081 | 0.127 | 0.048 |
| rule 1 (award fields) | 0.103 | 0.115 | 0.228 | 0.045 |
| rule 2 (within budget band) | 0.118 | 0.127 | 0.143 | 0.036 |
| logistic | 0.095 | 0.119 | 0.333 | 0.043 |
| boosted trees | 0.095 | 0.095 | 0.095 | 0.030 |
| logistic (budget fields only) | 0.095 | 0.095 | 0.143 | 0.036 |
| logistic (log budget only, setup check) | 0.190 | 0.190 | 0.333 | 0.046 |
| PU bagging (logistic) | 0.095 | 0.095 | 0.452 | 0.047 |

Average precision is computed inside each fold pool and averaged by group, so the random row is its reference.
The setup-check row ranks by a logistic fit on log budget alone. It must equal budget sort, because the fit is monotone in budget. It does, which supports the split and the tie handling.

![Groups found in the top 50 and top 100 by each method. The size sort finds 8.0 in the top 50 and no fitted model beats it there.](../assets/main.png)

At the top 100, PU bagging finds 19.0 groups against 14.0 for the size sort. The primary test was fixed at the top 50, so that gap is a lead. At the top 50 the same model finds 4.0.

![Groups found in the top 50 by contractor family held out of training.](../assets/by_family.png)

Most groups found sit in Contractor A and Contractor C. Rule 1 finds 4.8 of the 6 Contractor C groups and none elsewhere, so it behaves like a contractor flag.

### 4.3 Negative control

200 placebo label sets. Each real candidate contract is swapped for an unlabeled project of the same year and a budget within 5% (widened if none), keeping the fold of the real group. The whole pipeline ran on each set. The table shows the paired difference against budget sort at k=50.

| model | placebo mean | placebo 2.5th to 97.5th percentile | real result | placebo draws at or above the real result |
|---|---|---|---|---|
| logistic | -0.038 | -0.143 to +0.095 | -0.071 | 0.770 |
| boosted trees | +0.030 | -0.086 to +0.143 | -0.095 | 0.990 |

With placebo labels matched on year and budget, the models do about as well as on the real labels. Nothing separates the real result from chance.

![Real result against 200 placebo label sets for each fitted model.](../assets/placebo.png)

### 4.4 Leakage check

Status and progress are cited in COA findings, so they are not predictors. This table shows whether adding them changes the result. A gain would be a leak, not a finding.

| method | k=43 | k=50 | k=100 |
|---|---|---|---|
| rule 1 B (uses status and progress) | 0.123 | 0.138 | 0.243 |
| budget sort | 0.190 | 0.190 | 0.333 |
| logistic + status and progress | 0.048 | 0.048 | 0.238 |
| boosted trees + status and progress | 0.024 | 0.024 | 0.095 |

### 4.5 Bid-stage flags

The PhilGEPS mirror has no bidder counts. Notices joined to 96.3% of the pool, and the share is the same for labeled and unlabeled projects. Two of the six flags never fire. The index does not beat budget sort. Adding bid-stage inputs to the models makes them worse. Only the dominant winner flag stands out. It finds 9.8 groups of 42 in the top 50 against 8.0 for budget sort, and that gap is not significant (p = 0.28). It is close to a contractor identity flag: 59 of its 61 flagged pool projects belong to two contractor families.

### 4.6 Network features

A graph of offices and contractors from 248,220 projects adds six features, each built from earlier projects only. They make the fitted models worse. No network score beats budget sort.

### 4.7 Matched controls and hidden selection

| score | mean labeled minus controls | one-sided p |
|---|---|---|
| rule 1 (award fields) | +0.3111 | 0.002 |
| rule 2 (within budget band) | +0.1174 | 0.001 |
| repeated budget | +3.069 | 0.276 |
| biggest contractor (family share) | +0.02311 | 0.002 |
| same start date count | +14.56 | 0.001 |
| budget (check: matching should remove it) | +5.718e+04 | 0.316 |

Named projects score higher than look-alikes of the same year and a budget within 3% on rule 1, contractor share and same-start-date count. The budget check row shows no imbalance. A first run used a 10% budget tolerance. Its budget check row showed labeled projects at slightly higher budgets, so the tolerance was tightened to 3% after seeing results. [The matched-control results](../results/matched_controls.md) show both runs, and the conclusions agree. Rosenbaum bounds ask how much hidden selection a result can absorb.

| score | p at Gamma = 1 | Gamma where p passes 0.05 |
|---|---|---|
| contractor share of the pool | 0.294 | 1.0 |
| same start date count | 0.011 | 1.4 |
| rule 1 (award fields) | 0.253 | 1.0 |
| rule 2 (within budget band) | 0.163 | 1.0 |
| dominant winner flag | 0.000 | 2.9 |
| bid-stage index | 0.026 | 1.2 |
| office dependence on contractor | 0.385 | 1.0 |
| budget (check) | 0.970 | 1.0 |

The dominant winner flag survives hidden bias of about 3 to 4 in odds. Same start date count survives only up to about 1.4 to 1.7. The other scores are fragile.

### 4.8 Why the size sort wins, and what the null result means

Audits and news coverage probably favor large contracts, so a label built from them inherits that tilt. The size sort agrees with the tilt, not with a hidden feature of the projects. The matched controls remove size by design, and the simple flags then show some separation. That separation does not carry a project into the top 50 of 860.

The null result has three possible readings. The flags may carry no information. The labels may be too few to show a small gain, since the data could detect about 8 groups and no less. Or the labels may reflect auditor choice, which the flags cannot predict. The real result sits inside the placebo range. The matched controls show that the first reading is not the whole story. The third cannot be tested with these labels.

## 5. Limits

- The study measures agreement with COA's choice of what to audit. It does not measure fraud.
- It covers one office and 42 groups, most from three contractor families. A gap of a few groups is noise.
- Unlabeled projects are not clean. Some may hold unreported problems, which pushes every comparison toward no difference.
- The scores in the matched tests were chosen after the rule test, so those tests are exploratory.
- The matched tests and the bounds use different statistics and give different strengths for contractor share.

## 6. Related work

The UP NCPAG GRIT Laboratory's [FAIL Checker](https://zenodo.org/records/17515640) flags about 9 in 10 of nearly 10,000 DPWH flood control projects as potentially anomalous. Its record is dated 27 October 2025. A list that long is hard to check. The bid-stage index follows the seven red flags in an [IMF working paper on corruption vulnerabilities in procurement](https://www.elibrary.imf.org/view/journals/001/2022/094/article-A001-en.xml) (Abdou, Basdevant, Dávid-Barrett and Fazekas, 2022). A [2026 study of Mexican procurement](https://doi.org/10.1038/s41598-026-48873-w) (Medina-Hernández, Kertész and Fazekas) trained positive-unlabeled models on sanctioned suppliers. It found network features the most important. Here, bid-stage and network inputs did not improve the models, against a small set of named projects in one office.

## 7. Reproduce

Raw data and private files are not in the repo. Get the DPWH parquet and the PhilGEPS mirror extract first. Every number comes from a seeded command.

| Result | Command | Output | Runs |
|---|---|---|---|
| Label pipeline check | `python -m flood.extract.eval_extractor` | `results/extractor_check.md` | 1 |
| Primary endpoint, all methods | `python -m flood.run_benchmark DPWH` | `results/benchmark.md` | 300 tie-breaks, 500 bootstrap draws, 200 placebo sets, 200,000 sign flips |
| Matched controls | `python -m flood.run_matched DPWH` | `results/matched_controls.md` | 20,000 permutations |
| Bid-stage flags | `python -m flood.run_bidstage DPWH PHILGEPS` | `results/bid_stage.md` | 300 tie-breaks, 200 bootstrap draws |
| Network features | `python -m flood.run_network DPWH` | `results/network.md` | 300 tie-breaks, 200 bootstrap draws |
| Figures | `python -m flood.make_figures` | `assets/main.png`, `assets/by_family.png`, `assets/placebo.png` | 1 |
| Rosenbaum bounds | `python -m flood.run_bounds DPWH PHILGEPS` | `results/bounds.md` | 100,000 draws at Gamma 1 |
| This paper | `python -m flood.make_paper` | `docs/paper.md` | 1 |

A re-run of all of these on 3 December 2026 reproduced the committed result files exactly.

The contractor key built at `data/contractor_key.csv` is hashed and kept out of the repo. Hashing hides names. It does not make a contractor anonymous. PhilGEPS contractor IDs are short numbers, so anyone can hash every possible ID and match the key, with no data file needed. Publishing it would let a reader recover which real contractor each code stands for.

