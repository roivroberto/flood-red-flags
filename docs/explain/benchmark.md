# The benchmark

## What this part does

It asks whether a fitted model finds the COA-named projects better than simply sorting the 860 projects by contract size. It also asks whether named projects differ from look-alikes.

## The setup

- **Pool.** The 860 Bulacan 1st DEO flood control projects in the COA audit window. Labels exist only here.
- **Labels.** The 42 hand-built groups. A group counts as found if its best ranked candidate contract is in the top k.
- **Features.** Only fields known at award. These are budget, budget relative to the year, year, start month and contractor share. Counts of earlier projects with the same budget, start date or coordinates are also used. Status and progress are excluded because COA findings cite them.
- **Models.** Logistic regression with an L2 penalty, small boosted trees, and a bagged positive-unlabeled version. Settings were fixed in code before the full run, after a three-method smoke run with the same settings.
- **Split.** Contractor family. Folds are family A, B, C and one fold of all other families. A model never trains on the family it is ranking.

## Why that split

Most labels belong to a few contractors. A random split would let a model learn contractor identity and look good. The family split asks whether flags carry over to a contractor the model has not seen.

## The result

- Primary endpoint: the better fitted model (logistic) found 3 groups fewer than budget sort at k=50. The one-sided p-value is 0.93. There is no evidence that a fitted model beats budget sort.
- The data could only detect a gap of about 8 groups of 42. A smaller real gain would be invisible.
- A setup check passes: a logistic fit on log budget alone reproduces budget sort exactly, so the split and tie handling work.
- The negative control agrees: with placebo labels matched on year and budget, the same models scored about as well as on the real labels.
- Adding status and progress did not help, so the leakage check found nothing to remove.
- Matched controls give a different view. Named projects have more same-day starts and a larger contractor share than look-alikes of similar budget. The one-sided p is 0.002 or less with budgets matched within 3%. A first run at 10% showed a small budget imbalance, so I tightened to 3% after seeing results. Both runs are reported. Simple flags do separate named projects from look-alikes. They still do not rank them near the top of 860.

## How to defend it

The endpoint, the split and the test were fixed in git before any model ran. The test flips the sign of each group's paired difference. It already accounts for choosing the better of two models.

## How it could be wrong

- Forty-two groups is few, and groups in one family are not independent. The power note says so.
- Labels record who got named, not who is guilty. The matched controls ask how much that matters.
- Unlabeled projects may hold unreported problems. That pushes every comparison toward no difference.
- The matched-control scores were chosen after the rule test, so those tests are exploratory.
- Planned duration could not be used because the file records only the completion date.
