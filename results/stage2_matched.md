# Stage 5, analysis 1: matched controls

Flags are candidates for review, not findings. Unlabeled does not mean clean.

Each labeled contract is matched to up to 5 unlabeled pool projects of the same infra year with a budget within 10% (3% in the last table). The test asks whether the labeled project scores higher than its matches. One-sided permutation test inside matched sets, 20,000 draws. Exploratory: the author chose these scores after seeing version 1 results. The 10% tolerance was run first. Its budget check row showed labeled projects at slightly higher budgets, so the 3% tolerance was added and is the one the paper uses. Both are reported.

## all candidates, weight 1 per group (50 matched sets, 42 groups)

| score | mean labeled minus controls | one-sided p |
|---|---|---|
| rule 1 (award fields) | +0.2425 | 0.013 |
| rule 2 (within budget band) | +0.09171 | 0.009 |
| repeated budget | +7.952 | 0.078 |
| biggest contractor (family share) | +0.02243 | 0.001 |
| same start date count | +15.91 | 0.000 |
| budget (check: matching should remove it) | +1.126e+06 | 0.001 |

## unambiguous groups only (35 matched sets, 35 groups)

| score | mean labeled minus controls | one-sided p |
|---|---|---|
| rule 1 (award fields) | +0.2186 | 0.057 |
| rule 2 (within budget band) | +0.09098 | 0.026 |
| repeated budget | +9.636 | 0.059 |
| biggest contractor (family share) | +0.02389 | 0.004 |
| same start date count | +18.96 | 0.000 |
| budget (check: matching should remove it) | +9.669e+05 | 0.010 |

## all candidates, budget within 3% (50 matched sets, 42 groups)

| score | mean labeled minus controls | one-sided p |
|---|---|---|
| rule 1 (award fields) | +0.3111 | 0.002 |
| rule 2 (within budget band) | +0.1174 | 0.001 |
| repeated budget | +3.069 | 0.276 |
| biggest contractor (family share) | +0.02311 | 0.002 |
| same start date count | +14.56 | 0.001 |
| budget (check: matching should remove it) | +5.718e+04 | 0.316 |
