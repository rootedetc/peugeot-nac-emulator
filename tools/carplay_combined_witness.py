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
HMI_LOG = '/tmp/nac-combined-hmi.log'
STATE: dict = {}
REAL_POPEN = run_visible_emu.subprocess.Popen

# Display-stack probe (task 2026-11-29 fleet2): the app's Qt init used to finish
# long before the HMI plane existed. This probe reads the guest HMI state
# (pids, process names, the HMI bridge log head/tail) so the run can say whether
# a real HMI frame was on screen while the app was alive.
DISP_PROBE = ('echo DSC_PROBE_BEGIN; '
              f'echo "DSC_HMI_PIDS=$(pidof HMIInternalApplication 2>/dev/null)"; '
              f'echo "DSC_MASTER_PIDS=$(pidof UIFwkMasterProcess 2>/dev/null)"; '
              f'echo "DSC_DISPMGR=$(pidof DispMgrDaemon 2>/dev/null)"; '
              f'echo "DSC_DISPCFG=$(pidof DisplayConfigurationService 2>/dev/null)"; '
              f'echo "DSC_HMI_LOG_BYTES=$(wc -c < {HMI_LOG} 2>/dev/null)"; '
              f'echo "DSC_FIRST_SWAP=$(grep -ac NAC_RT_HOOK_eglSwapBuffers {HMI_LOG} 2>/dev/null)"; '
              f'echo "DSC_CAROUSEL_WIN=$(grep -ac carousel_capture_window {HMI_LOG} 2>/dev/null)"; '
              f'echo "DSC_GROUPS=$(grep -ac NAC_RT_WM_ATTACH {HMI_LOG} 2>/dev/null)"; '
              f'echo DSC_HMI_HEAD_BEGIN; head -n 8 {HMI_LOG} 2>/dev/null; echo DSC_HMI_HEAD_END; '
              'echo DSC_PROBE_END')


def nonblack(frame) -> int:
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def stream_pixels(server) -> dict:
    """Nonblack pixel count per raw stream, recorded at finish time."""
    out = {}
    for name, frame in (getattr(server, 'stream_frames', {}) or {}).items():
        out[name] = {'w': frame.width, 'h': frame.height, 'nonblack': nonblack(frame)}
    return out


def save_hmi_frame(server, tag: str) -> dict:
    """Dump every raw stream frame + the composite for the closing verdict.

    A PNG is written only when the guest actually delivered that stream; a
    missing stream is recorded as such (never a host-drawn stand-in).
    """
    out = {}
    try:
        frames = getattr(server, 'stream_frames', {}) or {}
        target = EV / 'frames'
        target.mkdir(parents=True, exist_ok=True)
        manifest = server.dump_stream_frames(target)
        # Pixel counts come from the live frames: the manifest records size my
        # only, so a "frame arrived" claim must carry its own nonblack count.
        streams = {}
        for name, entry in manifest.items():
            live = (server.composited_frame if name == '_composite'
                    else frames.get(name))
            if entry and live is not None:
                entry = dict(entry, nonblack=nonblack(live))
            streams[name] = entry
        out['dump'] = str(target / 'manifest.json')
        out['streams'] = streams
    except Exception as exc:  # noqa: BLE001 - evidence capture must not fail the run
        out['error'] = repr(exc)
    return out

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


def finish(tag: str, qemu_rc, server=None) -> int:
    STATE['finished'] = True
    text = console()
    (EV / f'console-{tag}.log').write_text(text)
    applied = 'NAC_CARPLAY_PROFILE_APPLIED' in text and 'CAPP_APPLIED=0' not in text
    geom = ''
    for line in text.replace('\r', '\n').splitlines():
        if line.strip().startswith('CAPP_GEOM'):
            geom = line.strip()
            break
    rows = [line.strip() for line in text.replace('\r', '\n').splitlines()]
    display = {}
    for key in ('DSC_HMI_PIDS', 'DSC_MASTER_PIDS', 'DSC_DISPMGR', 'DSC_DISPCFG',
                'DSC_FIRST_SWAP', 'DSC_CAROUSEL_WIN', 'DSC_HMI_LOG_BYTES',
                'DSC_GROUPS'):
        seen_rows = [r for r in rows if r.startswith(key + '=')]
        display[key.lower()] = seen_rows[-1] if seen_rows else None
    # Witness-observed marker times: the guest console has no wall clock.
    hmi_ready_at = STATE.get('t_hmi_ready')
    app_pid_at = STATE.get('t_app')
    frames = save_hmi_frame(server, tag) if server is not None else {}
    app_log = dump_app_log(tag)
    app_text = app_log.read_text(errors='replace') if app_log.is_file() else ''
    app_lines = [l for l in app_text.replace('\r', '\n').splitlines()
                 if l.strip() and l.strip() not in ('CAPP_LOG_BEGIN', 'CAPP_LOG_END')]
    bridge_prefixes = ('NAC_RT_BRIDGE_LOADED', 'NAC_CARPLAY_PROFILE_',
                       'NAC_BRIDGE_CONNECT', 'NAC_RT_STREAM_', 'NAC_RT_HOOK_',
                       'NAC_RT_PBUFFER_', 'NAC_RT_CAPTURE_SKIP', 'NAC_RT_COMPOSE',
                       'NAC_RT_PEUGEOT', 'NAC_RT_WM_')
    first_nonbridge = next((l for l in app_lines
                            if not l.strip().startswith(bridge_prefixes)), None)
    hmi_stream = ((frames.get('streams') or {}).get('hmi') or {})
    hmi_frame_ok = isinstance(hmi_stream, dict) and hmi_stream.get('nonblack', 0) > 10000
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
        'display_stack': display,
        'hmi_ready_minus_app_pid_s': (None if hmi_ready_at is None or app_pid_at is None
                                      else round(hmi_ready_at - app_pid_at, 1)),
        'elapsed_since_app_pid_s': (None if app_pid_at is None
                                    else round(time.monotonic() - app_pid_at, 1)),
        'frames': frames,
        'hmi_frame_proved': hmi_frame_ok,
        'app_first_nonbridge_line': first_nonbridge,
        'app_log_lines': app_lines[:40],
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
          f"geom={geom or '-'} hmi_frame={hmi_frame_ok} "
          f"first_nonbridge={first_nonbridge or '-'} evidence={EV}", flush=True)
    return 0 if applied else 1


