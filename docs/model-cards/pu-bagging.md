# Model card: PU bagging over logistic regression

A ranking model for the 860 Bulacan 1st DEO flood control projects in the COA audit window. It does not beat sorting by contract size, and its output is a reason to look, not a finding.

## Model details

- Type: 50 bags of the logistic model above. Each bag trains on all labeled rows and a random 30% of unlabeled rows as negatives. Unlabeled rows are scored only by bags that did not train on them.
- Version: repo version 2, 3 December 2026. Code: `flood/bench.py`, `flood/stage2.py`.
- Settings were set in code before the full run, after a three-method smoke run with the same settings. Nothing was tuned on the labels.

## Intended use

Studying whether award-time fields agree with the projects COA named. Reviewers may use a high rank to decide where to look first.

## Out-of-scope use

- Accusing a contractor or an official. A rank is not a finding.
- Estimating how much fraud exists.
- Ranking projects in other offices. The model saw one office.
- Ranking projects after award, using status or progress. Those fields leak the label and are excluded.

## Inputs

Eleven fields known at award. They are budget, budget relative to the year, infra year, start month and start date missing. Also used are contractor share of the pool and contractor missing. The last four are counts of earlier projects with the same exact budget, rounded budget, start date or coordinates.

## Training data

Positives are the candidate contracts of the label groups in the training folds. Every other pool project is unlabeled and trained as a negative, as in real use. Folds are contractor families, and a model never trains on the family it ranks. See `docs/datasheet.md`.

## Metrics

Primary metric: tie-aware recall at k = 50. A group counts as found if its best ranked candidate is in the top 50. Values average over 300 random tie-breaks.

| Measure | Result |
|---|---|
| Groups found at k = 50 | 4.0 of 42 groups (0.095) |
| Budget sort, same split | 8.0 of 42 groups (0.190) |
| Random order | 3.0 of 42 groups (0.071) |
| Paired difference from budget sort | -4.0 groups (-0.095), no bootstrap interval was computed for this variant |

The data could detect a gap of about 8 groups of 42. A smaller real gap stays possible.

## Results by contractor family

At k = 50: A: 0 of 16. B: 3.0 of 11. C: 1.0 of 6. Smaller families: 0 of 9. Family A holds 16 groups, B 11, C 6 and the smaller families 9. Each fold is ranked by a model trained on the other folds.

## Known failures

- It ranks below budget sort in the top 50.
- Positive-unlabeled bagging assumes labeled projects are a random sample of positives. They are not, so this variant lowers variance and does not correct for how projects were named.
- The base learner was picked by the k = 50 point estimate, so this card is exploratory.
- It fits noise easily. Adding bid-stage or network inputs made it worse (`results/stage3.md`, `results/stage4.md`).

## Caveats and ethics

- Labels record who was named, not who is guilty. COA findings are allegations in audit reports.
- Unlabeled projects are not clean.
- Forty-two groups from one office, most from three families, is too few to fit a rich model.
- Contractors appear as codes. The hashed key does not make them anonymous (`docs/datasheet.md`).
