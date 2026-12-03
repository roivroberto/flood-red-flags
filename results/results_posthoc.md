# Post-hoc reporting fixes (not fixed in advance)

Added after a reviewer pass over results.md. Rule 1, k, labels, the family merges and the pool rule are unchanged; every method gets the same treatment. results.md (seed-0 tie-break) is kept as the table fixed in advance. Flags are candidates for review. COA findings are audit allegations, not court rulings. Unlabeled does not mean clean.

Caveats the reviewer raised:
- Rule 1 scores are integers, so large groups of projects tie. The seed-0 numbers in results.md depend on that one shuffle; the expected-found numbers here average over tie-breaks.
- The pool rule was changed (kept unstarted projects, 792 to 860) after seeing that label row 7 fell outside it, so that change was label-informed. Results on the original 792-project pool are below.
- The family merges (joint ventures) and the rule 1 indicator ideas were written after the label file existed. Rule 1 was committed before it was scored, but it was not written fully blind.
- Contractor C hits come from contractor identity (it is the only family above 10% of the pool, and many of its projects share a start date), not from missing start dates. Its 5 groups are effectively one observation.
- Budget sort is likely a selection effect: COA audits and coverage favor large contracts. It is not a fraud signal.
- Variant B uses status and progress from a 2026 snapshot that may have been updated after the audit news. Variant A is primary, B secondary.
- 37 groups, mostly from three families. Pooled numbers have wide random ranges.

## Current pool (860)

Pool 860 projects, 37 label groups, expected found averaged over 1000 tie-break seeds.

### Overall, k = 50, main

| method | expected found / 37 | lift | P(random >= found) | precision lower bound (labeled contracts in top 50 / 50) |
|---|---|---|---|---|
| random reference | 2.60 (95% range 0 to 6) | 1.00 | | |
| budget | 8.00 | 3.08 | 0.003 | 0.220 |
| repeat budget (rounded 100k) | 0.47 | 0.18 | 1.000 | 0.009 |
| repeat budget (exact) | 2.04 | 0.78 | 0.758 | 0.041 |
| contractor list | 2.94 | 1.13 | 0.486 | 0.074 |
| rule 1 A | 4.21 | 1.62 | 0.257 | 0.126 |
| rule 1 B | 5.02 | 1.93 | 0.105 | 0.131 |

### Overall, k = 50, strict

| method | expected found / 37 | lift | P(random >= found) | precision lower bound (labeled contracts in top 50 / 50) |
|---|---|---|---|---|
| random reference | 1.75 (95% range 0 to 5) | 1.00 | | |
| budget | 8.00 | 4.56 | 0.000 | 0.220 |
| repeat budget (rounded 100k) | 0.47 | 0.27 | 1.000 | 0.009 |
| repeat budget (exact) | 0.78 | 0.44 | 0.839 | 0.041 |
| contractor list | 1.25 | 0.71 | 0.839 | 0.074 |
| rule 1 A | 2.71 | 1.55 | 0.254 | 0.126 |
| rule 1 B | 2.69 | 1.53 | 0.254 | 0.131 |

### Overall, k = 100, main

| method | expected found / 37 | lift | P(random >= found) | precision lower bound (labeled contracts in top 100 / 100) |
|---|---|---|---|---|
| random reference | 5.13 (95% range 2 to 9) | 1.00 | | |
| budget | 13.00 | 2.53 | 0.001 | 0.170 |
| repeat budget (rounded 100k) | 0.93 | 0.18 | 0.996 | 0.009 |
| repeat budget (exact) | 4.64 | 0.90 | 0.599 | 0.048 |
| contractor list | 4.61 | 0.90 | 0.599 | 0.074 |
| rule 1 A | 7.23 | 1.41 | 0.243 | 0.113 |
| rule 1 B | 8.21 | 1.60 | 0.126 | 0.123 |

### Overall, k = 100, strict

| method | expected found / 37 | lift | P(random >= found) | precision lower bound (labeled contracts in top 100 / 100) |
|---|---|---|---|---|
| random reference | 3.57 (95% range 1 to 7) | 1.00 | | |
| budget | 13.00 | 3.64 | 0.000 | 0.170 |
| repeat budget (rounded 100k) | 0.93 | 0.26 | 0.978 | 0.009 |
| repeat budget (exact) | 2.73 | 0.76 | 0.709 | 0.048 |
| contractor list | 3.56 | 1.00 | 0.485 | 0.074 |
| rule 1 A | 6.60 | 1.85 | 0.059 | 0.113 |
| rule 1 B | 7.01 | 1.96 | 0.059 | 0.123 |

