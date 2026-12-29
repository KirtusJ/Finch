"""Verify the experiment's stored rows without dependencies. --native also runs Lattice."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import argparse,csv,json,subprocess,sys,io,os
H=Path(__file__).resolve().parent
def read(p):return (H/p).read_bytes()
def obj(p):return json.loads(read(p))
def sha(data):return sha256(data).hexdigest()
def expect(pass_,why):
    if not pass_:raise RuntimeError(why)
def canonical(o):
    return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def readcsv(p):return list(csv.DictReader(io.StringIO(read(p).decode('utf8'))))
def confirm(rows):
    expect([int(r['mask']) for r in rows]==list(range(128)),'Missing, duplicate or unordered mask')
    return rows

def verify_rows():
    l=confirm(readcsv('evidence/trial.csv'))
    e=confirm(readcsv('emperor/outcomes.csv'))
    a=confirm(readcsv('proof/table.csv'))
    t=confirm(readcsv('lab/observed.csv'))
    b=readcsv('proof/repairs.csv')
    repair_map=defaultdict(list)
    for v in b: repair_map[int(v['mask'])].append(int(v['repair']))
    expect(len(b)==178,'repair row count')
    order='itcrpwu'
    routes={'photo':set('itc'),'tag':set('itr'),'field':set('ipw')}
    results=[]
    for m,row in enumerate(l):
        d={x for j,x in enumerate(order) if m&(1<<j)}
        live=[k for k,pins in routes.items() if not d&pins]
        results.append(bool(live))
        expect(row['live'].split()==live and row['support']==str(int(bool(live))),('route',m))
        expect(row['warnings'].split()==sorted(d-set('u')),('warning',m))
        expect(int(row['direct'])==sum(len(d&pins) for pins in routes.values())+int('u'in d),('direct',m))
        expect(int(row['indirect'])==(3 if d-set('u') else 0) and row['judgments']=='1',('indirect',m))
        expect(row['support']==a[m]['support']==e[m]['supported']==t[m]['support'],('support mismatch',m))
        expect(row['minimal_cut']==a[m]['minimal_cut']==e[m]['minimal_cut'],('cut mismatch',m))
        expect(all(row[k]==v for k,v in t[m].items()),('native row',m))
        expect(list(map(int,row['repairs'].split()))==repair_map[m],('repairs differ',m))
    for m,r in enumerate(l):
        small=[x for x in range(m) if x&m==x]
        minimal=not results[m] and all(results[x] for x in small)
        expect(str(int(minimal))==r['minimal_cut'],('cut definition',m))
        options=[x for x in range(1,128) if x&m==x and results[m^x]] if not results[m] else []
        expect(repair_map[m]==[x for x in options if not any(y<x and y&x==y for y in options)],('repair definition',m))
    summary=obj('evidence/summary.json')
    expect(sum(results)==summary['supported']==34,'support count')
    expect(len({r['packet_sha256'] for r in l})==summary['distinctPackets']==65,'packet identity count')
    expect(len({r['sha256'] for r in l})==128,'workspace identity count')
    expect(sum(1 for r in l if r['warnings'] and r['support']=='1')==summary['supportWithWarning']==32,'support with warnings')
    expect([int(r['mask']) for r in l if r['minimal_cut']=='1']==summary['minimalCuts']==[1,18,28,34,44],'cuts')
    expect([m for m in range(128) if len(l[m]['live'].split())==1]==obj('emperor/receipt.json')['family']['mutant']['misclassified_masks'],'mutant witness')
    for m,name in [(0,'baseline'),(2,'clock'),(34,'Finch'),(None,'repinned')]:
        d=read(f'evidence/{name}.json')
        pkt=obj(f'evidence/{name}.packet.json')
        ctx=obj(f'evidence/{name}.context.json')
        for part in [pkt,ctx]:
            expect(sha(canonical({k:v for k,v in part.items() if k!='sha256'}))==part['sha256'],'internal digest')
        expect(pkt['sha256']==ctx['packetSha256'],'context binding')
        if m is not None:
            expect([sha(d),pkt['sha256'],ctx['sha256']]==[l[m][k] for k in ['sha256','packet_sha256','context_sha256']],name)
    gr=obj('lab/guest/guest.json')
    expect(sha(read('lab/assessment.json'))==gr['assessment_sha256'] and gr['case_sha256']==l[34]['sha256'],'guest case')
    expect(sha(read('lab/guest/review.png'))==gr['review_png_sha256'],'guest capture')
    expect(gr['row']==','.join(t[34][k] for k in t[34] if k!='sha256'),'guest row')
    print('PASS · 128 ordered masks, four implementation tables, five minimal cuts, 178 restorations, 65 distinct packets')
    print('PASS · fixture receipts, guest case, returned file, screen capture and 22 one-route mutant errors')

def expect_failure(fn):
    try: fn()
    except ValueError:return
    raise RuntimeError('negative control was accepted')

def verify_native():
    import trial,finch
    from core.first_light import sample
    from scenario import q,repin,state,encoded,digest,batch
    with TemporaryDirectory() as work:
        out=Path(work)/'results'
        from contextlib import redirect_stdout
        with redirect_stdout(io.StringIO()):trial.run(out)
        for p in out.iterdir():
            expect(p.read_bytes()==read('evidence/'+p.name),('fresh Lattice run differs',p.name))
        doc=finch.read_source(H/'evidence/repinned.json')
        paired=finch.pair(doc,'handoff')
        expect(finch.verify(paired,H/'evidence/repinned.pair.json'),'pair binding')
        expect(finch.readout(paired)==read('evidence/paired-reader.html'),'reader mismatch')
        print('PASS · native Lattice across 128 states + extra re-pin, negative controls and paired handoff')
        # Transfer to upstream's own example without assigning field-study semantics.
        first=sample()
        f=finch.pair(first,'send')['current']
        expect([(x['id'],x['version'],x['head']) for x in f['packet']['warnings']]==[('room',1,2)],'First Light warning')
        expect([(x['subject'],x['outcome']) for x in f['context']['judgments']]==[('proof','Disagree')],'First Light objection')
        lock=finch.pair(first,'send',lock='Print proof')['current']
        expect(not lock['packet']['warnings'] and not lock['context']['judgments'],'baseline selection')
        guest=finch.read_source(H/'lab/assessment.json')
        compare=finch.pair(guest,'handoff')['current']
        expect([(x['subject'],x['subjectVersion'],x['outcome']) for x in compare['context']['judgments']]==[
            ('claim',1,'Disagree'),('claim',1,'Revisit')],'guest return')
        expect(guest['revisions'][:-1]==state(34)['revisions'] and guest['locks']==state(34)['locks'],'history')
        print('PASS · First Light live and locked views, guest assessment joined to exact claim in desktop Lattice')
        # Recheck the two distinct source snapshots with identical packet AND context.
        left,right=[finch.pair(state(m),'handoff') for m in [2,66]]
        expect(left['current']==right['current'] and left!=right,'same projection contrast')
        other=Path(work)/'pair'
        other.write_bytes(canonical(left))
        expect_failure(lambda:finch.verify(right,other))
        wrong=deepcopy(paired)
        wrong['comparison']['context']['judgments'][0]['subjectVersion']=2
        other.write_bytes(canonical(wrong))
        expect_failure(lambda:finch.verify(paired,other))
        expect_failure(lambda:finch.pair(first,'send',1))
        changed=deepcopy(doc)
        next(x for x in changed['revisions'] if x['id']=='claim' and x['version']==2)['body']='Reversed claim'
        expect_failure(lambda:trial.evaluate(changed))
        # A review can contain ordinary text that looks like markup.
        escaped=batch(first,[dict(op='revise',id='send',body='<script>untrusted</script>')],'21:30')
        wire=finch.readout(finch.pair(escaped,'send'))
        expect(b'<script>' not in wire and b'&lt;script&gt;' in wire,'unescaped record')
        # Inject wrong result fields in an isolated read. Stored data never changes.
        upstream=trial.q
        for variant in ['historical','reviewStatus','wrongTarget','wrongIndirect']:
            def altered(doc_,name,*args,**kw):
                res=upstream(doc_,name,*args,**kw)
                if name=='review-context' and kw.get('version')==1:
                    if variant=='historical':res['packetSha256']='0'*64
                    if variant=='reviewStatus':res['judgments'][0].update(outcome='Reviewed',subjectVersion=2)
                    res['sha256']=digest({k:v for k,v in res.items() if k!='sha256'})
                if name=='diagnostics':
                    if variant=='wrongTarget':res['direct'][0]['to']='weather'
                    if variant=='wrongIndirect':res['indirect']=['w']
                return res
            trial.q=altered
            try:expect_failure(lambda:trial.runone(doc,34,True))
            finally:trial.q=upstream
        print('PASS · wrong source, misbound history, altered judgment, repinned prose, changed diagnostic targets and safe record rendering')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--native',action='store_true')
    args=ap.parse_args()
    verify_rows()
    if args.native:verify_native()
