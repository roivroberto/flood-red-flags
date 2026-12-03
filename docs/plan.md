# Study plan, written before the analysis

Draft of 3 Dec 2026, revised the same day after an adversarial review. Fixed in advance in git: this file is committed before any benchmark code is scored. Later changes go in `results/change_log.md`, with the reason.

## The question

The rule test asked whether simple red flags land on flood control projects that auditors named. On 37 projects from one office, they did not. Sorting by contract size did better.

The full study asks the same question with more labels where they exist, a fitted model and a fair evaluation. If the negative result survives, the repo says so.

## What stays the same

- Flags are candidates for review. The repo accuses no one.
- Contractors appear as codes in all prose and tables.
- The repo stays private until the author decides otherwise.
- COA findings are allegations in audit reports, not court rulings.
- A project group counts as found if its best ranked candidate contract is in the top k. A strict version uses the worst ranked candidate, as in the rule test.

## What the review changed

An adversarial review found these problems in the first draft. Each is fixed below.

- A 34,000-project universe would let any office or year feature find the labels, because every label is one office in 2024 and 2025. The primary pool stays the audited pool.
- Status and progress leak the label, because COA's findings cite them. They are no longer predictors.
- Positive-unlabeled methods assume labels are a random sample of positives. Here they are not. The plan now says what PU adds and what it does not.
- Most splits are probably not feasible with these labels. The plan lists them as conditional and defines a minimum deliverable.
- The bootstrap and the sensitivity analysis were not well defined. Both are now.
- The extractor check was circular. It is now a consistency check, and the extractor is not called validated.

## Primary pool and endpoint

Primary pool: Bulacan 1st DEO flood control projects in the COA audit window, the same 860 projects as the rule test. Labels exist only here, so a pool of this size tests whether flags find named projects among comparable ones.

National scoring of all 34,079 flood control projects is descriptive only. It shows where a fitted model puts projects elsewhere. It is not evaluated, because no labels exist there.

Primary endpoint, fixed now: the paired difference in tie-aware recall at k=50, between the best fitted model and budget sort, under the contractor-family split. The test is a one-sided permutation test over label groups. Every other cell in every table is exploratory and labeled so.

Power note: with about 42 groups, a difference of a few groups is within noise. The write-up states the smallest difference the data could detect.

## Steps

Each step is one branch and one pull request. Each ends with a plain summary and a short `docs/explain/` page. The page covers what the part does, why, how to defend it, and how it could be wrong.

### Step 0. Setup and pilots (one day)

- Pinned environment, tests in continuous integration, and the DPWH snapshot date recorded in the datasheet.
- Field audit of the DPWH file: for each field, whether it is known at award. The file is a snapshot taken after the scandal, so budgets and coordinates may have changed. Fields that fail the audit are not used.
- PhilGEPS join pilot on the author's Mac, using the 42 labeled groups and 200 random pool projects. Report the match rate separately for labeled and unlabeled projects. A gap is treated as possible leakage, because a project's match status could itself track its irregularity.
- A list of features motivated by the rule test results (same exact budget, same start date, contractor share). On Bulacan labels these are exploratory, not confirmatory.

### Step 1. Answer key at scale (LLM extraction, timeboxed)

Goal: widen the label set where public sources allow, and show the extraction method.

1. Collect source documents. The types are COA fraud audit coverage, COA annual audit coverage, Senate and ICI hearings, DOJ and Ombudsman cases, and NBI and DPWH inspection lists. Each source gets a row in `data/label_sources.csv` with URL, date, outlet and content hash. Raw text stays out of git.
2. An extractor turns each document into structured rows: project title, place, amount, contractor, finding type, and a verbatim quote that supports the row. A row is dropped if its quote is not in the source text.
3. A matcher links each row to DPWH contract IDs. Rules come first: place words, amount within 5%, flood control category. A model call then picks among the remaining candidates or says none. A group keeps at most three candidates, and the strict metric is always reported.
4. Each group gets a tier. Tier 1 is physically inspected and found missing or wrong. Tier 2 is named in a COA finding. Tier 3 is named only in news or a preliminary list.
5. The extractor and matcher are frozen, with the prompt text hashed and committed, before they run on any new source.
6. Consistency check: run the frozen extractor on the articles behind the 37 hand labels. The author wrote the extractor after hand-labeling those articles. So this shows only that the extractor reproduces known rows. It does not validate the extractor. The 5 holdout groups are already used and are not a test.
7. A person checks a random sample of new groups (at least 30, or all if fewer). The repo reports the error rate.

Honest expectation: earlier research found no other office with a COA-named project list, and no COA batch after 14 Feb 2026. Most reachable sources were already read on 2 Dec. The pipeline may add few groups.

Timebox: two days. One targeted attempt at the COA 2024 annual audit report and one at the Senate or ICI project lists. The annual audit report measures idle or unusable projects, which differ from ghost projects, so it gets its own tier and label type.

Gate: if fewer than 15 groups outside Bulacan 1st DEO exist afterwards, leave-one-office-out is reported as infeasible.

### Step 2. Benchmark on the audited pool

Features come from fields known at award only. They are budget, budget relative to the office and year, planned duration, start month, and contractor share of the office. They also include counts of earlier projects in the office with the same exact budget, the same start date or the same coordinates. Counts use only projects that started earlier.

Status and progress are not predictors. COA's findings cite them, for example a project still marked on-going after full payment. They appear only in one leakage demonstration that shows how much a model gains from them.

