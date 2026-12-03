# Change log: code changes made after seeing results

Fixing code after seeing results is a degree of freedom, so each change is listed with its numbers. No threshold was tuned and no rule was added after scoring.

Numbers are labeled groups found out of those with a contract ID, main rule (best ranked candidate), k=50 / k=100.

| commit | change | before | after | label-informed? |
|---|---|---|---|---|
| 5aa72ab | Pool keeps projects with no start date (made before any rule was scored) | pool 792, 36 of 37 groups in pool | pool 860, 37 of 37 groups in pool | Yes: made after seeing that label row 7 fell outside the pool |
| 5aa72ab | Contractor families, `[REVOKED]` tag stripped | folds by raw contractor name | folds by family | Family merges were written after the label file existed |
| 2284479 | Rule 1 committed before any scoring | n/a | n/a | Indicators written after the label file existed, before scoring |
| 8ea6602 | rules.py docstring corrected (no logic change) | claimed blind | says written after label file, before scoring | No effect on numbers |
| a062e2d | Post-hoc reporting (`flood/posthoc.py`): exact-match repeat budget, tie-break expectation, per-family lift, 792-pool run, ablation | seed-0 tables only | extra tables in results/results_posthoc.md | Reporting only; results.md kept |
| 2e3be32 | Tie-break columns added to evaluate.py and results.md | seed-0 numbers only | rule 1 A 4.21 / 7.23, rule 1 B 5.02 / 8.21 expected found | Reporting only; no ranking changed |
| 52b6005 | Rule 2 fixed in advance in git (flood/rule2.py), before any new label was collected | n/a | n/a | Motivated by the within-band test on the first 37 groups; evaluated only on new labels |
| 9a8c689 | Holdout labels (data/coa_labels_holdout.csv) and one scoring run (flood/holdout.py); original labels untouched | n/a | 5 holdout groups. Found at k=50 / k=100 (seed-0 tie-break): rule 2 1 / 1, rule 1 A 1 / 1, rule 1 B 1 / 1, budget 0 / 1, contractor list 1 / 1. Random reference 0.30 / 0.59 | New labels found after all rules were frozen; H6 and H7 excluded as duplicates of existing labels |

## Build 3 investigations (no code bugs found, so no fix commits)

a) Ties. `positions()` in flood/evaluate.py sorts by score descending and breaks ties with a seeded permutation (`lexsort((permutation(seed), -score))`). It is not file order or contractId order. Rule 1 A has 4 distinct scores (score 0: 73, 1: 444, 2: 271, 3: 72 projects), B has 5. Over 1,000 tie-break seeds rule 1 A averages 4.21 found at k=50 (range 3 to 5) and 7.23 at k=100 (5 to 10); B averages 5.02 (3 to 7) and 8.21 (7 to 11). The seed-0 values in results.md (A 5 / 6, B 7 / 8) are within these ranges.

b) Contractor A under A scoring 0 of 16 at k=50 is not a bug. Family normalisation is correct (every Contractor A candidate maps to Contractor A, including the Contractor A / Contractor B JV; only 3 distinct contractor strings map to it) and dates parse correctly (68 pool projects start on 2024-02-07, 14 of them Contractor A). Of the 16 groups, 12 score 2 (indicators a and c), 4 score 1 and none score 3. Indicator (b) never fires for Contractor A because it holds 8.4% of the pool, under the 10% threshold. The 72 projects with score 3 are all Contractor C, the only family over 10%, so they fill the top 72 ranks. Contractor A groups sit in a tie of 271 projects with score 2.

c) repeat_budget (rounded to 100k) is saturated, not buggy. Score distribution over the 860 pool projects: 0: 58, 1: 58, 2: 18, 3 or more: 726 (max 106). The top 50 and top 100 are all one cluster at a rounded budget of 72,400,000 with score 106, which has 107 tied projects. Which of them rank in the top 50 is decided by the seeded tie-break. Labeled projects mostly sit in other clusters (77.2M, 96.5M, 99.0M), so the method finds 0 and 1. The exact-match version has 830 projects at 0, 4 at 1 and 26 at 3 or more, so its top 30 are real repeats and the other 20 are tie-break draws.

