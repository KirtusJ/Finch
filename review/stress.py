"""Deterministic branch and rollback stress for F2. No distributional claim."""
import sys, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from test_history import batch, state, pair, repin, oracle, LOCK, expect, encoded, inspect_packet, TemporaryDirectory

def trial(seed):
    rng=random.Random(seed)
    doc=repin(state(34))
    edits=[]
    for n in range(16):
        op=rng.choice(['title','edit','detach','roll','pending','retarget'])
        if op=='title':
            step=dict(op='revise',id='handoff',base=rng.choice([1,2]),title=f'Copy {n}')
        elif op=='roll':
            step=dict(op='select',id=rng.choice(['claim','handoff']),version=rng.randint(1,2))
        elif op=='pending':
            step=dict(op='canon',id=rng.choice(['claim','dissent']),chosen=rng.choice([True,False]))
        elif op=='detach':
            step=dict(op='revise',id='dissent',body=f'Unbound {n}',components=[])
        else:
            v=1 if op=='edit' else 2
            step=dict(op='revise',id='dissent',author=f'Editor {n}',body=f'Reason {n}',
                      components=[dict(type='lattice/review/v1',subject='claim',version=v,
                                 outcome=rng.choice(['Disagree','Revisit','Reviewed']))],
                      links=[dict(to='claim',version=v,type='reviews')])
            if rng.randrange(2): step['base']=1
        edits.append(step)
    return batch(doc,edits,'22:00')

if __name__=='__main__':
    total=0
    with TemporaryDirectory() as f:
        file=Path(f)/'packet.json'
        for seed in range(64):
            doc=trial(seed)
            for lock in (None,LOCK):
                a=pair(doc,'handoff',lock=lock)
                file.write_bytes(encoded(a))
                got=inspect_packet(file)['history']
                expect(got==oracle(doc,'handoff',lock),(seed,lock))
                total+=len(got)
    print('PASS · 64 seeds × 16 edit operations × live and saved views · 128 one-file checks ·',total,'history rows')
