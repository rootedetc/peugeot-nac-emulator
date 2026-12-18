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
            r'CPS3_BEGIN\n'
            r'(?:CPS3_AEC_IDS ids=(?:\d+(?: \d+)*)?\n'
            r'(?:CPS3_AEC_LAUNCH app_id=\d+ rc=\d+\n)?)?'
            r'CPS3_PID main=([1-9]\d*) owner=\1 mapped=1 iface=1\n'
            r'CPS3_BUS first=(:\d+\.\d+) last=\2\nCPS3_DONE\n'
            r'(CPS3_JOURNAL_LINES n=\d+\n)?'
            r'(CPS3_JOURNAL .*\n)*'
            r'(?:CPS3_AEC_MGT .*\n)*'
            r'(CPS3_PROC state=\S* wchan=\S* bus_fd=[01]\n)?'
            r'(?:CPS3_(?:AEC_(?:MGT|APPS|IFACE)|FD) .*\n)*'
            # Stage discriminators appended by carplay-s3.sh: which modules
            # the app process actually mapped, its cmdline/threads/QML fds,
            # the drop-in environment it received, the QML tree presence and
            # the bounded DLT tail. Evidence only; they never change the
            # owned() verdict.
            r'(?:CPS3_MAP .*\n)*'
            r'(CPS3_CMDLINE .*\n)?'
            r'(CPS3_THREADS n=\d+\n)?'
            r'(?:CPS3_THREAD .*\n)*'
            r'(CPS3_QMLFD n=\d+\n)?'
            r'(?:CPS3_ENV .*\n)*'
            r'(CPS3_QMLDIR .*\n)?'
            r'(CPS3_DLT_DIR .*\n)?'
            r'(CPS3_DLT_FILE .*\n)?'
            r'(?:CPS3_DLT .*\n)*'
            r'(CPS3_BUSCONN pid=\S* connected=[01] unique=\S*\n)?'
            r'(?:CPS3_TRACE .*\n)*'
            # Shipped-Dipo witness appended after the spy trace: the unit's own
            # state and whether the shipped CEDC bus name is currently owned.
            # Evidence only; never part of the owned() verdict.
            r'(CPS3_DIPO unit=\S+ state=\S+ sub=\S+\n)?'
            r'(CPS3_CEDC name=\S+ owner=[01] unique=\S*\n)?',
            '\n'.join(probe) + '\n')
        and f'NAC_FULLOS_UNIT unit={UNIT} active=active sub=running' in lines
        and f'NAC_FULLOS_NAME name={BUS_NAME} owner=1' in lines
        and 'NAC_FULLOS_CARPLAY_DIRECT' not in text)


# NAC_CARPLAY_DIPO_* markers from the opt-in seed (nac-carplay-dipo.service,
# emulator-rt/guest/carplay-dipo-seed.sh). Evidence only: they never change
# the owned() verdict, they record whether the availability-gate seed ran and
# what it reported, so an owned/unowned result stays attributable.
DIPO_KEY = 'ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000'
DIPO_APP = 'ovip-sys-conn-carplay'
DIPO_OK_RE = re.compile(
    r'^NAC_CARPLAY_DIPO_DONE ok=1 app=(\S+) key=(\S+) value=(\S+)$')
DIPO_STOP_RE = re.compile(r'^NAC_CARPLAY_DIPO_STOP reason=(\S+)')
DIPO_STAGE_RE = re.compile(r'^NAC_CARPLAY_DIPO_RCT_STAGE app=(\S+) .*copies=(\d+)')
DIPO_PAS_RE = re.compile(r'^NAC_CARPLAY_DIPO_PAS .*owned=([01])$')


