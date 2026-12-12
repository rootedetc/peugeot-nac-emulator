"""Gated stock boot. Verify the unit's own exported CarPlay interface."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from carplay_s1_witness import BUS_NAME, UNIT, gate_check
from qemu_slots import port_for
from stock_full_boot import FW, ROOT


def owned(text):
    lines = text.splitlines()
    probe = [line for line in lines if line.startswith('CPS3_')]
    return bool(
        re.fullmatch(
            r'CPS3_BEGIN\nCPS3_PID main=([1-9]\d*) owner=\1 mapped=1 iface=1\n'
            r'CPS3_BUS first=(:\d+\.\d+) last=\2\nCPS3_DONE\n'
            r'(CPS3_JOURNAL_LINES n=\d+\n)?'
            r'(CPS3_JOURNAL .*\n)*'
            r'(CPS3_PROC state=\S* wchan=\S* bus_fd=[01]\n)?',
            '\n'.join(probe) + '\n')
        and f'NAC_FULLOS_UNIT unit={UNIT} active=active sub=running' in lines
        and f'NAC_FULLOS_NAME name={BUS_NAME} owner=1' in lines
        and 'NAC_FULLOS_CARPLAY_DIRECT' not in text)


def rootfs_hash():
    digest = hashlib.sha256()
    with (FW / 'emulator/images/rootfs-sd.img').open('rb') as image:
        for chunk in iter(lambda: image.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    out = parser.parse_args().out.resolve()
    ok, reason = gate_check()
    if not ok:
        parser.error(reason)
    before = rootfs_hash()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'rootfs-before.txt').write_text(before + '\n')
    try:
        boot = subprocess.run(
            [sys.executable, 'tools/stock_full_boot.py', '--with-display',
             '--stream-port', str(port_for('hmi')), '--timeout', '600',
             '--evidence', str(out / 'boot')],
            cwd=ROOT, env=dict(os.environ, NAC_FULLOS_CARPLAY_UNIT='1',
                               NAC_FULLOS_CARPLAY_S3='1', NAC_QEMU_SNAPSHOT='on'))
    finally:
        after = rootfs_hash()
        (out / 'rootfs-after.txt').write_text(after + '\n')
    console = out / 'boot/console.txt'
    verified = console.is_file() and owned(console.read_text(errors='replace'))
    passed = verified and before == after and boot.returncode == 0
    summary = {'pass': passed, 'owned_interface': verified, 'boot_rc': boot.returncode,
               'rootfs_sha_match': before == after, 'vehicle_tested': False,
               'installable': False, 'installability_verified': False}
    report = json.dumps(summary, indent=2)
    (out / 'summary.json').write_text(report + '\n')
    print(report)
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