### By family, k = 50, main rule (expected found / groups, lift over the family's random mean; interval is Clopper-Pearson on the rounded count, families with 3+ groups)

| family | groups | random mean | budget | repeat budget (rounded 100k) | repeat budget (exact) | contractor list | rule 1 A | rule 1 B |
|---|---|---|---|---|---|---|---|---|
| Contractor A | 16 | 0.97 | 4.0/16 (lift 4.12; 0.07 to 0.52) | 0.5/16 (lift 0.49; 0.00 to 0.21) | 0.4/16 (lift 0.46; 0.00 to 0.21) | 0.0/16 (lift 0.00; 0.00 to 0.21) | 0.0/16 (lift 0.00; 0.00 to 0.21) | 1.2/16 (lift 1.21; 0.00 to 0.30) |
| Contractor B | 8 | 0.58 | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.2/8 (lift 0.36; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) |
| Contractor C | 5 | 0.52 | 4.0/5 (lift 7.72; 0.28 to 0.99) | 0.0/5 (lift 0.00; 0.00 to 0.52) | 0.2/5 (lift 0.41; 0.00 to 0.52) | 2.9/5 (lift 5.68; 0.15 to 0.95) | 4.2/5 (lift 8.13; 0.28 to 0.99) | 3.8/5 (lift 7.42; 0.28 to 0.99) |
| Contractor D | 2 | 0.12 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.1/2 (lift 0.49) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor E | 2 | 0.17 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 1.0/2 (lift 5.89) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor F | 2 | 0.11 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.35) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor G | 1 | 0.06 | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.60) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |
| Contractor H | 1 | 0.06 | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.31) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |

### By family, k = 100, main rule (expected found / groups, lift over the family's random mean; interval is Clopper-Pearson on the rounded count, families with 3+ groups)

| family | groups | random mean | budget | repeat budget (rounded 100k) | repeat budget (exact) | contractor list | rule 1 A | rule 1 B |
|---|---|---|---|---|---|---|---|---|
| Contractor A | 16 | 1.96 | 5.0/16 (lift 2.55; 0.11 to 0.59) | 0.9/16 (lift 0.48; 0.00 to 0.30) | 1.5/16 (lift 0.77; 0.02 to 0.38) | 0.0/16 (lift 0.00; 0.00 to 0.21) | 1.3/16 (lift 0.65; 0.00 to 0.30) | 2.6/16 (lift 1.34; 0.04 to 0.46) |
| Contractor B | 8 | 1.14 | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.8/8 (lift 0.70; 0.00 to 0.53) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.5/8 (lift 0.41; 0.00 to 0.37) | 0.3/8 (lift 0.24; 0.00 to 0.37) |
| Contractor C | 5 | 0.99 | 4.0/5 (lift 4.03; 0.28 to 0.99) | 0.0/5 (lift 0.00; 0.00 to 0.52) | 0.7/5 (lift 0.74; 0.01 to 0.72) | 4.6/5 (lift 4.65; 0.48 to 1.00) | 5.0/5 (lift 5.04; 0.48 to 1.00) | 5.0/5 (lift 5.04; 0.48 to 1.00) |
| Contractor D | 2 | 0.24 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.2/2 (lift 0.76) | 0.0/2 (lift 0.00) | 0.2/2 (lift 0.92) | 0.1/2 (lift 0.55) |
| Contractor E | 2 | 0.35 | 2.0/2 (lift 5.79) | 0.0/2 (lift 0.00) | 1.1/2 (lift 3.13) | 0.0/2 (lift 0.00) | 0.3/2 (lift 0.83) | 0.2/2 (lift 0.51) |
| Contractor F | 2 | 0.23 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.2/2 (lift 0.69) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor G | 1 | 0.11 | 1.0/1 (lift 8.83) | 0.0/1 (lift 0.00) | 0.1/1 (lift 0.90) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |
| Contractor H | 1 | 0.12 | 1.0/1 (lift 8.27) | 0.0/1 (lift 0.00) | 0.1/1 (lift 0.64) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |

