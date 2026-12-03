# Stage 6: write-up and release materials

## What this stage adds

- `docs/paper.md`, a short paper built by `python -m flood.make_paper` from `docs/paper/body.md` and the result files.
- `docs/datasheet.md` for the answer key and `docs/model-cards/` for each fitted model.
- `docs/explorer/index.html`, a static page where a reader picks a method and a cut-off.
- `flood/contractor_key.py`, which builds a hashed contractor key at `data/contractor_key.csv`. The key stays out of git because hashing can be reversed.

## How the paper is built

The prose sits in one file. Lines such as `{{section:results/stage2.md#Primary endpoint}}` pull tables straight from the result files. A change to a result flows into the paper on the next build. A test checks that the numbers quoted in the prose appear in the result files.

## The hashed key

The DPWH file names contractors with a PhilGEPS ID in brackets. The key stores a hash of each ID with a family letter. A reader with only the public file can rebuild the family tables with no names in the repo. On the 860-project pool, the hashed key gives the same families as the private name patterns.

## What hashing does not do

Hashing hides names. It does not make a contractor anonymous. Anyone with the public DPWH file can hash the same IDs and read the names next to them. The datasheet says so.

## How to defend it

The paper repeats the headline in plain terms. It states which results are primary and which are exploratory. It lists what the data cannot show.

## How it could be wrong

- The explorer shows the primary run only. It has no intervals.
- The hashed key covers the families I named. Others fall back to their own names.
- The paper is short. The explain pages carry the detail.
