# Methods

How each method scores projects, and how to rebuild every result file. For the short version see the [README](../README.md).

Every method gives each pool project a score. Higher scores rank first. Ties are broken by a seeded shuffle.

## Rule 1 (`flood/rules.py`)

Rule 1, award fields only (variant A). One point for each indicator that fires:

- The exact budget, rounded to 100,000 PHP, appears on at least 3 other pool projects.
- The contractor family holds over 10 percent of the pool.
- At least 3 other projects of the same family share the exact start date.
- The start date is missing.

Rule 1, variant B. Variant A plus one point for each of these:

- Status On-Going with progress 100 or more.
- Status Completed with no completion date.
- Status On-Going with progress 0 and a start more than 180 days before 2025-05-30.

The indicators come from general procurement red flag practice: repeated amounts, supplier concentration, batch awards, and status and progress inconsistency. I wrote them after the label file existed and before scoring anything.

## Rule 2 (`flood/rule2.py`)

Rule 1 variant A, expressed as a percentile within the pool's own budget quartiles.

## Baselines (`flood/baselines.py`)

Random, sort by budget, exact repeated budget, and biggest contractor families first.

## Scoring pool (`flood/pool.py`)

All labels sit in one office. Rules are ranked only over flood control projects of Bulacan 1st DEO in the audit window, so an office check cannot pass for a detector.

## Rebuild each result file

Each file comes from one command, run after downloading the data as described in the README.

```
python -m flood.build data/raw/dpwh.parquet        # pool size and labels (data/build_output.txt)
python -m flood.evaluate data/raw/dpwh.parquet     # results/results.md
python -m flood.posthoc data/raw/dpwh.parquet      # results/results_posthoc.md
python -m flood.bands data/raw/dpwh.parquet        # results/bands.md
python -m flood.holdout data/raw/dpwh.parquet      # results/holdout.md
python -m flood.run_benchmark data/raw/dpwh.parquet  # results/benchmark.md and results/benchmark_groups.csv
python -m flood.make_figures                         # assets/main.png, by_family.png, placebo.png
```

Contractor codes: the file that maps codes to names, `data/private/contractor_codes.csv`, is not published. Without it, names in the DPWH data are not merged into families. Family rows and rule 1's contractor indicator then will not match the published tables.
