"""Run the contracted trial against Lattice's actual graph and packet checker."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from scenario import (ROOT, IDS, LOCK, ROUTES, DISSENT, batch, put, q, state, make_base,
                      repin, digest, encoded, validate, withdrawn, generate)
from core.handoff import check_packet
from core.document import Fault
from core.workspace import View
from core.board import cards
import argparse, csv, json

def require(ok, message):
    if not ok:
        raise ValueError(message)

def _read_routes(doc):
    """Read the case via selected heads and exact links. Fail closed on schema drift.

    This is a fixed fixture evaluator. Arbitrary Lattice records do not carry these
    semantics. No record text or embedded instruction controls this method.
    """
    validate(doc)
    require(not doc['unsettled'], 'unsettled canon requires a separate assessment')
    claim = q(doc,'show','claim')
    require(claim['facts'].get('rule')=='any' and [e['to'] for e in claim['links']]==list(ROUTES), 'route set changed')
    heads=doc['heads']
    route_rows={}
    for edge in claim['links']:
        k=edge['to']
        require(edge['version']==heads[k], 'claim and routes are not co-selected')
        route=q(doc,'show',k,version=edge['version'])
        deps=[e['to'] for e in route['links']]
        require(route['facts'].get('rule')=='all' and deps==list(ROUTES[k][1]),'route definition changed')
        blocked=[]
        for link in route['links']:
            x=link['to']
            cited=q(doc,'show',x,version=link['version'])
            head=q(doc,'show',x)
            status=[r['facts'].get('reliance') for r in (cited,head)]
            require(all(s in ('ACTIVE','WITHDRAWN') for s in status), 'unknown reliance status')
            if 'WITHDRAWN' in status:
                blocked.append(x)
            elif cited['version'] != head['version']:
                raise ValueError('active successor needs substantive assessment')
        route_rows[k]=blocked
    return route_rows

def evaluate(doc):
    """Admit only a byte-exact canonical case, including selection and history."""
    rows=_read_routes(doc)
    mask=sum(1<<j for j,k in enumerate(IDS) if doc['heads'].get(k)==2)
    expected=state(mask)
    if doc['heads'].get('handoff')==2:
        require(mask==34,'repin control only exists at 34')
        expected=repin(expected)
    require(encoded(doc)==encoded(expected),'outside frozen F1 fixture')
    return rows

def controls(base):
    """These controls demonstrate scope differences. None modifies stored input."""
    result={}
    def rejected(label, fn, error=ValueError, field=None):
        try:
            fn()
        except error as e:
            if field is not None:
                require(getattr(e,'field',None)==field,(label,str(e)))
            result[label]={'rejected':True,'message':str(e),'field':getattr(e,'field','')}
            return
        raise ValueError('expected rejection: '+label)
    doc=state(34,base)
    packet=q(doc,'packet','handoff')
    # A changed assertion with a new internal checksum can describe a different selection.
    # No authenticator is implied. Separate source comparison is decisive.
    altered=deepcopy(packet)
    altered['warnings']=[]
    rejected('stale_checksum',lambda:check_packet(altered),Fault,'sha256')
    altered['sha256']=digest({k:v for k,v in altered.items() if k!='sha256'})
    result['warning_free_copy_internal_only']=check_packet(altered)
    rejected('warning_free_copy_against_source',lambda:check_packet(altered,against=doc),Fault,'warnings')
    rejected('warning_free_copy_against_receipt',lambda:check_packet(altered,expected=packet['sha256']),Fault,'sha256')
    weather=state(64,base)
    require(altered==q(weather,'packet','handoff'),'paired weather packet')
    result['warning_free_copy_against_weather']=check_packet(altered,against=weather)
    other=state(66,base)
    clock=state(2,base)
    require(digest(clock)!=digest(other),'fixture collision')
    require(all(q(clock,k,'handoff')==q(other,k,'handoff') for k in ['packet','review-context']),'paired workspace')
    result['same_projection']={'masks':[2,66],'distinctWorkspaces':True,'samePacket':True,'sameContext':True}
    changed=deepcopy(doc)
    next(r for r in changed['revisions'] if r['id']=='dissent')['components']=[]
    validate(changed)
    require(q(changed,'packet','handoff')==packet and not q(changed,'review-context','handoff')['judgments'],'lost review probe')
    require(q(doc,'review-context','handoff')['judgments'][0]['outcome']=='Disagree','original review probe')
    result['removed_assessment_binding']={'source':digest(doc),'mutant':digest(changed),
        'unchangedOutgoing':check_packet(packet,against=changed,expected=packet['sha256']),
        'modifiedContext':q(changed,'review-context','handoff'),'originalContext':q(doc,'review-context','handoff')}
    rejected('unbound_review',lambda:evaluate(changed))
    rejected('too_small_packet',lambda:q(doc,'packet','handoff',budget=100),Fault,'budget')
    rejected('stale_generation',lambda:batch_with_wrong_gen(doc),Fault,'expected')
    ambiguous=batch(base,[dict(op='canon',id='t',chosen=False)],'21:00')
    result['same_version_unsettled']=q(ambiguous,'packet','handoff')['warnings']
    require(result['same_version_unsettled']==[dict(id='t',head=1,version=1,noCanon=True)],'unsettled')
    rejected('unsettled',lambda:evaluate(ambiguous))
    successor=batch(base,[dict(op='revise',id='t',body='A fresh, unexamined statement.')],'21:00')
    rejected('unexamined_active_change',lambda:evaluate(successor))
    blankroute=batch(base,[dict(op='revise',id='tag',links=[]),dict(op='repair',id='claim')],'21:00')
    rejected('vacuous_empty_route',lambda:evaluate(blankroute))
    bad=deepcopy(doc)
    next(r for r in bad['revisions'] if r['id']=='w' and r['version']==2)['facts']['reliance']='UNKNOWN'
    rejected('unknown_status',lambda:evaluate(bad))
    for key, target, change in [
        ('reversed_relation','photo',lambda r:r['links'][0].update(type='contradicts')),
        ('forwarding','photo',lambda r:r['links'][0].update(propagate=True)),
        ('new_day','t',lambda r:r['facts'].update(day='15 May 2026')),
        ('inverted_claim','claim',lambda r:r.update(body='Juniper was NOT recorded.')),
        ('hidden_dissent','dissent',lambda r:r.update(body='No objection.'))]:
        bad=deepcopy(base)
        change(next(r for r in bad['revisions'] if r['id']==target))
        require(_read_routes(bad)==_read_routes(base),'expected narrow kernel limit')
        rejected(key,lambda:evaluate(bad))
    unlocked=deepcopy(base)
    unlocked['locks']=[]
    rejected('missing_baseline',lambda:evaluate(unlocked))
    rolled=batch(doc,[dict(op='select',id='t',version=1),dict(op='select',id='w',version=1)],'21:00')
    require(not q(rolled,'packet','handoff')['warnings'] and len(q(rolled,'versions','w'))==2,'selection rollback')
    result['rollback']={'packetWarnings':0,'watchVersions':2,'qualification':'Reproduces a prior selection. No substantive reinstatement follows.'}
    result['repaired_board'] = cards(View(repin(doc)))
    require({r['id'] for r in result['repaired_board'] if r.get('repinned')}==set(ROUTES)|{'claim','handoff'}, 'repin flags')
    return result

def batch_with_wrong_gen(doc):
    from core.workspace import apply
    apply(doc,[dict(op='rename',name='wrong generation')],0)

def runone(doc, mask, fixed=False):
    rows=evaluate(doc)
    alive=[k for k,v in rows.items() if not v]
    # Independent of graph traversal: the formula in the opening contract.
    i,t,c,r,p,w,u=[x not in withdrawn(mask) for x in IDS]
    require(bool(alive)==(i and (t and (c or r) or p and w)),('translation',mask))
    pack=q(doc,'packet','handoff')
    ctx=q(doc,'review-context','handoff')
    require(pack['sha256']==ctx['packetSha256'],'unbound review context')
    check=check_packet(pack,against=doc)
    diff=q(doc,'diff',before=LOCK)
    diag=q(doc,'diagnostics')
    locked=q(doc,'packet','handoff',lock=LOCK)
    require(not locked['warnings'] and locked['output']['version']==1,'baseline changed')
    require(locked['inputs']==q(make_base(),'packet','handoff')['inputs'],'baseline closure changed')
    require(not any(r['id'] in ['dissent','weather','u'] for r in pack['inputs']),'outgoing boundary')
    require(set(r['id'] for r in pack['inputs'])==set('itcrpw')|set(ROUTES)|{'brief','claim'},'closure members')
    past=q(doc,'review-context','handoff',version=1)
    old_packet=q(doc,'packet','handoff',version=1)
    require(past['packetSha256']==old_packet['sha256'],'historical context bound to wrong packet')
    require(past['version']==1 and past['id']=='handoff' and past['generation']==doc['generation'],'historical scope')
    require(len(past['judgments'])==1,'lost dissent')
    j=past['judgments'][0]
    require(j==dict(id='dissent',version=1,subject='claim',subjectVersion=1,subjectHead=2 if fixed else 1,
                    outcome='Disagree',author='Lin · fictional reviewer',reason=DISSENT,noCanon=False,subjectNoCanon=False),'misbound review')
    for context in (past,ctx):
        require(digest({k:v for k,v in context.items() if k!='sha256'})==context['sha256'],'context digest')
    if fixed:
        check_packet(old_packet,against=doc)
        require({t['id'] for t in old_packet['warnings']}=={'t','w','field','photo','tag','claim','handoff'},'historical warnings')
    require(ctx['judgments']==([] if fixed else past['judgments']),'misbound dissent')
    warnings=sorted(set(withdrawn(mask))-{'u'}) if not fixed else []
    require(sorted(r['id'] for r in pack['warnings'])==warnings,'warning ids')
    require(all(r['head']==2 and r['version']==1 and not r['noCanon'] for r in pack['warnings']),'warning direction')
    require(set(r['id'] for r in diff)==set(withdrawn(mask))|(set(ROUTES)|{'claim','handoff'} if fixed else set()),'lock comparison')
    expected_edges={('dissent','claim','reviews')} if fixed else {
        (k,x,'uses') for k,v in rows.items() for x in v}
    if not u: expected_edges.add(('weather','u','uses'))
    require({(e['source'],e['to'],e['type']) for e in diag['direct']}==expected_edges,'diagnostic target')
    require(all(e['version']==1 and e['head']==2 and e['drift']==1 and not e['noCanon'] for e in diag['direct']),'diagnostic pins')
    require(diag['indirect']==(['claim','dissent','handoff'] if warnings else []),'indirect scope')
    edges=Counter(e['source'] for e in diag['direct'])
    if not fixed:
        expected=Counter({k:len(v) for k,v in rows.items()})
        expected['weather']=int(not u)
        require(edges==expected and ('claim' in diag['indirect'])==bool(warnings),('native diagnostics',mask))
    else:
        require(edges==Counter(dissent=1) and not alive,'repair control')
    return dict(mask=mask,repinned=fixed,workspace=doc,snapshot=digest(doc),packet=pack,context=ctx,
                historical=past if fixed else None,oldPacket=old_packet if fixed else None,check=check,diff=diff,diagnostics=diag,blocked=rows,alive=alive,
                baselinePacket=locked['sha256'])

def minimal_sets(options):
    return [x for x in options if not any(y!=x and x&y==y for y in options)]

def run(out,cache=None):
    base=make_base()
    generate(out)
    experiment=[runone(state(m,base),m) for m in range(128)]
    special=runone(repin(state(34,base)),34,True)
    negative=controls(base)
    cuts=minimal_sets([r['mask'] for r in experiment if not r['alive']])
    require(cuts==[1,18,28,34,44],'minimal cuts')
    counts=Counter(len(r['alive']) for r in experiment)
    for m,s in enumerate(experiment):
        s['minimal']=m in cuts
        options=[n for n in range(1,128) if (n&m)==n and experiment[m^n]['alive']]
        s['repairs']=minimal_sets(options) if not s['alive'] else []
        require(experiment[m^64]['alive']==s['alive'],'weather control')
        for bit in range(7):
            require(set(experiment[m|(1<<bit)]['alive']) <= set(s['alive']),'monotonicity')
    special.update(minimal=True,repairs=experiment[34]['repairs'])
    impacts={k:[n['id'] for n in q(base,'impact',k)] for k in IDS}
    paths={k:q(base,'why',k,target='handoff',reverse=True)['path'] for k in IDS}
    require(paths['u']==[] and 'weather' in impacts['u'] and set(impacts['t'])=={'photo','tag','claim','dissent','handoff'}, 'control exposure')
    edges=[(m,m|(1<<b),x) for m in range(128) for b,x in enumerate(IDS) if not m&(1<<b)]
    losses=Counter(x for m,n,x in edges if experiment[m]['alive'] and not experiment[n]['alive'])
    distinct=len({r['packet']['sha256'] for r in experiment})
    require(len(edges)==448 and sum(losses.values())==84 and distinct==65,'edge totals')
    summary=dict(edges=len(edges),losses={k:losses[k] for k in IDS},distinctPackets=distinct,checked=len(experiment), additionalRepin=1, cardinalities=dict(sorted(counts.items())),
                 supported=sum(bool(r['alive']) for r in experiment),minimalCuts=cuts,
                 recheck=sum(bool(r['packet']['warnings']) for r in experiment),
                 supportWithWarning=sum(bool(r['alive'] and r['packet']['warnings']) for r in experiment),
                 minimalRestorationPairs=sum(len(r['repairs']) for r in experiment),
                 impact=impacts, paths=paths)
    for m,name in [(0,'baseline'),(2,'clock'),(34,'Finch'),(128,'repinned')]:
        selected=(experiment+[special])[m]
        for key in ('packet','context','check','diagnostics','diff','historical','oldPacket'):
            if selected[key] is not None:
                put(out/(name+'.'+key+'.json'),selected[key])
    put(out/'controls.json',negative)
    put(out/'summary.json',summary)
    with (out/'trial.csv').open('w',encoding='utf-8',newline='') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow('mask support minimal_cut photo tag field claim handoff weather live repairs warnings direct indirect judgments sha256 packet_sha256 context_sha256'.split())
        for s in experiment:
            d=s['diagnostics']
            dr=Counter(e['source'] for e in d['direct'])
            wr.writerow([s['mask'],int(bool(s['alive'])),int(s['minimal']),*(dr[k] for k in (*ROUTES,'claim','handoff','weather')),
                ' '.join(s['alive']),' '.join(map(str,s['repairs'])),' '.join(r['id'] for r in s['packet']['warnings']),
                len(d['direct']),len(d['indirect']),len(s['context']['judgments']),s['snapshot'],s['packet']['sha256'],s['context']['sha256']])
    if cache:
        put(cache,dict(summary=summary,states=experiment+[special],controls=negative))
    print(json.dumps(summary,indent=2))
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'evidence')
    parser.add_argument('--cache',type=Path)
    args=parser.parse_args()
    run(args.out,args.cache)
