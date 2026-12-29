"""F2 re-attack. Synthetic inputs only. Run with a built Lattice checkout."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, os, subprocess, sys
from scenario import batch, state, repin, make_base, validate, encoded, q, DISSENT, LOCK, ROOT, digest
from finch import pair, verify, readout
from inspect_packet import inspect_packet
from check import expect, expect_failure
from core.workspace import RevisionView
from core.review import judgments


def controls():
    base = make_base()
    revised = batch(base, [dict(op='revise', id='dissent', author='Assistant editor',
                     body='Read the file.', components=[dict(type='lattice/review/v1',
                     subject='claim', version=1, outcome='Reviewed')])], '20:15')
    def title(doc):
        return batch(doc, [dict(op='revise', id='handoff',
                     title='Send to archive editor (copy)')], '20:20')
    no = deepcopy(base)
    no['revisions'] = [r for r in no['revisions'] if r['id'] != 'dissent']
    for v in [no, *no['locks']]:
        del v['heads']['dissent']
    fork = batch(base, [
        dict(op='revise', id='handoff', links=[dict(to='weather')]),
        dict(op='revise', id='handoff', base=1, title='Sibling'),
        dict(op='create', id='later', kind='Assessment', title='Weather objection',
             author='Reed', body='Overcast is disputed.',
             links=[dict(to='weather', type='reviews')],
             components=[dict(type='lattice/review/v1', subject='weather', version=1, outcome='Revisit')])
    ], '21:12')
    hostile = batch(base,[dict(op='revise',id='dissent',body='<img src=x onerror=alert(1)>')],'21:10')
    return dict(grandparent=title(repin(state(34))), superseded=title(revised),
                missing=state(34,validate(no)), original=state(34), fork=fork, hostile=hostile,
                rollback=batch(state(34),[dict(op='select',id=k,version=1) for k in ('t','w')],'21:00'))


def oracle(doc, output, lock):
    # Different traversal. Ask the Lattice mesh for every individual closure,
    # then project each candidate review as its own selected head.
    view = RevisionView(doc, lock)
    refs = set()
    for key, version in view.index:
        if key == output:
            refs.update((r['id'],r['version']) for r in view.trace(key,version))
    actual = q(doc,'review-context',output,**({'lock':lock} if lock else {}))
    current = {(j['id'],j['version']) for j in actual['judgments']}
    rows = []
    for (k,v),r in view.index.items():
        if r['kind'] != 'Assessment':
            continue
        view.heads = {**doc['heads'], k:v}
        view.state = {**view.state, "heads":view.heads}
        for j in judgments(view, refs):
            if (j['id'],j['version']) == (k,v):
                rows.append(dict(id=k,version=v,subject=j['subject'],subjectVersion=j['subjectVersion'],
                                 outcome=j['outcome'],author=j['author'],reason=j['reason'],
                                 unsettled=j['noCanon'] or j['subjectNoCanon'],inContext=(k,v) in current))
    return rows


def run(browser=False):
    docs = controls()
    packets = {k:pair(v,'handoff') for k,v in docs.items()}
    for k in ['grandparent','superseded']:
        a = packets[k]
        expect(DISSENT.encode() not in encoded([a['current'],a['comparison']]),k)
        expect(a['history'][0]['reason']==DISSENT and not a['history'][0]['inContext'],k)
        expect(DISSENT.encode() in readout(a),k)
    expect([j['outcome'] for j in packets['superseded']['history']]==['Disagree','Reviewed'],'supersession')
    expect([j['inContext'] for j in packets['fork']['history']]==[True,False],'sibling')
    expect(packets['missing']['current']['packet']==packets['original']['current']['packet'],'same raw')
    expect(packets['missing']['history']==[] and len(packets['original']['history'])==1,'deletion')
    expect(not packets['rollback']['current']['packet']['warnings'] and
           b'WITHDRAWN' in encoded(packets['rollback']['workspace']),'rollback')
    expect(b'<img src=x' not in readout(packets['hostile']),'unsafe markup')
    expect(pair(make_base(),'weather')['history']==[],'unrelated assessment')
    locked = pair(docs['fork'],'handoff',lock=LOCK)
    expect(locked['history'][-1]['inContext'] is False,'post-baseline')
    packets['locked']=locked
    deep=make_base()
    payload='boundary'
    for _ in range(29): payload=[payload]
    next(r for r in deep['revisions'] if r['id']=='weather')['payload']=payload
    packets['depth']=pair(deep,'handoff')
    print('PASS · grandparent, supersession, sibling-only citation, removal, rollback, hostile text, unrelated output, saved selection')
    bad=[]
    for key,value in [('reason','changed'),('author','copy editor'),('outcome','Reviewed'),
                      ('subjectVersion',2),('inContext',True),('unsettled',True),('version',7)]:
        x=deepcopy(packets['grandparent'])
        x['history'][0][key]=value
        bad.append(x)
    for rows in [[],packets['grandparent']['history']*2]:
        x=deepcopy(packets['grandparent'])
        x['history']=rows
        bad.append(x)
    x=deepcopy(packets['superseded'])
    x['current']['context']['judgments']=[]
    bad.append(x)
    with TemporaryDirectory() as temp:
        path=Path(temp)/'only.json'
        for a in packets.values():
            path.write_bytes(encoded(a))
            expect(inspect_packet(path)==a,'one-file reconstruction')
        for a in bad:
            path.write_bytes(encoded(a))
            expect_failure(lambda:inspect_packet(path))
        a=deepcopy(packets['grandparent'])
        a['workspace']['revisions'][0]['title']='Changed'
        path.write_bytes(encoded(a))
        expect_failure(lambda:inspect_packet(path))
        path.write_bytes(encoded(packets['missing']))
        expect(inspect_packet(path)['history']==[],'coherent substitute')
        expect_failure(lambda:inspect_packet(path,digest(docs['original'])))
        expect_failure(lambda:verify(packets['original'],path))
        path.unlink()
        cmd=[sys.executable,'-B',str(ROOT/'finch.py'),'packet',str(ROOT/'evidence/repinned.json'),'handoff',str(path)]
        expect(subprocess.run(cmd,capture_output=True).returncode==2 and not path.exists(),'opt-in')
        subprocess.run(cmd+['--include-workspace'],capture_output=True,check=True)
        expect(path.read_bytes()==(ROOT/'evidence/repinned.pair.json').read_bytes(),'CLI parity')
    print('PASS · 9 standalone reads including depth boundary, 11 mutations refused, disclosure guard and CLI export')
    print('LIMIT · coherent deletion passes self-check. Independent snapshot digest and original source each reject it.')
    if browser:
        from test_reader import generated, upstream, finch
        from playwright.sync_api import sync_playwright
        with sync_playwright() as api:
            b=api.chromium.launch(**({'executable_path':os.environ['CHROME']} if os.getenv('CHROME') else {}))
            page=b.new_page()
            page.goto((ROOT/'Finch.html').as_uri())
            page.click('nav [data-view=reader]')
            n=0
            for generator in (finch,generated,upstream):
                for probe in generator():
                    args=[probe.doc,probe.output,probe.lock]
                    expected=oracle(*args)
                    got=pair(probe.doc,probe.output,lock=probe.lock)['history']
                    js=page.evaluate('a=>window.finchHistory(...a)',args)
                    expect(got==expected==js,probe.label)
                    n+=1
            print('PASS ·',n,'history comparisons including repeated output selections · mesh oracle, CLI and JS')
            for i,a in enumerate([*packets.values(),*bad]):
                page.set_input_files('#json-file',dict(name=f'case-{i}.json',mimeType='application/json',buffer=encoded(a)))
                page.wait_for_function("""name=>document.querySelector('#filename').textContent===name ||
                  document.querySelector('#filename').textContent==='File not loaded'""",arg=f'case-{i}.json')
                if i<len(packets):
                    expect(page.locator('.archive-panel article').count()==len(a['history']),(i,page.inner_text('#read-error')))
                    for j in a['history']:
                        expect(j['reason'] in page.locator('.archive-panel').text_content(),i)
                    expect(not page.locator('.archive-panel img').count(),'markup')
                else:
                    expect(page.is_visible('#read-error') and not page.is_visible('#file-pane'),i)
            print('PASS · browser file picker showed all 9 histories and refused 10 inconsistent projections')
            b.close()

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--browser',action='store_true')
    run(ap.parse_args().browser)
