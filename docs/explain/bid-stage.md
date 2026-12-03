# Bid-stage flags from PhilGEPS

## What this part does

It adds flags from the bidding record, such as how long a contract was advertised. It asks whether they find the named projects.

## Where the data comes from

The BetterGov mirror of PhilGEPS has 18.5 million rows. It has no bidder counts, so the usual single-bidder flag is not possible. Each DPWH contract joins to its notice by the contract ID at the start of the notice title. This matched 96.3% of the pool, and the same share of labeled and unlabeled projects. The gap check found nothing.

## The six flags

[The flag definitions](../bid-stage-flags.md) were committed before any scoring. They are non-competitive mode, short advertisement, award near budget, dominant winner, award batch and late award publication.

## What happened

- Two flags never fire. Every notice used public bidding, and none was advertised under 19 days. The index is effectively four flags.
- The index did not beat budget sort. At k=50 it found 11% of groups, against 19% for budget sort.
- The dominant winner flag did best alone, at 23% against 19%. The difference is small, unadjusted and not significant (p = 0.28). It is close to a contractor identity flag: 59 of its 61 flagged projects belong to two contractor families.
- Models with the extra inputs did worse than without them. The bootstrap interval for the gap to budget sort lies below zero. More inputs with 42 groups let a model fit noise.
- In matched controls, named projects more often have a dominant winner. Award price, late publication and award batches do not separate them.

## How to defend it

The flags came from published practice and the data allowed, and the definitions are fixed in git. Every cut-off is a stated rule of thumb. The write-up says the index is adapted from the IMF paper and is not a replication.

## How it could be wrong

- The 7 day cut-offs rest on the author's reading of the procurement rules, not a checked legal text.
- The dominant winner flag was motivated by the rule test, so a good score there is exploratory.
- PhilGEPS gives one office. The result says nothing about other offices.
- The p-values are not adjusted for the number of methods compared.
