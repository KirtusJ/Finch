#!/usr/bin/env python3
"""Recheck recorded rows, optionally rerunning Tailorbird's engine and guest OS."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OBSERVED = HERE / 'observed.csv'
HEADER = 'mask,photo,tag,field,claim,handoff,weather,support,sha256'
SOURCE = {
    'lib/json.txt': 'd0c3baf5d714a574d754ce65c6ab3eaab340a4e6efef099345b9af9b3c56562b',
    'lib/lattice.txt': '6f8d0ca935d71f4ea03706e709b1aecbf19978ba226336a2bb6a385b2e7b776a',
    'lib/words.txt': 'df2192a2a6ccb852f2b1572700c436b86f289fe0c42ba4f0470452d920c2c838',
}
SPLENDIDA = 'c9b368408989d82c1dd9213853dc4a5cdfc00c15376409639b033878602eb122'
HUMBOLDT = 'c78645390d945f449e1641b918d857e2d8fd304234eccc57c333fe3386611294'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, why):
    if not condition:
        raise RuntimeError(why)


def compile_probe(repo, work):
    tool = shutil.which(os.environ.get('HUMBOLDT', 'humboldt'))
    need(tool, 'Set HUMBOLDT to the pinned Linux x86-64 compiler')
    need(sha(Path(tool).read_bytes()) == HUMBOLDT, 'Unexpected Humboldt executable')
    for name, digest in SOURCE.items():
        blob = (repo / name).read_bytes()
        need(sha(blob) == digest, f'Unexpected Tailorbird source: {name}')
        (work / Path(name).name).write_bytes(blob)
    source = work / 'pins.txt'
    binary = work / 'pins.hb'
    shutil.copyfile(HERE / 'pins.txt', source)
    subprocess.run([tool, 'make', source, '--output', binary], check=True, timeout=30, stdout=subprocess.DEVNULL)
    need(sha(binary.read_bytes()) == json.loads((HERE / 'guest/guest.json').read_bytes())['hb03_sha256'],
         'Compiled Humboldt differs from original guest input')
    return tool, binary


def native(repo, work, states, output):
    tool, binary = compile_probe(repo, work)

    def run(raw, action='inspect', status=0):
        result = subprocess.run([tool, 'run', binary, '-', '=' + action, '--memory', '250000000'],
                                input=raw, capture_output=True, timeout=30)
        need(result.returncode == status,
             f'Unexpected {action} status {result.returncode}, wanted {status}, {result.stderr[:200]!r}')
        return result.stdout

    if states is None:
        states = work / 'states'
        subprocess.run([sys.executable, '-B', ROOT / 'scenario.py', '--out', work / 'examples',
                        '--states', states], check=True)
    rows = [HEADER]
    examples = {0:'baseline', 2:'clock', 34:'Finch'}
    for mask in range(128):
        raw = (states / f'{mask:03d}.json').read_bytes()
        if mask in examples:
            need(raw == (ROOT / 'evidence' / (examples[mask]+'.json')).read_bytes(),
                 f'Unexpected published bytes for case {mask}')
        row = run(raw).decode('ascii')
        need(row.split(',')[0] == str(mask), f'Mask mismatch on document {mask}')
        rows.append(row + ',' + sha(raw))
    csv = ('\n'.join(rows)+'\n').encode('ascii')
    need(csv == OBSERVED.read_bytes(), 'Direct drifts, support or input digest mismatch')
    print('PASS 128 native observations match all recorded rows and workspace digests')
    main = (ROOT / 'evidence/Finch.json').read_bytes()
    assessment = run(main, 'judge')
    need(assessment == (HERE / 'assessment.json').read_bytes(), 'Assessment bytes differ')
    need(assessment == run(assessment, 'echo'), 'Assessment could not be read back')
    before, after = json.loads(main), json.loads(assessment)
    need(after['revisions'][:-1] == before['revisions'], 'Revision history changed')
    need(after['locks'] == before['locks'], 'Baseline changed')
    review = after['revisions'][-1]
    need(review['components'] == [{'type':'lattice/review/v1', 'subject':'claim', 'version':1, 'outcome':'Revisit'}],
         'Unexpected review subject or outcome')
    run((ROOT / 'evidence/clock.json').read_bytes(), 'judge', 10)
    repinned = (ROOT / 'evidence/repinned.json').read_bytes()
    need(sha(repinned) == '8811190278ddf3c1090b5c291923d1a37044d6d797d102f6f72bde412d404239', 'Unexpected re-pinned fixture')
    run(repinned, 'inspect', 2)
    need(run(repinned, 'repinned') == b'0,0,0,0,0,0', 'Repin control failed')
    print('PASS locked history, assessment, wrong-case refusal, and repin with zero drift on five handoff-related rows and no support')

    # Probe the receiver independently of the digest comparison.
    tests = [
        ('dangling target', 1, lambda d,r:r['photo',1]['links'][0].update(version=42)),
        ('changed source', 2, lambda d,r:r['photo',1]['links'][0].update(to='u')),
        ('changed relation', 2, lambda d,r:r['photo',1]['links'][0].update(type='reviews')),
        ('changed reliance', 13, lambda d,r:r['t',2]['facts'].update(reliance='ACTIVE')),
        ('changed claim rule', 15, lambda d,r:r['claim',1]['facts'].update(rule='all')),
        ('unsettled source', 11, lambda d,r:d.update(unsettled=['c'])),
        ('objection detached', 14, lambda d,r:r['dissent',1].update(links=[])),
        ('changed route rule', 16, lambda d,r:r['tag',1]['facts'].update(rule='any')),
        ('changed pin version', 3, lambda d,r:r['tag',1]['links'][1].update(version=2)),
        ('invalid generation', 1, lambda d,r:d.update(generation=-1)),
        ('changed claim prose', 0, lambda d,r:r['claim',1].update(body='The observer saw nothing.')),
        ('removed baseline', 0, lambda d,r:d.update(locks=[])),
    ]
    reference = run(main)
    for label, code, edit in tests:
        changed = copy.deepcopy(before)
        records = {(r['id'],r['version']):r for r in changed['revisions']}
        edit(changed, records)
        altered = json.dumps(changed, sort_keys=True, ensure_ascii=False, separators=(',',':')).encode()
        need(sha(altered) != sha(main), 'Mutation did not change the input digest')
        result = run(altered, status=code)
        if code:
            print(f'REJECT {label}, native status {code}')
        else:
            need(result == reference, f'Boundary probe changed the observation: {label}')
            print(f'LIMIT {label}, native row unchanged, different workspace digest')
    if output:
        from guest import guest
        output.mkdir(parents=True, exist_ok=True)
        guest(repo, binary, work, output.resolve())


def check_table(work):
    need(sha((HERE / 'vendor/Splendida/invariant.rs').read_bytes()) == SPLENDIDA,
         'Unexpected Splendida module')
    exe = work / 'finch'
    rustc = os.environ.get('RUSTC','rustc')
    subprocess.run([rustc,'--edition=2021','-O',HERE / 'check.rs','-o',exe], check=True)
    result = subprocess.check_output([exe, OBSERVED])
    need(result == (HERE / 'check.txt').read_bytes(), 'Unexpected invariant transcript')
    print(result.decode('utf-8'), end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native', action='store_true', help='recompile and run the OS document engine')
    parser.add_argument('--states', type=Path, help='use existing 000.json to 127.json instead of regenerating')
    parser.add_argument('--guest', type=Path, help='also boot QEMU, writing fresh receipts to this directory')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        if args.native or args.guest or args.states:
            repo = os.environ.get('TAILORBIRD_ROOT')
            need(repo, 'Set TAILORBIRD_ROOT to the pinned Tailorbird-OS checkout')
            native(Path(repo).resolve(), work, args.states, args.guest)
        check_table(work)
