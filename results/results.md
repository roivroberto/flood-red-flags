# Results: baselines and rule 1

- Scoring pool: 860 projects
- Label groups scored: 37 (with a contract ID, inside the pool); ambiguous groups: 7
- Data download date: 2026-12-02 (Asia/Manila)
- Git commit of flood/rules.py: 8ea6602

Flags are candidates for review. COA findings are audit allegations, not court rulings. Unlabeled does not mean clean.

Main rule: a group is found at k if its best ranked candidate is in the top k. Strict: its worst ranked candidate is. Random reference: mean found count over 10,000 shuffles of the pool with the same rule. Family cells are found/groups; families with 3 or more groups add an exact Clopper-Pearson 95% interval. Rule 1 and the baselines were not tuned on these results.

## Overall, k = 50

### Main (best ranked candidate)

| method | found / 37 | recall | lift over random |
|---|---|---|---|
| random reference (10,000 shuffles) | mean 2.58 (95% range 0 to 6) | 0.070 | 1.00 |
| random (seed 0) | 4 | 0.108 | 1.55 |
| budget | 8 | 0.216 | 3.10 |
| repeat budget | 0 | 0.000 | 0.00 |
| contractor list | 4 | 0.108 | 1.55 |
| rule 1 A | 5 | 0.135 | 1.94 |
| rule 1 B | 7 | 0.189 | 2.71 |

### Strict (worst ranked candidate)

| method | found / 37 | recall | lift over random |
|---|---|---|---|
| random reference (10,000 shuffles) | mean 1.77 (95% range 0 to 5) | 0.048 | 1.00 |
| random (seed 0) | 3 | 0.081 | 1.69 |
| budget | 8 | 0.216 | 4.52 |
| repeat budget | 0 | 0.000 | 0.00 |
| contractor list | 1 | 0.027 | 0.56 |
| rule 1 A | 4 | 0.108 | 2.26 |
| rule 1 B | 4 | 0.108 | 2.26 |

## Overall, k = 100

### Main (best ranked candidate)

| method | found / 37 | recall | lift over random |
|---|---|---|---|
| random reference (10,000 shuffles) | mean 5.12 (95% range 1 to 9) | 0.138 | 1.00 |
| random (seed 0) | 5 | 0.135 | 0.98 |
| budget | 13 | 0.351 | 2.54 |
| repeat budget | 1 | 0.027 | 0.20 |
| contractor list | 5 | 0.135 | 0.98 |
| rule 1 A | 6 | 0.162 | 1.17 |
| rule 1 B | 8 | 0.216 | 1.56 |

### Strict (worst ranked candidate)

| method | found / 37 | recall | lift over random |
|---|---|---|---|
| random reference (10,000 shuffles) | mean 3.57 (95% range 1 to 7) | 0.097 | 1.00 |
| random (seed 0) | 3 | 0.081 | 0.84 |
| budget | 13 | 0.351 | 3.64 |
| repeat budget | 1 | 0.027 | 0.28 |
| contractor list | 4 | 0.108 | 1.12 |
| rule 1 A | 6 | 0.162 | 1.68 |
| rule 1 B | 7 | 0.189 | 1.96 |

## Tie-break sensitivity (main rule)

Ties are broken by a seeded shuffle (seed 0 in the tables above). This table reruns the tied methods with 1,000 different tie-break seeds.

| method | k | seed-0 found | mean found over 1000 tie-break seeds | 2.5th percentile | 97.5th percentile | distinct scores |
|---|---|---|---|---|---|---|
| rule 1 A | 50 | 5 | 4.21 | 3 | 5 | 4 |
| rule 1 A | 100 | 6 | 7.23 | 5 | 10 | 4 |
| rule 1 B | 50 | 7 | 5.02 | 3 | 7 | 5 |
| rule 1 B | 100 | 8 | 8.21 | 7 | 11 | 5 |
| repeat budget | 50 | 0 | 0.47 | 0 | 1 | 23 |
| repeat budget | 100 | 1 | 0.93 | 0 | 1 | 23 |
| repeat budget (exact) | 50 | 2 | 2.04 | 1 | 4 | 3 |
| repeat budget (exact) | 100 | 3 | 4.64 | 2 | 8 | 3 |
| contractor list | 50 | 4 | 2.94 | 1 | 5 | 26 |
| contractor list | 100 | 5 | 4.61 | 3 | 5 | 26 |

