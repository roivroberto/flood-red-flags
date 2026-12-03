# Datasheet: the audit answer key

## Motivation

The key tests whether red flags land on flood control projects that auditors named. It was built for this repo only. It is not a list of guilty parties.

## Composition

- 42 groups of candidate contracts, each with one to three DPWH contract IDs. 50 candidate contracts sit inside the 860-project scoring pool.
- All groups belong to the Bulacan 1st District Engineering Office. Three contractor families hold most of them (16, 11 and 6 groups). Six smaller families hold the other 9.
- Each group has a source row, a contractor code and a COA amount. Real contractor names are not in the repo.
- A pipeline run over 14 registered articles (`data/label_sources.csv`) reproduced 39 of the 42 groups and left 3 new groups for human review (`data/labels_v2_review.csv`). Those 3 are not labels.
- Of the 39 confirmed groups, 33 are tier 1 and 6 are tier 2. Tier 1 means people inspected the site and found it missing or wrong. Tier 2 means a COA finding names it. Tiers are in `data/labels_v2.csv`.

## Collection

Hand labeling from news coverage of COA fraud audit reports, September 2025 to February 2026. A project name can match several contracts, so ambiguous groups keep all candidates. The DPWH file was downloaded on 2 December 2026 (Asia/Manila). It is a snapshot taken after the scandal, so budgets, coordinates and status may have changed.

## Preprocessing

Contractor names are mapped to family codes by a private pattern file. Raw article text is kept out of git. Only URL, date, outlet and content hash are stored.

## Uses

Fit for testing whether flags agree with COA's choice of what to audit. Not fit for deciding who committed fraud, for accusing a contractor, or for estimating fraud prevalence.

## Known problems

- COA findings are allegations in audit reports, not court rulings.
- Being named depends on what auditors reached first and what the press covered. Large contracts draw both.
- Unlabeled projects are not clean. They may hold unreported problems.
- The extraction pipeline was written after the hand labels. It checks consistency, not accuracy.
- Forty-two groups in one office is a small sample.

## Distribution and privacy

The repo is private. The hashed key in `data/contractor_key.csv` maps hashed PhilGEPS contractor IDs to family letters. Hashing hides names. It does not make a contractor anonymous to someone holding the public DPWH file, who can hash the same IDs and read the names.

## Maintenance

Frozen at the 3 December 2026 version. Later changes go in `results/change_log.md` with the reason.
