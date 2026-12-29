"""Adapt the upstream test driver to a local QEMU monitor pipe and serial log."""
import os
from pathlib import Path
import select
import shutil
import subprocess
import sys
import time


def boot(repo, work, disk):
    sys.path.insert(0, str(repo / 'tests'))
    os.environ['OUT'] = str(work)
    import vm

    class Machine(vm.VM):
        # Reuse the upstream driver for mouse, keyboard, framebuffer and boot log.
        def __init__(self):
            if os.environ.get('OVMF'):
                code = Path(os.environ['OVMF'])
                var = code.with_name('OVMF_VARS_4M.fd')
            else:
                code, var = map(Path, vm.firmware())
            self.firmware = (code, var)
            self.name = str(work / 'finch')
            self.serial = self.name + '.log'
            shutil.copyfile(var, self.name + '.vars')
            self.x, self.y = 640, 400
            args = [
                'qemu-system-x86_64', '-machine', 'q35', '-m', '1280', '-smp', '2',
                '-accel', 'tcg,thread=multi', '-cpu', 'max',
                '-drive', f'if=pflash,format=raw,readonly=on,file={code}',
                '-drive', f'if=pflash,format=raw,file={self.name}.vars',
                '-display', 'none', '-vga', 'std', '-serial', f'file:{self.serial}',
                '-monitor', 'stdio', '-no-reboot', '-nic', 'none',
                '-drive', f'format=raw,file={repo}/tailorbird.iso,if=none,id=d0,snapshot=on',
                '-device', 'virtio-blk-pci,drive=d0,bootindex=0',
                '-drive', f'file={disk},format=raw,if=virtio',
            ]
            self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            try:
                self.said()
            except BaseException:
                self.end()
                raise

        def said(self):
            result = bytearray()
            stop = time.monotonic() + 30
            while not result.endswith(b'(qemu) '):
                left = stop - time.monotonic()
                if left <= 0 or not select.select([self.p.stdout], [], [], left)[0]:
                    raise TimeoutError('No QEMU monitor prompt')
                chunk = os.read(self.p.stdout.fileno(), 65536)
                if not chunk:
                    raise RuntimeError('QEMU monitor closed')
                result.extend(chunk)
            return result.decode(errors='replace')

        def do(self, command):
            self.p.stdin.write(command.encode() + b'\n')
            self.p.stdin.flush()
            return self.said()

        def end(self):
            if not self.on():
                return
            try:
                self.p.stdin.write(b'quit\n')
                self.p.stdin.flush()
                self.p.wait(10)
            except (BrokenPipeError, subprocess.TimeoutExpired):
                self.p.kill()
                self.p.wait()

    return Machine()
