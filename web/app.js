'use strict';
const $=id=>document.getElementById(id), all=sel=>Array.from(document.querySelectorAll(sel));
const db=JSON.parse($('archive').textContent);
const states=db.states, ids='itcrpwu', order='ctripwu', routes=['photo','tag','field'];
const rev=(k,v=1,doc=states[0].workspace)=>doc.revisions.find(r=>r.id===k && r.version===v);
const title=k=>rev(k).title, code=n=>String(n).padStart(3,'0');
const bits=n=>[...ids].filter((x,j)=>n&(1<<j)), bit=x=>1<<ids.indexOf(x);
const names=n=>bits(n).map(title).join(' + '), signs=n=>bits(n).join('').toUpperCase();
const list=(a,sep=', ')=>(a.length?a.join(sep):'none');
const buttons=(data,content,cl='link')=>`<button class="${cl}" ${data}>${content}</button>`;
const icons={
 photo:'<rect x="3" y="6" width="18" height="14" rx="3"/><path d="M8 6l2-3h4l2 3"/><circle cx="12" cy="13" r="4"/>',
 tag:'<path d="M12 14v7m-4-4a7 7 0 010-11m8 0a7 7 0 010 11m-11 3a11 11 0 010-17m14 0a11 11 0 010 17"/><circle cx="12" cy="11.5" r="2"/>',
 field:'<rect x="5" y="3" width="15" height="18" rx="2"/><path d="M3 7h4m-4 5h4m-4 5h4m3-9h6m-6 4h6m-6 4h4"/>'
};
const icon=k=>`<span class="sym"><svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${icons[k]}</svg></span>`;
let selected=2, page='desk', chosenFilter=-1, drafts=Object.create(null), toastTimer,focusWire='';
const state=()=>states[selected], head=k=>rev(k,state().workspace.heads[k],state().workspace);
const pin=k=>state().packet.inputs.find(r=>r.id===k);
const label=s=>s.repinned?'034 · re-pinned':code(s.mask);
const changed=s=>bits(s.mask&63);
const asID=(k,v)=>`${k}@${v}`;
function say(msg){
  $('toast').textContent=msg; clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>$('toast').textContent='',3600);
}
function choose(n,jump=false){
  if(!Number.isInteger(n)||!states[n])return;
  selected=n;
  focusWire='';
  render();
  if(jump)show('desk');
}
function show(v){
  if(!['desk','cases','review','reader'].includes(v))return;
  page=v;
  for(const x of ['desk','cases','review','reader'])$(x).hidden=x!==page;
  for(const btn of all('nav [data-view]')){
    btn.removeAttribute('aria-current');
    if(btn.dataset.view===page)btn.setAttribute('aria-current','page');
  }
  if(page==='cases')renderCases();
  if(page==='review')renderReview();
  if(page==='desk')requestAnimationFrame(wires);
  window.scrollTo(0,0);
  $('main').focus({preventScroll:true});
}
function headline(s){
  const n=s.alive.length;
  if(n===0)return 'No route remains';
  if(n===1)return 'One route remains';
  if(n===2)return 'Two routes remain';
  return 'All three routes hold';
}
function reading(s){
  if(s.repinned)return 'All pins in the outgoing packet now match. Both time checks are still withdrawn. The earlier objection stays with claim v1.';
  if(s.mask&1)return 'All three routes depend on the same band registry. Without it, the tag cannot establish Juniper’s identity.';
  if((s.mask&63)===2)return 'One clock supplied both electronic timestamps. The field note still has its own watch check.';
  if((s.mask&63)===34)return 'Neither time source has a usable check. This leaves the claim unresolved. It does not show that Juniper was absent.';
  if(s.mask===64)return 'Only the site note depends on the weather log. The noon record still has three complete routes.';
  if(s.mask===0)return 'Each route meets the case rule. All use one identity record, and two share the same clock.';
  if(!s.alive.length)return 'Every route has lost at least one required source. That leaves the sighting unresolved.';
  return s.alive.map(title).join(' and ')+(s.alive.length===1?' still has':' still have')+' all required records. Recheck the changed dependencies before relying on the result.';
}
function render(){
  const s=state();
  $('code').textContent=(s.repinned?'PIN FIX':'CASE '+label(s));
  for(const btn of all('.timeline button'))btn.setAttribute('aria-pressed',String(+btn.dataset.state===selected));
  $('sources').innerHTML=[...order].map(k=>{
    const a=!(s.mask&bit(k)),src=head(k);
    return `<div class="evidence ${a?'':'out'}" data-id="${k}" id="src-${k}">
      <button data-record="${k}" class="evname" title="Inspect ${title(k)} · ${src.facts.reliance.toLowerCase()}" aria-label="Inspect ${title(k)}, version ${src.version}">
      <span class="letter">${k.toUpperCase()}</span><span>${title(k)}</span><span class="rev">v${src.version}</span></button>
      <button role="switch" aria-checked="${a}" class="toggle" aria-label="${title(k)} active" title="${a?'Withdraw':'Reinstate'} ${title(k)}" data-toggle="${k}"><i></i></button></div>`;
  }).join('');
  $('routes').innerHTML=routes.map(k=>{
    const lost=s.blocked[k],ok=!lost.length;
    return `<button class="route ${ok?'':'out'}" id="rt-${k}" data-id="${k}" data-route="${k}">
    <span class="rtitle">${icon(k)}${title(k)}<span class="rmark">${ok?'✓':'×'}</span></span>
    <span class="rs">${ok?'3 of 3 active':'Missing '+lost.join(' + ').toUpperCase()}</span></button>`;
  }).join('');
  const n=s.alive.length,warn=s.packet.warnings.length;
  $('finding').className=n?'':'hold';
  $('finding').innerHTML=`<div class="stamp"><i class="liveicon"></i>${n?(changed(s).length?'Recheck required':'Complete routes'):'Unresolved'}</div>
    <h3>${headline(s)}</h3><p>${reading(s)}</p>
    <div class="meta"><b>${n} / 3</b> usable &nbsp; · &nbsp; ${warn} packet warning${warn===1?'':'s'}</div>
    <button class="cta" data-view="review">Review handoff <span>→</span></button>`;
  const metrics=[[s.diff.length,'Changed heads','diff'],[s.diagnostics.direct.length,'Direct pin alerts','direct'],
      [s.diagnostics.indirect.length,'Indirect alerts','direct'],[s.context.judgments.length,'Current objections','context']];
  $('footprint').innerHTML=metrics.map(([v,l,k])=>buttons('data-act="'+k+'"','<b>'+v+'</b> '+(v===1?l.slice(0,-1):l),'metric')).join('');
  const note=(s.historical||s.context).judgments[0];
  $('objection').innerHTML=`<div class="eyebrow">${s.repinned?'Historical objection · Claim v1':'Incoming assessment · Claim v1'}</div>
    <h2>One clock, two records</h2><p>“${note.reason}”</p>
    <button data-act="context" class="link">Inspect ${s.repinned?'historical':'incoming'} review ↗</button>`;
  const alterations=n?db.summary.minimalCuts.map(x=>x&~s.mask).filter((v,i,a)=>a.indexOf(v)===i&&!a.some(y=>y!==v&&(y&v)===y)):s.repairs;
  $('options').innerHTML=`<div class="eyebrow">${n?'Minimal further withdrawals':'Minimal restorations'}</div>
    <h2>${n?'What would break the case?':'What could reopen a route?'}</h2>
    <p>${n?'Try a set that removes all remaining support. No smaller subset of it works.':'Try a set of records to reinstate in a fresh scenario. Actual reinstatement would need new evidence.'}</p>
    <div class="chips">${alterations.map(a=>buttons('data-sim="'+(s.mask^a)+'"',(n?'− ':'+ ')+names(a),'chip')).join('')}</div>`;
  if(page==='desk')requestAnimationFrame(wires);
}
function wires(){
  if(page!=='desk')return;
  const s=state(),svg=$('wires'),bounds=svg.getBoundingClientRect();
  const rect=id=>$(id).getBoundingClientRect();
  const output=rect('finding');
  let lines=[];
  function draw(a,b,offset,off,first,last){
    let x=a.right-bounds.left-2,y=a.top+a.height/2-bounds.top;
    let X=b.left-bounds.left+2,Y=b.top+b.height/2+offset-bounds.top;
    if(X<=x)return;
    const d=(X-x)*.5, hi=!focusWire||first===focusWire||last===focusWire||
      (last==='claim'&&rev(first).links.some(e=>e.to===focusWire));
    lines.push(`<path class="wire ${off?'off':''} ${focusWire?(hi?'lit':'dim'):''}" d="M${x} ${y} C${x+d} ${y} ${X-d} ${Y} ${X} ${Y}"/>`);
  }
  routes.forEach((k,j)=>{
    const end=rect('rt-'+k);
    [...rev(k).links].sort((a,b)=>order.indexOf(a.to)-order.indexOf(b.to)).forEach((e,i)=>{
      draw(rect('src-'+e.to),end,(i-1)*16,s.blocked[k].includes(e.to),e.to,k);
    });
    draw(end,output,(j-1)*Math.min(68,output.height*.24),!s.alive.includes(k),k,'claim');
  });
  svg.innerHTML=lines.join('');
}
function highlight(e){
  const node=e.target.closest('[data-id]');
  const x=node?.dataset.id||'';
  if(x!==focusWire){focusWire=x; wires()}
}
$('map').addEventListener('pointerover',highlight);
$('map').addEventListener('focusin',highlight);
for(const ev of ['pointerleave','focusout'])$('map').addEventListener(ev,()=>{focusWire='';wires()});
new ResizeObserver(()=>requestAnimationFrame(wires)).observe($('map'));
document.fonts.ready.then(wires);

