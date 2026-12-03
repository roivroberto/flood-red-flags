# Stage 5, analysis 2: Rosenbaum bounds (exploratory)

Flags are candidates for review, not findings. Unlabeled does not mean clean.

Gamma is the odds by which a hidden factor could make one project in a matched set more likely to be the labeled one than another. The table gives the p-value if matching is perfect (Gamma = 1) and the smallest Gamma where the result stops being significant at 5%, one-sided. 'never' means it stays significant up to Gamma = 10. A Gamma near 1 means a small hidden bias would erase the result. This bounds selection on unobserved factors. It cannot separate being named from being fraudulent.

## unambiguous groups, budget within 3% (35 matched sets)

| score | p at Gamma = 1 | Gamma where p passes 0.05 |
|---|---|---|
| contractor share of the pool | 0.294 | 1.0 |
| same start date count | 0.011 | 1.4 |
| rule 1 (award fields) | 0.253 | 1.0 |
| rule 2 (within budget band) | 0.163 | 1.0 |
| dominant winner flag | 0.000 | 2.9 |
| bid-stage index | 0.026 | 1.2 |
| office dependence on contractor | 0.385 | 1.0 |
| budget (check) | 0.970 | 1.0 |

## all candidates, budget within 3% (50 matched sets)

| score | p at Gamma = 1 | Gamma where p passes 0.05 |
|---|---|---|
| contractor share of the pool | 0.341 | 1.0 |
| same start date count | 0.001 | 1.7 |
| rule 1 (award fields) | 0.002 | 1.6 |
| rule 2 (within budget band) | 0.002 | 1.6 |
| dominant winner flag | 0.000 | 4.0 |
| bid-stage index | 0.057 | 1.0 |
| office dependence on contractor | 0.409 | 1.0 |
| budget (check) | 0.275 | 1.0 |

The 'budget (check)' row should show no effect, because matching holds budget nearly fixed.