def dipo_view(console_text: str) -> dict:
    """Parse the NAC_CARPLAY_DIPO_* markers out of the console (or {})."""
    out = {'begin_seen': False, 'ok': None, 'stop_reason': None,
           'rct_copies': None, 'pas_owned': None, 'key': None,
           'value': None, 'app': None}
    for raw in console_text.splitlines():
        line = raw.strip()
        if line == 'NAC_CARPLAY_DIPO_BEGIN' or line.startswith(
                'NAC_CARPLAY_DIPO_BEGIN '):
            out['begin_seen'] = True
            continue
        m = DIPO_OK_RE.match(line)
        if m:
            out.update(app=m.group(1), key=m.group(2), value=m.group(3),
                       ok=True)
            continue
        m = DIPO_STOP_RE.match(line)
        if m:
            out['stop_reason'] = m.group(1)
            continue
        m = DIPO_STAGE_RE.match(line)
        if m:
            out['app'] = out['app'] or m.group(1)
            out['rct_copies'] = int(m.group(2))
            continue
        m = DIPO_PAS_RE.match(line)
        if m:
            out['pas_owned'] = m.group(1) == '1'
    return out


def dipo_armed(env: dict = None) -> bool:
    """Whether this run armed the opt-in DIPO seed (NAC_FULLOS_CARPLAY_DIPO)."""
    return (os.environ if env is None else env).get(
        'NAC_FULLOS_CARPLAY_DIPO') == '1'


# Shipped Dipo service / CEDC bus name. The S3 lane wires this unit in
# (Wants/After= from the CarPlay unit's own drop-in) and its overlay drop-in
# only clears the hardware-only Requires= edges; the unit and its bus name
# are the firmware's. These two markers are read-only evidence: the unit's
# own ActiveState/SubState and a GetNameOwner on the shipped name.
DIPO_SERVICE = 'oip-pi-dipo.service'
CEDC_BUS_NAME = 'com.contiautomotive.cedc'
DIPO_SERVICE_RE = re.compile(
    r'^CPS3_DIPO unit=(\S+) state=(\S+) sub=(\S+)$')
CEDC_RE = re.compile(r'^CPS3_CEDC name=(\S+) owner=([01]) unique=(\S*)$')


def dipo_service_view(console_text: str) -> dict:
    """Parse the CPS3_DIPO/CPS3_CEDC markers out of the console.

    Every field is None unless its marker was seen: a lane that never packed
    the S3 probe must not read as "unit started but name unowned".
    """
    out = {'unit': None, 'state': None, 'sub': None,
           'cedc_name': None, 'cedc_owned': None, 'cedc_unique': None}
    for raw in console_text.splitlines():
        line = raw.strip()
        m = DIPO_SERVICE_RE.match(line)
        if m:
            out.update(unit=m.group(1), state=m.group(2), sub=m.group(3))
            continue
        m = CEDC_RE.match(line)
        if m:
            out.update(cedc_name=m.group(1), cedc_owned=m.group(2) == '1',
                       cedc_unique=m.group(3))
    return out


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
    print('CPS3_DIPO armed=%s key=%s (opt-in via NAC_FULLOS_CARPLAY_DIPO=1; '
          'seeds %s=01 through the real PCL client before '
          '%s starts)' % (dipo_armed(), DIPO_KEY, DIPO_KEY, UNIT),
          flush=True)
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
    dipo = dipo_view(console.read_text(errors='replace')) if console.is_file() \
        else dipo_view('')
    dipo_service = dipo_service_view(
        console.read_text(errors='replace')) if console.is_file() \
        else dipo_service_view('')
    passed = verified and before == after and boot.returncode == 0
    summary = {'pass': passed, 'owned_interface': verified, 'boot_rc': boot.returncode,
               'rootfs_sha_match': before == after, 'vehicle_tested': False,
               'installable': False, 'installability_verified': False,
               'dipo_seed': dict(dipo, armed=dipo_armed(),
                                 key=dipo['key'] or DIPO_KEY),
               'dipo_service': dipo_service}
    report = json.dumps(summary, indent=2)
    (out / 'summary.json').write_text(report + '\n')
    print(report)
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
