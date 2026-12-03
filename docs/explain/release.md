# The paper, explorer and hashed key

## What this part adds

- [The paper](../paper.md), built by `python -m flood.make_paper` from `docs/paper/body.md` and the result files.
- [The answer key datasheet](../datasheet.md) and [the model card](../model-card.md).
- [The interactive explorer](https://roivroberto.github.io/flood-red-flags/), a static page built from the benchmark curves by `python -m flood.render_explorer`.
- A hashed contractor key, built by `flood/contractor_key.py` at `data/contractor_key.csv`. The key stays out of git.

## How the paper is built

Lines such as `{{section:results/benchmark.md#Primary endpoint}}` pull tables straight from the result files. A change to a result flows into the paper on the next build. A test checks that the numbers quoted in the prose appear in the result files. Another test checks that every relative link points at a file that exists.

## The hashed key

The DPWH file names contractors with a PhilGEPS ID in brackets. The key stores a hash of each ID with a family letter. A reader with only the public file can rebuild the family tables with no names in the repo. On the 860-project pool, the hashed key gives the same families as the private name patterns.

Hashing hides names. It does not make a contractor anonymous. Anyone with the public DPWH file can hash the same IDs and read the names next to them. So the key is not published.

## How to defend it

The paper states the headline in plain terms, says which results are primary and which are exploratory, and lists what the data cannot show.

## How it could be wrong

- The explorer shows the primary run only, with no intervals.
- The hashed key covers the families I named. Others fall back to their own names.
