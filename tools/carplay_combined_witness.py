#!/usr/bin/env python3
"""CarPlay display-profile witness, COMBINED lane (T-CARPLAY-7/8).

Boots the real combined lane (stock HMI + one real app child) with the shipped
CarPlayApplication as the app and libNacCarPlayProfile.so preloaded into it,
then reads the shim's own markers out of the app's log.

Pass condition (emulator only): the app log contains
`NAC_CARPLAY_PROFILE_APPLIED` with the applied geometry. That proves two things
in the guest: the interposed setClientProperties was reached by the SHIPPED
CarPlay AL, and the shipped code then received these display numbers.

It does NOT prove anything about a phone session: no iPhone is present, no
CarPlay link is established, the 1920x720/292x109 display list is never
delivered to a device. The real-unit command (tools/carplay_profile.sh
real-unit-command full) stays the end-to-end proof.
vehicle_tested=false, installable=false.

Usage (after NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py, under the gate):

    python3 tools/carplay_combined_witness.py

Env:
    CARPLAY_EVIDENCE     evidence dir (default evidence/carplay-combined)
    NAC_CARPLAY_PROFILE  profile to prove (default full)
    NAC_RT_SMP           guest SMP (default 4; the combined lane default is 1)
    CARPLAY_DEADLINE     seconds to wait for APPLIED after the app pid (900)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402
from headless_witness import run_headless_viewer as HEADLESS_LOOP  # noqa: E402

APP = '/usr/share/ovip/CarPlayApplication/CarPlayApplication'
# QEMU SLOT DISCIPLINE (owner directive, FLEET-BRIEF 2026-11-29 "Port
# discipline per slot"): every 55xx port shifts by 100*(slot-1), so two lanes
# never bind the same listener. Slot 2 -> HMI 5655, app 5656.
HMI_PORT = int(os.environ.get('NAC_RT_PORT', '5555'))
APP_PORT = HMI_PORT + 1
PROFILE = os.environ.get('NAC_CARPLAY_PROFILE', 'full')
EV = Path(os.environ.get('CARPLAY_EVIDENCE', ROOT / 'evidence' / 'carplay-combined'))
EV.mkdir(parents=True, exist_ok=True)
DEADLINE = float(os.environ.get('CARPLAY_DEADLINE', '900'))
APP_LOG = '/tmp/nac-combined-app-1.log'
STATE: dict = {}
REAL_POPEN = run_visible_emu.subprocess.Popen

PROBE = ('echo CAPP_PROBE_BEGIN; '
         f'echo "CAPP_LOADED=$(grep -ac NAC_CARPLAY_PROFILE_LOADED {APP_LOG})"; '
         f'echo "CAPP_APPLIED=$(grep -ac NAC_CARPLAY_PROFILE_APPLIED {APP_LOG})"; '
         f'echo "CAPP_ERROR=$(grep -ac NAC_CARPLAY_PROFILE_ERROR {APP_LOG})"; '
         f'echo "CAPP_INVALID=$(grep -ac NAC_CARPLAY_PROFILE_INVALID {APP_LOG})"; '
         "sed -n 's/.*NAC_CARPLAY_PROFILE_APPLIED profile=\\([a-z]*\\) width=\\([0-9]*\\)"
         " height=\\([0-9]*\\) physW=\\([0-9]*\\) physH=\\([0-9]*\\) orig_width=\\([0-9]*\\)"
         " orig_height=\\([0-9]*\\) orig_physW=\\([0-9]*\\) orig_physH=\\([0-9]*\\).*/"
         "CAPP_GEOM p=\\1 w=\\2 h=\\3 pw=\\4 ph=\\5 ow=\\6 oh=\\7 opw=\\8 oph=\\9/p' "
         f'{APP_LOG} | head -n 2; '
         f'echo "CAPP_PROCS=$(ps | grep -c [C]arPlayApplicat)"; '
         f'echo CAPP_TAIL_BEGIN; tail -n 6 {APP_LOG} 2>/dev/null; echo CAPP_TAIL_END; '
         'echo CAPP_PROBE_END')


def console() -> str:
    d = STATE.get('run_dir')
    try:
        return (Path(d) / 'console.log').read_text(errors='replace') if d else ''
    except OSError:
        return ''


def send_cmd(text: str) -> None:
    d = STATE.get('run_dir')
    if d:
        (Path(d) / 'extra.cmd').write_text(text + '\n')


def dump_app_log(tag: str) -> Path:
    send_cmd(f'echo CAPP_LOG_BEGIN; tail -n 120 {APP_LOG} 2>/dev/null; echo CAPP_LOG_END')
    time.sleep(8)
    text = console()
    out = EV / f'app-log-{tag}.txt'
    start = text.rfind('CAPP_LOG_BEGIN')
    end = text.rfind('CAPP_LOG_END')
    out.write_text(text[start:end] if start >= 0 and end > start else '')
    return out


def finish(tag: str, qemu_rc) -> int:
    STATE['finished'] = True
    text = console()
    (EV / f'console-{tag}.log').write_text(text)
    applied = 'NAC_CARPLAY_PROFILE_APPLIED' in text and 'CAPP_APPLIED=0' not in text
    geom = ''
    for line in text.replace('\r', '\n').splitlines():
        if line.strip().startswith('CAPP_GEOM'):
            geom = line.strip()
            break
    app_log = dump_app_log(tag)
    summary = {
        'lane': 'combined',
        'app': APP,
        'profile': PROFILE,
        'qemu_rc': qemu_rc,
        'app_pid_marker': 'NAC_RT_COMBINED_APP_PID_1' in text,
        'carplay_preload_marker': [line.strip() for line in text.replace('\r', '\n').splitlines()
                                   if line.strip().startswith('NAC_RT_CARPLAY_PRELOAD')],
        'shim_missing': 'NAC_RT_CARPLAY_SHIM_MISSING' in text,
        'applied': bool(applied),
        'app_processes': [line.strip() for line in text.replace('\r', '\n').splitlines()
                          if line.strip().startswith('CAPP_PROCS=')][-1:],
        'geometry': geom,
        'verdict': 'PASS' if applied else 'NO_CLAIM',
        'proves': ('the shipped CarPlay AL called the interposed '
                   'setClientProperties in this guest and passed the applied '
                   'display values on'),
        'does_not_prove': 'any phone session, any CarPlay link, any vehicle',
        'honesty': {'vehicle_tested': False, 'installable': False},
        'console': str(EV / f'console-{tag}.log'),
        'app_log': str(app_log),
    }
    (EV / f'summary-{tag}.json').write_text(json.dumps(summary, indent=2))
    print(f"CARPLAY WITNESS {summary['verdict']} applied={summary['applied']} "
          f"geom={geom or '-'} evidence={EV}", flush=True)
    return 0 if applied else 1


def witness(server, binary, *, scale, snapshot_path, poll_child):
    st = {'stage': 0, 't0': time.monotonic(), 't_app': 0.0, 'next_probe': 0.0}

    def step(now: float):
        if st['stage'] == 0:
            if 'NAC_RT_COMBINED_APP_PID_1' in console():
                st['stage'] = 1
                st['t_app'] = now
                st['next_probe'] = now + 20
                print('carplay witness: app pid seen', flush=True)
            return None
        if st['stage'] == 1:
            if now >= st['next_probe']:
                send_cmd(PROBE)
                st['next_probe'] = now + 25
            text = console()
            seen = [int(n) for n in re.findall(r'CAPP_APPLIED=(\d+)', text)]
            if seen and max(seen) > 0:
                return finish('applied', 0)
            if now - st['t_app'] >= DEADLINE:
                print('carplay witness: deadline without APPLIED', flush=True)
                return finish('deadline', 0)
            return None
        return None

    def observe():
        try:
            v = step(time.monotonic())
        except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
            print(f'carplay witness exception: {exc!r}', flush=True)
            return finish('exception', 1)
        return v if v is not None else poll_child()

    rc = HEADLESS_LOOP(server, None, scale=1, snapshot_path=None, poll_child=observe)
    # The guest can exit before the deadline (app/HMI death); never lose the
    # evidence in that case - finish() rewrites the console copy, dumps the app
    # log and the verdict.
    if not STATE.get('finished'):
        finish('guest-exit', rc)
    return 0 if rc == 0 else (rc or 1)


def spy(cmd, *a, **k):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except (ValueError, TypeError):
        pass
    return REAL_POPEN(cmd, *a, **k)


def main() -> int:
    os.environ.update({
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_SMP': os.environ.get('NAC_RT_SMP', '4'),
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_SCREEN_DEBUG': '1', 'NAC_RT_AEC_DEBUG': '1',
        'NAC_RT_APPS': APP, 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_HMI_TAIL': '0', 'NAC_RT_DLT': '0',
        'NAC_CARPLAY_PROFILE': PROFILE,
    })
    # This witness runs ONE app child, so it binds exactly the two listeners it
    # needs (HMI + app). Requesting seven used to print a port-count warning and
    # need a hand-maintained name map; the slot shift now moves both port
    # numbers together.
    names = ','.join(f'{HMI_PORT + i}={n}' for i, n in enumerate(('hmi', 'carplay')))
    run_visible_emu.build_native_viewer = lambda *a, **k: 'witness-headless'
    run_visible_emu.run_native_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    sys.argv = ['carplay-combined-witness', '--mode', 'combined', '--skip-build',
                '--console-commands', '--ports', f'{HMI_PORT}-{APP_PORT}',
                '--stream-names', names, '--scale', '1']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
