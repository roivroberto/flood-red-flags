# Holdout check

Descriptive check on 5 groups found after the rules were frozen. Too few to confirm anything. Flags are candidates for review. COA findings are allegations, not court rulings.

- Git commit of flood/rules.py: 8ea6602; flood/rule2.py: 52b6005
- Scoring pool: 860 projects (same pool as the main evaluation). The 45 original label contracts were not removed from the pool; they are ordinary pool projects here.
- Holdout groups scored: 5 (source rows H1, H2, H3, H4, H5). Excluded as duplicate_of_existing: H6, H7. Outside the pool: none.
- A group is found at k if its best ranked candidate is in the top k. Counts only; no p-values and no per-family breakdown.
- Scored once. Ties broken by a seeded shuffle; the tie-break column averages 1000 tie-break seeds. Random reference: mean over 10,000 shuffles of the pool.

## k = 50 (5 groups)

| method | found of 5 (seed-0 tie-break) | mean found over 1000 tie-break seeds | distinct scores |
|---|---|---|---|
| random reference | n/a | 0.30 (2.5th to 97.5th percentile 0 to 2) | n/a |
| rule 2 | 1 | 0.50 | 13 |
| rule 1 A | 1 | 0.69 | 4 |
| rule 1 B | 1 | 0.58 | 5 |
| budget | 0 | 0.00 | 833 |
| contractor list | 1 | 0.42 | 26 |

## k = 100 (5 groups)

| method | found of 5 (seed-0 tie-break) | mean found over 1000 tie-break seeds | distinct scores |
|---|---|---|---|
| random reference | n/a | 0.59 (2.5th to 97.5th percentile 0 to 2) | n/a |
| rule 2 | 1 | 1.00 | 13 |
| rule 1 A | 1 | 1.31 | 4 |
| rule 1 B | 1 | 1.20 | 5 |
| budget | 1 | 1.00 | 833 |
| contractor list | 1 | 0.81 | 26 |

