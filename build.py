"""Build a self-contained offline reader from an executed trial."""
import argparse, base64, json, tempfile
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
WEB=HERE/'web'
def binary(f):
    return base64.b64encode(f.read_bytes()).decode()
def text(f):
    return f.read_text(encoding='utf-8')
def build(cache,out):
    db=json.loads(text(cache))
    db['table']=text(HERE/'evidence/trial.csv')
    db['mutant']=json.loads(text(HERE/'emperor/receipt.json'))['family']['mutant']['misclassified_masks']
    db['guestRaw']=text(HERE/'lab/assessment.json')
    db['guestReason']=json.loads(db['guestRaw'])['revisions'][-1]['body']
    if len(db['states'])!=129 or not db['states'][128]['repinned']:
        raise ValueError('Trial cache incomplete')
    # Sorted keys match Lattice canonical JSON for this ASCII-keyed, integer-only fixture.
    data=json.dumps(db,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    fonts=''
    for family,filename,style,weight in [
        ('Plex','IBMPlexSans_400Regular','normal',400),
        ('Plex','IBMPlexSans_700Bold','normal',700),
        ('Fraunces','Fraunces_400Regular','normal',400),
        ('Fraunces','Fraunces_400Regular_Italic','italic',400)]:
        src=binary(WEB/(filename+'.ttf'))
        fonts+=f'@font-face{{font-family:{family};font-weight:{weight};font-style:{style};src:url(data:font/ttf;base64,{src}) format("truetype")}}\n'
    doc=text(WEB/'index.html')
    licenses='\n'.join(text(f) for f in sorted(WEB.glob('*.txt')))
    for key,value in [('/* DESIGN */',text(WEB/'style.css')),('/* FONTS */',fonts),('%%ART%%',binary(WEB/'Juniper.png')),
                      ('%%ARCHIVE%%',data),('/* ENGINE */',text(WEB/'app.js')),('/* READER */',text(WEB/'reader.js')),('%%SCREEN%%',binary(HERE/'lab/guest/review.png')),
                      ('%%LICENSES%%',licenses)]:
        if doc.count(key)!=1: raise RuntimeError(key)
        doc=doc.replace(key,value)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_bytes(doc.encode())
    print(out.name, len(doc.encode()),sha256(doc.encode()).hexdigest())
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,default=HERE/'Finch.html')
    ap.add_argument('--cache',type=Path,help='reuse a local trial cache')
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as d:
        cache=args.cache or Path(d)/'db.json'
        if not args.cache:
            from trial import run
            run(Path(d)/'evidence',cache)
            if (Path(d)/'evidence/trial.csv').read_bytes()!=(HERE/'evidence/trial.csv').read_bytes():
                raise SystemExit('Replayed trial rows differ')
        build(cache,args.out)