function modal(kind,name,body){
  $('dkind').textContent=kind;
  $('dialogbody').innerHTML='<h2 id="dtitle">'+name+'</h2>'+body;
  if(!$('detail').open)$('detail').showModal();
  $('detail').scrollTop=0;
  document.querySelector('.close').focus({preventScroll:true});
}
function openRecord(k){
  const base=rev(k),curr=head(k),cited=pin(k),lost=curr.version===2;
  const trace=db.summary.paths[k],affected=db.summary.impact[k];
  modal('Evidence · '+base.facts.ref,title(k),`<p><strong>First reading · ${k}@1</strong></p><p>${base.body}</p>
    ${lost?`<div class="notice caution"><b>Withdrawn · ${k}@2</b><br>${curr.body}</div>`:'<div class="notice">Active in this scenario.</div>'}
    <div class="pair">Cited by handoff <small>${cited?asID(k,cited.version):'outside packet'}</small></div>
    <div class="pair">Selected head <small>${asID(k,curr.version)}</small></div>
    <h3>Where a change travels</h3>
    <p>${trace.length?'One shortest impact path through the selected records.':'This control reaches the site note only. It has no path to the handoff.'}</p>
    ${trace.length?`<p><b>${trace.map(title).join(' → ')}</b></p>`:''}
    <p>Downstream records on the original map include ${list(affected.map(title))}.</p>
    <button class="cta" data-toggle="${k}">${lost?'Reinstate':'Withdraw'} this source →</button>
    <p class="fine" style="margin-top:12px">This opens a separate case with the original citation structure. The original workspace stays unchanged.</p>`);
}
function openRoute(k){
  const s=state(),r=pin(k),bad=s.blocked[k];
  const reason=bad.length?'The recorded inference cannot be used while '+bad.map(title).join(' and ')+(bad.length===1?' is':' are')+' withdrawn.':'The three exact dependencies meet the stipulated rule.';
  modal('Evidence route · '+asID(k,r.version),title(k),`<p><strong>Recorded inference</strong></p><p>${r.body}</p>
  <div class="notice ${bad.length?'caution':''}">${reason}</div>
  <h3>Check all three pins</h3><p>Open a source to compare its original content with the selected head.</p>
  ${r.links.map(e=>`<div class="pair">${buttons('data-record="'+e.to+'"',title(e.to)+' ↗')}<small>${asID(e.to,e.version)} · ${bad.includes(e.to)?'withdrawn':'active'}</small></div>`).join('')}
  <h3>Remaining assumptions</h3><p>Assume the place and day are correct, the band is read correctly, and time bounds cover the exact readings. An unrecorded clock reset after noon could otherwise produce an earlier timestamp. Accuracy, authenticity and contrary sightings are outside this exercise.</p>`);
}
function context(){
  const s=state(),j=(s.historical||s.context).judgments[0];
  modal('Lattice · Review context','Where the objection lives',`<p>${s.repinned?'The current lookup found no assessment on claim@2. Inspecting the old handoff still finds one on claim@1. The old objection remains material.':'The packet walks outward to the records used. The context lookup also checks who reviewed each exact version.'}</p>
  <div class="notice caution"><b>${j.outcome} · ${j.subject}@${j.subjectVersion}</b><br>${j.reason}<br><small>${j.author}</small></div>
  <h3>What this changes</h3><p>The observation channels differ, but both electronic times need the same clock. Treat them as dependent on that check. The field route still shares the identity registry with both.</p>
  <p>Author labels are fictional. The presence or absence of a judgment does not authorize release.</p>
  ${buttons('data-dl="context"','Save current context ↓')}
  ${s.repinned?' &nbsp; '+buttons('data-dl="historical"','Save historical context ↓'):''}`);
}
function diagnostics(diff){
  const s=state(),d=s.diagnostics;
  if(diff){
    modal('Lattice · Baseline comparison','Since “First reading”',`<p>The baseline preserves the original selection. The list shows the record heads that differ now.</p>
    ${s.diff.map(e=>`<div class="pair">${title(e.id)}<small>v${e.before} → v${e.after}</small></div>`).join('')||'<div class="notice">All original versions are selected.</div>'}
    <h3>Selections have limits</h3><p>A selected version can withdraw an earlier record. An aligned citation to the withdrawal still cannot support the old wording. Reverting a selection alone cannot establish a new time check.</p>${buttons('data-dl="diff"','Save baseline comparison ↓')}`);
    return;
  }
  modal('Lattice · Diagnostics','Pins and downstream work',`<p>Direct alerts count changed input links in the workspace. Indirect alerts identify other exposed records. Both counts can differ from the number of distinct versions flagged in a packet.</p>
  <h3>Direct pin alerts · ${d.direct.length}</h3>${d.direct.map(e=>`<div class="pair">${title(e.source)} → ${title(e.to)}<small>v${e.version} → v${e.head}</small></div>`).join('')||'<p>No changed input links.</p>'}
  <h3>Indirect alerts · ${d.indirect.length}</h3><p>${list(d.indirect.map(title))}</p>
  <h3>Outgoing packet · ${s.packet.warnings.length}</h3><p>${list(s.packet.warnings.map(e=>title(e.id)))}</p>
  <p>${s.repinned?'The old objection still cites claim@1. It is the remaining direct alert, outside the current outgoing packet.':'A shared pin can appear in two routes and produce one packet warning. Weather can affect the site note without entering the claim.'}</p>
  ${buttons('data-dl="diagnostics"','Save diagnostics ↓')}`);
}
function renderCases(){
  const a=states.slice(0,128),sum=db.summary;
  $('filters').innerHTML=[-1,0,1,2,3].map(n=>buttons('data-filter="'+n+'" aria-pressed="'+(chosenFilter===n)+'"',n===-1?'All 128':`<i class="n${n}"></i>${n} · ${sum.cardinalities[n]}`,'')).join('');
  $('squares').innerHTML=a.map(s=>{
    const v=s.alive.length;
    return buttons(`data-case="${s.mask}" data-cut="${s.minimal}" aria-current="${state().mask===s.mask}" aria-label="Case ${s.mask}, ${v} routes. Withdrawn records, ${names(s.mask)||'none'}" ${chosenFilter!==-1 && v!==chosenFilter?'disabled':''}`,s.mask,'sq n'+v);
  }).join('');
  $('hoverline').textContent='Each square gives the case number. Outlined in rust are the five minimal cuts.';
  $('cuts').innerHTML=sum.minimalCuts.map(m=>buttons('data-case="'+m+'"','<b>'+signs(m)+'</b>'+names(m),'')).join('');
  $('compare').innerHTML=`<div class="eyebrow">A paired check</div><h2>Does a clean packet settle the claim?</h2>
  <div class="tablewrap"><table><thead><tr><th>Inspect a case</th><th>Packet warnings</th><th>Usable routes</th><th>Review context</th></tr></thead><tbody>
  ${[0,2,34,128].map((m,i)=>{const r=states[m];return `<tr><td>${buttons('data-case="'+m+'"',['Original record','Station clock lost','Both clocks lost','Both lost · pins updated'][i]+' ↗')}</td><td>${r.packet.warnings.length}</td><td><b>${r.alive.length} / 3</b></td><td>${r.context.judgments.length?'Objection on v1':'v1 objection is historical'}</td></tr>`}).join('')}</tbody></table></div>
  <p>Updating the pins changes which versions are cited. It does not fix the clocks. The last row is an extra revision experiment on case 034, outside the 128 withdrawal combinations.</p>`;
  const checks=[
    ['A warning means no support.',`${sum.supportWithWarning} of the 128 cases still have a complete route despite an outgoing warning. Case 002 isolates the field route.`,'Open case 002',2],
    ['A clean packet is sufficient.',`Original and re-pinned packets have the same empty warning list. The former has three usable routes. The latter has none.`,'Inspect the re-pin',128],
    ['A safe output range is enough.',`A one-byte change still returned only zero or one, yet rejected exactly ${db.mutant.length} cases where one route remained. Splendida found a witness at one route.`,'See the control','control']];
  $('challenge').innerHTML=checks.map(([t,p,b,n])=>`<article class="challenge"><h3>“${t}”</h3><p>${p}</p>${buttons(typeof n==='number'?'data-case="'+n+'"':'data-act="control"',b+' ↗')}</article>`).join('');
}
function previewCase(e){
  const b=e.target.closest('.sq');
  if(!b)return;
  const s=states[+b.dataset.case];
  $('hoverline').textContent='Case '+label(s)+' · '+s.alive.length+' usable · Withdrawn records — '+(names(s.mask)||'none')+(s.minimal?' · minimal cut':'');
}
$('squares').addEventListener('pointerover',previewCase);
$('squares').addEventListener('focusin',previewCase);
function control(){
  modal('G5 · Negative control','A check can be too weak',`<p>The native detector should report an empty set exactly when the count of surviving routes is zero. A one-byte edit changed that threshold to include one.</p>
  <div class="notice caution">Both implementations satisfy Canary’s output-range check. Emperor and Splendida reject the edited detector against the exact zero test.</div>
  <p>A count of one separates the implementations. The wrong test would discard every one-route case below. Each button opens the corresponding withdrawal case.</p>
  <div class="chips">${db.mutant.map(m=>buttons('data-case="'+m+'"',code(m),'chip')).join('')}</div>
  <h3>Another weak check</h3><p>In a separate control we omitted the two warnings from a copy of case 034 and recomputed its internal checksum. Internal packet consistency passed. Checking against the real source projection rejected it. That same copy matched the genuine packet from case 064. A checksum by itself cannot authenticate a reviewer.</p>`);
}
function download(filename,bytes,type='application/json'){
  const a=document.createElement('a'),url=URL.createObjectURL(new Blob([bytes],{type}));
  a.href=url;a.download=filename;document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),15000);
}
function paired(s){
  // Key order is the native canonical order for the frozen F1 cases.
  return {comparison:s.repinned?{context:s.historical,packet:s.oldPacket}:null,
    current:{context:s.context,packet:s.packet},format:'finch/packet/v2',
    history:window.finchHistory(s.workspace,'handoff'),workspace:s.workspace,workspaceSha256:s.snapshot};
}
function saveKey(k){
  const s=state(),id=s.repinned?'034-repinned':code(s.mask);
  if(k==='packet')download('Finch-'+id+'-raw-lattice.json',JSON.stringify(s.packet));
  else if(k==='pair')download('Finch-'+id+'-packet.json',JSON.stringify(paired(s)));
  else if(k==='guest')download('Finch-034-Tailorbird.json',db.guestRaw);
  else if(k==='batch'){
    if(!document.querySelector("[data-act=batch]").disabled && $('outcome').value && trimReason($('reason').value))
      download('Finch-'+id+'-review.json',JSON.stringify(reviewBatch(),null,2));
  }else if(s[k])download('Finch-'+id+'-'+k+'.json',JSON.stringify(s[k]));
}
function reviewBatch(){
  const s=state(), version=s.workspace.heads.claim, outcome=$('outcome').value;
  return {expected:s.workspace.generation,snapshot:s.snapshot,changes:[{op:'create',id:'desk-review',kind:'Assessment',role:'Active',
    title:outcome+' · The noon record',body:trimReason($('reason').value),author:'Finch desk · local reader',
    links:[{to:'claim',version,type:'reviews',propagate:false}],
    components:[{type:'lattice/review/v1',subject:'claim',version,outcome}],
    facts:{exercise:'Finch F1',caseMask:s.mask,mechanicalRepin:s.repinned,sourceSnapshot:s.snapshot,packet:s.packet.sha256,
      reviewContext:s.context.sha256,historicalContext:s.historical?.sha256||'none',release:'No release decision'}}]};
}
// Treat C0 separators and NEXT LINE as whitespace, as in the Python receiver.
const trimReason=t=>t.replace(/^[\s\u0085\u001c-\u001f]+|[\s\u0085\u001c-\u001f]+$/gu,'');
function updateForm(){
  const text=$('reason').value,outcome=$('outcome').value;
  drafts[selected]={text,outcome};
  const disabled= !outcome || trimReason(text).length<1;
  document.querySelector('[data-act=batch]').disabled=disabled;
  $('length').textContent=text.length+' / 1800';
  $('formhint').textContent=disabled?'Choose an outcome and give your reason. Drafts stay with each case until you close or reload the page.':'Ready for the matching workspace only. This batch records your judgment and makes no publication decision.';
  const btn=document.querySelector('[data-act=draft]');
  btn.disabled=Boolean(trimReason(text));
  btn.title=btn.disabled?'Clear the reason first to avoid overwriting your draft.':'Insert a suggested training note';
}
function draft(){
  const s=state();
  if(!$('outcome').value)$('outcome').value='Revisit';
  $('reason').value=`Case ${label(s)}. ${headline(s)}. ${reading(s)} Usable under the case assumptions — ${list(s.alive.map(k=>asID(k,pin(k).version)))}. Withdrawn heads — ${list(bits(s.mask).map(k=>asID(k,head(k).version)))}. Consider Lin’s objection on claim@1. This is a provisional record check. The archive editor owns any further decision.`;
  updateForm();
  $('reason').focus();
}
$('reason').addEventListener('input',updateForm);
$('outcome').addEventListener('change',updateForm);
function renderReview(){
  const s=state(),saved=drafts[selected]||{outcome:'',text:''};
  $('situation').innerHTML=`<div class="split"><span class="eyebrow">Case ${label(s)} · claim@${head('claim').version}</span>${buttons('data-view="desk"','Edit case ↗')}</div>
  <h3>“${head('claim').body}”</h3>
  <div class="notice ${s.alive.length?'':'caution'}"><b>${headline(s)}.</b> ${reading(s)}</div>
  <p><strong>Claim status</strong> &nbsp; ${s.alive.length?'Conditional on record accuracy and the stated time bounds.':'Unresolved. Missing evidence does not establish absence.'}</p>
  <p><strong>Recheck</strong> &nbsp; ${changed(s).length?'Required for changed evidence.':'No change to a cited source. Inspect the original objection.'}</p>
  <p><strong>Usable routes</strong> &nbsp; ${list(s.alive.map(title))}</p>
  <p><strong>Withdrawn records</strong> &nbsp; ${list(bits(s.mask).map(title))}</p>
  <p>${buttons('data-act="context"',s.repinned?'Read the historical objection ↗':'Read the reviewer’s objection ↗')}</p>`;
  $('outcome').value=saved.outcome;
  $('reason').value=saved.text;
  updateForm();
  const files=[
    ['pair','Finch packet · full history','Includes the whole workspace, all branches and unrelated records'],
    ['workspace','Lattice workspace',s.workspace.revisions.length+' revisions · includes “First reading”'],
    ['packet','Raw Lattice only','Outgoing links only · omits incoming reviews'],
    ['context','Review context',s.context.judgments.length+' assessment'+(s.context.judgments.length===1?'':'s')+' of current packet records'],
    ...(s.repinned?[['historical','Historical context','Earlier handoff@1 · distinct packet'],['oldPacket','Raw earlier Lattice packet','No incoming reviews · handoff@1']]:[]),
    ['check','Packet check','Compared with the source projection'],
    ['diagnostics','Workspace diagnostics','Pin drift and exposed records'],
    ['diff','Baseline comparison','Changed records since first reading']
  ];
  $('files').innerHTML=files.map(([k,t,f])=>buttons('data-dl="'+k+'"','<span><strong>'+t+'</strong><small>'+f+'</small></span>','file')).join('')+
    (selected===34?'<p style="margin-top:15px">'+buttons('data-act="guest"','Inspect the Tailorbird OS return ↗')+'</p>':'');
  $('binding').innerHTML=`<details><summary>Workspace and packet identifiers</summary>
    <p class="fine">Canonical SHA-256 values from this run. Packet and context identifiers exclude their own checksum fields. They cannot identify an author.</p>
    Workspace <code>${s.snapshot}</code>Packet <code>${s.packet.sha256}</code>Context <code>${s.context.sha256}</code></details>`;
}
function guest(){
  modal('Recorded execution · Case 034','Back from Tailorbird OS',`<p>In a network-free QEMU guest, the Humboldt receiver opened case 034 and wrote a “Revisit” assessment on claim@1. The returned 8,800 bytes matched the host run. Lattice read both assessments.</p>
  <img src="data:image/png;base64,%%SCREEN%%" alt="Tailorbird OS review screen listing three items to check, Lin’s objection and a Revisit assessment on claim version 1.">
  <div class="notice">${db.guestReason}</div>
  <p>“Aligned” in the guest describes the assessment’s pin to the selected claim. Its author still requests another review. Only this case ran in the booted guest.</p>
  ${buttons('data-dl="guest"','Save the returned Lattice workspace ↓')}`);
}
function method(){
  modal('Finch F1 · Experimental','How to read the desk',`<p>Can a record retain support when a source changes? This is a fictional, focused construction exercise. All observations and named people in the case are invented.</p>
  <h3>G1 · Declare the question</h3>
  <p>To identify Juniper, every route needs the band registry I. The photograph needs station clock T and frame C. The radio tag needs T and reader R. The field note needs notebook P and watch W. Weather U is an unrelated control.</p>
  <div class="notice">A route needs every member. Any one complete route meets the stipulated support rule. This is a rule for the exercise, separate from ACR Core.</div>
  <h3>G5 · Challenge and check</h3>
  <p>Open a source or route to inspect its exact basis. Lines run from evidence toward the claim. Solid input lines show available records. Dashed lines show withdrawn inputs or a blocked route. The screen replays precomputed Lattice cases locally.</p>
  <p>We checked all 128 subsets with Lattice’s source and packet comparison. The two electronic observations need the same station clock. Repeated links give it no extra weight. The weather control changes the site note only.</p>
  <ul><li><b>Lean 4.19</b> checked the abstract logic, including the five minimal cuts and the limits of pin mismatch as a classifier. The native parsers and UI are outside the proof.</li>
  <li><b>Humboldt and Emperor</b> supplied an executable cross-check. Canary and Splendida helped separate output range from correctness. ${buttons('data-act="control"','See the mutant ↗')}</li>
  <li><b>Splendida</b> checked 896 mask and cursor combinations covering 448 single withdrawals. The host ran the Tailorbird document engine over all cases. ${buttons('data-act="guest"','See the booted case ↗')}</li></ul>
  <h3>G6 · Hand off the limits</h3>
  <p>Record sufficiency is conditional on the supplied records. Missing support leaves the fictional claim unresolved. A review can remain necessary even with a complete route. These tools share one case definition. No finding establishes the truth of a real sighting, author identity, protocol effectiveness or authority to release.</p>
  <h3>Sources and credit</h3>
  <p>Kirtus Justus created ACR and Lattice. The two Core sources below match at the specified revisions. This experiment applies sections 1.2, 2.2, 4.3–5.2, 6.1 and 10.3 of Core 1.0. The illustration is AI-generated.</p>
  <ul>
  <li><a href="https://github.com/KirtusJ/acr-protocol/blob/532032da7f9b6182f3da14076672cb0a590ec90f/method/MODULES/01_Core/SOURCE/Specification.md" target="_blank" rel="noopener">ACR Core specification</a> · <a href="https://github.com/KirtusJ/scarlett/blob/af51f0b050501fa47e229d88adc861c35d2f6f41/publications/scarlett/method/MODULES/01_Core/SOURCE/Specification.md" target="_blank" rel="noopener">Scarlett copy</a></li>
  <li><a href="https://github.com/KirtusJ/Lattice/blob/712071097c1ab8155fb35a4e12cdd62ff571bb07/docs/contract.md" target="_blank" rel="noopener">Lattice graph contract</a> · selected heads and pinned revisions</li>
  <li><a href="https://www.w3.org/TR/2013/REC-prov-dm-20130430/" target="_blank" rel="noopener">W3C PROV-DM</a> · derivation and revision terminology</li>
  <li><a href="https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Fault%20Tree%20Handbook_NASA.pdf#page=45" target="_blank" rel="noopener">NASA Fault Tree Handbook</a> · minimal cuts as a structural analogy</li></ul>
  <p>All views work offline. Links open external reference material. The accompanying replay kit records raw checks and their limits.</p>`);
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button');
  if(!b||b.disabled)return;
  const d=b.dataset;
  if(d.dl)return saveKey(d.dl);
  if(d.record)return openRecord(d.record);
  if(d.route)return openRoute(d.route);
  if(d.answer!==undefined)return reveal(+d.answer);
  if(d.filter!==undefined){
    chosenFilter=+d.filter;renderCases();
    document.querySelector('[data-filter="'+d.filter+'"]').focus({preventScroll:true});
    return;
  }
  if(d.act==='method')return method();
  if(d.act==='control')return control();
  if(d.act==='blind')return blind();
  if(d.act==='sample')return download('Finch-sample.packet.json',JSON.stringify(states[34].packet));
  if(d.act==='sampleResult')return download('Finch-sample.result.json',JSON.stringify(db.controls.removed_assessment_binding));
  if(d.act==='guest')return guest();
  if($('detail').open)$('detail').close();
  if(d.view)return show(d.view);
  if(d.case!==undefined)return choose(+d.case,true);
  if(d.state!==undefined)return choose(+d.state);
  if(d.sim!==undefined){choose(+d.sim,true);return}
  if(d.toggle){
    if(state().repinned)say('Opened a fresh scenario with the original pins.');
    choose(state().mask^bit(d.toggle));
    document.querySelector('#sources [data-toggle="'+d.toggle+'"]')?.focus({preventScroll:true});
    return;
  }
  switch(d.act){
    case 'reset':choose(0);break;
    case 'direct':diagnostics(false);break;
    case 'diff':diagnostics(true);break;
    case 'context':context();break;
    case 'csv':download('Finch-trial.csv',db.table,'text/csv');break;
    case 'draft':draft();break;
    case 'batch':saveKey('batch');break;
  }
});
$('detail').addEventListener('click',e=>{
  if(e.target===$('detail')){
    const r=$('detail').getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('detail').close();
  }
});
render();
function blind(){
  const s=states[34];
  modal('Packet test · Synthetic source pair','What does the packet prove?',`<p>Two archives supply the identical outgoing packet below. Both pass Lattice’s comparison with their own source. You receive only the packet.</p>
  <div class="notice"><b>handoff@1</b> · ${s.check.inputs} inputs · ${s.check.warnings} warnings<br>All outgoing references are present. No assessment appears among the cited records.</div>
  <details><summary>Inspect packet membership</summary><p>${s.packet.inputs.map(r=>asID(r.id,r.version)).join(' · ')}</p><p>Packet ID</p><code>${s.packet.sha256}</code>${buttons('data-act="sample"','Save sample packet ↓')}</details>
  <h3>Which answer is warranted?</h3>
  <div class="answers">
  <button data-answer="0">Neither archive contains a bound objection.</button>
  <button data-answer="1">The two warnings prove there is a disagreement.</button>
  <button data-answer="2">The packet alone cannot distinguish the archives.</button>
  </div><div id="reveal" role="status"></div>`);
}
function reveal(i){
  const a=db.controls.removed_assessment_binding;
  for(const btn of all('[data-answer]'))btn.setAttribute('aria-pressed',String(+btn.dataset.answer===i));
  $('reveal').innerHTML=`<div class="notice ${i===2?'':'caution'}"><strong>${['An incoming review can be outside the packet.','Version warnings do not count reviewers.','Correct. The observations are identical.'][i]}</strong>
  <p>In archive A, Lin’s assessment is bound to claim@1. In a control copy, B, we removed its review component but kept the text and edge. Lattice’s selected review lookup now returns zero judgments.</p></div>
  <div class="pair">Archive A · ${a.originalContext.judgments.length} bound objection <small>${a.source.slice(0,12)}…</small></div>
  <div class="pair">Archive B · ${a.modifiedContext.judgments.length} bound objections <small>${a.mutant.slice(0,12)}…</small></div>
  <p style="margin-top:12px">The packet ID stays the same. The complete workspace IDs above change. Copy B is a deliberately altered control, outside the 128 authorized cases. A missing binding is a reason to investigate.</p>
  ${buttons('data-act="sampleResult"','Save both readings ↓')}`;
  $('reveal').scrollIntoView({block:'nearest'});
}
