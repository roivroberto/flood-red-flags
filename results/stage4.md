# Stage 4: network features (exploratory)

Flags are candidates for review, not findings. Graph built from all 248,220 DPWH projects. Each project's features use only projects that started before its start month. Contractor-family split only, because these features can memorize contractor identity under other splits.

| method | k=43 | k=50 | k=100 | average precision | difference from budget sort at k=50 | one-sided p |
|---|---|---|---|---|---|---|
| random | 0.061 | 0.071 | 0.136 | 0.024 | -0.120 |  |
| budget sort | 0.190 | 0.190 | 0.333 | 0.046 | +0.000 |  |
| rule 1 (award fields) | 0.107 | 0.118 | 0.227 | 0.046 | -0.072 | 0.898 |
| office dependence on contractor | 0.095 | 0.119 | 0.119 | 0.033 | -0.071 | 0.969 |
| contractor concentration across offices | 0.000 | 0.000 | 0.095 | 0.023 | -0.190 | 1.000 |
| contractor k-core | 0.000 | 0.000 | 0.147 | 0.028 | -0.190 | 1.000 |
| logistic + network | 0.024 | 0.024 | 0.119 | 0.025 | -0.167 | 0.998 |
| boosted trees + network | 0.000 | 0.000 | 0.048 | 0.024 | -0.190 | 1.000 |
| logistic | 0.095 | 0.119 | 0.333 | 0.043 | -0.071 | 0.887 |
| boosted trees | 0.095 | 0.095 | 0.095 | 0.030 | -0.095 | 0.945 |

p-values are not adjusted for the number of rows. Treat them as descriptive.

## Bootstrap, models with network inputs (200 draws, models refit)

| model | 95% interval for difference from budget sort |
|---|---|
| logistic + network | -0.263 to -0.024 |
| boosted trees + network | -0.286 to -0.071 |

## Matched controls (50 sets, budget within 3%)

| feature | mean labeled minus controls | one-sided p |
|---|---|---|
| net_c_projects | -15.33 | 0.687 |
| net_c_offices | +0.9687 | 0.329 |
| net_c_concentration | +0.0213 | 0.301 |
| net_office_dependence | +0.005284 | 0.008 |
| net_c_kcore | +0.8437 | 0.100 |
| net_jv_partners | +0.3802 | 0.375 |
