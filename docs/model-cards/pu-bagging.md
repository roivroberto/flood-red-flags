# Model card: PU bagging over logistic regression

## What it is

A model that ranks the 860 Bulacan 1st DEO flood control projects by a score built from award-time fields. Settings: 50 bags, each with all labeled rows and a random 30% of unlabeled rows as negatives. Settings were fixed in code before any score was seen.

## Intended use

Studying whether award-time fields agree with the projects COA named. A high rank is a reason to look, not a finding. Do not use it to accuse a contractor or an official.

## Inputs

Eleven fields known at award. They are budget, budget relative to the year, infra year, start month and start date missing. Also used are contractor share of the pool and contractor missing. The last four are counts of earlier projects with the same exact budget, rounded budget, start date or coordinates. Status, progress and completion date are excluded because COA findings cite them.

## Training data

Positives are the candidate contracts of the label groups in the training folds. Every other pool project is unlabeled and trained as a negative, as it would be in real use. Folds are contractor families, and a model never trains on the family it ranks.

## Evaluation

Recall at k = 50 under the family split, tie-aware: 0.095, against 0.190 for budget sort and 0.070 for a random order. The primary endpoint is in `results/stage2.md`. The data could detect a gap of about 8 groups of 42.

## Limits

- Positive-unlabeled bagging assumes labeled projects are a random sample of positives. They are not, so this variant lowers variance and does not correct for how projects were named.
- The base learner was picked by the k = 50 point estimate, so this card is exploratory.
- It does not beat sorting by contract size.
- Forty-two groups, most from three families, is too few to fit a rich model.
- Labels record who was named, not who is guilty.
- It was fit on one office. Results say nothing about other offices.
