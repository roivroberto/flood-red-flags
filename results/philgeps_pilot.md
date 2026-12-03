# PhilGEPS join pilot

Run on 45 labeled pool projects and 200 random unlabeled pool projects.

| Group | n | T | A | B | C | none |
|---|---|---|---|---|---|---|
| labeled | 45 | 44 | 0 | 0 | 1 | 0 |
| random | 200 | 195 | 0 | 2 | 3 | 0 |

T: contract ID is the first token of a title. A: contract number equals contract ID. B: amount within 1% and title overlap. C: amount within 1% only.
Full pool check with key T only (Bulacan DPWH PhilGEPS rows, 860 pool projects): 824 match (95.8%). Labeled and holdout groups: 48 of 50 candidate contracts (96.0%). Unlabeled: 776 of 810 (95.8%). By year of appropriation: 2023 99.3%, 2024 98.7%, 2025 98.9%, 2022 71.4%. Match status does not differ between labeled and unlabeled projects, so it is not a leak. The stage 3 gate (60%) passes.

Not available in the mirror: the number of bidders. Contract numbers (`contract_no`) exist only for notices up to 2023, which is why the first pilot run found no key A matches.