## Original pool before the unstarted change (792)

Pool 792 projects, 36 label groups, expected found averaged over 1000 tie-break seeds.

### Overall, k = 50, main

| method | expected found / 36 | lift | P(random >= found) | precision lower bound (labeled contracts in top 50 / 50) |
|---|---|---|---|---|
| random reference | 2.67 (95% range 0 to 6) | 1.00 | | |
| budget | 8.00 | 3.00 | 0.003 | 0.220 |
| repeat budget (rounded 100k) | 0.47 | 0.18 | 1.000 | 0.009 |
| repeat budget (exact) | 3.35 | 1.25 | 0.508 | 0.069 |
| contractor list | 2.53 | 0.95 | 0.508 | 0.065 |
| rule 1 A | 3.60 | 1.35 | 0.277 | 0.115 |
| rule 1 B | 4.66 | 1.74 | 0.123 | 0.124 |

### Overall, k = 50, strict

| method | expected found / 36 | lift | P(random >= found) | precision lower bound (labeled contracts in top 50 / 50) |
|---|---|---|---|---|
| random reference | 1.89 (95% range 0 to 5) | 1.00 | | |
| budget | 8.00 | 4.22 | 0.000 | 0.220 |
| repeat budget (rounded 100k) | 0.47 | 0.25 | 1.000 | 0.009 |
| repeat budget (exact) | 1.82 | 0.96 | 0.571 | 0.069 |
| contractor list | 1.28 | 0.68 | 0.860 | 0.065 |
| rule 1 A | 2.85 | 1.51 | 0.298 | 0.115 |
| rule 1 B | 2.86 | 1.51 | 0.298 | 0.124 |

### Overall, k = 100, main

| method | expected found / 36 | lift | P(random >= found) | precision lower bound (labeled contracts in top 100 / 100) |
|---|---|---|---|---|
| random reference | 5.30 (95% range 2 to 10) | 1.00 | | |
| budget | 13.00 | 2.45 | 0.001 | 0.170 |
| repeat budget (rounded 100k) | 0.93 | 0.18 | 0.998 | 0.009 |
| repeat budget (exact) | 5.95 | 1.12 | 0.444 | 0.062 |
| contractor list | 3.86 | 0.73 | 0.802 | 0.065 |
| rule 1 A | 7.78 | 1.47 | 0.146 | 0.109 |
| rule 1 B | 8.26 | 1.56 | 0.146 | 0.114 |

### Overall, k = 100, strict

| method | expected found / 36 | lift | P(random >= found) | precision lower bound (labeled contracts in top 100 / 100) |
|---|---|---|---|---|
| random reference | 3.86 (95% range 1 to 8) | 1.00 | | |
| budget | 13.00 | 3.37 | 0.000 | 0.170 |
| repeat budget (rounded 100k) | 0.93 | 0.24 | 0.985 | 0.009 |
| repeat budget (exact) | 3.88 | 1.01 | 0.549 | 0.062 |
| contractor list | 3.53 | 0.91 | 0.549 | 0.065 |
| rule 1 A | 6.76 | 1.75 | 0.081 | 0.109 |
| rule 1 B | 6.83 | 1.77 | 0.081 | 0.114 |

### By family, k = 50, main rule (expected found / groups, lift over the family's random mean; interval is Clopper-Pearson on the rounded count, families with 3+ groups)

| family | groups | random mean | budget | repeat budget (rounded 100k) | repeat budget (exact) | contractor list | rule 1 A | rule 1 B |
|---|---|---|---|---|---|---|---|---|
| Contractor A | 16 | 1.04 | 4.0/16 (lift 3.83; 0.07 to 0.52) | 0.5/16 (lift 0.45; 0.00 to 0.21) | 1.0/16 (lift 0.95; 0.00 to 0.30) | 0.0/16 (lift 0.00; 0.00 to 0.21) | 0.0/16 (lift 0.00; 0.00 to 0.21) | 1.4/16 (lift 1.36; 0.00 to 0.30) |
| Contractor B | 8 | 0.63 | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.6/8 (lift 0.89; 0.00 to 0.53) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) |
| Contractor C | 4 | 0.43 | 4.0/4 (lift 9.25; 0.40 to 1.00) | 0.0/4 (lift 0.00; 0.00 to 0.60) | 0.4/4 (lift 0.88; 0.00 to 0.60) | 2.5/4 (lift 5.84; 0.19 to 0.99) | 3.6/4 (lift 8.34; 0.40 to 1.00) | 3.2/4 (lift 7.49; 0.19 to 0.99) |
| Contractor D | 2 | 0.13 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.1/2 (lift 0.89) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor E | 2 | 0.18 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 1.1/2 (lift 5.96) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor F | 2 | 0.13 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.1/2 (lift 1.09) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor G | 1 | 0.06 | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.1/1 (lift 0.85) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |
| Contractor H | 1 | 0.07 | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.1/1 (lift 0.78) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |

### By family, k = 100, main rule (expected found / groups, lift over the family's random mean; interval is Clopper-Pearson on the rounded count, families with 3+ groups)

| family | groups | random mean | budget | repeat budget (rounded 100k) | repeat budget (exact) | contractor list | rule 1 A | rule 1 B |
|---|---|---|---|---|---|---|---|---|
| Contractor A | 16 | 2.11 | 5.0/16 (lift 2.37; 0.11 to 0.59) | 0.9/16 (lift 0.44; 0.00 to 0.30) | 2.1/16 (lift 0.99; 0.02 to 0.38) | 0.0/16 (lift 0.00; 0.00 to 0.21) | 2.1/16 (lift 0.99; 0.02 to 0.38) | 3.1/16 (lift 1.46; 0.04 to 0.46) |
| Contractor B | 8 | 1.25 | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 1.2/8 (lift 0.95; 0.00 to 0.53) | 0.0/8 (lift 0.00; 0.00 to 0.37) | 0.8/8 (lift 0.68; 0.00 to 0.53) | 0.6/8 (lift 0.48; 0.00 to 0.53) |
| Contractor C | 4 | 0.82 | 4.0/4 (lift 4.87; 0.40 to 1.00) | 0.0/4 (lift 0.00; 0.00 to 0.60) | 0.8/4 (lift 0.96; 0.01 to 0.81) | 3.9/4 (lift 4.71; 0.40 to 1.00) | 4.0/4 (lift 4.87; 0.40 to 1.00) | 4.0/4 (lift 4.87; 0.40 to 1.00) |
| Contractor D | 2 | 0.25 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.3/2 (lift 1.03) | 0.0/2 (lift 0.00) | 0.4/2 (lift 1.44) | 0.3/2 (lift 1.00) |
| Contractor E | 2 | 0.36 | 2.0/2 (lift 5.49) | 0.0/2 (lift 0.00) | 1.1/2 (lift 3.13) | 0.0/2 (lift 0.00) | 0.5/2 (lift 1.32) | 0.3/2 (lift 0.96) |
| Contractor F | 2 | 0.26 | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.3/2 (lift 1.07) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) | 0.0/2 (lift 0.00) |
| Contractor G | 1 | 0.12 | 1.0/1 (lift 8.07) | 0.0/1 (lift 0.00) | 0.1/1 (lift 0.96) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |
| Contractor H | 1 | 0.14 | 1.0/1 (lift 7.30) | 0.0/1 (lift 0.00) | 0.1/1 (lift 0.79) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) | 0.0/1 (lift 0.00) |

## Drop-one-indicator ablation (exploratory, descriptive only, current pool, main rule, expected found over tie-breaks)

| score | k=50 | k=100 |
|---|---|---|
| A (a-d) full | 4.19 | 7.34 |
| A (a-d) without (a) | 4.06 | 6.97 |
| A (a-d) without (b) | 5.11 | 9.35 |
| A (a-d) without (c) | 2.61 | 4.09 |
| A (a-d) without (d) | 3.64 | 7.97 |
| B (a-g) full | 4.95 | 8.29 |
| B (a-g) without (a) | 4.68 | 7.86 |
| B (a-g) without (b) | 5.28 | 9.14 |
| B (a-g) without (c) | 2.67 | 4.61 |
| B (a-g) without (d) | 4.60 | 8.49 |
| B (a-g) without (e) | 4.19 | 7.28 |
| B (a-g) without (f) | 4.95 | 8.29 |
| B (a-g) without (g) | 4.95 | 8.32 |