d) Duplicate groups. No contract ID appears in two groups, and the label file has no duplicate contract rows. Candidate IDs: row 6: 24CC0592, 25CC0195; row 7: 25CC0132, 25CC0151; row 8: 24CC0149; row 9: 24CC0401; row 14: 25CC0054, 25CC0063; row 15: 24CC0023, 24CC0030; row 31: 24CC0297, 24CC0298; row 32: 24CC0151, 24CC0402, 24CC0403. Labels were not changed. Note that 25CC0151 (row 7) and 24CC0151 (row 32) are different IDs.

## 3 Dec 2026, label pipeline outcome

- Primary endpoint labels stay the 42 hand-built groups. The pipeline confirmed 39 of 42 and found 3 groups for human review. None were added as labels.
- The leave-one-office-out gate (15 groups outside Bulacan 1st DEO) failed with 0 groups. The split is reported as infeasible.
- The human-sample step covered all 3 new groups, since fewer than 30 exist. They stay unconfirmed.

## 3 Dec 2026, benchmark implementation choices

Fixed in code before the full benchmark ran: four family folds (A, B, C, all others), logistic C=0.1, boosted trees of depth 2 with 100 rounds, 300 random tie-breaks, 500 bootstrap draws, 200 placebo sets. The better learner for PU bagging was picked by the k=50 point estimate, so the PU row is exploratory. Planned duration was dropped because it is not known at award. A smoke run of three methods used these settings first.

## 3 Dec 2026, bid-stage wording

The wording of `docs/bid-stage-flags.md` was shortened for readability after it was committed and before scoring. No definition or cut-off changed. Flags 1 and 2 never fire in this pool. They stay in the index as defined.

## 3 Dec 2026, review before merge

- Corrected a wrong reference line in `results/benchmark.md`. It compared average precision to groups over pool size. Average precision is computed inside fold pools, so the random row is the reference.
- Added a setup check to the benchmark: a logistic fit on log budget alone must equal budget sort. It does, and the script now asserts it.
- Disclosed that the matched-control tolerance moved from 10% to 3% after the first run showed a small budget imbalance. Both runs stay in `results/matched_controls.md`.
- Added the fact that 59 of 61 projects flagged as dominant winner belong to two contractor families.
- Rewrote the datasheet and model cards to the Datasheets for Datasets and Model Cards structure. Added the hashed-key warning: contractor IDs are short, so the key can be reversed by brute force.
- README now opens with the full result. A re-run of every analysis reproduced the committed results exactly before these edits.

## 3 Dec 2026, consolidation into one study

- Renamed scripts, result files, explainers and the answer-key files by topic, so no name refers to an earlier round of work. Results are unchanged. Headings in the result files lost their "Stage N" prefixes, and the scripts that write them changed to match.
- Rewrote the README and the paper's framing as one study. The rule test on 37 groups is the first step, and the benchmark on 42 groups is the second.
- Replaced the old figures with `assets/main.png`, `assets/by_family.png` and `assets/placebo.png`. `python -m flood.make_figures` draws them from the committed result files, with no raw data.
- Added to the paper that PU bagging finds 19.0 groups against 14.0 for the size sort at the top 100. The primary test was fixed at the top 50, so that gap is a lead.
- Renamed the plan for the rule test to `docs/rule-test-plan.md`. Its text is unchanged.

## 3 Dec 2026, final edit of the docs

- Merged the three model cards into one, `docs/model-card.md`. The cards repeated the same use, training and caveat text. Per-model facts now sit in two tables.
- Merged three overlapping sections of the paper (why the size sort wins, how to read the null, limits) into two.
- Rewrote the README's method section to avoid repeating the paper. Links in prose are now descriptive text, not file paths.
- Cited the IMF working paper, the Mexican procurement study and the FAIL Checker record in the related work. Each was checked against its source.
- Explained why 39 pipeline groups cover 40 hand groups in the datasheet and the label pipeline page.
- Shortened the release explainer and brought it in line with the new explorer.