Methods:

- Random, budget sort, repeated budget, biggest contractor (from the rule test)
- Rule 1 and rule 2 (from the rule test, unchanged)
- A seven-flag index adapted from the IMF working paper, using the flags the data allows (step 3 adds the bid-stage flags)
- Logistic regression with L2 penalty
- Gradient boosted trees
- One positive-unlabeled variant, bagging over the better of the two learners

What PU adds: PU bagging assumes labeled projects are a random sample of positives. step 5 shows they are not. Under that assumption, ranking by the chance of being labeled gives the same order as ranking by the chance of being positive. So PU here reduces variance. It does not correct for how projects were named.

Splits:

1. Grouped by contractor family. Feasible. Most labels sit in three families, so this is a few folds with wide intervals.
2. Leave one office out. Feasible only if step 1 passes its gate.
3. Train early, test later. Feasible only if labels span enough start dates. All current labels start in a two-year window.
4. Discovery split. Feasible only if step 1 finds labels after the freeze.

Expect only split 1 to run. The others are listed with the reason when they do not.

Metrics: recall at k of 50, 100 and 5% of the pool, with ties handled by the expected value over random tie-breaks. Cumulative gain and lift curves, tie-aware. PR-AUC against prevalence.

Intervals: a bootstrap that resamples label groups and refits the model on each draw. Comparisons with budget sort use the paired difference on the same draws. No family-level bootstrap is reported with fewer than 10 families.

Negative control: draw placebo labels that match the real ones on office, year and budget. Run the whole pipeline on them. It should find nothing.

Model size stays small. With few labels per family, extra complexity is a risk.

### Step 3. PhilGEPS bid-stage data

Checked on 3 Dec. The BetterGov PhilGEPS mirror has 18.5 million rows from 2000 to 2025. It lists approved budget, procurement mode, publish date, closing date, award amount, awardee and contract number. It does not list the number of bidders, so a single-bidder flag is not possible.

The pilot in step 0 decides whether this step runs in full. Joins go by contract number, then by title, amount and procuring entity. The DPWH contract ID may not match the PhilGEPS contract number, so the pilot may fail.

Gate: if fewer than 60% of pool projects match, bid-stage features cover the matched subset only, and the write-up describes who is in it. If fewer than 20% match, the stage ends with a negative note.

Six flags can be built. They are non-competitive procurement mode, short advertisement period, award close to approved budget, winner share of the entity's awards, repeat awardee and late award publication. Each is defined in a file committed before it is scored. The result is an adapted version of the IMF index. It is not a replication.

### Step 4. Network features

Build a graph of offices and contractors from all 248,220 DPWH projects. Join-venture strings link contractors. Features are contractor degree, office dependence on the contractor, k-core number, and how concentrated the contractor's work is across offices.

Leakage rule: features for a project use only projects that started before it. Labels never enter a feature.

Caveat: these features were chosen knowing the labels sit with a few dominant contractors. Outside the family split they can memorize contractor identity. They are reported under the family split only. The Mexico paper reports that network features helped. This repo tests whether that holds here and does not assume it.

### Step 5. Audit selection

COA's fraud audit covered every flood control project of Bulacan 1st DEO in the window. Being named depends on what COA reached first and what the press reported. The stage has two analyses.

1. Matched controls. Each labeled project is matched to unlabeled projects of the same office and year with similar budget. A permutation test asks whether a flag score separates labeled projects from their matches. This extends the within-band test of the rule test and is the core question of the repo.
2. Rosenbaum bounds on the matched test from analysis 1. Gamma is the odds that matching missed a hidden factor. For each gamma the bound gives a p value, and the result is the gamma at which the test stops being significant. It bounds selection on unobserved factors. It cannot separate being named from being fraudulent.

### Step 6. Write-up and release materials

- Paper of six to eight pages in Markdown with the figures, built by one command.
- Datasheet for the answer key and a model card for each fitted model.
- A small static explorer page where a reader picks a method and a cut-off.
- A hashed contractor key, so the contractor-level tables reproduce without names. Hashing hides names. It does not make a contractor anonymous to someone holding the public DPWH file. The datasheet says so.

## Minimum deliverable

Steps 1, 3 and 4 may produce little. The repo still ships step 2 on the audited pool with the primary endpoint. It also ships the step 5 matched controls and bounds, the negative control and the write-up. The README says which stages found nothing.

## Not in this plan

Satellite checking and the evidence-dossier agent. Both are separate projects.

## Order

Step 0, step 1 (timeboxed), step 2 with step 5 analysis 1, step 3, step 4, step 5 bounds, step 6. After each step the author gets a plain summary.

## Risks

| Risk | Handling |
|---|---|
| Few labels outside Bulacan 1st DEO | Gates and the minimum deliverable |
| Extractor errors become labels | Verbatim quote check, human sample, error rate reported |
| Labels measure naming, not fraud | Step 5, and the README keeps this at the top |
| Overfitting with few labels | Small models, grouped splits, paired intervals, negative control |
| Feature choice tuned to known labels | Features motivated by the rule test are listed and called exploratory |
| PhilGEPS does not join | Pilot in step 0 and the gate in step 3 |
| Naming real contractors | Codes in prose, no names in data files that ship |
| Cloud cannot reach some hosts | Fetch text through the search tool, run the large download on the Mac |

## What will be reported whatever the result

The primary endpoint, with its interval and test. The exploratory table for every method on every feasible split. Splits that are not feasible, with the reason.
