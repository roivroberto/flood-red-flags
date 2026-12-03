# Within-band test

- Scoring pool: 860 projects; labeled projects (all candidate contracts of label groups) in the pool: 45
- Bands: budget quartiles of the pool; second stratum Contractor A family only. Fixed in advance, as the analysis plan (docs/analysis-plan.md) records, before this run.
- Statistic: mean rank percentile of labeled projects within the stratum (1 = ranked first, about 0.5 at random), one-sided permutation p over 10,000 permutations of which projects are labeled.
- Cells with fewer than 5 labeled projects are small; read them as descriptive only.

Flags are candidates for review. COA findings are audit allegations, not court rulings. Unlabeled does not mean clean.

| stratum | rule | pool projects | labeled projects | mean percentile of labeled | mean under permutation | one-sided p |
|---|---|---|---|---|---|---|
| Q1 (budget <= 48,998,271) | rule 1 A | 215 | 4 (small) | 0.363 | 0.503 | 0.8250 |
| Q1 (budget <= 48,998,271) | rule 1 B | 215 | 4 (small) | 0.357 | 0.500 | 0.8382 |
| Q2 (48,998,271 < budget <= 72,374,582) | rule 1 A | 215 | 5 | 0.712 | 0.505 | 0.0517 |
| Q2 (48,998,271 < budget <= 72,374,582) | rule 1 B | 215 | 5 | 0.697 | 0.501 | 0.0680 |
| Q3 (72,374,582 < budget <= 82,024,437) | rule 1 A | 215 | 14 | 0.645 | 0.502 | 0.0278 |
| Q3 (72,374,582 < budget <= 82,024,437) | rule 1 B | 215 | 14 | 0.648 | 0.502 | 0.0287 |
| Q4 (budget > 82,024,437) | rule 1 A | 215 | 22 | 0.630 | 0.502 | 0.0157 |
| Q4 (budget > 82,024,437) | rule 1 B | 215 | 22 | 0.608 | 0.502 | 0.0338 |
| Contractor A family only | rule 1 A | 72 | 17 | 0.517 | 0.507 | 0.4369 |
| Contractor A family only | rule 1 B | 72 | 17 | 0.563 | 0.507 | 0.1927 |
