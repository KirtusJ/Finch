"""Offline Finch replay. Default uses Python alone. Optional steps require the pinned tools."""
from pathlib import Path
from hashlib import sha256
import argparse, os, subprocess, sys, tempfile

HERE=Path(__file__).resolve().parent
def run(*args,cwd=HERE):
    print('→', ' '.join(map(str,args)), flush=True)
    subprocess.run(args,cwd=cwd,check=True)

def py(*args,cwd=HERE):
    run(sys.executable,'-B',*args,cwd=cwd)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--desktop',action='store_true',help='run desktop Lattice, its selected upstream tests and a clean HTML rebuild')
    ap.add_argument('--lean',action='store_true',help='compile and check proof artifacts')
    ap.add_argument('--browser',action='store_true',help='test offline browser views and Lattice integration, implies desktop')
    ap.add_argument('--family',type=Path,help='parent folder of Emperor, Splendida and Canary source trees')
    ap.add_argument('--receiver',action='store_true',help='hosted Tailorbird engine and Splendida invariant replay')
    ap.add_argument('--guest',type=Path,help='also boot Tailorbird in QEMU, writing into a new folder')
    a=ap.parse_args()
    native=a.desktop or a.browser
    manifest=HERE/'SHA256SUMS'
    if manifest.exists():
        for line in manifest.read_text('utf-8').splitlines():
            expected,path=line.split('  ',1)
            target=(HERE/path).resolve()
            if not target.is_relative_to(HERE) or sha256(target.read_bytes()).hexdigest()!=expected:
                raise SystemExit('Manifest mismatch at '+path)
        print('PASS · package member hashes match SHA256SUMS',flush=True)
    py('check.py',*(['--native'] if native else []))
    py('emperor/test_replay.py','-v')
    if a.family:py('emperor/replay.py','--family',a.family.resolve())
    else:py('emperor/replay.py')
    if a.lean:run('bash','proof/check.sh')
    if native:
        py('test_history.py',*(['--browser'] if a.browser else []))
        from scenario import LATTICE
        py('-m','unittest','test.test_first_light','test.test_handoff','test.test_judgments',
           'test.test_review_context','test.test_workspace',cwd=LATTICE)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'Finch.html'
            py('build.py','--out',out)
            if out.read_bytes()!=(HERE/'Finch.html').read_bytes():
                raise SystemExit('Rebuilt HTML differs from the packaged version')
            print('PASS · native rebuild matches packaged HTML byte for byte',flush=True)
    if a.browser:
        py('test_reader.py')
        py('test_browser.py')
    if a.guest:
        if a.guest.exists(): raise SystemExit('Guest output folder must be new')
        py('lab/replay.py','--guest',a.guest.resolve())
    elif a.receiver:py('lab/replay.py','--native')
    print('PASS · requested replay steps completed',flush=True)

if __name__=='__main__':main()