def witness(server, binary, *, scale, snapshot_path, poll_child):
    st = {'stage': 0, 't0': time.monotonic(), 't_app': 0.0, 'next_probe': 0.0,
          'next_disp': 0.0}

    def step(now: float):
        text = console()
        if STATE.get('t_hmi_ready') is None and (
                'NAC_RT_COMBINED_HMI_READY=1' in text
                or 'NAC_RT_COMBINED_CAROUSEL_READY' in text):
            STATE['t_hmi_ready'] = now
            print(f'carplay witness: hmi ready marker at +{now - st["t0"]:.1f}s',
                  flush=True)
        if st['stage'] == 0:
            if 'NAC_RT_COMBINED_APP_PID_1' in text:
                st['stage'] = 1
                st['t_app'] = now
                STATE['t_app'] = now
                st['next_probe'] = now + 20
                st['next_disp'] = now + 15
                print('carplay witness: app pid seen', flush=True)
            return None
        if st['stage'] == 1:
            if now >= st['next_disp']:
                send_cmd(DISP_PROBE)
                st['next_disp'] = now + 45
            if now >= st['next_probe']:
                send_cmd(PROBE)
                st['next_probe'] = now + 25
            seen = [int(n) for n in re.findall(r'CAPP_APPLIED=(\d+)', text)]
            if seen and max(seen) > 0:
                return finish('applied', 0, server)
            if now - st['t_app'] >= DEADLINE:
                print('carplay witness: deadline without APPLIED', flush=True)
                return finish('deadline', 0, server)
            return None
        return None

    def observe():
        try:
            v = step(time.monotonic())
        except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
            print(f'carplay witness exception: {exc!r}', flush=True)
            return finish('exception', 1, server)
        if v is not None:
            return v
        return watchdog(poll_child)

    rc = HEADLESS_LOOP(server, None, scale=1, snapshot_path=None, poll_child=observe)
    # The guest can exit before the deadline (app/HMI death); never lose the
    # evidence in that case - finish() rewrites the console copy, dumps the app
    # log, the stream frames and the verdict.
    if not STATE.get('finished'):
        finish('guest-exit', rc, server)
    return 0 if rc == 0 else (rc or 1)


def console_watchdog(poll_child):
    """End the lane when the serial pipe is lost, never on a slow guest alone.

    run3 (evidence/carplay-fleet2-run3) hung ~10 min past its deadline: the QEMU
    child had gone but console() stopped growing, so the app-log probe never
    completed and CAPP_APPLIED could never appear. A healthy boot always talks
    on the serial console (mock/service markers), so "console idle AND no QEMU
    child" is a lost pipe; the witness then finishes with its evidence rather
    than waiting forever. The idle window is at least the app deadline.
    """
    st = STATE.setdefault('_watch', {'size': 0, 't': time.monotonic()})
    idle_needed = max(float(os.environ.get('CARPLAY_IDLE_S', '180')), DEADLINE)
    try:
        size = len(console())
    except OSError:
        size = st['size']
    if size > st['size'] + 200:
        st['size'] = size
        st['t'] = time.monotonic()
    idle = time.monotonic() - st['t']
    if idle >= idle_needed:
        child = poll_child()
        if child is not None:
            print(f'carplay witness: console idle {idle:.0f}s and the QEMU child '
                  f'exited ({child}) - serial lost, ending the run', flush=True)
            return finish('serial-lost', 0, STATE.get('server'))
    return None


def witness(server, binary, *, scale, snapshot_path, poll_child):
    STATE['server'] = server
    st = {'stage': 0, 't0': time.monotonic(), 't_app': 0.0, 'next_probe': 0.0,
          'next_disp': 0.0}


def spy(cmd, *a, **k):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except (ValueError, TypeError):
        pass
    return REAL_POPEN(cmd, *a, **k)


def main() -> int:
    # Fleet slot discipline (notes/FLEET-BRIEF-2026-11-29.md): every 55xx port
    # shifts by 100*(slot-1). The gate exports NAC_QEMU_SLOT; slot 1 keeps the
    # historical 5555..5561 set, slot 2 uses 5655..5661, etc.
    try:
        slot = max(1, int(os.environ.get('NAC_QEMU_SLOT', '1')))
    except ValueError:
        slot = 1
    shift = 100 * (slot - 1)
    base = 5555 + shift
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
    # ONE app child, so bind exactly the two listeners this witness needs
    # (HMI + app); the slot shift moves both port numbers together.
    names = ','.join(f'{HMI_PORT + i}={n}' for i, n in enumerate(('hmi', 'carplay')))
    run_visible_emu.build_native_viewer = lambda *a, **k: 'witness-headless'
    run_visible_emu.run_native_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    print(f'carplay witness: slot={slot} ports={base}-{base + len(names) - 1}',
          flush=True)
    sys.argv = ['carplay-combined-witness', '--mode', 'combined', '--skip-build',
                '--console-commands', '--ports', f'{HMI_PORT}-{APP_PORT}',
                '--stream-names', names, '--scale', '1']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
