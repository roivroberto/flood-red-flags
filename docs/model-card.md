# Model card: the three fitted models

Three models rank the 860 Bulacan 1st DEO flood control projects in the COA audit window. None beats sorting by contract size, and a high rank is a reason to look, not a finding.

## The models

| Model | What it is | Groups found in the top 50, of 42 |
|---|---|---|
| Logistic regression | L2 penalty with C = 0.1, balanced class weights, median imputation and standard scaling. | 5.0 |
| Boosted trees | scikit-learn histogram gradient boosting, depth 2, 100 rounds, learning rate 0.05, at least 10 rows per leaf, L2 regularization 1.0. | 4.0 |
| PU bagging | 50 bags of the logistic model. Each bag trains on all labeled rows and a random 30% of unlabeled rows as negatives. Unlabeled rows are scored only by bags that did not train on them. | 4.0 |

The code is `flood/bench.py` and `flood/run_benchmark.py`. Settings were set in code before the full run, after a three-method smoke run with the same settings. Nothing was tuned on the labels.

## Intended use

Studying whether award-time fields agree with the projects COA named. A reviewer may use a high rank to decide where to look first.

## Out-of-scope use

- Accusing a contractor or an official. A rank is not a finding.
- Estimating how much fraud exists.
- Ranking projects in other offices. The models saw one office.
- Ranking projects after award with status or progress. Those fields leak the label and are excluded.

## Inputs

Eleven fields known at award. They are budget, budget relative to the year, infra year, start month and start date missing. Also used are contractor share of the pool and contractor missing. The last four are counts of earlier projects with the same exact budget, rounded budget, start date or coordinates.

## Training data

Positives are the candidate contracts of the label groups in the training folds. Every other pool project is unlabeled and trained as a negative, as in real use. Folds are contractor families, and a model never trains on the family it ranks. The [answer key datasheet](datasheet.md) describes the labels.

## Results

The primary metric is tie-aware recall at 50, averaged over 300 random tie-breaks. A group counts as found if its best ranked candidate is in the top 50.

| Measure | Logistic | Boosted trees | PU bagging |
|---|---|---|---|
| Groups found, of 42 | 5.0 | 4.0 | 4.0 |
| Budget sort, same split | 8.0 | 8.0 | 8.0 |
| Random order | 3.0 | 3.0 | 3.0 |
| Difference from budget sort | -3.0 | -4.0 | -4.0 |
| Bootstrap 95% interval | -9.0 to +3.0 | -10.0 to +2.0 | not computed |

The data could detect a gap of about 8 groups of 42, so a smaller real gap stays possible.

Groups found in the top 50 by contractor family held out:

| Model | Contractor A (16 groups) | Contractor B (11) | Contractor C (6) | Smaller families (9) |
|---|---|---|---|---|
| Logistic regression | 1.0 | 3.0 | 1.0 | 0 |
| Boosted trees | 4.0 | 0 | 0 | 0 |
| PU bagging | 0 | 3.0 | 1.0 | 0 |

## Known failures

- All three rank below budget sort in the top 50.
- They fit noise easily. Adding bid-stage or network inputs made them worse. The [bid-stage results](../results/bid_stage.md) and [network results](../results/network.md) show it.
- Boosted trees find the same 4.0 groups at the top 43, 50 and 100. All four rank in the top 43, and no other group ranks in the top 100.
- PU bagging assumes labeled projects are a random sample of positives. They are not, so it lowers variance and does not correct for how projects were named.
- The PU bagging base learner was picked by the top 50 point estimate, so its row is exploratory. At the top 100 it finds 19.0 groups against 14.0 for budget sort. The test was fixed at the top 50, so that gap is a lead.

## Caveats and ethics

- Labels record who was named, not who is guilty. COA findings are allegations in audit reports.
- Unlabeled projects are not clean.
- Forty-two groups from one office, most from three families, is too few to fit a rich model.
- Contractors appear as codes. The hashed key does not make them anonymous, as the datasheet explains.