## By contractor family, k = 50 (main rule)

| family | groups | random (seed 0) | budget | repeat budget | contractor list | rule 1 A | rule 1 B |
|---|---|---|---|---|---|---|---|
| Contractor A | 16 | 1/16 (0.00 to 0.30) | 4/16 (0.07 to 0.52) | 0/16 (0.00 to 0.21) | 0/16 (0.00 to 0.21) | 0/16 (0.00 to 0.21) | 2/16 (0.02 to 0.38) |
| Contractor B | 8 | 2/8 (0.03 to 0.65) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) |
| Contractor C | 5 | 0/5 (0.00 to 0.52) | 4/5 (0.28 to 0.99) | 0/5 (0.00 to 0.52) | 4/5 (0.28 to 0.99) | 5/5 (0.48 to 1.00) | 5/5 (0.48 to 1.00) |
| Contractor D | 2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| Contractor E | 2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| Contractor F | 2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| Contractor G | 1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| Contractor H | 1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |

## By contractor family, k = 100 (main rule)

| family | groups | random (seed 0) | budget | repeat budget | contractor list | rule 1 A | rule 1 B |
|---|---|---|---|---|---|---|---|
| Contractor A | 16 | 1/16 (0.00 to 0.30) | 5/16 (0.11 to 0.59) | 1/16 (0.00 to 0.30) | 0/16 (0.00 to 0.21) | 0/16 (0.00 to 0.21) | 2/16 (0.02 to 0.38) |
| Contractor B | 8 | 2/8 (0.03 to 0.65) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) | 0/8 (0.00 to 0.37) |
| Contractor C | 5 | 1/5 (0.01 to 0.72) | 4/5 (0.28 to 0.99) | 0/5 (0.00 to 0.52) | 5/5 (0.48 to 1.00) | 5/5 (0.48 to 1.00) | 5/5 (0.48 to 1.00) |
| Contractor D | 2 | 0/2 | 0/2 | 0/2 | 0/2 | 1/2 | 1/2 |
| Contractor E | 2 | 1/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| Contractor F | 2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| Contractor G | 1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| Contractor H | 1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 |

## Sensitivity: the 7 ambiguous groups removed

### k = 50, main rule, 30 groups

| method | found / 30 | recall | lift over random |
|---|---|---|---|
| random reference (10,000 shuffles) | mean 1.73 (95% range 0 to 4) | 0.058 | 1.00 |
| random (seed 0) | 3 | 0.100 | 1.73 |
| budget | 6 | 0.200 | 3.47 |
| repeat budget | 0 | 0.000 | 0.00 |
| contractor list | 1 | 0.033 | 0.58 |
| rule 1 A | 2 | 0.067 | 1.16 |
| rule 1 B | 3 | 0.100 | 1.73 |

### k = 100, main rule, 30 groups

| method | found / 30 | recall | lift over random |
|---|---|---|---|
| random reference (10,000 shuffles) | mean 3.47 (95% range 1 to 7) | 0.116 | 1.00 |
| random (seed 0) | 3 | 0.100 | 0.86 |
| budget | 10 | 0.333 | 2.88 |
| repeat budget | 1 | 0.033 | 0.29 |
| contractor list | 2 | 0.067 | 0.58 |
| rule 1 A | 3 | 0.100 | 0.86 |
| rule 1 B | 4 | 0.133 | 1.15 |
