"""Split the pipeline groups into confirmed labels and a review list.

Primary endpoint labels stay the 42 hand-built groups (37 original, 5 holdout).
A pipeline group is "confirmed" when its candidates overlap a hand group.
Other pipeline groups go to data/extracted_review.csv. They are not labels until a person checks them.

Usage: python -m flood.extract.finalize
Writes data/extracted_labels.csv, data/extracted_review.csv, results/label_pipeline.md
"""

from __future__ import annotations

import pandas as pd

from flood.extract.eval_extractor import load_hand, split_ids
from flood.extract.extractor import ROOT


def main() -> None:
    cands = pd.read_csv(ROOT / "data" / "extracted_candidates.csv", dtype=str)
    hand = pd.concat([load_hand(ROOT / "data" / "coa_labels.csv"), load_hand(ROOT / "data" / "coa_labels_holdout.csv")])
    hand_groups = hand.groupby("group_id")["contract_id"].apply(set).to_dict()
    all_hand = set().union(*hand_groups.values())

    confirmed, review = [], []
    for r in cands.itertuples():
        (confirmed if split_ids(r.contract_ids) & all_hand else review).append(r._asdict())
    conf = pd.DataFrame(confirmed).drop(columns="Index")
    rev = pd.DataFrame(review).drop(columns="Index")
    conf.to_csv(ROOT / "data" / "extracted_labels.csv", index=False)
    rev.to_csv(ROOT / "data" / "extracted_review.csv", index=False)

    lines = ["# Label pipeline summary", "",
             f"- pipeline groups: {len(cands)}",
             f"- confirmed against hand labels: {len(conf)}",
             f"- left for human review: {len(rev)}",
             f"- tier counts among confirmed: {conf.tier.value_counts().sort_index().to_dict()}",
             f"- hand groups: {len(hand_groups)}", ""]
    (ROOT / "results" / "label_pipeline.md").write_text("\n".join(lines))
    print("\n".join(lines))
    print(rev[["group_id", "title", "municipality", "amount_php", "n_candidates", "contract_ids"]].to_string())


if __name__ == "__main__":
    main()
