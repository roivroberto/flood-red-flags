# Bid-stage flags: definitions

Fixed in git before any bid-stage flag is scored against labels. The source is the BetterGov PhilGEPS mirror (Hugging Face `bettergovph/philgeps-v2`). Projects join by the DPWH contract ID at the start of the notice title (`flood/philgeps_join.py`). The mirror has no bidder counts, so a single-bidder flag is not possible. This index is adapted from the IMF working paper's flags. It is not a replication.

The file repeats rows for one notice. Rows are first reduced to one per bid reference number. If a contract has several notices, the notice with an award is used. Failed and cancelled notices count only toward the extra column below.

| # | Flag | Definition | Known at |
|---|---|---|---|
| 1 | Non-competitive mode | Procurement mode is not public bidding, national competitive bidding or international competitive bidding | Advertisement |
| 2 | Short advertisement | Closing date minus publication date is 7 calendar days or less | Advertisement |
| 3 | Award near budget | Contract amount is 99% or more of the approved budget | Award |
| 4 | Dominant winner | The awardee won 10% or more of earlier pool awards, counted only over awards dated strictly before this one, with at least 10 earlier awards | Award |
| 5 | Award batch | The awardee received 3 or more other awards within the 30 days before this award date | Award |
| 6 | Late award publication | The award was published on PhilGEPS more than 7 days after the award date | Award |

The index is the sum of the six flags, so it runs from 0 to 6. A project with no matched award scores 0 on every flag. Match rates are reported with the results.

Continuous companions used as model inputs (never in the index): advertisement days, contract amount over approved budget, awardee's earlier share, awards to the awardee in the prior 30 days, days from award to publication, and the number of failed or cancelled notices for the contract.

The legal minimums behind flags 2 and 6 are the author's reading of RA 9184 and its rules, and have not been checked against the current text. Treat the 7 day cut-offs as a stated rule of thumb.

Unlabeled does not mean clean. A flag is a reason to look, not a finding.
