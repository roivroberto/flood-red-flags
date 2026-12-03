"""Render docs/explorer/index.html from results/explorer_curves.json. No raw data needed.

The page answers one question: if auditors checked only the top projects of each ranking, how many
of the 42 named project groups would they catch? It holds aggregate curves and method names only.

Usage: python -m flood.render_explorer
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Red flags explorer</title>
<style>
:root{--bg:#fff;--fg:#191919;--mute:#5f5f5f;--line:#e4e4e4;--acc:#257de0;--fit:#4a4a4a;--oth:#a8a8a8;--card:#f6f6f6}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--mute:#aaa;--line:#333;--acc:#5aa2f2;--fit:#cfcfcf;--oth:#777;--card:#202020}}
*{box-sizing:border-box}
body{font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--fg);max-width:46rem;margin:0 auto;padding:1.25rem 16px 3rem}
h1{font-size:1.45rem;line-height:1.25;margin:0 0 .5rem}
.lead{color:var(--mute);margin:0 0 1rem}
.take{background:var(--card);border-left:4px solid var(--acc);padding:.75rem 1rem;margin:1rem 0;border-radius:4px}
.take b{font-weight:650}
.ctl{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap;margin:1rem 0 .25rem}
.ctl span{color:var(--mute);font-size:.95rem}
.seg{display:flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.seg button{font:inherit;background:var(--bg);color:var(--fg);border:0;padding:.45rem .9rem;min-height:44px;cursor:pointer;border-right:1px solid var(--line)}
.seg button:last-child{border-right:0}
.seg button[aria-pressed=true]{background:var(--acc);color:#fff}
.hint{color:var(--mute);font-size:.88rem;margin:.25rem 0 .75rem}
.row{display:block;width:100%;text-align:left;font:inherit;color:inherit;background:none;border:0;border-bottom:1px solid var(--line);padding:.55rem .25rem;cursor:pointer;min-height:44px}
.row:hover,.row[aria-pressed=true]{background:var(--card)}
.name{display:flex;justify-content:space-between;gap:.5rem;font-size:.95rem}
.name b{font-weight:600}.val{font-variant-numeric:tabular-nums;white-space:nowrap}
.desc{color:var(--mute);font-size:.82rem}
.track{position:relative;height:18px;margin-top:.2rem}
.track i{position:absolute;top:8px;height:2px;background:var(--line);left:0}
.track u{position:absolute;top:2px;width:14px;height:14px;border-radius:50%;margin-left:-7px;border:2px solid var(--bg)}
.track s{position:absolute;top:0;bottom:0;border-left:1.5px dashed var(--mute)}
.key{color:var(--mute);font-size:.82rem;margin:.5rem 0 1.25rem}
h2{font-size:1.05rem;margin:1.5rem 0 .25rem}
svg{width:100%;height:auto;display:block}
.limits{color:var(--mute);font-size:.88rem;border-top:1px solid var(--line);margin-top:1.5rem;padding-top:.75rem}
.limits li{margin:.25rem 0}
</style></head><body>
<h1>If auditors checked only the top projects, how many named ones would they catch?</h1>
<p class="lead">Every method ranks 860 flood control projects of one district office. 42 project groups were named in audit reports. Pick how many top-ranked projects to check and see how many named groups each ranking catches.</p>
<div class="take" id="take" aria-live="polite"></div>
<div class="ctl"><span>Projects checked, from the top of each ranking:</span>
<div class="seg" id="seg" role="group" aria-label="Projects checked"></div></div>
<p class="hint">Dot position is the number of the 42 named groups caught. The dashed line is a random order. Tap a method to draw its curve below.</p>
<div id="rows"></div>
<p class="key"><span style="color:var(--acc)">&#9679;</span> sort by contract size &nbsp; <span style="color:var(--fit)">&#9679;</span> fitted model &nbsp; <span style="color:var(--oth)">&#9679;</span> other &nbsp; Expected groups caught, averaged over 300 random tie-breaks. Models were tested on a contractor family they never trained on.</p>
<h2>How the count grows as more projects are checked</h2>
<p class="hint">The blue line is the size sort and the dashed line is a random order. The dark line is the method you tapped. The vertical line marks the cut-off chosen above.</p>
<svg id="c" viewBox="0 0 600 292" role="img" aria-label="Groups caught against projects checked"></svg>
<ul class="limits">
<li>The main test was fixed in advance at the top 50. The other cut-offs are exploratory.</li>
<li>One district office, 42 groups, most from three contractors. Differences of a few groups are noise.</li>
<li>The groups were named by auditors and news coverage, which favor large contracts. A flag marks a candidate for review. It is not a finding.</li>
<li>Projects not named are not clean.</li>
</ul>
<script>
const D=__DATA__, G=D.groups, N=860, KS=[25,50,100,200];
const M=[
 ["budget sort","Sort by contract size","Largest budget first","acc"],
 ["random","Random order","A shuffle, for reference","oth"],
 ["rule 1 (award fields)","Rule 1","Four warning signs known at award","oth"],
 ["rule 2 (within budget band)","Rule 2","Rule 1 scored within budget bands","oth"],
 ["biggest contractor","Biggest contractor first","Projects of the largest contractor families first","oth"],
 ["repeated budget","Repeated budget first","Exact same budget as other projects","oth"],
 ["logistic","Logistic model","Fitted on award-time features","fit"],
 ["boosted trees","Boosted trees","Fitted on award-time features","fit"],
 ["PU bagging (logistic)","PU bagging","Logistic model trained on positive and unlabeled data","fit"]];
const FIT=M.filter(m=>m[3]==="fit").map(m=>m[0]);
let k=50, pick=null;
const f=(n,kk)=>D.curves[n][kk-1]*G, fmt=v=>v.toFixed(1);
const seg=document.getElementById('seg');
KS.forEach(v=>{const b=document.createElement('button');b.textContent="Top "+v;b.dataset.k=v;b.onclick=()=>{k=v;draw()};seg.appendChild(b)});
function take(){
  const s=f("budget sort",k), r=f("random",k);
  const bf=FIT.reduce((a,b)=>f(a,k)>=f(b,k)?a:b), bfv=f(bf,k), name=M.find(m=>m[0]===bf)[1].replace(/^Logistic/,"logistic").replace(/^Boosted/,"boosted");
  let t="At the top <b>"+k+"</b> of "+N+" projects, sorting by contract size catches <b>"+fmt(s)+" of "+G+"</b> named groups. A random order catches "+fmt(r)+". The best fitted model, "+name+", catches "+fmt(bfv)+".";
  if(bfv>s+0.5) t+=" That model is ahead here, but the test was fixed at the top 50, so treat the gap as a lead.";
  else t+=" No fitted model beats the size sort here.";
  document.getElementById('take').innerHTML=t;
}
function rows(){
  const vals=M.map(m=>f(m[0],k)), mx=Math.max(4,Math.ceil(Math.max(...vals)*1.1)), rnd=f("random",k);
  const order=M.map((m,i)=>[m,vals[i]]).sort((a,b)=>b[1]-a[1]);
  document.getElementById('rows').innerHTML=order.map(([m,v])=>{
    const col="var(--"+m[3]+")";
    return '<button class="row" aria-pressed="'+(pick===m[0])+'" data-n="'+m[0]+'"><div class="name"><span><b>'+m[1]+'</b><br><span class="desc">'+m[2]+'</span></span><span class="val">'+fmt(v)+' of '+G+'</span></div>'+
    '<div class="track"><i style="width:'+(v/mx*100)+'%"></i><s style="left:'+(rnd/mx*100)+'%"></s><u style="left:'+(v/mx*100)+'%;background:'+col+'"></u></div></button>';
  }).join('');
  document.querySelectorAll('.row').forEach(b=>b.onclick=()=>{pick=pick===b.dataset.n?null:b.dataset.n;draw()});
}
function chart(){
  const X=i=>40+(i)*(540/429), Y=v=>250-v/G*230;
  const line=(n,c,w,d)=>'<polyline fill="none" stroke="'+c+'" stroke-width="'+w+'"'+(d?' stroke-dasharray="5 4"':'')+' points="'+D.curves[n].map((v,i)=>X(i).toFixed(1)+','+Y(v*G).toFixed(1)).join(' ')+'"/>';
  let s='<line x1="40" y1="250" x2="580" y2="250" stroke="var(--line)"/><line x1="40" y1="20" x2="40" y2="250" stroke="var(--line)"/>';
  [0,10,20,30,40].forEach(v=>{s+='<line x1="40" y1="'+Y(v)+'" x2="580" y2="'+Y(v)+'" stroke="var(--line)" stroke-width=".5"/><text x="34" y="'+(Y(v)+4)+'" font-size="11" text-anchor="end" fill="var(--mute)">'+v+'</text>'});
  [1,100,200,300,430].forEach(v=>{s+='<text x="'+X(v-1)+'" y="268" font-size="11" text-anchor="middle" fill="var(--mute)">'+v+'</text>'});
  s+=line("random","var(--mute)",1.5,true);
  if(pick&&pick!=="budget sort"&&pick!=="random") s+=line(pick,"var(--fit)",2);
  s+=line("budget sort","var(--acc)",2.5);
  const x=X(k-1); s+='<line x1="'+x+'" y1="20" x2="'+x+'" y2="250" stroke="var(--fg)" stroke-dasharray="2 3"/>';
  s+='<text x="40" y="12" font-size="11" fill="var(--mute)">named groups caught, of '+G+'</text><text x="580" y="288" font-size="11" text-anchor="end" fill="var(--mute)">projects checked</text>';
  document.getElementById('c').innerHTML=s;
}
function draw(){
  document.querySelectorAll('#seg button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.k===k));
  take();rows();chart();
}
draw();
</script></body></html>
"""


def render() -> Path:
    data = json.loads((ROOT / "results" / "explorer_curves.json").read_text())
    out = ROOT / "docs" / "explorer"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(PAGE.replace("__DATA__", json.dumps(data, separators=(",", ":"))))
    return out / "index.html"


if __name__ == "__main__":
    print("wrote", render())
