# Datasheet: the audit answer key

Datasheet for the 42 hand-built groups of flood control projects that COA fraud audit reports named. The key tests whether red flags agree with COA's choice of what to audit. It is not a list of guilty parties. Format follows Datasheets for Datasets (Gebru et al.).

## Motivation

- Purpose: measure whether simple flags land on projects that auditors named.
- Creator: the repo author, as a personal research project. No funder.
- Gap it fills: public flag lists are long and are not checked against audit findings.

## Composition

- 42 groups of candidate contracts, each with one to three DPWH contract IDs. 50 candidate contracts sit inside the 860-project scoring pool.
- All groups belong to the Bulacan 1st District Engineering Office. Contractor family A holds 16 groups, B holds 11 and C holds 6. Six smaller families hold the other 9.
- Fields: group, contract IDs, contractor code, COA amount, source. Real contractor names are not in the repo.
- Not included: projects nobody named. Unlabeled does not mean clean.
- Candidate-matching error: the pipeline picked the hand-chosen contract first for 26 of 35 recovered groups (74%) and within the top three for all 35.

## Collection process

- Hand labeling from news coverage of COA fraud audit reports, September 2025 to February 2026.
- A name can match several contracts, so ambiguous groups keep every candidate.
- The DPWH file was downloaded on 2 December 2026 (Asia/Manila). It is a snapshot taken after the scandal, so budgets, coordinates and status may have changed.

## Preprocessing and labeling

- Contractor names map to family codes through a private pattern file.
- The extraction pipeline has two steps. A language model reads each article and returns rows, each with a supporting quote that must appear in the source. The model is named in `flood/extract/schema.py`. The 14 outputs were produced by interactive prompting and are cached in `data/extractions/`, so the pipeline replays them without calling a model. Contractor names in the cache are replaced by family codes, and quotes are checked against the source around those codes. A rule-based matcher then links rows to DPWH contract IDs by place words and amount.
- Raw article text stays out of git. `data/label_sources.csv` stores URL, date, outlet and content hash for 14 articles.
- A frozen extraction pipeline recovered 40 of the 42 groups. Of its 42 groups, 39 overlap a hand group (nine overlap two) and 3 are new and wait for human review (`data/extracted_review.csv`). Those 3 are not labels.
- Of the 39 confirmed groups, 33 are tier 1 and 6 are tier 2. Tier 1 means people inspected the site and found it missing or wrong. Tier 2 means a COA finding names it.

## Uses

- Fit for: testing whether flags agree with COA's choice of what to audit.
- Not fit for: deciding who committed fraud, accusing a contractor, estimating fraud prevalence, or ranking projects in other offices.

## Known problems

- COA findings are allegations in audit reports, not court rulings.
- Being named depends on what auditors reached first and what the press covered. Large contracts draw both.
- The extraction pipeline was written after the hand labels. It checks consistency, not accuracy.
- Forty-two groups in one office is a small sample.

## Distribution and privacy

The repo is private. The hashed key built at `data/contractor_key.csv` is kept out of git. It maps hashed PhilGEPS contractor IDs to family letters. Hashing hides names. It does not make a contractor anonymous. PhilGEPS IDs are short numbers, so anyone can hash every possible ID and match the key. Do not publish it if the codes must stay anonymous.

## Maintenance

Frozen at the 3 December 2026 version. Later changes go in [the change log](../results/change_log.md) with the reason. Report errors through the repo owner.
