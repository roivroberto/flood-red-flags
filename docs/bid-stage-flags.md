# Bid-stage flags: definitions

Fixed in git before any bid-stage flag is scored against labels. The source is the BetterGov PhilGEPS mirror (Hugging Face `bettergovph/philgeps-v2`). Projects join by the DPWH contract ID at the start of the notice title (`flood/philgeps_join.py`). The mirror has no bidder counts, so a single-bidder flag is not possible. This index is adapted from the flags in an [IMF working paper](https://www.elibrary.imf.org/view/journals/001/2022/094/article-A001-en.xml). It is not a replication.

The file repeats rows for one notice. Rows are first reduced to one per bid reference number. If a contract has several notices, the notice with an award is used. Failed and cancelled notices count only toward the extra column below.

| # | Flag | Definition | Known at |
|---|---|---|---|
| 1 | Non-competitive mode | Procurement mode is not public bidding, national competitive bidding or international competitive bidding | Advertisement |
| 2 | Short advertisement | Closing date minus publication date is 7 calendar days or less | Advertisement |
| 3 | Award near budget | Contract amount is 99% or more of the approved budget | Award |
| 4 | Dominant winner | The awardee won 10% or more of earlier pool awards (strictly earlier award dates, at least 10 earlier awards) | Award |
| 5 | Award batch | The awardee received 3 or more other awards within the 30 days before this award date | Award |
| 6 | Late award publication | The award was published on PhilGEPS more than 7 days after the award date | Award |

The index is the sum of the six flags, so it runs from 0 to 6. A project with no matched award scores 0 on every flag. Match rates are reported with the results.

Continuous companions feed the models and never the index. They are advertisement days and contract amount over approved budget. They also include the awardee's earlier share and awards to the awardee in the prior 30 days. The last two are days from award to publication and the count of failed or cancelled notices.

The author read RA 9184 and its rules to set flags 2 and 6. That reading has not been checked against the current text. Treat the 7 day cut-offs as a rule of thumb.

Unlabeled does not mean clean. A flag is a reason to look, not a finding.
