"""Build the offline code talk directly from finch.py and the F2 counterexample."""
from pathlib import Path
from base64 import b64encode
from html import escape
import json, re
here=Path(__file__).resolve().parent
root=here.parent
def asset(f): return b64encode((root/'web'/f).read_bytes()).decode()
packet=json.loads((here/'grandparent.packet.json').read_bytes())
source=(root/'finch.py').read_text()
snippet=source[source.index('def cited_history'):source.index('def history(')].strip()
def syntax(line):
    if '"""' in line:return '<i>'+escape(line)+'</i>'
    return re.sub(r'\b(def|in|for|if|not|while|return)\b',r'<b>\1</b>',escape(line))
lines=''.join(f'<span data-i="{i}">{syntax(line)}</span>' for i,line in enumerate(snippet.splitlines(),1))
doc="""<!doctype html><html lang=en><meta charset=utf-8><title>Finch · The objection two edits back</title>
<meta name=viewport content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; font-src data:; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<style>
@font-face{font-family:Fraunces;src:url(data:font/ttf;base64,%%face%%)}
@font-face{font-family:Plex;src:url(data:font/ttf;base64,%%plex%%)}
*{box-sizing:border-box}body{background:#f8f6ed;color:#163e32;font:17px/1.5 Plex,system-ui;margin:0;padding:0 5%}
main{max-width:1300px;margin:auto}header,footer,nav,.bar{display:flex;align-items:center;justify-content:space-between;gap:12px}
header{padding:22px 0 16px;border-bottom:1px solid #b9c9b9}
label,.mono,small{font:600 12px/1.3 monospace;letter-spacing:1.3px;text-transform:uppercase}
.logo{font:30px Fraunces;display:flex;gap:10px;align-items:center}
.intro{display:flex;align-items:center;justify-content:space-between;padding:16px 0 20px;position:relative}
img{width:22%;max-width:262px;mix-blend-mode:multiply}
h1,h2{font:normal clamp(36px,4.2vw,64px)/1.08 Fraunces;letter-spacing:-.04em;margin:8px 0 12px}
h2{font-size:clamp(25px,2.65vw,40px);letter-spacing:-.03em}
p{margin:8px 0 0;max-width:63ch}
section{display:grid;grid-template-columns:1.48fr 1fr;gap:20px}
.code{background:#11392e;color:#eff8ec;border-radius:18px;overflow:hidden;min-width:0}
.bar{color:#cfdfcc;border-bottom:1px solid #406455;padding:20px 24px}
pre{margin:22px 0;overflow:auto;font:clamp(12px,1.08vw,16px)/1.92 'DejaVu Sans Mono',monospace}
pre span{display:block;padding:0 18px 0 12px;width:max-content;min-width:100%;border-left:4px solid transparent}
pre span:before{content:attr(data-i);display:inline-block;color:#91b3a3;width:2ch;text-align:right;margin-right:2ch}
pre b{color:#f9cd69}pre i{color:#aacaaf;font-style:normal}
pre span.on{border-color:#f5bd45;background:#2a5846}
aside{background:#e9eee1;border-radius:18px;padding:26px;display:flex;flex-direction:column;gap:14px}
aside small{color:#376850}#story{min-height:154px}
#evidence{border-top:1px solid #bdceb9;padding-top:16px;margin-top:auto}
#evidence p{font:18px/1.42 Fraunces}#evidence small{color:#954718}
#graph{width:100%;max-height:124px}svg text{font:14px monospace;fill:#183f32}
footer{padding:22px 0 30px}button{font:600 15px Plex;cursor:pointer;border-radius:24px;border:1px solid #94af9b;color:inherit;padding:11px 20px;background:none}button:disabled{opacity:.4;cursor:default}
#next{background:#164b39;color:white;border-color:#164b39}
#steps button{padding:9px 14px;border-radius:9px;border:none}#steps .sel{background:#f5c555;color:#183f32}
@media(max-width:1000px){section{grid-template-columns:1fr}#story{min-height:0}aside{display:grid;grid-template-columns:1fr 1fr}#evidence{margin:0}pre{font-size:14px}footer>small{display:none}}
@media(max-width:680px){body{font-size:16px}header small{font-size:10px;text-align:right}.intro img{display:none}aside{display:flex;padding:18px}footer{flex-wrap:wrap}nav{gap:4px}button,#steps button{padding:8px 11px}pre{font-size:11px}.bar{padding:14px}.bar small{font-size:10px}section{gap:10px}}
</style><main><header><div class=logo><svg width=29 height=33 viewBox="0 0 38 42"><path d="M5 32C9 16 15 6 35 3C34 23 24 32 5 32Z" fill="#e4b22f"/><path d="M2 39L29 9M9 31l1-12M15 24l13-3M21 17l1-10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>Finch</div><small>ACR Core &nbsp; × &nbsp; Lattice &nbsp; / &nbsp; Code study 01</small></header>
<div class=intro><div><h1>The objection two edits back</h1>
<p>Both clock checks were withdrawn. Someone updated the citations, then changed the title. Lin’s objection vanished from the handoff. Where did it go?</p></div><img alt="Juniper, the fictional banded goldfinch" src="data:image/png;base64,%%bird%%"></div>
<section><div class=code><div class=bar><small>finch.py &nbsp; / &nbsp; cited_history</small><small>Python</small></div><pre>%%lines%%</pre></div>
<aside aria-live=polite><div id=story><small id=count></small><h2 id=title></h2><p id=copy></p></div>
<svg id=graph viewBox="0 0 370 118" role=img aria-label="Handoff versions 3 and 2 point to claim 2. Handoff 1 points to claim 1.">
<g fill=none stroke="#829c86" stroke-width=2><path d="M58 36V51L115 76M183 36V51L115 76"/><path id=old d="M309 36V76"/></g>
<g id=nodes></g></svg>
<div id=evidence><small id=tag></small><p id=result></p></div></aside></section>
<footer><nav id=steps aria-label="Choose a step"></nav><small>Use ← and → to step through</small><nav><button id=back>← Back</button><button id=next>Next →</button></nav></footer>
<details><summary>Source and font credits</summary><p>Fictional Reed Point fixture · review/grandparent.packet.json. The graph omits shared inputs. Counts refer to retained revisions. This page demonstrates the traversal on one fixture. Its result cannot authenticate the source.</p><pre style="white-space:pre-wrap">%%licenses%%</pre></details></main>
<script>
const el=id=>document.getElementById(id);
const steps=[
[0,0,'The missing review','The old export showed the selected handoff and its parent. Both cite claim@2. Lin reviewed claim@1, so neither panel showed her reason.','Old export · v3 and v2','Zero selected objections. Can we infer that nobody disagreed?'],
[3,4,'Start with every version','This is the line I like most. The starting set determines which objections we can find. Include every stored handoff, even a sibling fork or a version above a rollback.','Three starting points','handoff@3, handoff@2 and handoff@1'],
[5,8,'Keep the version attached','Each edge names an exact record. Keying by ID alone would merge the two claims and could put yesterday’s objection on today’s wording.','Two distinct targets','claim@1 and claim@2 stay separate.'],
[9,12,'Visit each record once','Mark a target when it goes on the stack. A shared clock is visited once. Even a link back to the starting record cannot keep the loop running.','Citation union · full fixture','20 exact records, including the original claim.'],
[12,12,'Bring Lin back','The next function joins every valid assessment to that set. The old objection is visible outside the selected context. The editor still decides whether the concern applies.','Lin · Disagree on claim@1','%%quote%%']
];
let pos=0;
function draw(i){
  pos=Math.max(0,Math.min(4,i));
  const [a,b,title,copy,tag,result]=steps[pos];
  for(const [id,v] of Object.entries({title,copy,tag,result,count:'Step 0'+(pos+1)+' / 05'}))el(id).textContent=v;
  for(const l of document.querySelectorAll('pre span'))l.classList.toggle('on',+l.dataset.i>=a&&+l.dataset.i<=b);
  [...el('steps').children].forEach((e,j)=>{e.className=j===pos?'sel':'';e.setAttribute('aria-pressed',String(j===pos))});
  el('old').style.opacity=pos>=2?1:.25;
  el('nodes').innerHTML=[[58,20,'handoff@3'],[183,20,'handoff@2'],[309,20,'handoff@1'],[115,91,'claim@2'],[309,91,'claim@1']].map(([x,y,t],j)=>{
    let focus=pos===1?j<3:pos===2?j>=3:pos>=3?j===4:false;
    return '<g opacity="'+((j===2&&pos===0||j===4&&pos<2)?.32:1)+'"><rect x="'+(x-53)+'" y="'+(y-16)+'" width="106" height="32" rx="8" fill="'+(focus?'#f5c555':'#fffef8')+'"/><text text-anchor="middle" x="'+x+'" y="'+(y+5)+'">'+t+'</text></g>'
  }).join('');
  el('back').disabled=!pos;el('next').textContent=pos===4?'Replay ↺':'Next →';
}
steps.forEach((s,i)=>{let b=document.createElement('button');b.textContent='0'+(i+1);b.title=s[2];b.onclick=()=>draw(i);el('steps').append(b)});
el('back').onclick=()=>draw(pos-1);el('next').onclick=()=>draw((pos+1)%5);
onkeydown=e=>{if(e.key==='ArrowLeft')draw(pos-1);if(e.key==='ArrowRight')draw(pos+1)};draw(0);
</script></html>"""
for token,value in dict(face=asset('Fraunces_400Regular.ttf'),plex=asset('IBMPlexSans_400Regular.ttf'),
        bird=asset('Juniper.png'),lines=lines,licenses=escape('\n'.join(f.read_text() for f in sorted((root/'web').glob('*OFL.txt')))),
        quote='“'+packet['history'][0]['reason'].replace('<',r'\u003c').replace("'",r"\'")+'”').items():
    doc=doc.replace('%%'+token+'%%',value)
(here/'Finch-Code.html').write_text(doc)
