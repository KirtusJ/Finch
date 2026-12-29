// A separate, display-only reading of Lattice revision and review data.
// No user-provided string enters HTML or an event handler.
(()=>{
  const arr=Array.isArray, obj=x=>x!==null&&typeof x==='object'&&!arr(x);
  const ok=(test,why='Unsupported file structure.')=>{if(!test)throw new Error(why)};
  const keys=(v,list)=>obj(v)&&Object.keys(v).sort().join('|')===list.split(' ').sort().join('|');
  const slug=v=>typeof v==='string' && /^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/.test(v);
  const num=n=>Number.isSafeInteger(n)&&n>0;
  const key=(i,v)=>i+'@'+v, rid=r=>key(r.id,r.version);
  const txt=x=>typeof x==='string';
  const item=record=>{
    if(record.kind!=='Assessment'||!/[^\p{White_Space}\u001c-\u001f]/u.test(record.body))return null;
    const vs=record.components.filter(c=>c.type==='lattice/review/v1');
    if(vs.length!==1||record.links.length!==1)return null;
    const a=vs[0],e=record.links[0];
    return keys(a,'type subject version outcome')&&num(a.version)&&
      ['Reviewed','Revisit','Disagree'].includes(a.outcome)&&e.to===a.subject&&e.version===a.version&&
      e.type==='reviews'&&e.propagate===false?a:null;
  };
  function bind(r,idx,positions){
    const a=item(r);
    if(!a||r.id===a.subject)return null;
    let author=r.author,exact=true;
    while(r.parent!==null){
      const prev=idx.get(key(r.id,r.parent)),prior=item(prev);
      if(!prior||a.subject!==prior.subject||a.version!==prior.version)return null;
      exact=exact&&prev.body===r.body&&prior.outcome===a.outcome;
      if(exact)author=prev.author;
      r=prev;
    }
    if(positions.get(key(a.subject,a.version))>=positions.get(rid(r)))return null;
    return {...a,author};
  }
  function inspectRecords(rows,workspace=false){
    ok(arr(rows)&&rows.length<=25000,'Unsupported record count.');
    const idx=new Map(),pos=new Map(),versions=new Map();
    let edgeCount=0;
    for(const r of rows){
      ok(obj(r)&&slug(r.id)&&num(r.version)&&txt(r.title)&&txt(r.body)&&txt(r.kind)&&txt(r.author)&&
        arr(r.links)&&arr(r.components)&&r.components.every(obj),'Malformed record.');
      ok(!idx.has(rid(r)),'Duplicate record revision.');
      if(workspace){
        ok(r.version===(versions.get(r.id)||0)+1,'Nonconsecutive revisions.');
        ok(r.version===1?r.parent===null:num(r.parent)&&r.parent<r.version,'Invalid parent.');
      }
      const unique=new Set();
      for(const e of r.links){
        ok(keys(e,'to version type propagate')&&slug(e.to)&&num(e.version)&&typeof e.propagate==='boolean'&&txt(e.type),'Malformed pin.');
        const identity=e.to+'|'+e.type;
        ok(!unique.has(identity),'Duplicate relation.');
        unique.add(identity);
      }
      edgeCount+=r.links.length;
      ok(edgeCount<=200000,'Too many links.');
      versions.set(r.id,r.version);
      pos.set(rid(r),idx.size);
      idx.set(rid(r),r);
    }
    for(const r of rows)for(const e of r.links)ok(idx.has(key(e.to,e.version)),'One or more pins cannot resolve.');
    return {idx,pos,versions};
  }
  function selectedView(doc,lock=null){
    ok(obj(doc)&&doc.format==='lattice/v1'&&arr(doc.locks)&&txt(doc.name),'Expected a complete Lattice v1 workspace.');
    const catalog=inspectRecords(doc.revisions,true);
    const named=new Map();
    for(const l of doc.locks){
      ok(obj(l)&&txt(l.name)&&!named.has(l.name),'Invalid or duplicate baseline name.');
      named.set(l.name,l);
    }
    const v=lock===null?doc:named.get(lock);
    ok(obj(v)&&obj(v.heads)&&arr(v.unsettled),'Missing selection.');
    const heads=new Map(Object.entries(v.heads)),unsettled=new Set(v.unsettled);
    if(lock===null)ok(heads.size===catalog.versions.size,'Each record needs a selected version.');
    for(const [id,n] of heads)ok(slug(id)&&num(n)&&catalog.idx.has(key(id,n)),'Invalid selected version.');
    for(const id of unsettled)ok(heads.has(id),'An unsettled record is outside the selection.');
    if(lock!==null){
      for(const [id,n] of heads)for(const l of catalog.idx.get(key(id,n)).links)ok(heads.has(l.to),'Baseline omits a direct input.');
    }
    return {...catalog,heads,unsettled};
  }
  function visit(start,idx){
    ok(start,'Unknown record or version.');
    const seen=new Set([rid(start)]),rows=[start];
    for(let i=0;i<rows.length;i++){
      const r=rows[i];
      for(const e of r.links){
        const name=key(e.to,e.version);
        if(!seen.has(name)){seen.add(name);rows.push(idx.get(name))}
      }
    }
    return {rows,seen};
  }
  function preview(doc,id,version=null,lock=null){
    const {idx,pos,heads,unsettled}=selectedView(doc,lock);
    ok(heads.has(id),'Output is outside the selected view.');
    ok(version===null||num(version),'Invalid output revision.');
    const s=idx.get(key(id,version??heads.get(id)));
    const {rows,seen}=visit(s,idx),warnings=[],judgments=[];
    for(const r of rows){
      const head=heads.get(r.id)??null;
      if(head!==r.version||unsettled.has(r.id))
        warnings.push({id:r.id,version:r.version,head,noCanon:unsettled.has(r.id)});
    }
    let unbound=0;
    for(const [k,v] of heads){
      const record=idx.get(key(k,v)),a=bind(record,idx,pos);
      if(!a){
        if(record.kind==='Assessment'||record.components.some(c=>c.type==='lattice/review/v1'))unbound++;
        continue;
      }
      if(!seen.has(key(a.subject,a.version)))continue;
      judgments.push({id:k,version:v,noCanon:unsettled.has(k),subject:a.subject,subjectVersion:a.version,
        subjectHead:heads.get(a.subject)??null,subjectNoCanon:unsettled.has(a.subject),
        outcome:a.outcome,author:a.author,reason:record.body});
    }
    return {records:rows,warnings,judgments,unbound};
  }
  window.finchPreview=preview;

  function fromPacket(p,c=null){
    ok(obj(p)&&p.format==='lattice/packet/v1'&&arr(p.inputs)&&arr(p.warnings)&&txt(p.workspace)&&txt(p.sha256),'Malformed outgoing packet.');
    const records=[p.output,...p.inputs], {idx}=inspectRecords(records);
    const {seen}=visit(p.output,idx);
    ok(seen.size===records.length,'Unrelated packet records.');
    const seenWarning=new Set();
    for(const w of p.warnings){
      ok(obj(w)&&slug(w.id)&&num(w.version)&&seen.has(rid(w))&&(w.head===null||num(w.head))&&typeof w.noCanon==='boolean'&&
        (w.noCanon||w.version!==w.head)&&!seenWarning.has(rid(w)),'Inconsistent packet warning.');
      seenWarning.add(rid(w));
    }
    if(c!==null){
      ok(obj(c)&&c.format==='lattice/review-context/v1'&&c.packetSha256===p.sha256&&c.id===p.output.id&&c.version===p.output.version&&
         c.generation===p.generation&&c.lock===p.lock&&c.workspace===p.workspace&&arr(c.judgments),'Context identifiers do not match this packet.');
      for(const j of c.judgments){
        ok(obj(j)&&slug(j.id)&&num(j.version)&&slug(j.subject)&&num(j.subjectVersion)&&seen.has(key(j.subject,j.subjectVersion))&&
           txt(j.author)&&txt(j.reason)&&['Reviewed','Revisit','Disagree'].includes(j.outcome)&&typeof j.noCanon==='boolean'&&
           typeof j.subjectNoCanon==='boolean'&&(j.subjectHead===null||num(j.subjectHead)),'Invalid assessment reference.');
      }
    }
    return {records,warnings:p.warnings,judgments:c?.judgments??null,unbound:0};
  }
  // JSON.parse would otherwise silently keep the last copy of a repeated key.
  function parse(text){
    const parsed=JSON.parse(text);
    let depth=0,stack=[],i=0;
    while(i<text.length){
      const c=text[i++];
      if(c==='{'||c==='['){
        ok(++depth<=45,'File is nested too deeply.');
        stack.push(c==='{'?new Set():null);
      }else if(c==='}'||c===']'){depth--;stack.pop()}
      else if(c==='"'){
        const start=i-1;
        while(i<text.length){const ch=text[i++];if(ch==='"')break;if(ch==='\\')i++}
        let j=i;
        while(j<text.length&&/\s/.test(text[j]))j++;
        if(text[j]===':'){
          const names=stack[stack.length-1],k=JSON.parse(text.slice(start,i));
          ok(names&&!names.has(k),'Duplicate JSON key. Inspect the source in Lattice.');
          names.add(k);
          // A native review version must be an integer token. JavaScript
          // otherwise silently equates JSON 1.0 and 1 in a review component.
          if(k==='version'){
            const fractional=/\s*-?[0-9]+[.eE]/y;
            fractional.lastIndex=j+1;
            ok(!fractional.test(text),'A version uses decimal or exponent notation. Check it in native Lattice.');
          }
        }
      }
    }
    return parsed;
  }
  const base=$('base-pick'),picker=$('id-pick'),ver=$('rev-pick'),pane=$('inspection');
  let active=null, name='',epoch=0;
  const add=(parent,tag,value='',className='')=>{
    const node=document.createElement(tag);
    if(className)node.className=className;
    node.textContent=value;
    parent.appendChild(node);
    return node;
  };
  const opt=(select,value,text)=>select.add(new Option(text,value));
  const short=t=>t.length>180?t.slice(0,180)+'…':t;
  const isolated=(parent,txt)=>add(parent,'bdi',txt);
  function drawPreview(container,view,caption,workspace){
    const {records,warnings,judgments,unbound}=view;
    const output=records[0];
    const hd=add(container,'div','','split'),left=add(hd,'div');
    add(left,'div',caption+' · '+rid(output),'eyebrow');
    isolated(add(left,'h2'),output.title);
    add(hd,'span',judgments===null?'Incoming reviews unknown':workspace?'Local preview':'Reported values','tag');
    if(output.body)add(container,'p',output.body,'recordtext');
    const columns=add(container,'div','','casegrid');
    const changes=add(columns,'div'),incoming=add(columns,'div');
    add(changes,'h3','Citation warnings · '+warnings.length);
    if(!warnings.length)add(changes,'p',workspace?'Cited versions match this selection.':'The file reports no warnings.');
    for(const w of warnings){
      const line=add(changes,'div','','pair');
      add(line,'code',rid(w));
      add(line,'span',(w.head===null?'Outside baseline':'Selected v'+w.head)+(w.noCanon?' · unsettled':''));
    }
    add(incoming,'h3',judgments===null?'Incoming assessments':'Bound assessments · '+judgments.length);
    if(judgments===null)add(incoming,'p','This outgoing packet does not supply review context. A reviewer may have objected to the exact record you see. Request the full workspace or a Finch v2 packet.','notice caution');
    else if(!judgments.length)add(incoming,'p','No bound judgment is visible here. A different revision, selection or source may still have one. Absence does not imply approval.');
    else for(const j of judgments){
      const box=add(incoming,'div','','file-note');
      add(box,'strong',j.outcome+' · '+key(j.subject,j.subjectVersion));
      add(box,'p',j.reason,'recordtext');
      isolated(add(box,'small'),j.author+' · '+rid(j));
      if(j.subjectHead!==j.subjectVersion)add(box,'b','Historical subject in this selection');
      if(j.noCanon||j.subjectNoCanon)add(box,'b','Unsettled selection');
    }
    if(unbound)add(incoming,'p','Across this selection, '+unbound+(unbound===1?' assessment candidate lacks':' assessment candidates lack')+' a valid binding. Inspect the underlying records.','notice caution');
    const area=add(container,'details');
    add(area,'summary','Inspect '+records.length+' exact record'+(records.length===1?'':'s'));
    // Lazy construction avoids creating thousands of DOM records on every change.
    let built=false;
    area.addEventListener('toggle',()=>{
      if(!area.open||built)return;
      built=true;
      for(const r of records){
        const row=add(area,'details'),summary=add(row,'summary');
        add(summary,'code',rid(r));
        isolated(summary,short(r.title));
        row.addEventListener('toggle',()=>{
          if(!row.open||row.childElementCount>1)return;
          add(row,'p',r.body,'recordtext');
          if(r.links.length)add(row,'p','Pins · '+r.links.map(e=>key(e.to,e.version)).join(' · '),'fine');
          add(row,'pre',JSON.stringify(r,null,2));
        });
      }
    });
  }
  const lock=()=>base.value===''?null:active.locks[Number(base.value)].name;
  function renderChoice(){
    const view=preview(active,picker.value,+ver.value,lock());
    pane.replaceChildren();
    drawPreview(pane,view,'Workspace · '+(lock()===null?'live':'baseline'),true);
    const parent=view.records[0].parent;
    if(parent!==null){
      const prior=preview(active,picker.value,parent,lock());
      const now=new Set(view.judgments.map(rid));
      const absent=prior.judgments.filter(j=>!now.has(rid(j)));
      if(absent.length){
        const wrap=document.createElement('div');
        wrap.className='notice caution';
        add(wrap,'strong','A previous revision has more to inspect.');
        add(wrap,'p','The parent’s exact records have '+absent.length+
          (absent.length===1?' bound assessment that is':' bound assessments that are')+
          ' absent from this reading. Review the earlier reasons before deciding whether they still apply.');
        const action=add(wrap,'button','Inspect parent v'+parent+' →','link');
        action.id='parent-review';
        action.addEventListener('click',()=>{
          ver.value=String(parent);attempt(renderChoice);ver.focus();
        });
        pane.insertBefore(wrap,pane.children[1]);
      }
    }
  }
  function selectRecord(){
    const current=selectedView(active,lock()),id=picker.value;
    ver.replaceChildren();
    const n=current.heads.get(id);
    for(let v=current.versions.get(id);v>=1;v--)opt(ver,String(v),'v'+v+(v===n?' · selected':''));
    ver.value=String(n);
    renderChoice();
  }
  function selectBase(){
    const current=selectedView(active,lock()),old=picker.value;
    picker.replaceChildren();
    ok(current.heads.size>0,'This selection contains no records.');
    for(const k of [...current.heads.keys()].sort()){
      const record=current.idx.get(key(k,current.heads.get(k)));
      opt(picker,k,k+' · '+short(record.title));
    }
    if(current.heads.has(old))picker.value=old;
    else if(current.heads.has('handoff'))picker.value='handoff';
    selectRecord();
  }
  // Traverse every output fork once. Review revisions enter by an exact
  // reverse join, never by following the selected review head alone.
  function historyFor(doc,id,lock=null){
    const {idx,pos,unsettled}=selectedView(doc,lock);
    const context=preview(doc,id,null,lock);
    const selected=new Set(context.judgments.map(rid));
    const pending=doc.revisions.filter(r=>r.id===id),seen=new Set(pending.map(rid));
    while(pending.length){
      for(const edge of pending.pop().links){
        const target=key(edge.to,edge.version);
        if(!seen.has(target)){seen.add(target);pending.push(idx.get(target))}
      }
    }
    const rows=[];
    for(const r of doc.revisions){
      const a=bind(r,idx,pos);
      if(!a||!seen.has(key(a.subject,a.version)))continue;
      rows.push({author:a.author,id:r.id,inContext:selected.has(rid(r)),outcome:a.outcome,
        reason:r.body,subject:a.subject,subjectVersion:a.version,
        unsettled:unsettled.has(r.id)||unsettled.has(a.subject),version:r.version});
    }
    return rows;
  }
  window.finchHistory=historyFor;
  const ordered=x=>Array.isArray(x)?x.map(ordered):obj(x)?
    Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const same=(a,b)=>JSON.stringify(ordered(a))===JSON.stringify(ordered(b));
  function checkPart(doc,part){
    const {packet:p,context:c}=part;
    const actual=preview(doc,p.output.id,p.output.version,p.lock);
    const byId=rows=>[...rows].sort((a,b)=>rid(a)<rid(b)?-1:rid(a)>rid(b)?1:0);
    ok(p.workspace===doc.name&&p.generation===doc.generation&&
      same(byId(actual.records),byId([p.output,...p.inputs]))&&
      same(byId(actual.judgments),byId(c.judgments))&&same(byId(actual.warnings),byId(p.warnings)),
      'Selected records, warnings or reviews differ from the embedded workspace.');
  }
  function showHistory(data){
    const p=data.current.packet,doc=data.workspace;
    const {heads}=selectedView(doc,p.lock);
    ok(heads.get(p.output.id)===p.output.version,'Output differs from the selected head.');
    checkPart(doc,data.current);
    if(data.comparison)checkPart(doc,data.comparison);
    else ok(p.output.parent===null,'Missing parent comparison.');
    const rows=historyFor(doc,p.output.id,p.lock);
    ok(same(rows,data.history),'Review history differs from the embedded workspace.');
    const n=rows.filter(r=>r.outcome!=='Reviewed').length;
    const panel=add(pane,'section','','archive-panel');
    add(panel,'div','ALL RETAINED BRANCHES  /  FINCH 02','eyebrow');
    add(panel,'h2',n+' Disagree or Revisit revision'+(n===1?'':'s'));
    add(panel,'p','Includes reviews outside the selection, even after a saved baseline. Revisions can repeat a decision. Unbound notes are excluded. Silence does not imply agreement.');
    for(const r of rows){
      const card=add(panel,'article','',r.outcome==='Reviewed'?'notice':'notice caution');
      add(card,'strong',r.outcome+' · '+key(r.subject,r.subjectVersion));
      add(card,'div',(r.inContext?'In selected context':'Outside selected context')+(r.unsettled?' · unsettled':''));
      const reason=add(card,'p');isolated(reason,r.reason);
      isolated(card,r.author);add(card,'small','  /  '+rid(r));
    }
  }
  function display(doc,filename,kind=''){
    active=doc;name=filename;
    $('read-error').hidden=true;
    $('file-pane').hidden=false;
    pane.replaceChildren();
    $('picker').hidden=true;
    $('filename').textContent=name;
    for(const b of all('[data-demo]'))b.setAttribute('aria-pressed',String(b.dataset.demo===kind));
    ok(obj(doc),'Expected a JSON object.');
    if(doc.format==='lattice/v1'){
      const current=selectedView(doc);
      ok(current.heads.size>0,'This workspace has no selected records.');
      $('picker').hidden=false;
      picker.replaceChildren();base.replaceChildren();opt(base,'','Live heads');
      doc.locks.forEach((l,i)=>opt(base,String(i),l.name));
      selectBase();
    }else if(doc.format==='lattice/packet/v1'){
      drawPreview(pane,fromPacket(doc),'Packet only',false);
    }else if(['finch/pair/v1','finch/packet/v2'].includes(doc.format)){
      ok(obj(doc.current)&&obj(doc.current.context)&&txt(doc.workspaceSha256),'Incomplete paired file.');
      const {packet,context}=doc.current;
      if(doc.format==='finch/packet/v2')showHistory(doc);
      else add(pane,'p','Legacy pair · earlier dissent may be missing. Request a Finch v2 packet.','notice caution');
      drawPreview(pane,fromPacket(packet,context),'Selected output',false);
      if(doc.comparison!==null){
        const c=doc.comparison;
        ok(obj(c)&&obj(c.packet)&&obj(c.context)&&c.packet.output?.id===packet.output.id&&c.packet.output.version!==packet.output.version&&
          c.packet.lock===packet.lock&&c.packet.workspace===packet.workspace&&c.packet.generation===packet.generation,'Invalid comparison scope.');
        const area=add(pane,'details');area.open=true;
        add(area,'summary','Open the comparison revision');
        drawPreview(area,fromPacket(c.packet,c.context),'Comparison',false);
      }
    }else throw Error('Choose a Lattice v1 workspace, a Lattice packet or a Finch packet.');

  }
  function fail(err){
    $('read-error').hidden=false;
    $('read-error').textContent=err instanceof SyntaxError?'Could not parse this JSON. Choose a complete export.':(err instanceof TypeError?'The file has an unsupported field or encoding.':err.message);
    pane.replaceChildren();
    if(!active||active.format!=='lattice/v1'||!base.options.length){
      $('file-pane').hidden=true;
      picker.replaceChildren();base.replaceChildren();ver.replaceChildren();
    }else{
      picker.replaceChildren();ver.replaceChildren();
    }
  }
  function attempt(fn){try{$('read-error').hidden=true;fn()}catch(e){fail(e)}}
  function demo(k){
    epoch++;
    const s=states[128];
    attempt(()=>display(k==='pair'?paired(s):s[k],'Example · Pins updated',k));
  }
  base.addEventListener('change',()=>attempt(selectBase));
  picker.addEventListener('change',()=>attempt(selectRecord));
  ver.addEventListener('change',()=>attempt(renderChoice));
  for(const b of all('[data-demo]'))b.addEventListener('click',()=>demo(b.dataset.demo));
  $('choose-file').addEventListener('click',()=>$('json-file').click());
  $('clear-file').addEventListener('click',()=>demo('workspace'));
  $('json-file').addEventListener('change',async e=>{
    const file=e.target.files[0];if(!file)return;
    e.target.value='';
    const token=++epoch;
    active=null;
    $('filename').textContent='Opening file…';
    $('file-pane').hidden=true;
    for(const b of all('[data-demo]'))b.setAttribute('aria-pressed','false');
    try{
      ok(file.size<=4194304,'File exceeds 4 MiB. Use the native tool on the complete source.');
      const bytes=await file.arrayBuffer();
      if(epoch!==token)return;
      const doc=parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
      display(doc,file.name);
    }catch(err){
      if(epoch!==token)return;
      active=null;
      $('filename').textContent='File not loaded';
      fail(err);
    }
  });
  demo('workspace');
})();
