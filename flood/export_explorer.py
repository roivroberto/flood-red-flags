"""Build docs/explorer/index.html: pick a method and a cut-off, see the share of label groups found.

Usage: python -m flood.export_explorer data/raw/dpwh.parquet
Same primary run as the benchmark (contractor-family split, 300 tie-breaks). One self-contained page, no network calls.
"""

from __future__ import annotations

import json
import sys
import warnings

import numpy as np

from flood import bench
from flood.features import FEATURES, build_features
from flood.hand_groups import load_hand_groups
from flood.loader import load_dpwh
from flood.pool import scoring_pool
from flood.run_benchmark import ROOT, at, label_free, model_fns

warnings.filterwarnings("ignore")

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flood red flags explorer</title>
<style>
:root{--bg:#fff;--fg:#1a1a1a;--mute:#666;--line:#ddd;--acc:#b3261e;--grey:#8a8a8a}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--mute:#aaa;--line:#444;--acc:#ff8a80;--grey:#999}}
body{font:16px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg);max-width:44rem;margin:0 auto;padding:1rem 16px}
select,input{font:inherit}label{display:block;margin:.75rem 0 .25rem}
svg{width:100%;height:auto;border:1px solid var(--line)}.note{color:var(--mute);font-size:.9rem}
</style></head><body>
<h1>Flood red flags explorer</h1>
<p class="note">Share of 42 COA-named project groups found in the top k of 860 Bulacan 1st DEO projects. Contractor-family split, tie-aware. Flags are candidates for review, not findings. COA findings are allegations in audit reports.</p>
<label for="m">Method</label><select id="m"></select>
<label for="k">Top k: <b id="kv">50</b></label><input id="k" type="range" min="1" max="430" value="50" style="width:100%">
<p id="out"></p>
<svg id="c" viewBox="0 0 600 300" role="img" aria-label="Gain curve"></svg>
<p class="note">Grey line: random order. Red line: the selected method. Budget sort is the baseline to beat.</p>
<script>
const D=__DATA__;
const sel=document.getElementById('m'),k=document.getElementById('k'),kv=document.getElementById('kv'),out=document.getElementById('out'),svg=document.getElementById('c');
Object.keys(D.curves).forEach(n=>{const o=document.createElement('option');o.textContent=n;sel.appendChild(o)});
sel.value='budget sort';
function pts(a){return a.map((v,i)=>[40+i*(540/(a.length-1)),270-v*250])}
function path(a,c){return '<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+pts(a).map(p=>p.join(',')).join(' ')+'"/>'}
function draw(){
  const n=sel.value,kk=+k.value;kv.textContent=kk;
  const a=D.curves[n],r=D.curves['random'],b=D.curves['budget sort'];
  out.textContent=n+': '+(a[kk-1]*100).toFixed(1)+'% of groups found ('+(a[kk-1]*D.groups).toFixed(1)+' of '+D.groups+'). Random: '+(r[kk-1]*100).toFixed(1)+'%. Budget sort: '+(b[kk-1]*100).toFixed(1)+'%.';
  const x=40+(kk-1)*(540/(a.length-1));
  svg.innerHTML='<line x1="40" y1="270" x2="580" y2="270" stroke="var(--line)"/><line x1="40" y1="20" x2="40" y2="270" stroke="var(--line)"/>'+
   path(r,'var(--grey)')+path(b,'var(--line)')+path(a,'var(--acc)')+'<line x1="'+x+'" y1="20" x2="'+x+'" y2="270" stroke="var(--fg)" stroke-dasharray="3"/>'+
   '<text x="40" y="290" font-size="11" fill="var(--mute)">k = 1</text><text x="540" y="290" font-size="11" fill="var(--mute)">430</text><text x="4" y="24" font-size="11" fill="var(--mute)">100%</text>';
}
sel.onchange=k.oninput=draw;draw();
</script></body></html>
"""


def main(path: str) -> None:
    pool = scoring_pool(load_dpwh(path)).sort_values("contractId").reset_index(drop=True)
    F = build_features(pool)
    B = bench.Bench(pool, load_hand_groups())
    models = model_fns(F, FEATURES)
    lf = label_free(pool)
    res = B.run(lf, models, T=300, seed=1)
    X = F[FEATURES].to_numpy(float)
    better = "logistic" if at(res, "logistic", 50).mean() >= at(res, "boosted trees", 50).mean() else "boosted trees"
    maker = bench.make_lr if better == "logistic" else bench.make_gbt
    res |= B.run({}, {f"PU bagging ({better})": lambda tm: bench.pu_bag_score(maker, X, tm.astype(int), 50, 0.3, 0)}, T=300, seed=2)
    ks = list(res["random"]["ks"])
    curves = {n: [round(float(v), 4) for v in r["found"].mean(axis=0)[: bench.KGRID.max()]] for n, r in res.items()}
    assert ks[:5] == [1, 2, 3, 4, 5]
    data = {"groups": len(B.gids), "curves": curves}
    out = ROOT / "docs" / "explorer"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(PAGE.replace("__DATA__", json.dumps(data)))
    print("wrote", out / "index.html", {n: round(c[49], 3) for n, c in curves.items()})


if __name__ == "__main__":
    main(sys.argv[1])
