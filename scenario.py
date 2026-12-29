"""Versioned fictional case. Uses the pinned upstream Lattice write model."""
from pathlib import Path
import argparse, os, sys
ROOT = Path(__file__).resolve().parent
LATTICE = Path(os.environ.get('LATTICE_ROOT', ROOT.parent / 'refs' / 'Lattice')).resolve()
if not (LATTICE/'core/workspace.py').exists():
    raise SystemExit("Set LATTICE_ROOT to a built checkout of KirtusJ/Lattice (see README).")
sys.path.insert(0, str(LATTICE))
from core.document import blank, encoded, digest, validate
from core.workspace import apply
from core.query import query

IDS = 'itcrpwu'
DAY = '14 May 2026'
TITLE = 'Finch · Reed Point'
CLAIM = 'Juniper was recorded at Reed Point before noon on 14 May 2026.'
RECORDS = {
    'i': ('Band registry', 'RP-17', 'Registry row 17 assigns band F17 to Juniper on 14 May. Both the printed code and radio tag resolve to F17.', 'The archive found a possible duplicate issue of F17. Identity is unconfirmed.'),
    't': ('Station clock', 'SYNC-8', 'Station S supplies the time on camera C4 and reader R6. The morning check bounds error to 1 minute through noon.', 'SYNC-8 belongs to another station. Neither electronic time has a valid error bound.'),
    'c': ('Camera frame', 'C4-281', 'Frame 281 at Reed Point shows band F17. The station stamp reads 11:42 local on 14 May.', 'The original frame is unavailable for inspection. The transcription alone is out of scope.'),
    'r': ('Tag reader', 'R6-093', 'Reed Point reader R6 logged F17 at 11:43 local station time on 14 May.', 'The reader log cannot be tied to Reed Point. Remove this observation from the case.'),
    'p': ('Field notebook', 'FN-12', 'At Reed Point on 14 May, observer Lin read F17 through a scope at 11:47 local by watch W2.', 'The page has no reliable date. This observation cannot establish the day.'),
    'w': ('Watch check', 'W2-14', 'A separate time check bounds watch W2 error to 2 minutes through noon on 14 May. It did not use station S.', 'The check was made on a different watch. W2 has no reliable bound for that day.'),
    'u': ('Weather log', 'WX-4', 'The morning was overcast. Weather is cited by the site note only.', 'The weather entry belongs to another day. This does not affect any sighting route.')
}
ROUTES = {'photo':('Photograph', 'itc', 'The latest possible time in the frame is 11:43.'),
          'tag':('Radio tag', 'itr', 'The latest possible time in the reader log is 11:44.'),
          'field':('Field note', 'ipw', 'The latest possible time in the notebook is 11:49.')}
DISSENT = 'I disagree with counting the two electronic timestamps as independent checks. Both use station S. Check the watch and band registry separately.'
LOCK = 'First reading'

def put(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(obj))

def batch(doc, changes, stamp):
    # Deterministic synthetic record times. They are not execution timestamps.
    return apply(doc, changes, doc['generation'], clock=lambda: f'2026-05-14T{stamp}:00Z')[0]

def make_base():
    edits = []
    def new(k, title, body, kind='Observation', deps=(), **kwargs):
        edits.append(dict(op='create', id=k, title=title, body=body, kind=kind, role='Active',
                          author='Finch · synthetic', links=[dict(to=x, type='uses') for x in deps], **kwargs))
    new('brief', 'Review the noon record', 'The archive editor owns publication. Fictional training material only.', 'Protocol',
        rules=dict(use=['Check each exact reference and consult review context before a handoff.'],
                   avoid=['Never treat a clean packet or a surviving route as authority to publish.']))
    for k,(name, ref, body, _) in RECORDS.items():
        new(k, name, body, facts=dict(ref=ref, reliance='ACTIVE', site='Reed Point', day=DAY))
    for k,(title, deps, body) in ROUTES.items():
        new(k, title, body, 'Work item', deps, facts=dict(status='Done', owner='Archive', rule='all'))
    new('weather', 'Site note', 'Overcast at the point.', 'Note', ['u'])
    new('claim', 'The noon record', CLAIM, 'Work item', list(ROUTES), facts=dict(status='In review',owner='Reviewer',rule='any'))
    new('handoff', 'Send to archive editor', 'Hold for assessment. Inspect all three routes, objections and changes.', 'Work item',
        ['claim','brief'], facts=dict(status='To do',owner='Editor'))
    edits.append(dict(op='create', id='dissent', title='A shared time source', kind='Assessment', role='Active',
        body=DISSENT, author='Lin · fictional reviewer', links=[dict(to='claim', version=1, type='reviews')],
        components=[dict(type='lattice/review/v1',subject='claim',version=1,outcome='Disagree')]))
    edits.append(dict(op='lock', name=LOCK))
    return batch(blank(TITLE), edits, '19:30')

def withdrawn(mask):
    if type(mask) is not int or not 0 <= mask <= 127:
        raise ValueError('Expected withdrawal mask 0..127')
    return [k for j,k in enumerate(IDS) if mask & (1<<j)]

def state(mask, base=None):
    """Parallel counterfactuals sharing a frozen baseline. Same mask, same bytes."""
    doc = base if base is not None else make_base()
    changes=[]
    for k in withdrawn(mask):
        name, ref, _, reason = RECORDS[k]
        changes.append(dict(op='revise', id=k, title=name+' · withdrawn', body=reason,
                            author='Archive · synthetic', facts=dict(ref=ref, reliance='WITHDRAWN', site='Reed Point', day=DAY)))
    return batch(doc,changes,'20:00') if changes else doc

def repin(doc):
    return batch(doc, [dict(op='repair',id=k,author='Mechanical update') for k in (*ROUTES,'claim','handoff')], '20:10')

def q(doc, name, key=None, **extra):
    return query(doc, dict(query=name, **({'id':key} if key else {}), **extra))

def generate(out, states=None):
    base=make_base()
    for m, name in [(0,'baseline'),(2,'clock'),(34,'Finch')]:
        put(out/(name+'.json'), state(m,base))
    put(out/'repinned.json',repin(state(34,base)))
    if states:
        for m in range(128):
            put(states/f'{m:03d}.json',state(m,base))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,default=ROOT/'evidence')
    ap.add_argument('--states',type=Path)
    a=ap.parse_args()
    generate(a.out,a.states)
