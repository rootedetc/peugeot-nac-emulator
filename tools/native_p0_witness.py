#!/usr/bin/env python3
"""P0 acceptance witness for the native stock-OS lane (run-native-qemu.sh --stock-os).

Gate-only tool. Run it exactly like this (the gate env is mandatory; the tool
refuses to start without NAC_QEMU_GATE_HELD=1):

    NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> sh tools/qemu_gate.sh \
        python3 tools/native_p0_witness.py --out evidence/p0-native-<date>

It boots the stock-OS lane headless and verifies, from runtime artifacts only:

  1. the OBSERVED QEMU command line carries snapshot=on (read back from the
     spawned descendant's argv, not assumed);
  2. stock /sbin/init (systemd) reached multi-user and printed the
     NAC_FULLOS_REPORT_* table (unmodified report.sh, stock unit tree);
  3. wayland.service is active with a live wayland-viv-compositor process
     (NOT a masked unit and NOT the fb0 libNacStreamBridge.so stand-in: a
     NAC_NATIVE_FB_FRAME line classifies the run as bridge-output = fail);
  4. DispMgrDaemon and SurfaceManager processes are alive;
  5. com.contiautomotive.DisplayManager / DisplayConfigurationService are owned;
  6. every captured screendump is exactly 1920x720 and lit;
  7. no unexpected failed units (bluetooth-class hardware-absence failures are
     recorded but known on this lane);
  8. the guest kernel bound the emulated usb-tablet (hid/evdev delivery
     evidence in the console), and a QMP-injected usb-tablet click changed
     the scanout by more than a CONTROLLED NO-CLICK comparison window
     (animation floor measured from pre-click AND no-click control dumps).

Result shape: result['rendering'] and result['input'] carry SEPARATE verdicts,
so a run whose input response stays no-claim still records the full rendering
evidence and completes (the first gated smoke stays runnable). Overall pass
(exit 0) requires rendering ok AND input verdict 'causal'.

Every pixel fact is a QEMU screendump of the real scanout; every process/name
fact is an unmodified report.sh console marker. Offline fixtures can never
produce pass=true: pass is computed in-process from this run's own captures.
Cleanup is an enforced postcondition: the tool verifies its spawned QEMU
descendant is gone after the stop and fails the run if it is not.
"""
import argparse
import hashlib
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from native_qemu_smoke import ppm_stats, ppm_to_png  # noqa: E402

QMP_SETTLE_S = 20.0         # after NAC_FULLOS_REPORT_DONE before baseline dumps
FRAME_GAP_S = 2.0           # spacing of the dump triples
CLICK_SETTLE_S = 3.0        # between click batches
CAUSAL_MIN_PX = 20000       # absolute floor for a visible input-caused change
CAUSAL_ANIM_FACTOR = 3      # post-click change must exceed factor * anim floor

STOCK_FAILURES = ('NAC_FULLOS_RESCUE_SHELL', 'Kernel panic',
                  'unable to open an initial console')

# Failed-unit policy: bluetooth-class units fail for hardware absence on this
# lane (CSR8811 SDIO/UART, notes/re/native-stock-os-gaps P4); they are recorded
# but do not gate the P0 rendering verdict. Any OTHER failed unit does.
KNOWN_FAILED_UNITS = {'bluetooth.service', 'conn_recovery@bluetooth.service'}

# report.sh markers the P0 verdict keys on (report.sh extension is the lead's
# integration step; a missing marker is recorded as missing-evidence)
WANT_UNITS = {'wayland.service': 'active'}
WANT_PROCS = ('wayland-viv-compositor', 'DispMgrDaemon', 'SurfaceManager')
WANT_NAMES = ('com.contiautomotive.DisplayManager',
              'com.contiautomotive.DisplayConfigurationService')

