"""Boot a disposable Tailorbird OS guest and return an assessed Finch workspace to the host."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from qvm import boot

LAB = Path(__file__).resolve().parent
ISO = '5b178fb25a585c72bb4ea0cff87d6b9310c54e753808ee01e460a12beb569533'
VM = 'c05a011e98166088c4f4abf418960685c88d48971a47ef99e694a7f58eff6fea'
COMMANDS = [
    ('cd /disks/FINCH', 1.0),
    ('run pins.hb finch.jsn =inspect --memory 250000000 --output row.csv', 4),
    ('run pins.hb finch.jsn =judge --memory 250000000 --output new.jsn', 4),
    ('cp new.jsn /notes/Lattice.json', 2),
    ('cp /notes/Lattice.json round.jsn', 2),
    ('ls', 1),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(test, reason):
    if not test:
        raise RuntimeError(reason)


def guest(repo, binary, work, out):
    need(sha((repo / 'tests/vm.py').read_bytes()) == VM, 'Unexpected Tailorbird test driver')
    need(sha((repo / 'tailorbird.iso').read_bytes()) == ISO, 'Unexpected OS image')
    case = LAB.parent / 'evidence/Finch.json'
    disk = work / 'transfer.raw'
    scale = float(os.environ.get('FINCH_WAIT_SCALE', '1'))
    need(1 <= scale <= 10, 'Use FINCH_WAIT_SCALE between 1 and 10')
    subprocess.run(['mkfs.fat', '-F', '16', '-n', 'FINCH', '-C', disk, '34000'],
                   check=True, capture_output=True)
    for path, dest in [(case, 'finch.jsn'), (binary, 'pins.hb')]:
        subprocess.run(['mcopy', '-i', disk, path, '::/' + dest], check=True)
    machine = boot(repo, work, disk)
    try:
        if not machine.until('ready after', 180 * scale):
            raise RuntimeError('Tailorbird did not start: ' + machine.log()[-1000:])
        time.sleep(2 * scale)
        machine.open('term')
        time.sleep(scale)
        for cmd, wait in COMMANDS:
            print(cmd, flush=True)
            machine.type(cmd + '\n')
            time.sleep(wait * scale)
        machine.picture().save(out / 'terminal.png')
        machine.open('lattice')
        time.sleep(5 * scale)
        machine.picture().save(out / 'workspace.png')
        machine.click(523, 213)  # Review, then the fifth record on a 1280 x 800 desktop.
        time.sleep(1.5 * scale)
        machine.click(339, 520)
        time.sleep(2 * scale)
        machine.move(158, 334)
        machine.picture().save(out / 'review.png')
        boot_log = machine.log().strip()
    finally:
        machine.end()

    def read(filename):
        return subprocess.run(['mtype', '-i', disk, '::/' + filename],
                              check=True, capture_output=True).stdout

    row, new, round_trip = map(read, ['row.csv', 'new.jsn', 'round.jsn'])
    need(row == b'34,1,1,1,0,0,0,0', 'Guest observation mismatch')
    need(new == round_trip == (LAB / 'assessment.json').read_bytes(), 'Guest and host bytes differ')
    need(read('finch.jsn') == case.read_bytes(), 'Input file changed')
    need(read('pins.hb') == binary.read_bytes(), 'Compiled receiver changed')
    report = dict(
        qemu=subprocess.check_output(['qemu-system-x86_64', '--version'], text=True).splitlines()[0],
        image_sha256=ISO, vm_helper_sha256=VM, hypervisor='TCG', guest='Tailorbird OS 1.1.0',
        firmware_sha256={p.name: sha(p.read_bytes()) for p in machine.firmware},
        machine='q35, max, 2 CPUs, 1280 MiB, UEFI, no NIC',
        serial_after_gate=boot_log.splitlines(), commands=[s for s, _ in COMMANDS],
        hb03_sha256=sha(binary.read_bytes()), case_sha256=sha(case.read_bytes()),
        row=row.decode(), assessment_bytes=len(new), assessment_sha256=sha(new),
        guest_file_equals_notes_copy_equals_host=True,
        review_png_sha256=sha((out / 'review.png').read_bytes()),
        scope='FAT import, two executions, returned file and byte comparison. Review image requires visual inspection.'
    )
    (out / 'guest.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
