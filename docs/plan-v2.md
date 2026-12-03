# Plan for version 2

Draft of 3 Dec 2026. Fixed in advance in git: this file is committed before any version 2 code is scored. Later changes go in `results/change_log.md`, with the reason.

## The question

Version 1 asked whether simple red flags land on flood control projects that auditors named. On 37 projects from one office, they did not. Sorting by contract size did better.

Version 2 asks the same question with more labels, a fitted model and a fair evaluation. If the negative result survives, the repo says so.

## What stays the same

- Flags are candidates for review. The repo accuses no one.
- Contractors appear as codes in all prose and tables.
- The repo stays private until Roi decides otherwise.
- COA findings are allegations in audit reports, not court rulings.
- The evaluation counts a project group as found if its best ranked candidate contract is in the top k.

## Stages

Each stage is one branch and one pull request. Each stage ends with a plain summary for Roi. It also adds a short `docs/explain/` page on what the stage does, why, how to defend it, and how it could be wrong.

### Stage 1. Answer key at scale (LLM extraction)

Goal: grow the label set past 37 groups and past one office, and measure the extractor honestly.

1. Collect source documents. The types are COA fraud audit coverage, COA annual audit coverage, Senate and ICI hearings, DOJ and Ombudsman cases, and NBI and DPWH inspection lists. Each source gets a row in `data/label_sources.csv` with URL, date, outlet and a content hash. Raw text stays out of git.
2. An extractor turns each document into structured rows: project title, place, amount, contractor, finding type, and a verbatim quote that supports the row. A row is dropped if its quote is not found in the source text.
3. A matcher links each row to DPWH contract IDs. Step one is rules: place words, amount within 5%, flood control category. Step two is a model call that picks among the remaining candidates or says none. Every group keeps all candidates.
4. Each group gets a tier. Tier 1: physically inspected and found missing or wrong (COA site inspection, DOJ confirmation). Tier 2: named in a COA finding. Tier 3: named only in news or a preliminary list.
5. The extractor and matcher are frozen (prompt text hashed and committed) before they see any document outside the version 1 sources.
6. Extractor check: run the frozen extractor on the news articles behind the 37 hand labels and the 5 holdout labels. Report precision and recall of projects, and accuracy of contract matches, with intervals.
7. Run on the new sources. A person checks a random sample of new groups (at least 30 or all, if fewer), and the repo reports the error rate.

Gate: if fewer than 15 groups outside Bulacan 1st DEO exist after step 7, the leave-one-office-out split is reported as not feasible. It is not forced.

Honest limit: the extractor was written by someone who has seen the 37 labels. The check in step 6 is therefore a sanity check, and only the new sources test it.

### Stage 2. Benchmark

Universe: all 34,079 flood control projects in the DPWH file, 2016 to 2025. Labels come from stage 1. Unlabeled projects are unknown, not clean.

Features come in two sets. Set A uses only fields known at award. These are budget, budget relative to the office and year, planned duration, start month and contractor share of the office. It also counts projects in the office with the same exact budget, the same start date or the same coordinates. Set B adds status and progress, which are known only after award, and is reported separately.

Methods:

- Random, budget sort, repeated budget, biggest contractor (from version 1)
- Rule 1 and rule 2 (from version 1, unchanged)
- Seven-flag index replicated from the IMF working paper, using the flags the data allows (stage 3)
- Logistic regression with L2 penalty
- Gradient boosted trees
- Positive-unlabeled bagging with each of the two learners above

Splits, each reported separately:

1. Grouped by contractor family: no family appears in both train and test.
2. Leave one office out, if the stage 1 gate passes.
3. Train early, test later: train on projects started before a date, test on later starts.
4. Discovery split: freeze everything, then score only labels found after the freeze.

Metrics: recall at k for k of 50, 100 and 5% of the pool, with ties handled by the expected value over random tie-breaks. Cumulative gain and lift curves, tie-aware. PR-AUC against prevalence. Intervals from a bootstrap that resamples label groups, and a second version that resamples contractor families.

Each model is compared with budget sort. A model that does not beat budget sort with an interval clear of zero is reported as not beating it.

Model size stays small. With few labels per family, extra complexity is a risk, and the repo says so.

### Stage 3. PhilGEPS bid-stage data

Check first (done, 3 Dec). The BetterGov PhilGEPS mirror has 18.5 million rows from 2000 to 2025. It lists approved budget, procurement mode, publish date, closing date, award amount, awardee and contract number. It does not list the number of bidders. A single-bidder flag is therefore not possible.

Plan: download on Roi's Mac, because the cloud container cannot reach the host. Join to DPWH by contract number, then by title, amount and procuring entity. Report the match rate on the whole pool and on the labeled groups.

Gate: if fewer than 60% of pool projects match, bid-stage features are reported for the matched subset only, with the selection into that subset described. If fewer than 20% match, the stage ends with a negative note.

Six flags can be built. They are non-competitive procurement mode, short advertisement period, award close to approved budget, winner share of the entity's awards, repeat awardee and late award publication. Each is defined in a file committed before it is scored.

### Stage 4. Network features

Build a graph of offices and contractors from all 248,220 DPWH projects. Join-venture strings link contractors. Features: contractor degree, office dependence on the contractor, k-core number, and a measure of how much of the contractor's work is concentrated in few offices.

Leakage rule: features for a project use only projects that started before it. Labels never enter a feature.

Test: do network features add to Set A under the stage 2 splits, with intervals? The Mexico paper found network features useful. This repo checks whether that holds here.

### Stage 5. Audit selection

COA's fraud audit covered every flood control project of Bulacan 1st DEO in the window. Being named therefore depends on what COA reached first and what the press reported. There are three analyses.

1. Model who gets named, using budget, year, contractor and place. Report what predicts naming.
2. Matched controls: each labeled project is matched to unlabeled projects of the same office and year with similar budget. Test whether flags separate them, using a permutation test.
3. A sensitivity analysis: how strong would a hidden naming effect need to be to explain a flag's apparent signal. Reported as a bound, in plain words.

### Stage 6. Write-up and release materials

- Paper of six to eight pages in Markdown with the figures, built by one command.
- Datasheet for the answer key and a model card for each fitted model.
- Pinned environment, continuous integration that runs the tests and rebuilds the tables from a small public sample.
- A static explorer page where a reader picks a method and a cut-off.
- A hashed contractor key, so the contractor-level tables reproduce without names. Hashing hides names. It does not make a contractor anonymous to someone holding the public DPWH file. The datasheet says so.

## Not in this plan

Satellite checking and the evidence-dossier agent. Both are separate projects.

## Order and checkpoints

Plan, adversarial review, revision, then stages 1 to 6 in order. Stage 3 can run alongside stage 2 once stage 1 lands. After each stage Roi gets a plain summary.

## Risks and how each is handled

| Risk | Handling |
|---|---|
| Few labels outside Bulacan 1st DEO | Gates above. Report what exists. |
| Extractor errors become labels | Verbatim quote check, human sample, error rate reported |
| Labels measure naming, not fraud | Stage 5, and the README keeps this at the top |
| Overfitting with few labels | Small models, grouped splits, intervals, discovery split |
| PhilGEPS does not join | Gate in stage 3 |
| Naming real contractors | Codes in prose, no names in data files that ship |
| Cloud cannot reach some hosts | Fetch text through the search tool, run the large download on the Mac |

## What will be reported whatever the result

The main table, with intervals, for every method on every split that is feasible. Splits that are not feasible are listed with the reason.
