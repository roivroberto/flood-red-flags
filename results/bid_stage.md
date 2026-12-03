# Bid-stage flags (exploratory)

Flags are candidates for review, not findings. Definitions were fixed before scoring in `docs/bid-stage-flags.md`. Same split, labels and metrics as the benchmark. The primary endpoint stays in the benchmark.

## Join coverage

Pool projects matched to a PhilGEPS notice: 96.3% (828 of 860). The analysis plan's gate is 60%, so the full analysis runs.

| group | projects | matched share |
|---|---|---|
| other pool projects | 810 | 0.963 |
| labeled contracts | 50 | 0.960 |

## How often each flag fires in the pool

| flag | share of pool |
|---|---|
| f_noncompetitive | 0.000 |
| f_short_ad | 0.000 |
| f_near_budget | 0.003 |
| f_dominant_winner | 0.071 |
| f_batch | 0.165 |
| f_late_publication | 0.107 |

Flags 1 and 2 never fire. Every matched notice used public bidding, and the shortest advertisement ran 19 days. The index is effectively four flags.

## Recall (exploratory)

| method | k=43 | k=50 | k=100 | average precision | difference from budget sort at k=50 | one-sided p |
|---|---|---|---|---|---|---|
| random | 0.061 | 0.069 | 0.139 | 0.024 | -0.121 |  |
| budget sort | 0.190 | 0.190 | 0.333 | 0.046 | +0.000 |  |
| rule 1 (award fields) | 0.104 | 0.116 | 0.226 | 0.045 | -0.075 | 0.907 |
| bid-stage index (flags 1 to 6) | 0.095 | 0.114 | 0.237 | 0.041 | -0.077 | 0.864 |
| f_near_budget | 0.059 | 0.072 | 0.139 | 0.021 | -0.119 | 0.968 |
| f_dominant_winner | 0.201 | 0.234 | 0.341 | 0.085 | +0.043 | 0.279 |
| f_batch | 0.110 | 0.128 | 0.251 | 0.045 | -0.063 | 0.795 |
| f_late_publication | 0.023 | 0.026 | 0.061 | 0.018 | -0.164 | 0.989 |
| logistic + bid-stage | 0.024 | 0.024 | 0.048 | 0.016 | -0.167 | 0.998 |
| boosted trees + bid-stage | 0.000 | 0.000 | 0.095 | 0.021 | -0.190 | 1.000 |
| logistic | 0.095 | 0.119 | 0.333 | 0.043 | -0.071 | 0.887 |
| boosted trees | 0.095 | 0.095 | 0.095 | 0.030 | -0.095 | 0.946 |

p-values here are not adjusted for the number of rows. Treat them as descriptive.

## Bootstrap, models with bid-stage inputs (200 draws, models refit)

| model | 95% interval for difference from budget sort |
|---|---|
| logistic + bid-stage | -0.286 to -0.047 |
| boosted trees + bid-stage | -0.310 to -0.071 |

## Matched controls (50 sets, budget within 3%)

| score | mean labeled minus controls | one-sided p |
|---|---|---|
| bid-stage index | +0.2754 | 0.000 |
| f_near_budget | +0 | 1.000 |
| f_dominant_winner | +0.2381 | 0.000 |
| f_batch | +0.07619 | 0.138 |
| f_late_publication | -0.03889 | 0.855 |
| award over approved budget | -0.000139 | 0.676 |
| advertisement days | +1.991 | 0.049 |
