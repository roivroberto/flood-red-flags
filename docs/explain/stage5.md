# Stage 5: audit selection and Rosenbaum bounds

## The worry

The labels are not a random sample of bad projects. COA's fraud audit reached every Bulacan 1st DEO flood control project in its window, but only some were reported. Being named depends on what auditors reached first and what the press picked up. A flag could separate named projects from others because of that selection, not because of fraud.

## What this stage does

1. **Matched controls** (stage 2 results). Each named project is paired with unnamed projects of the same year and nearly the same budget. A permutation test asks whether a flag separates the named one from its pairs.
2. **Rosenbaum bounds** (this stage). Suppose a hidden factor made one project in a pair more likely to be the named one. Gamma is the odds ratio of that factor. The bound gives the Gamma where the result stops being significant.

## How the bound is computed

- In each matched set, the named project scores a point if it has the top score. Tied top scores share the point.
- If matching is perfect, each project in a set of size n is named with chance 1/n.
- At Gamma, the chance for a project in the top block is raised as far as Gamma allows. A simulation of independent sets gives the worst-case p-value.

## What it shows

- Dominant winner flag: significant up to Gamma of about 3 to 4. A hidden factor would need to raise the odds of being named three to four times to explain it away.
- Same start date count: significant only up to Gamma of 1.4 to 1.7. A modest hidden bias would erase it.
- Rule 1 and rule 2 are significant only in the all-candidates variant, up to Gamma of 1.6. Contractor share is not significant at all under this top-of-set statistic, though it was in the mean-difference test.
- The budget check row shows no effect, as it should.

## How to defend it

The bound answers one narrow question: how much hidden selection the matched result can absorb. It says nothing about fraud. A large Gamma means selection by unseen factors is an unlikely explanation. It does not mean the flag finds fraud.

## How it could be wrong

- Matching uses only year and budget. The pool is one office, so office is held fixed.
- Unnamed projects may include real problems nobody reported. That weakens every result.
- The all-candidates variant counts each candidate contract, so groups with several candidates weigh more. The unambiguous variant is the cleaner one.
- Forty or so sets give wide uncertainty.
