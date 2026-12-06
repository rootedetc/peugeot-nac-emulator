#!/usr/bin/env python3
"""B6 / P5a witness: what does the SHIPPED CarPlayApplication do at its own
init gate, and what exactly does `isCarPlayAvailable()` read? (2026-12-06)

One gated boot. The stock guest entry (rt-start.sh) brings up the real service
stack (D-Bus, master, mocks, pers_admin_svc, HMI), then this witness types ONE
short command line that runs the packed guest probe:

    sh /tmp/nac/nac-carplay-init-probe.sh /tmp/nac-capp-init.log probe <settle>

The probe starts the shipped binary with its own unit environment and the
documented `-platform offscreen` substitution, plus one observation-only
preload (`libNacCappInit.so`, built by prepare_rt.py) that forwards every call
and logs:

    NAC_CAPP_PCL_INIT / NAC_CAPP_PCL_SIZE / NAC_CAPP_PCL_READ   (exact PCL bytes)
    NAC_CAPP_OPEN_QML                                            (.qml opens)

and reports from inside the guest: the app log (the shipped code prints its
own gate inputs), /proc/<pid>/maps, thread state, QML dirs, and an independent
read-only PCL readback of ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000.

No shipped byte is written; nothing is bind-mounted over a shipped path; the
shim only observes. vehicle_tested=false, installable=false.

Usage (needs an orchestrator GO slot):

    NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 \
        python3 tools/carplay_init_witness.py

Evidence: evidence/carplay-init-2026-12-06/<attempt>/console.log, block.txt,
summary.json.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / 'evidence/carplay-init-2026-12-06'
SETUP = 'NAC_RT_START_END'
END = 'CAPP_END'
PROBE = '/tmp/nac/nac-carplay-init-probe.sh'
PROBE_CMD = 'sh {probe} /tmp/nac-capp-init.log probe {settle}'


def read_text(path: Path) -> str:
    try:
        return path.read_text(errors='replace')
    except OSError:
        return ''


def host_class() -> dict:
    out = {'host_class': 'owner-mac', 'qemu': 'unknown'}
    try:
        r = subprocess.run(['qemu-system-arm', '--version'], capture_output=True,
                           text=True, timeout=20)
        m = re.search(r'version\s+([0-9.]+)', r.stdout)
        if m:
            out['qemu'] = m.group(1)
    except (OSError, subprocess.SubprocessError):
        pass
    out['machine'] = os.uname().machine
    out['host'] = os.uname().nodename
    return out


def start_driver(slot: int, run_dir: Path) -> subprocess.Popen:
    """One QEMU through the gate; stock guest entry, extra.cmd diagnostics.

    The driver's own stdout/stderr go to run_dir/driver.out (a pipe nobody
    drains would eventually block the driver mid-boot)."""
    env = dict(os.environ)
    env.update({
        'NAC_QEMU_SLOTS': os.environ.get('NAC_QEMU_SLOTS', '3'),
        'NAC_QEMU_SLOT_PREF': str(slot),
        'NAC_RT_SMP': os.environ.get('NAC_RT_SMP', '1'),
        'NAC_RT_STREAM_PARK': '0',
        'NAC_RT_PORT': str(5555 + 100 * (slot - 1)),
    })
    env.pop('NAC_GUEST_ENTRY', None)
    argv = ['sh', str(ROOT / 'tools/qemu_gate.sh'), sys.executable,
            str(ROOT / 'tools/qemu_rt3.py'), '--console-commands',
            '--run-dir', str(run_dir)]
    driver = (run_dir / 'driver.out').open('wb')
    return subprocess.Popen(argv, cwd=str(ROOT), env=env,
                            stdout=driver, stderr=subprocess.STDOUT)


def wait_for(pattern: str, path: Path, proc: subprocess.Popen,
             deadline: float) -> bool:
    while time.monotonic() < deadline:
        if pattern in read_text(path):
            return True
        if proc.poll() is not None and pattern not in read_text(path):
            return False
        time.sleep(5)
    return pattern in read_text(path)


def deliver(run_dir: Path, text: str) -> None:
    (run_dir / 'extra.cmd').write_text(text + '\n')


def between(text: str, head: str, tail: str) -> str:
    i = text.rfind(head)
    if i < 0:
        return ''
    j = text.find(tail, i)
    return text[i + len(head):j if j > 0 else len(text)]


def parse(text: str) -> dict:
    text = text.replace('\r', '')
    out: dict = {}
    for key in ('CAPP_MASTER', 'CAPP_MASTER_WAIT', 'CAPP_SFW_XML', 'CAPP_SFW_DBUS',
                'CAPP_ALIVE', 'CAPP_ALIVE_END', 'CAPP_OPEN_QML_COUNT',
                'CAPP_APP_FD_QML', 'CAPP_SYSCFG_MAPPED', 'CAPP_LOG_BYTES',
                'CAPP_LOG_LINES', 'CAPP_AL_PATH', 'CAPP_PRELOAD',
                'CAPP_GATE_CAP', 'CAPP_GATE_DIPO', 'CAPP_GATE_FEATURE',
                'CAPP_GATE_DECISION', 'CAPP_FIRST_CLASS',
                'CAPP_FD0', 'CAPP_FD1', 'CAPP_FD2', 'CAPP_DLT_PID',
                'CAPP_DLT_PID_BEFORE', 'CAPP_DLT_CONF', 'CAPP_DLT_RECEIVE',
                'CAPP_DLT_LOG_BYTES', 'CAPP_DLT_HITS'):
        m = re.findall(rf'^{key}=(.*)$', text, re.M)
        out[key.lower()] = m[-1].strip() if m else None
    out['gate_reached'] = re.findall(r'^CAPP_GATE_REACHED=(.*)$', text, re.M)
    out['gate_lines'] = between(text, 'CAPP_GATE_LINES_BEGIN\n', '\nCAPP_GATE_LINES_END')
    out['first_nonprobe'] = between(text, 'CAPP_FIRST_NONPROBE_BEGIN\n',
                                    '\nCAPP_FIRST_NONPROBE_END')
    out['pcl_reader'] = between(text, 'CAPP_PCL_READER_BEGIN\n', '\nCAPP_PCL_READER_END')
    out['maps'] = [ln.strip() for ln in
                   between(text, 'CAPP_MAPS_BEGIN\n', '\nCAPP_MAPS_END').splitlines()
                   if ln.strip()]
    out['threads'] = re.findall(r'^CAPP_THREAD .*$', text, re.M)[:20]
    out['services'] = re.findall(r'^CAPP_SVC .*$', text, re.M)
    out['qml_dirs'] = re.findall(r'^CAPP_QMLDIR .*$', text, re.M)
    gate = out['gate_lines']
    out['feature_cap'] = None
    out['dipo_byte'] = None
    out['gate_verdict'] = 'unknown'
    cap = out.get('capp_gate_cap')
    if cap and cap not in ('none', ''):
        try:
            out['feature_cap'] = int(cap)
        except ValueError:
            out['feature_cap'] = None
    dipo = out.get('capp_gate_dipo')
    if dipo and dipo not in ('none', ''):
        try:
            out['dipo_byte'] = int(dipo)
        except ValueError:
            out['dipo_byte'] = None
    feature = out.get('capp_gate_feature')
    if feature == 'not-available':
        out['gate_verdict'] = 'feature-not-available'
    elif feature == 'coded':
        out['gate_verdict'] = 'feature-coded'
    if out.get('capp_gate_decision') == 'stopApplication':
        out['gate_verdict'] += '+stopApplication'
    out['reached_onstart'] = 'onStartApplication' in out.get('gate_reached', [])
    out['reached_diag_ctor'] = 'diagnosis-ctor' in out.get('gate_reached', [])
    out['first_class'] = out.get('capp_first_class')
    return out


def one_boot(slot: int, settle: int, tag: str, budget: float) -> dict:
    out_dir = EV / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    run_dir = Path(f'/tmp/nac-capp-init-{tag}')
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir()
    t0 = time.monotonic()
    proc = start_driver(slot, run_dir)
    result = {'tag': tag, 'slot': slot, 'settle': settle,
              'honesty': {'vehicle_tested': False, 'installable': False},
              'host': host_class()}
    try:
        if not wait_for('Guest entry launched', run_dir / 'driver.out', proc,
                        time.monotonic() + 900):
            result.update(verdict='no-setup', why='guest entry never launched')
            return result
        if not wait_for(SETUP, run_dir / 'console.log', proc, time.monotonic() + budget):
            text = read_text(run_dir / 'console.log')
            result.update(verdict='no-setup',
                          why='NAC_RT_START_END absent (B8 lottery: master/transport stall)',
                          master_wait=re.findall(r'NAC_MASTER_WAIT[^\n]*', text)[-2:])
            return result
        result['setup_at_s'] = round(time.monotonic() - t0, 1)
        deliver(run_dir, PROBE_CMD.format(probe=PROBE, settle=settle))
        if not wait_for(END, run_dir / 'console.log', proc,
                        time.monotonic() + settle + 480):
            result.update(verdict='no-claim', why='probe block did not complete')
            return result
        result['block_at_s'] = round(time.monotonic() - t0, 1)
        result['verdict'] = 'captured'
        return result
    finally:
        try:
            deliver(run_dir, 'echo CAPP_HOST_END; poweroff -f 2>/dev/null || '
                             'reboot -f 2>/dev/null || echo o > /proc/sysrq-trigger 2>/dev/null')
        except OSError:
            pass
        driver_timed_out = False
        try:
            proc.wait(timeout=90)
        except subprocess.TimeoutExpired:
            driver_timed_out = True
            # terminate + wait + kill: a bare terminate() can leave the driver
            # (and therefore QEMU) alive, which is exactly what must not happen.
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    pass
        # Targeted sweep: only a QEMU whose argv names THIS run's QMP socket.
        subprocess.run(['pkill', '-f', f'{run_dir}/qmp.sock'], check=False)
        time.sleep(1)
        log = run_dir / 'console.log'
        if log.is_file():
            shutil.copyfile(log, out_dir / 'console.log')
        text = read_text(run_dir / 'console.log')
        parsed = parse(text)
        (out_dir / 'block.txt').write_text(
            '\n'.join([parsed.get('gate_lines', ''),
                       parsed.get('pcl_reader', ''),
                       parsed.get('first_nonprobe', '')]) + '\n')
        result['parsed'] = parsed
        result['driver_timed_out'] = driver_timed_out
        result['probe_cmd'] = PROBE_CMD.format(probe=PROBE, settle=settle)
        result['qemu_argv_note'] = ('tools/qemu_gate.sh python3 tools/qemu_rt3.py '
                                    '--console-commands --run-dir <run_dir>')
        # A boot whose master never owned the bus is a B8 no-setup, never a
        # CarPlay result (the app cannot register with the app framework).
        if result.get('verdict') == 'captured' and parsed.get('capp_master') != '1':
            result['verdict'] = 'no-claim'
            result['why'] = ('org.ovip.uifwk never owned (B8); app ran without '
                             'the app framework')
        at_eof = read_text(run_dir / 'driver.out').strip().splitlines()[-1:] or ['']
        result['driver_tail'] = at_eof[0]
        (out_dir / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
        print(f"capp-init {tag}: verdict={result['verdict']} "
              f"gate={parsed.get('gate_verdict')} "
              f"cap={parsed.get('feature_cap')} dipo={parsed.get('dipo_byte')} "
              f"master={parsed.get('capp_master')} "
              f"-> {out_dir}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--slot', type=int,
                    default=int(os.environ.get('NAC_QEMU_SLOT_PREF', '2')))
    ap.add_argument('--settle', type=int,
                    default=int(os.environ.get('CAPP_SETTLE', '150')),
                    help='seconds the app runs before the report is taken')
    ap.add_argument('--retries', type=int,
                    default=int(os.environ.get('CAPP_RETRIES', '2')),
                    help='extra boots when an attempt is no-setup (B8 lottery)')
    ap.add_argument('--budget', type=float,
                    default=float(os.environ.get('CAPP_SETUP_BUDGET', '900')))
    args = ap.parse_args()
    check = subprocess.run([sys.executable, str(ROOT / 'tools/check_rootfs_image.py')],
                           cwd=str(ROOT), capture_output=True, text=True, check=False)
    print(check.stdout.strip() or check.stderr.strip(), flush=True)
    if 'ROOTFS_IMAGE_OK' not in check.stdout:
        print('capp-init: rootfs image is not the pinned one - refusing to boot',
              flush=True)
        return 2
    for attempt in range(args.retries + 1):
        tag = f'attempt{attempt + 1}'
        res = one_boot(args.slot, args.settle, tag, args.budget)
        if res.get('verdict') == 'captured':
            return 0
        retryable = (res.get('verdict') == 'no-setup' or
                     'B8' in str(res.get('why', '')))
        if not retryable:
            return 1
        if attempt >= args.retries:
            return 1
        print(f"capp-init: {tag} was no-setup ({res.get('why')}); retrying", flush=True)
        time.sleep(20)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
