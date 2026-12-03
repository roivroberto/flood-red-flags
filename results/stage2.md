# Stage 2: benchmark on the audited pool

Flags are candidates for review, not findings. COA findings are audit allegations. Unlabeled does not mean clean.

Pool: 860 Bulacan 1st DEO flood control projects. Label groups: 42 (hand-built, with a contract ID in the pool). A group is found at k if its best ranked candidate is in the top k. Ties are broken at random and every number is the expected value over 300 random tie-breaks.

Split: contractor family. Folds are Contractor A, B, C and one fold of all smaller families. Each fold is ranked by models trained on the other folds, with the training labels removed from the ranking pool. Every method uses the same fold pools.

## Primary endpoint

Paired difference in recall at k=50, better fitted model minus budget sort. The better fitted model is logistic (the larger mean difference of the two, and the test accounts for that choice).

| model | mean difference | groups | bootstrap 95% interval | 
|---|---|---|---|
| logistic | -0.071 | -3.0 of 42 | -0.214 to +0.071 |
| boosted trees | -0.095 | -4.0 of 42 | -0.238 to +0.048 |

One-sided sign-flip p-value over label groups: **0.932**. The bootstrap resamples label groups and refits each model on every draw (500 draws).
Smallest difference this data could detect (80% power, one-sided 5%, groups treated as independent): about +0.197, or 8.3 groups of 42. Groups in one contractor family are not independent, so the true threshold is larger.

## Recall by method (exploratory)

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

## Recall at k=50 by fold (exploratory)

| method | Contractor A | Contractor B | Contractor C | rest |
|---|---|---|---|---|
| random | 0.064 (16) | 0.070 (11) | 0.090 (6) | 0.070 (9) |
| budget sort | 0.250 (16) | 0.000 (11) | 0.667 (6) | 0.000 (9) |
| repeated budget | 0.027 (16) | 0.000 (11) | 0.000 (6) | 0.000 (9) |
| biggest contractor | 0.000 (16) | 0.000 (11) | 0.567 (6) | 0.000 (9) |
| rule 1 (award fields) | 0.000 (16) | 0.000 (11) | 0.804 (6) | 0.000 (9) |
| rule 2 (within budget band) | 0.000 (16) | 0.000 (11) | 0.889 (6) | 0.000 (9) |
| logistic | 0.062 (16) | 0.273 (11) | 0.167 (6) | 0.000 (9) |
| boosted trees | 0.250 (16) | 0.000 (11) | 0.000 (6) | 0.000 (9) |
| logistic (budget fields only) | 0.000 (16) | 0.364 (11) | 0.000 (6) | 0.000 (9) |
| logistic (log budget only, setup check) | 0.250 (16) | 0.000 (11) | 0.667 (6) | 0.000 (9) |
| PU bagging (logistic) | 0.000 (16) | 0.273 (11) | 0.167 (6) | 0.000 (9) |

## Negative control

200 placebo label sets. Each real candidate contract is swapped for an unlabeled project of the same year and a budget within 5% (widened if none), keeping the fold of the real group. The whole pipeline ran on each set. The table shows the paired difference against budget sort at k=50.

| model | placebo mean | placebo 2.5th to 97.5th percentile | real result | placebo draws at or above the real result |
|---|---|---|---|---|
| logistic | -0.038 | -0.143 to +0.095 | -0.071 | 0.770 |
| boosted trees | +0.030 | -0.086 to +0.143 | -0.095 | 0.990 |

## Leakage demonstration

Status and progress are cited in COA findings, so they are not predictors. This table shows whether adding them changes the result. A gain would be a leak, not a finding.

| method | k=43 | k=50 | k=100 |
|---|---|---|---|
| rule 1 B (uses status and progress) | 0.123 | 0.138 | 0.243 |
| budget sort | 0.190 | 0.190 | 0.333 |
| logistic + status and progress | 0.048 | 0.048 | 0.238 |
| boosted trees + status and progress | 0.024 | 0.024 | 0.095 |