# rendering verdict ladder (checked in order)
R_NO_SNAPSHOT = 'snapshot-not-observed'
R_NO_REPORT = 'no-report'
R_BRIDGE = 'bridge-output'
R_NO_MULTIUSER = 'no-multiuser'
R_NO_COMPOSITOR = 'no-compositor'
R_PARTIAL = 'compositor-partial'
R_NAMES = 'display-names-unowned'
R_FAILED_UNITS = 'unexpected-failed-units'
R_DIMENSIONS = 'frame-dimensions'
R_OK = 'p0-genuine-compositing'

# input verdicts (separate from rendering per Luna review)
I_NOT_MEASURED = 'not-measured'
I_NO_CLAIM = 'no-claim'
I_CAUSAL = 'causal'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b''):
            h.update(chunk)
    return h.hexdigest()


def parse_p0_console(text):
    """Pure parser: the P0 facts a stock-lane console carries."""
    facts = {
        'report_done': 'NAC_FULLOS_REPORT_DONE' in text,
        'multi_user_active': None,
        'units': {},
        'procs': {},
        'names': {},
        'bridge_frame': 'NAC_NATIVE_FB_FRAME' in text,
        'failed_units': [],
        'tablet_kernel_bind': bool(re.search(
            r'input: QEMU QEMU USB Tablet as \S*input/input0', text)),
        'tablet_hid': 'hid-generic' in text and 'QEMU USB Tablet' in text,
    }
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('NAC_FULLOS_MULTIUSER '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            facts['multi_user_active'] = kv.get('active')
        elif s.startswith('NAC_FULLOS_UNIT '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            facts['units'][kv.get('unit', '?')] = kv.get('active', '?')
        elif s.startswith('NAC_FULLOS_PROC '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if kv.get('pattern'):
                facts['procs'][kv['pattern']] = int(kv.get('pid', '0') or 0)
        elif s.startswith('NAC_FULLOS_NAME '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if kv.get('name'):
                facts['names'][kv['name']] = kv.get('owner') == '1'
        elif s.startswith('NAC_FULLOS_FAILED '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            facts['failed_units'].append(kv.get('unit', '?'))
    return facts


def to_abs(pixel, extent):
    """Map a pixel coordinate into the usb-tablet absolute range 0..0x7FFF."""
    return max(0, min(0x7FFF, int(round(pixel * 0x7FFF / max(1, extent - 1)))))


def build_click(x_px, y_px, w, h):
    """abs-move then left press/release, as ordered QMP event batches."""
    return [
        [{'type': 'abs', 'data': {'axis': 'x', 'value': to_abs(x_px, w)}},
         {'type': 'abs', 'data': {'axis': 'y', 'value': to_abs(y_px, h)}}],
        [{'type': 'btn', 'data': {'down': True, 'button': 'left'}}],
        [{'type': 'btn', 'data': {'down': False, 'button': 'left'}}],
    ]


class Qmp:
    """Minimal QMP client: one connection, sequential commands."""

    def __init__(self, sock_path, timeout=20.0):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(timeout)
        self.sock.connect(str(sock_path))
        self.f = self.sock.makefile('rwb')
        json.loads(self.f.readline())  # greeting
        self.cmd({'execute': 'qmp_capabilities'})

    def cmd(self, obj):
        self.f.write(json.dumps(obj).encode() + b'\n')
        self.f.flush()
        while True:
            msg = json.loads(self.f.readline())
            if 'return' in msg or 'error' in msg:
                return msg

    def screendump(self, out_path):
        return self.cmd({'execute': 'screendump',
                         'arguments': {'filename': str(out_path)}})

    def send(self, events):
        return self.cmd({'execute': 'input-send-event',
                         'arguments': {'events': events}})

    def close(self):
        try:
            self.f.close()
            self.sock.close()
        except OSError:
            pass


def diff_pixels(a_path, b_path):
    """Count differing RGB pixels; -1 if the frames are not comparable."""
    a, b = Path(a_path).read_bytes(), Path(b_path).read_bytes()
    if len(a) != len(b) or len(a) == 0:
        return -1
    return sum(1 for i in range(0, len(a), 3) if a[i:i + 3] != b[i:i + 3])


def follow_text(console_path):
    """Full console text so far (parse pass over everything printed)."""
    return open(console_path, 'rb').read().decode('utf-8', 'replace')


def shoot(qmp, out, tag):
    p = out / f'{tag}.ppm'
    reply = qmp.screendump(p)
    if 'error' in reply:
        return None
    w, h, lit = ppm_stats(p.read_bytes())
    return {'tag': tag, 'path': str(p), 'w': w, 'h': h, 'nonblack': lit}


def qemu_descendants(root_pid):
    """Live qemu-system-arm descendants of root_pid: [(pid, argv)]."""
    out = subprocess.run(['ps', '-Ao', 'pid=,ppid=,command='],
                         stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL).stdout.decode()
    rows = {}
    order = []
    for line in out.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) < 3:
            continue
        pid, ppid, argv = int(parts[0]), int(parts[1]), parts[2]
        rows[pid] = (ppid, argv)
        order.append(pid)
    found = []
    for pid in order:
        if 'qemu-system-arm' not in rows[pid][1]:
            continue
        walk, ppid, depth = pid, rows[pid][0], 0
        while ppid in rows and depth < 64:
            if ppid == root_pid:
                found.append((pid, rows[pid][1]))
                break
            walk, ppid = ppid, rows[ppid][0]
            depth += 1
    return found


def classify_rendering(facts, frames, snapshot_observed):
    """Pure rendering verdict ladder; no side effects, no pass fabricating.

    frames: list of screendump records from THIS run (empty -> not lit).
    """
    c = {
        'wayland_active': facts['units'].get('wayland.service') == 'active',
        'winston_pid': facts['procs'].get('wayland-viv-compositor', 0),
        'dispmgr_pid': facts['procs'].get('DispMgrDaemon', 0),
        'surfacemgr_pid': facts['procs'].get('SurfaceManager', 0),
        'names_owned': {n: facts['names'].get(n, False) for n in WANT_NAMES},
        'bridge_frame': facts['bridge_frame'],
        'multi_user_active': facts['multi_user_active'],
        'snapshot_observed': bool(snapshot_observed),
        'unexpected_failed_units': [u for u in facts['failed_units']
                                    if u not in KNOWN_FAILED_UNITS],
    }
    c['missing_evidence'] = [k for k, v in (
        ('wayland.service unit row', 'wayland.service' in facts['units']),
        ('winston proc row', 'wayland-viv-compositor' in facts['procs'] or
         c['wayland_active']),
        ('DispMgrDaemon proc row', 'DispMgrDaemon' in facts['procs']),
        ('SurfaceManager proc row', 'SurfaceManager' in facts['procs']),
    ) if not v]
    lit_dims = bool(frames) and all(
        f['w'] == 1920 and f['h'] == 720 for f in frames)
    c['frames_exact_dims'] = lit_dims
    c['frames_lit'] = bool(frames) and all(f['nonblack'] > 0 for f in frames)

    if not c['snapshot_observed']:
        verdict = R_NO_SNAPSHOT
    elif not facts['report_done']:
        verdict = R_NO_REPORT
    elif facts['bridge_frame']:
        # the fb0 libNacStreamBridge.so stand-in drew the pixels: that is the
        # documented bridge path, never winston compositing
        verdict = R_BRIDGE
    elif facts['multi_user_active'] != 'active':
        verdict = R_NO_MULTIUSER
    elif not c['wayland_active'] and not c['winston_pid']:
        verdict = R_NO_COMPOSITOR
    elif not (c['winston_pid'] and c['dispmgr_pid'] and c['surfacemgr_pid']):
        verdict = R_PARTIAL
    elif not all(c['names_owned'].values()):
        verdict = R_NAMES
    elif c['unexpected_failed_units']:
        verdict = R_FAILED_UNITS
    elif not (lit_dims and c['frames_lit']):
        verdict = R_DIMENSIONS
    else:
        verdict = R_OK
    c['verdict'] = verdict
    return c


def classify_input(facts, measured, causal, qmp_errors):
    """Pure input verdict, separate from rendering (Luna review)."""
    delivery = {
        'kernel_bind_input0': facts['tablet_kernel_bind'],
        'hid_generic': facts['tablet_hid'],
    }
    i = {'delivery_evidence': delivery, 'qmp_errors': list(qmp_errors)}
    if not measured:
        i['verdict'] = I_NOT_MEASURED
    elif not (delivery['kernel_bind_input0'] and delivery['hid_generic']):
        # no guest-side evidence the tablet reached the kernel input stack
        i['verdict'] = I_NO_CLAIM
    elif causal is True:
        i['verdict'] = I_CAUSAL
    else:
        i['verdict'] = I_NO_CLAIM
    return i


def main():
    ap = argparse.ArgumentParser(description='P0 stock-OS acceptance witness')
    ap.add_argument('--out', required=True)
    ap.add_argument('--deadline', type=float, default=300.0)
    ap.add_argument('--click-x', type=int, default=960,
                    help='click pixel x on the 1920x720 scanout (default centre)')
    ap.add_argument('--click-y', type=int, default=360)
    args = ap.parse_args()
    if args.deadline > 360:
        sys.exit('--deadline is capped at 360 s')

    if os.environ.get('NAC_QEMU_GATE_HELD') != '1':
        sys.exit('run through sh tools/qemu_gate.sh (gate env missing)')

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    qmp_path = Path(tempfile.mkdtemp(prefix='nacp0')) / 'q.sock'

    result = {
        'mode': 'stock-os-p0',
        'display': 'none',
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
        'witness': sha256(Path(__file__)),
        'run_native_qemu_sh': sha256(ROOT / 'run-native-qemu.sh'),
        'click': {'x': args.click_x, 'y': args.click_y,
                  'rationale': 'QMP input-send-event abs+btn on the emulated '
                               'usb-tablet (kernel-bound /dev/input/event0); '
                               'carousel centre; no host-side input shortcut'},
    }

    env = dict(os.environ, NAC_NATIVE_DISPLAY='none',
               NAC_NATIVE_QMP=str(qmp_path))
    cmd = ['sh', str(ROOT / 'run-native-qemu.sh'), '--stock-os']
    console_path = out / 'console.log'
    frames, qmp_errors = [], []
    t0 = time.monotonic()
    proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                            start_new_session=True)

    def pump():
        """Pipe QEMU output into console.log (run-native-qemu uses stdio)."""
        with open(console_path, 'wb') as fh:
            for raw in proc.stdout:
                fh.write(raw)
                fh.flush()

    th = threading.Thread(target=pump, daemon=True)
    th.start()

    def observe_qemu():
        """Record the OBSERVED qemu argv (snapshot=on proof), or None."""
        desc = qemu_descendants(proc.pid)
        if desc:
            pid, argv = desc[0]
            return {'pid': pid, 'argv': argv,
                    'snapshot_on': 'snapshot=on' in argv}
        return None

    observed = None
    report_ok = False
    causal = None
    input_measured = False
    try:
        deadline = t0 + args.deadline
        while time.monotonic() < deadline and proc.poll() is None:
            if observed is None:
                observed = observe_qemu()
            text = follow_text(console_path)
            if 'NAC_FULLOS_REPORT_DONE' in text:
                report_ok = True
                break
            if any(f in text for f in STOCK_FAILURES):
                break
            time.sleep(2.0)
        if observed is None:
            observed = observe_qemu()
        if report_ok and proc.poll() is None and qmp_path.exists():
            time.sleep(QMP_SETTLE_S)
            try:
                qmp = Qmp(qmp_path)
                # baseline triple + CONTROLLED NO-CLICK comparison triple:
                # together they bound the no-input animation floor at the same
                # dump cadence the click arm uses
                base, control = [], []
                for i in range(3):
                    f = shoot(qmp, out, f'pre-{i + 1}')
                    if f:
                        base.append(f)
                    time.sleep(FRAME_GAP_S)
                for i in range(3):
                    f = shoot(qmp, out, f'control-{i + 1}')
                    if f:
                        control.append(f)
                    time.sleep(FRAME_GAP_S)
                # causal click through the emulated usb-tablet
                click_sent = True
                for batch in build_click(args.click_x, args.click_y, 1920, 720):
                    reply = qmp.send(batch)
                    if 'error' in reply:
                        qmp_errors.append(reply['error'])
                        click_sent = False
                        break
                    time.sleep(CLICK_SETTLE_S)
                post = []
                for i in range(3):
                    f = shoot(qmp, out, f'post-{i + 1}')
                    if f:
                        post.append(f)
                    time.sleep(FRAME_GAP_S)
                qmp.close()
                frames = base + control + post
                if not click_sent:
                    causal = None  # half-injected click proves nothing
                    input_measured = False
                elif len(base) >= 2 and post:
                    pairs = [(base[i], base[j])
                             for i in range(len(base))
                             for j in range(i + 1, len(base))]
                    pairs += [(control[i], control[j])
                              for i in range(len(control))
                              for j in range(i + 1, len(control))]
                    anim_floor = max(diff_pixels(a['path'], b['path'])
                                     for a, b in pairs) if pairs else 0
                    post_px = min(diff_pixels(a['path'], b['path'])
                                  for a in base + control for b in post)
                    causal = bool(post_px > max(CAUSAL_MIN_PX,
                                                CAUSAL_ANIM_FACTOR *
                                                max(0, anim_floor)))
                    input_measured = True
                    result['input_causality'] = {
                        'anim_floor_px': anim_floor,
                        'post_click_min_px': post_px,
                        'causal': causal,
                        'rule': (f'post-click min diff > max({CAUSAL_MIN_PX}, '
                                 f'{CAUSAL_ANIM_FACTOR}x no-click animation '
                                 'floor over pre+control windows)'),
                        'comparison': 'controlled no-click window (pre + '
                                      'control triples) vs post-click triple'}
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                qmp_errors.append(repr(exc))
    finally:
        # Enforced cleanup postcondition: stop the guest, then VERIFY no
        # qemu-system-arm descendant of this run survives.
        try:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    proc.wait(30)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait(10)
        except ProcessLookupError:
            pass
        th.join(10)
        cleanup = {'sigterm_sent': True}
        for attempt in range(3):
            left = qemu_descendants(proc.pid)
            if not left:
                break
            cleanup['left_after_sigterm'] = [pid for pid, _ in left]
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait(10)
        cleanup['verified_no_descendants'] = not qemu_descendants(proc.pid)
        result['cleanup'] = cleanup

    text = follow_text(console_path)
    facts = parse_p0_console(text)
    if observed is None:
        observed = {'pid': None, 'argv': None, 'snapshot_on': False}
    rendering = classify_rendering(facts, frames, observed.get('snapshot_on'))
    inp = classify_input(facts, input_measured, causal, qmp_errors)
    for f in frames:
        ppm_path = out / f['path']
        try:
            ppm_to_png(ppm_path.read_bytes(),
                       out / (Path(f['tag']).name + '.png'))
            ppm_path.unlink()
        except (ValueError, OSError):
            pass

    result.update(
        qemu_observed=observed,
        markers={'report_done': facts['report_done']},
        multi_user_active=facts['multi_user_active'],
        units=facts['units'], procs=facts['procs'], names=facts['names'],
        failed_units=facts['failed_units'],
        bridge_frame_marker=facts['bridge_frame'],
        frames=frames,
        wall_s=round(time.monotonic() - t0, 1),
        rendering=rendering, input=inp)
    result['pass'] = bool(rendering['verdict'] == R_OK
                          and inp['verdict'] == I_CAUSAL
                          and result['cleanup']['verified_no_descendants'])
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
