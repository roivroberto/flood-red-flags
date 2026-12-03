# The answer key at scale

## What this part does

It turns news and audit articles into a list of flagged projects with a program, not by hand. A model reads each article and returns rows. Each row has a project title, a place, an amount, and a quote. A rule-based matcher then links each row to DPWH contract IDs.

## Why

The original answer key was built by hand from 37 groups. A pipeline can be checked, repeated and extended. It also shows how the key was made, which a reader can judge.

## How it works

1. `data/label_sources.csv` lists 14 articles with URL, date, outlet and a content hash. The raw text stays out of git.
2. The extraction prompt is `flood/extract/prompt_v1.md`. Its hash is `b602a68b7162`. It was committed before any extraction ran.
3. A row is dropped if its quote is not in the source text. No rows were dropped in this run.
4. The matcher keeps flood control contracts. It scores place words, then checks that the amount is within 5%. A group keeps at most three candidates.
5. Each group gets a tier. Tier 1 means people inspected the site and found it missing or wrong. Tier 2 means a COA finding names it.
6. `flood/extract/finalize.py` splits the groups into confirmed labels and a review list.

## What it found

- 54 rows kept from 14 articles, merged into 42 groups.
- 39 groups overlap a hand-labeled group. These are in `data/extracted_labels.csv`.
- 3 groups are left for a person to check, in `data/extracted_review.csv`. They are not labels yet. One has no candidate contract.
- The pipeline recovered 35 of 37 original hand groups and 5 of 5 holdout groups, so 40 of 42 hand groups. The count of 39 pipeline groups is lower because nine pipeline groups each overlap two hand groups. Three pipeline groups match no hand group.
- The top ranked candidate was the hand-chosen contract for 26 of the 35 recovered original groups. The correct contract sat in the top three for all 35.

## How to defend it

The extractor was written after the hand labels, and the sources are the same articles. So the recovery numbers show consistency, not accuracy. The check counts only that known rows reappear.

## How it could be wrong

- All sources are Bulacan 1st DEO. The pipeline adds no group outside that office, so leave-one-office-out is infeasible. The plan set the gate at 15 groups elsewhere. The count is zero.
- Amounts and place words can match several contracts. Top-1 accuracy is about 74%, which is why a group keeps three candidates and the strict metric is always reported.
- Being named in a news story depends on what COA reached first and what the press covered. The matched controls test that.
- Searches for other offices found single named projects (Naujan, Culaman, La Union) and totals. None gave a project list with contract IDs.
