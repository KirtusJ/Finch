"""Offline browser and Lattice integration. Requires Playwright and built Lattice."""
from pathlib import Path
import sys,os,subprocess,json,csv,tempfile
from collections import Counter
from playwright.sync_api import sync_playwright, expect as check_ui
from scenario import ROOT,LATTICE,state,repin,q,digest,encoded,apply
from finch import pair,verify
from check import expect

def run(file):
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        options={}
        if os.environ.get('CHROME'): options['executable_path']=os.environ['CHROME']
        browser=p.chromium.launch(**options)
        page=browser.new_page(accept_downloads=True,viewport={'width':1360,'height':850})
        print('Chromium',browser.version)
        page.set_default_timeout(6000)
        errors=[]; external=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        page.on('request',lambda req:external.append(req.url) if req.url.startswith(('http:','https:')) else None)
        page.goto(file.resolve().as_uri())
        page.evaluate('document.fonts.ready')
        click=page.click
        def view(v):click('nav [data-view='+v+']')
        def save(css):
            with page.expect_download() as dl:click(css)
            return Path(dl.value.path()).read_bytes()
        def no_overflow():
            over=page.evaluate('document.documentElement.scrollWidth - innerWidth')
            expect(over<=1,('horizontal overflow',over,page.viewport_size))
        def cli(f,*args,ok=True):
            z=subprocess.run([sys.executable,str(LATTICE/'lattice'),'--db',str(f),*args],capture_output=True)
            expect(z.returncode==(0 if ok else 3),(args,z.returncode,z.stderr[:280]))
            return json.loads(z.stdout if ok else z.stderr)
        page.wait_for_selector('#wires path')
        expect(page.locator('#wires path').count()==12,'desktop links')
        for w in [320,360,390,540,541,735,736,768,910,911,1024,1280,1500]:
            page.set_viewport_size({'width':w,'height':850})
            for v in ('cases','review','reader','desk'):
                view(v);no_overflow()
            check_ui(page.locator("#wires path")).to_have_count(12 if w>735 else 9)
        print('PASS · 13 widths × 4 views, expected graph links and page width')
        click('[data-route=photo]');click('#detail [data-record=t]');click('#detail [data-toggle=t]')
        expect(page.evaluate('document.activeElement?.dataset?.toggle')=='t','nested source lost focus')
        page.keyboard.press('Space')
        expect(page.inner_text('#code')=='CASE 002','keyboard toggle')
        click('nav [data-act=method]');click('#detail [data-act=guest]')
        check_ui(page.locator("#detail img")).to_have_js_property("naturalWidth",1280)
        expect(save('[data-dl=guest]')==(ROOT/'lab/assessment.json').read_bytes(),'guest workspace')
        page.keyboard.press('Escape')
        view('cases')
        expect(save('[data-act=csv]')==(ROOT/'evidence/trial.csv').read_bytes(),'cases CSV')
        click('[data-filter="1"]')
        expect(page.locator('.sq:enabled').count()==22,'filter')
        click('[data-act=blind]')
        click('#detail summary')
        expect(save('[data-act=sample]')==(ROOT/'evidence/Finch.packet.json').read_bytes(),'sample')
        for n in range(3):click(f'[data-answer="{n}"]')
        expect('Correct' in page.inner_text('#reveal'),'paired exercise')
        sample=json.loads(save('[data-act=sampleResult]'))
        expect(sample['originalContext']['judgments'] and not sample['modifiedContext']['judgments'],'source pair')
        page.keyboard.press('Escape')
        click('[data-act=control]');click('#detail [data-case="2"]')
        expect(page.inner_text('#code')=='CASE 002','mutant link')
        view('review')
        page.select_option('#outcome','Disagree')
        click('[data-act=draft]')
        expect(page.input_value('#outcome')=='Disagree','choice overwritten')
        page.fill('#reason','\u0085\x1f')
        expect(page.is_disabled('[data-act=batch]'),'blank review')
        print('PASS · nested keyboard focus, method, external receiver, paired exercise, filters, control, review validation')
        view('reader')
        def upload(raw,bad=False):
            page.set_input_files('#json-file',{'name':'lattice.json','mimeType':'application/json','buffer':raw})
            check_ui(page.locator("#filename")).not_to_have_text("Opening file…")
            expect(page.is_visible('#read-error')==bad,('import',bad,page.inner_text('#read-error')))
            expect(page.is_visible('#file-pane')!=bad,'stale display after error')
        upload((ROOT/'evidence/repinned.json').read_bytes())
        click('#parent-review')
        expect('Disagree' in page.inner_text('#inspection') and page.input_value('#rev-pick')=='1','parent hint')
        page.select_option('#base-pick','0')
        expect('Citation warnings · 0' in page.inner_text('#inspection'),'lock')
        upload((ROOT/'evidence/repinned.packet.json').read_bytes())
        expect('Incoming reviews unknown' in page.inner_text('#inspection'),'packet scope')
        upload((ROOT/'evidence/repinned.pair.json').read_bytes())
        expect('Disagree' in page.inner_text('#inspection') and 'comparison' in page.inner_text('#inspection').lower(),'pair')
        upload((ROOT/'lab/assessment.json').read_bytes())
        expect('Revisit' in page.inner_text('#inspection'),'guest selection')
        z=state(34)
        next(r for r in z['revisions'] if r['id']=='dissent')['body']='<img src=x onerror=alert(1)>'
        upload(encoded(z))
        expect('<img src=x' in page.inner_text('#inspection') and page.locator('#inspection img').count()==0,'literal text')
        misplaced=pair(state(2),'handoff')
        misplaced['current']['context']['packetSha256']='0'*64
        upload(encoded(misplaced),True)
        upload(b'{}',True)
        upload(b'\xff',True)
        upload(b'x'*4194305,True)
        upload(b'{"format":"a","fo\\u0072mat":"b"}',True)
        expect('Duplicate' in page.inner_text('#read-error'),'escaped duplicate')
        z=state(34)
        next(r for r in z['revisions'] if r['id']=='dissent')['components'][0]['version']=1.0
        expect(not q(z,'review-context','handoff')['judgments'],'float binding in native')
        raw=encoded(z)
        for changed in (raw,raw.replace(b'"version":1.0',b'"version":1e0')):
            upload(changed,True)
            expect('decimal' in page.inner_text('#read-error'),'version type')
        upload((ROOT/'evidence/Finch.json').read_bytes())
        expect('Disagree' in page.inner_text('#inspection'),'recovery')
        click('#clear-file')
        expect(page.input_value('#rev-pick')=='2','restore example')
        print('PASS · workspace, parent comparison, baseline, packet, pair, guest and text rendering')
        print('PASS · bad context, invalid shape, invalid UTF-8, oversized file, duplicate key, decimal and exponential versions refused')
        page.reload()
        with (ROOT/'evidence/trial.csv').open() as f:rows=list(csv.DictReader(f))
        # Use all visible case controls, inspect the resulting DOM, and submit
        # each suggested review to the actual Lattice mutation model in memory.
        counts=Counter()
        samples={}
        for i in range(129):
            data=page.evaluate("""i=>{
                const get=s=>document.querySelector(s), arr=s=>[...document.querySelectorAll(s)];
                if(i<128) {
                    get('nav [data-view=cases]').click();
                    get('.sq[data-case="'+i+'"]').click();
                } else get('[data-state="128"]').click();
                const result={off:arr('button[aria-checked=false]').map(b=>b.dataset.toggle).sort(),
                    routes:arr('.route:not(.out)').map(b=>b.dataset.route),
                    targets:arr('#options button').map(b=>+b.dataset.sim),counts:arr('#footprint b').map(e=>+e.innerText),
                    pair:JSON.stringify(paired(state())),scope:state().mask};
                get('#finding button').click();
                if(!get('[data-act=batch]').disabled)throw Error('unexpected prefilled draft');
                get('[data-act=draft]').click(); result.batch=reviewBatch();
                get('nav [data-view=desk]').click();
                return result;
            }""", i)
            m=i if i<128 else 34
            doc=state(m) if i<128 else repin(state(34))
            row=rows[m]
            live=row['live'].split()
            expected=[m.bit_count(),int(row['direct']),int(row['indirect']),1] if i<128 else [7,1,0,0]
            expect(data['counts']==expected and data['scope']==m,('metrics',i))
            expect(data['routes']==live and data['off']==sorted(x for j,x in enumerate('itcrpwu') if m>>j&1),('display',i))
            opts=[n for n in range(128) if (bool(live)!=bool(rows[n]['live'])) and (n&m==(m if live else n))]
            best=[n for n in opts if not any(y!=n and ((y^m)&(n^m))==y^m for y in opts)]
            expect(sorted(data['targets'])==sorted(best),('minimal actions',i))
            counts['extra' if i==128 else 'loss' if live else 'restore']+=len(best)
            expect(data['pair'].encode()==encoded(pair(doc,'handoff')),('projected pair',i))
            edit=data['batch']
            expect(edit['snapshot']==digest(doc),('snapshot',i))
            revised,_=apply(doc,edit['changes'],edit['expected'])
            j=next(x for x in q(revised,'review-context','handoff')['judgments'] if x['id']=='desk-review')
            expect(j['subjectVersion']==doc['heads']['claim'] and j['outcome']=='Revisit',('judgment',i))
        print('PASS · 129 DOM states, 129 exact pairs and 129 applied review drafts')
        print('PASS · minimal actions',dict(counts))
        tmp=Path(tmp)
        for i,name in [(0,'baseline'),(2,'clock'),(34,'Finch'),(128,'repinned')]:
            click(f'[data-state="{i}"]')
            view('review')
            work=tmp/(name+'.json')
            for k in ('workspace','context','packet','pair','batch'):
                raw=save('[data-'+('act' if k=='batch' else 'dl')+'='+k+']')
                f=work if k=='workspace' else tmp/(name+'.'+k+'.json')
                f.write_bytes(raw)
                if k in ('workspace','context','packet'):expect(raw==(ROOT/'evidence'/f.name).read_bytes(),f.name)
                if k=='pair':verify(pair(json.loads(work.read_bytes()),'handoff'),f)
            review=tmp/(name+'.batch.json')
            if i==2:
                other=tmp/'same-generation.json'
                other.write_bytes(encoded(state(66)))
                cli(other,'apply',str(review),ok=False)
                expect(other.read_bytes()==encoded(state(66)),'wrong snapshot modified')
            cli(work,'apply',str(review))
            cli(work,'apply',str(review),ok=False)
            expect(any(x['id']=='desk-review' for x in cli(work,'review-context','handoff')['judgments']),name)
            view('desk')
        expect(not external and not errors,('browser errors or network',errors,external))
        print('PASS · four file round-trips via CLI, same-generation swap and duplicate apply rejected')
        print('PASS · no page errors or HTTP(S) requests observed during the exercise')
        browser.close()

if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'Finch.html')
