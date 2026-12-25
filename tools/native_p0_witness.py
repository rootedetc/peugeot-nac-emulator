#!/usr/bin/env python3
"""P0 acceptance witness for the native stock-OS lane (run-native-qemu.sh --stock-os).

Gate-only tool. Run it exactly like this (the gate env is mandatory; the tool
refuses to start without NAC_QEMU_GATE_HELD=1):

    NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> sh tools/qemu_gate.sh \
        python3 tools/native_p0_witness.py --out evidence/p0-native-<date>

It boots the stock-OS lane headless and verifies, from runtime artifacts only:

  1. the OBSERVED qemu command line attaches the independently hashed
     rootfs-sd.img as the `nacroot` raw SD drive with snapshot=on;
  2. stock /sbin/init (systemd) reached multi-user and printed the unmodified
     report.sh table (NAC_FULLOS_REPORT_* markers);
  3. wayland.service is active with a live wayland-viv-compositor process
     (NOT masked, and NOT the fb0 libNacStreamBridge.so stand-in: a
     NAC_NATIVE_FB_FRAME line classifies the run as bridge-output = fail);
  4. DispMgrDaemon and SurfaceManager processes are alive;
  5. com.contiautomotive.DisplayManager / DisplayConfigurationService owned;
  6. every captured screendump is exactly 1920x720 and lit;
  7. no unexpected failed units (bluetooth-class hardware-absence failures are
     recorded but known on this lane);
  8. the guest kernel bound the emulated usb-tablet (hid/evdev delivery
     evidence in the console) and a QMP-injected usb-tablet click changed the
     scanout beyond a CONTROLLED NO-CLICK comparison window (animation floor
     from pre-click AND no-click control dumps).

Input evidence is layered, and only the last layer passes (W63):
  * `click_target`: the sampled pixel under the click target, so an empty
    (black) target is recorded instead of being silently read as "no input";
  * `pointer_probe`: an abs-move alone (no button) sampled against the
    immediately preceding captured frame (control-3; never the first
    baseline frame — diffing against pre-1 once reported a phantom
    pointer-visible delta after the scanout had gone black) — the
    discriminator between "the compositor never owned the device" and
    "the device is delivered but the shipped client did not react".
    W68 caveat: on a wl_touch-only (MT bridge) seat hover carries no
    touch point and the bridge emits nothing until a press, so a silent
    probe is expected there even when delivery works — it must not be
    read as non-delivery (the old detail text claimed exactly that);
  * `input.path_evidence`: the lane's seat-binding markers plus the patched
    libwayland-client `seat #N not in filter, ignoring` lines and the
    compositor's own `ignore-evdev:` config warnings;
  * `input_causality`: the scanout change beyond the animation floor — the
    only input pass. All three pre-click, control, and post-click captures
    are required. Its per-frame post-click diffs vs control-3, their
    max, the per-frame diff bboxes and `reaction_class` are diagnostic
    visibility only: a transient (large but auto-dismissed) or localized
    (small but sustained) reaction is reported as such and NEVER passes —
    only the strict sustained gate does. `input.path_evidence.mt_emits`
    and the top-level `vuc_persist` summary surface the MT-touch bridge
    and VUC-persist console markers when present.

Diagnostics independent of the report (fail-closed for acceptance):
  - periodic RAW FRAMEBUFFER snapshots (QMP screendumps, tags diag-NN) are
    captured while waiting for the report, at least one pre-report frame, so a
    stalled report still yields scanout evidence;
  - on report timeout the run records `report_timeout`, the LAST CONFIRMED
    stage (latest known marker BY POSITION in the console) and the report
    stall trigger evidence (`report_stall`: the serially stacked bounded
    report.sh waits), and still runs the click phase (labelled
    phase=report-timeout) for evidence;
  - the rendering ladder keeps the report gate first: diagnostic frames can
    never produce a pass.

Durability (hard executor kill can prevent finalization):
  - result.json is written ATOMICALLY (tmp+rename) at start, after every phase
    step, and on catchable early exits, so the last durable partial state
    always exists;
  - partial states carry finalized=false, pass=false and EXPLICIT unmeasured
    verdicts (rendering/input 'not-measured' unless that phase actually
    measured); cleanup is recorded as observed ONLY with its real verification
    outcome (verified_no_descendants=None until checked);
  - interrupted runs keep their durable partial result and never claim a
    runtime verdict.

Cleanup and locking discipline:
  - the witness signals ONLY its own spawned process group while the launcher
    PID is still reserved. Cleanup checks the group and run-specific QMP
    argument even if the launcher has exited and its children were reparented;
  - it NEVER touches gate locks (/tmp/nac-qemu-gate.lock*) and NEVER signals
    gate-holder pids: locking belongs to gate ownership; recovering a dead
    gate's stale lock is the lead's separate manual operation, not cleanup.

Overall pass (exit 0) = rendering p0-genuine-compositing AND input causal AND
verified rootfs identity/hash AND verified cleanup AND finalized. Every pixel
fact is a QEMU screendump of the real scanout; every process/name fact is an
unmodified report.sh marker. Offline fixtures can never produce pass=true.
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
QMP_SETTLE_TIMEOUT_S = 10.0  # reduced settle on a report-timeout phase
FRAME_GAP_S = 2.0           # spacing of the dump triples
CLICK_SETTLE_S = 3.0        # between click batches
CAUSAL_MIN_PX = 20000       # absolute floor for a visible input-caused change
POINTER_PROBE_X = 96        # abs-move probe target: opposite corner from the
POINTER_PROBE_Y = 96        # default click target, on the empty centre field
POINTER_SETTLE_S = 2.0      # after an abs-move before sampling the scanout
CONTENT_MIN_SUM = 30        # r+g+b above this = rendered (non-black) pixel
CAUSAL_ANIM_FACTOR = 3      # post-click change must exceed factor * anim floor
LOCALIZED_MIN_PX = 500      # diagnostic floor for a localized-reaction class
                            # (visibility only; never a pass, see classify_reaction)
DIAG_POLL_S = 10.0          # periodic raw framebuffer snapshot cadence
DIAG_MAX_FRAMES = 12        # bounded number of pre-report diagnostic frames

STOCK_FAILURES = ('NAC_FULLOS_RESCUE_SHELL', 'Kernel panic',
                  'unable to open an initial console')

# Known console markers for last-confirmed-stage reporting. Ordering is BY
# POSITION in the console text (the staged report.sh section order has changed
# between lanes); the latest marker line seen is the honest "last confirmed
# stage". A marker split across two UART-wrapped console lines is not counted.
STAGE_MARKERS = (
    'Booting Linux',
    'mxsfb 2400000.lcdif: initialized',
    'NAC_FULLOS_INITRD_ENTRY',
    'NAC_FULLOS_INITRD_ROOT',
    'NAC_FULLOS_STAGE_DONE',
    'NAC_FULLOS_PREPARE_DONE',
    'NAC_FULLOS_BUS_READY',
    'NAC_FULLOS_HMI_ASSETS_DONE',
    'NAC_FULLOS_NET_READY',
    'NAC_FULLOS_REPORT_BEGIN',
    'NAC_FULLOS_MULTIUSER',
    'NAC_FULLOS_REPORT_DONE',
)

# Failed-unit policy: bluetooth-class units fail for hardware absence on this
# lane (gaps note P4) and are recorded but do not gate; any OTHER failed unit
# blocks the rendering pass.
KNOWN_FAILED_UNITS = {'bluetooth.service', 'conn_recovery@bluetooth.service'}

# report.sh markers the P0 verdict keys on (the report.sh extension is the
# lead's integration step; a missing marker is recorded as missing-evidence)
WANT_PROCS = ('wayland-viv-compositor', 'DispMgrDaemon', 'SurfaceManager')
# DisplayConfigurationService is deliberately ABSENT here: static RE
# (notes/re/display-config-contract.md section 2) identified NO well-known
# name request for it - it exports its lifecycle object on a unique
# connection and readiness is judged from its notify unit state
# (NAC_DISPMGR_* samples), never from a name it does not register.
WANT_NAMES = ('com.contiautomotive.DisplayManager',)

# rendering verdict ladder (checked in order)
R_NOT_MEASURED = 'not-measured'   # partial/durable state only, never a pass
R_NO_SNAPSHOT = 'snapshot-not-observed'
R_NO_REPORT = 'no-report'
R_ROOTFS = 'rootfs-integrity-not-verified'
R_BRIDGE = 'bridge-output'
R_NO_MULTIUSER = 'no-multiuser'
R_NO_COMPOSITOR = 'no-compositor'
R_PARTIAL = 'compositor-partial'
R_NAMES = 'display-manager-name-unowned'
R_NOT_SUSTAINED = 'dispmgr-not-sustained'   # name owned but no sustained
                                            # NAC_DISPMGR unit samples
R_FAILED_UNITS = 'unexpected-failed-units'
R_DIMENSIONS = 'frame-dimensions'
R_UNIFORM = 'uniform-frame'       # single-colour (e.g. blank white) fill
R_OK = 'p0-genuine-compositing'

# input verdicts (independent of rendering)
I_NOT_MEASURED = 'not-measured'
I_NO_CLAIM = 'no-claim'
I_CAUSAL = 'causal'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b''):
            h.update(chunk)
    return h.hexdigest()


def atomic_write_json(path, obj):
    """Durable write: tmp file + atomic rename on the same filesystem."""
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2) + '\n')
    tmp.replace(path)


def parse_p0_console(text):
    """Pure parser: the P0 facts a stock-lane console carries."""
    facts = {
        'report_done': 'NAC_FULLOS_REPORT_DONE' in text,
        'multi_user_active': None,
        'units': {}, 'procs': {}, 'names': {},
        'bridge_frame': 'NAC_NATIVE_FB_FRAME' in text,
        'failed_units': [],
        # LVDS flips the tablet's evdev index (input0 without LVDS, input3
        # with LVDS on — the Continental gesture devices take input0/1/2);
        # record the ACTUAL index instead of requiring a fixed one. The bind
        # alone is capability evidence, distinct from event delivery.
        'tablet_device_index': _tablet_index(text),
        'tablet_hid': 'hid-generic' in text and 'QEMU USB Tablet' in text,
        'hmi_status_127': _hmi_status_127(text),
        'broker_hmi_wait': _broker_hmi_wait(text),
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


def _tablet_index(text):
    """Pure: the evdev index the QEMU USB Tablet actually bound as, or None."""
    m = re.search(r'input: QEMU QEMU USB Tablet as \S*input/input(\d+)', text)
    return int(m.group(1)) if m else None


def _hmi_status_127(text):
    """Pure: the HMI app unit's status=127 failure lines (exit code evidence).

    This is the report-ordering blocker observation (the broker's HMI wait
    never resolves); the loader diagnosis is owned by the runtime worker.
    """
    return [line.strip()[:200] for line in text.splitlines()
            if 'status=127' in line]


def _broker_hmi_wait(text):
    """Pure: the broker's own HMI-wait outcome line, when it ever printed."""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('NAC_FULLOS_BROKER_HMI '):
            return s[:200]
    return None


def parse_report_watch(text):
    """Pure parser for NAC_REPORTWATCH_* passive observer markers."""
    samples = []
    cur = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('NAC_REPORTWATCH_SAMPLE '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            cur = {'uptime_s': float(kv['uptime']) if 'uptime' in kv else None,
                   'report': {}, 'timer': {}, 'broker': {}, 'hmiunit': {},
                   'multiuser': None}
            samples.append(cur)
        elif cur is None:
            continue
        elif s.startswith('NAC_REPORTWATCH_REPORT '):
            cur['report'].update(
                dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok))
        elif s.startswith('NAC_REPORTWATCH_TIMER '):
            cur['timer'].update(
                dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok))
        elif s.startswith('NAC_REPORTWATCH_BROKER '):
            cur['broker'].update(
                dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok))
        elif s.startswith('NAC_REPORTWATCH_HMIUNIT '):
            cur['hmiunit'].update(
                dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok))
        elif s.startswith('NAC_REPORTWATCH_MULTIUSER '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            cur['multiuser'] = kv.get('state')
    return {'samples': len(samples), 'latest': samples[-1] if samples else None}


def find_first_genuine_ui_frame(frames):
    """Pure: first 1920x720 non-black, non-uniform-white frame (prefers post-report)."""
    post = [f for f in frames if not f.get('pre_report')]
    pre = [f for f in frames if f.get('pre_report')]
    for group in (post, pre):
        for f in group:
            if (f.get('w') == 1920 and f.get('h') == 720
                    and f.get('nonblack', 0) > 0
                    and not f.get('uniform_white')):
                return {
                    'tag': f.get('tag'),
                    'png_path': f.get('png_path') or f.get('path'),
                    'w': f['w'],
                    'h': f['h'],
                    'nonblack': f['nonblack'],
                    'pre_report': bool(f.get('pre_report')),
                }
    return None


def _find_rootfs_path():
    """Resolve the same rootfs path as run-native-qemu.sh."""
    assets = os.environ.get('NAC_ASSETS')
    if not assets:
        assets = str(ROOT)
        if not (ROOT / 'firmware').is_dir():
            home = os.environ.get('HOME')
            if home:
                assets = str(Path(home) / 'Documents/peugeot')
    assets_path = Path(assets)
    if not assets_path.is_absolute():
        assets_path = ROOT / assets_path
    path = assets_path / 'firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img'
    return path.resolve() if path.is_file() else None


def record_hash(path, phase, errors):
    try:
        return sha256(path) if path else None
    except OSError as exc:
        errors[phase] = str(exc)
        return None


def launcher_options(argv):
    """Recognize the launcher's ps spelling only. ps does not shell-quote."""
    if not isinstance(argv, str) or not argv or '\n' in argv:
        return None
    parts = re.split(r' +(?=-)', argv)
    if Path(parts[0]).name != 'qemu-system-arm':
        return None
    options = {}
    for part in parts[1:]:
        key, _, value = part.partition(' ')
        if key not in {
                '-M', '-accel', '-smp', '-m', '-device', '-display', '-monitor',
                '-serial', '-nic', '-plugin', '-qmp', '-kernel', '-dtb',
                '-initrd', '-append', '-drive'} or not value:
            return None
        options.setdefault(key, []).append(value)
    return options


def launcher_fields(fields):
    options = {}
    for field in fields:
        key, sep, value = field.partition('=')
        if (not sep or not value or key in options
                or not re.fullmatch(r'[a-zA-Z0-9_-]+', key)
                or (key != 'file' and re.search(r'\s', value))):
            return None
        options[key] = value
    return options


def matches_process(pid, argv, qmp_path):
    options = launcher_options(argv)
    if not options or options.get('-qmp') != [
            f'unix:{qmp_path},server=on,wait=off']:
        return False
    comm = subprocess.run(['ps', '-p', str(pid), '-o', 'comm='],
                          capture_output=True, text=True)
    return comm.returncode == 0 and Path(comm.stdout.strip()).name == 'qemu-system-arm'


def inspect_rootfs_drive(argv, rootfs_path):
    """Check that observed QEMU argv attaches the independently hashed rootfs.

    Snapshot is accepted only on the exact expected image drive, not from an
    unrelated extra drive elsewhere in the command line.
    """
    result = {
        'observed': False,
        'path': None,
        'path_match': False,
        'id': None,
        'format': None,
        'snapshot': None,
        'snapshot_on': False,
        'sd_device_attached': False,
        'verified': False,
        'matching_drive_count': 0,
    }
    if not argv or not rootfs_path:
        return result
    try:
        expected = Path(rootfs_path).resolve(strict=True)
    except (OSError, RuntimeError):
        return result

    args = launcher_options(argv)
    if not args:
        return result
    matches, ids = [], set()
    for spec in args.get('-drive', []):
        options = launcher_fields(spec.split(','))
        if (not options or set(options) != {'file', 'if', 'id', 'format', 'snapshot'}
                or options['id'] in ids or options['if'] != 'none'
                or options['snapshot'] != 'on' or options['format'] != 'raw'
                or ':' in options['file']):
            return result
        ids.add(options['id'])
        try:
            # run-native-qemu.sh changes directory to the repository root.
            if (ROOT / options['file']).samefile(expected):
                matches.append(options)
        except (OSError, ValueError, RuntimeError):
            return result

    result['matching_drive_count'] = len(matches)
    if len(matches) != 1:
        return result
    drive = matches[0]
    attached = []
    for spec in args.get('-device', []):
        model, *fields = spec.split(',')
        properties = launcher_fields(fields)
        if not model or properties is None:
            return result
        if properties.get('drive') == 'nacroot':
            attached.append(model)
    sd_device_attached = attached == ['sd-card']
    result.update(
        observed=True,
        path=drive.get('file'),
        path_match=True,
        id=drive.get('id'),
        format=drive.get('format'),
        snapshot=drive.get('snapshot'),
        snapshot_on=(drive.get('id') == 'nacroot'
                     and drive.get('snapshot') == 'on'
                     and sd_device_attached),
        sd_device_attached=sd_device_attached,
    )
    result['verified'] = (
        drive.get('id') == 'nacroot'
        and drive.get('format') == 'raw'
        and drive.get('snapshot') == 'on'
        and sd_device_attached
    )
    return result


def assess_rootfs_integrity(rootfs_path, sha_before, sha_after, argv):
    """Require a stable independent hash and the matching observed QEMU drive."""
    sha_match = bool(
        isinstance(sha_before, str)
        and re.fullmatch(r'[0-9a-f]{64}', sha_before)
        and sha_before == sha_after
    )
    drive = inspect_rootfs_drive(argv, rootfs_path)
    return {
        'sha256_before': sha_before,
        'sha256_after': sha_after,
        'sha_match': sha_match,
        'qemu_drive': drive,
        'verified': bool(sha_match and drive['verified']),
    }


def build_spawn_env(environ=None, qmp_path=None):
    """Env for the run-native-qemu.sh --stock-os child (pure).

    NAC_STOCK_DISPMGR_TRACE defaults ON ('1'): classify_rendering requires
    NAC_DISPMGR sample rows for sustained DispMgr readiness
    (dispmgr-not-sustained), but those markers are only packed into the
    GAL-shim overlay when build_gal_shim_overlay sees the var == '1' — a
    witness run whose caller forgot it false-fails with zero samples
    (W71 slots 3/4/5: dispmgr_samples=0, no NAC_DISPMGR lines at all).
    An explicit caller NAC_STOCK_DISPMGR_TRACE=0 is preserved as opt-out;
    any other unset/non-'0' value becomes '1' so the observer is reliably
    present on this lane.
    """
    env = dict(os.environ if environ is None else environ)
    if env.get('NAC_STOCK_DISPMGR_TRACE') != '0':
        env['NAC_STOCK_DISPMGR_TRACE'] = '1'
    env['NAC_NATIVE_DISPLAY'] = 'none'
    if qmp_path is not None:
        env['NAC_NATIVE_QMP'] = str(qmp_path)
    return env


def parse_dispmgr(text):
    """Pure parser for the dispmgr-watch.sh NAC_DISPMGR_* console markers.

    Sustained DispMgr readiness is judged from these samples, never from a
    single name-ownership instant. Absent markers = unknown (fail closed).
    """
    parsed = {'samples': 0, 'active_states': [], 'bus_names': {},
              'device_opens': set(), 'done': False}
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('NAC_DISPMGR_SAMPLE '):
            parsed['samples'] += 1
        elif s.startswith('NAC_DISPMGR_UNIT '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if 'ActiveState' in kv:
                parsed['active_states'].append(kv['ActiveState'])
        elif s.startswith('NAC_DISPMGR_BUS '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if kv.get('name'):
                parsed['bus_names'][kv['name']] = kv.get('owner')
        elif s.startswith('NAC_DISPMGR_OPEN '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if kv.get('path'):
                parsed['device_opens'].add(kv['path'])
        elif s.startswith('NAC_DISPMGR_DONE'):
            parsed['done'] = True
    return parsed


def dispmgr_sustained(parsed, min_active=2):
    """Pure: sustained DispMgr unit readiness vs one-instant name ownership.

    The actual good runs start 'activating' then go 'active' for the rest of
    the sample window. Rule: allow ANY initial non-active prefix, require at
    least min_active 'active' samples, and NO non-active state after the
    first 'active' (no subsequent loss). Fewer than min_active active
    samples or any loss -> False. No samples at all -> None (unknown: fail
    closed upstream). Name ownership is NOT folded in here.
    """
    states = parsed.get('active_states', [])
    if not states:
        return None
    first_active = None
    for i, s in enumerate(states):
        if s == 'active':
            first_active = i
            break
    if first_active is None or len(states) - first_active < min_active:
        return False
    return all(s == 'active' for s in states[first_active:])


def frame_uniform_white(data):
    """Pure: is this PPM a (near-)uniform blank white fill?

    A blank 0xff framebuffer fill is 'lit' and full-size but is NOT UI
    compositing. Samples every 7th pixel; white = every channel >= 0xf8.
    True only when >=99% of sampled pixels are white.
    """
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    if not m:
        return False
    w, h = int(m.group(1)), int(m.group(2))
    body = data[m.end():m.end() + w * h * 3]
    if len(body) != w * h * 3:
        return False
    n = total = 0
    for i in range(0, len(body), 7 * 3):
        total += 1
        if body[i] >= 0xf8 and body[i + 1] >= 0xf8 and body[i + 2] >= 0xf8:
            n += 1
    return total > 0 and n / total >= 0.99


def to_abs(pixel, extent):
    """Map a pixel coordinate into the usb-tablet absolute range 0..0x7FFF."""
    return max(0, min(0x7FFF, int(round(pixel * 0x7FFF / max(1, extent - 1)))))


def abs_to_px(value, extent):
    """Map a usb-tablet absolute value (0..0x7FFF) back to a scanout pixel."""
    return int(round(max(0, min(0x7FFF, value)) * max(1, extent - 1) / 0x7FFF))


def ppm_pixel(data, x, y):
    """Pure: RGB triple at (x, y) of a P6 PPM, or None when out of range."""
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    if not m:
        return None
    w, h = int(m.group(1)), int(m.group(2))
    if not (0 <= x < w and 0 <= y < h):
        return None
    off = m.end() + (y * w + x) * 3
    body = data[off:off + 3]
    if len(body) != 3:
        return None
    return [body[0], body[1], body[2]]


def _ppm_window_stats(data, x, y, radius=32):
    """Pure: non-black fraction and sharp-edge density around (x, y).

    W68 (Wave 67 Slot 4): the click target (109,142) sampled a non-black
    pixel --- `on_content=true` --- yet the frame there is only the smooth
    blue gradient sidebar: no icon, button, clock or text anywhere in the
    window (measured: 65x65 window non-black fraction 1.0, largest
    adjacent-pixel step 4/765). A single pixel cannot distinguish that
    background from a widget, so the window is measured too: adjacent
    pixels whose summed channel jump exceeds 60 count as edges. An
    edge-free, mostly-lit window is smooth background, not a control.
    Returns None when the frame cannot be read.
    """
    if ppm_pixel(data, x, y) is None:
        return None
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    w, h = int(m.group(1)), int(m.group(2))
    nb = tot = edges = etot = 0
    for wy in range(max(0, y - radius), min(h, y + radius + 1)):
        prev = None
        for wx in range(max(0, x - radius), min(w, x + radius + 1)):
            p = ppm_pixel(data, wx, wy)
            tot += 1
            if sum(p) > CONTENT_MIN_SUM:
                nb += 1
            if prev is not None:
                etot += 1
                if sum(abs(a - b) for a, b in zip(p, prev)) > 60:
                    edges += 1
            prev = p
    return {'window_nonblack_frac': round(nb / tot, 4) if tot else 0.0,
            'window_edge_frac': round(edges / etot, 4) if etot else 0.0}


def click_target_evidence(data, x, y, min_sum=CONTENT_MIN_SUM):
    """Pure: is the QMP click target on rendered content or on empty field?

    A zero-delta click means two very different things depending on this: an
    event that never arrived, or an event that arrived over a black area with
    nothing to activate. The 2026-12-13 stock frames render only the left/right
    sidebars (columns 0-251 and 1665-1919 at 1920x720), so the default centre
    target (960,360) sits on empty black field. Recording the sampled pixel
    keeps the input verdict honest without changing the pass rule.

    W68: the window statistics (_ppm_window_stats) separate a third case the
    single pixel conflates --- a lit but smooth, widget-free background
    (the Slot 4 sidebar gradient at (109,142)).
    """
    rgb = ppm_pixel(data, x, y)
    if rgb is None:
        return {'x': x, 'y': y, 'pixel': None, 'on_content': None,
                'detail': 'target outside the frame'}
    ev = {'x': x, 'y': y, 'pixel': rgb,
          'on_content': sum(rgb) > min_sum,
          'detail': ('target pixel is rendered content'
                     if sum(rgb) > min_sum else
                     'target pixel is empty (black) field')}
    stats = _ppm_window_stats(data, x, y)
    if stats:
        ev.update(stats)
    return ev


def build_pointer_move(x_px, y_px, w, h):
    """Absolute pointer move only (no button), as one QMP event batch."""
    return [[{'type': 'abs', 'data': {'axis': 'x', 'value': to_abs(x_px, w)}},
             {'type': 'abs', 'data': {'axis': 'y', 'value': to_abs(y_px, h)}}]]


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
        try:
            self.f.write(json.dumps(obj).encode() + b'\n')
            self.f.flush()
            while True:
                line = self.f.readline()
                if not line:
                    raise RuntimeError('QMP connection closed')
                msg = json.loads(line)
                if 'return' in msg or 'error' in msg:
                    return msg
        except (BrokenPipeError, ConnectionResetError) as exc:
            raise RuntimeError('QMP connection closed') from exc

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
    """Count differing RGB pixels; -1 if frames are not comparable."""
    a, b = Path(a_path).read_bytes(), Path(b_path).read_bytes()
    return _ppm_changes(a, b)[0]


def sustained_causal(post_click_min_px, anim_floor_px):
    """Pure: the strict sustained input gate, unchanged.

    True iff post_click_min_px > max(CAUSAL_MIN_PX,
    CAUSAL_ANIM_FACTOR * max(0, anim_floor_px)). This is the ONLY
    predicate that can make a run causal (and, with the rest of the
    ladder, pass); the reaction classes below never override it.
    """
    return bool(post_click_min_px > max(
        CAUSAL_MIN_PX, CAUSAL_ANIM_FACTOR * max(0, anim_floor_px or 0)))


def classify_reaction(causal, post_click_min_px, post_click_max_px,
                      anim_floor_px):
    """Pure: diagnostic reaction class; never feeds the pass gate.

    - `sustained-causal` iff causal is True (the strict gate passed);
    - `transient-reaction` iff not causal but some single post-click
      frame cleared the same magnitude bar (e.g. the W68 Slot 4
      LOADING overlay, 50,900 px on post-1, auto-dismissed before
      post-2 so the sustained min stayed ~0);
    - `localized-reaction` iff not causal but the sustained min is at
      least LOCALIZED_MIN_PX and still clears 3x the animation floor
      (e.g. W68 Slot 3: 2,213 px sustained across post-1..3, below the
      20,000 px causal bar);
    - `none` otherwise. None values count as no measured reaction.
    """
    if causal is True:
        return 'sustained-causal'
    anim = max(0, anim_floor_px or 0)
    if (post_click_max_px or 0) > max(CAUSAL_MIN_PX,
                                     CAUSAL_ANIM_FACTOR * anim):
        return 'transient-reaction'
    floor_px = post_click_min_px or 0
    if floor_px >= LOCALIZED_MIN_PX and \
            floor_px > CAUSAL_ANIM_FACTOR * anim:
        return 'localized-reaction'
    return 'none'


def ppm_diff_bbox(a_data, b_data):
    """Pure: bbox of differing pixels between two P6 PPM byte strings.

    Returns the half-open [x_min, y_min, x_max_exclusive,
    y_max_exclusive] box (the convention of
    tools/statusline_acceptance.py), or None when zero pixels differ
    or the frames are not comparable (bad header, dimension mismatch,
    truncated body). Identical rows are skipped wholesale, so a
    localized change in a mostly static scanout stays cheap.
    """
    return _ppm_changes(a_data, b_data)[1]


def _p6_frame(data):
    """Single 8-bit QMP frame. Consume exactly one separator before RGB."""
    if not data.startswith(b'P6'):
        return None
    pos = 2
    fields = []
    for _ in range(3):
        start = pos
        while pos < len(data):
            if data[pos] in b' \t\r\n\v\f':
                pos += 1
            elif data[pos] == ord('#'):
                end = re.search(rb'[\r\n]', memoryview(data)[pos:])
                if not end:
                    return None
                pos += end.end()
            else:
                break
        if pos == start:
            return None
        start = pos
        while pos < len(data) and 48 <= data[pos] <= 57:
            pos += 1
        if not 1 <= pos - start <= 10:
            return None
        fields.append(int(data[start:pos]))
    width, height, maximum = fields
    if not width or not height or maximum != 255:
        return None
    if pos >= len(data) or data[pos] not in b' \t\r\n\v\f':
        return None
    # Match frame_provenance.decode_ppm. A bare CR plus a first LF
    # sample is indistinguishable from truncated CRLF. Fail closed
    # in that case, never retry with a shorter delimiter.
    pos += 2 if data.startswith(b'\r\n', pos) else 1
    if len(data) - pos != width * height * 3:
        return None
    return width, height, data[pos:]


def _ppm_changes(a_data, b_data):
    a, b = _p6_frame(a_data), _p6_frame(b_data)
    if not a or not b or a[:2] != b[:2]:
        return -1, None
    wa, ha, a_body = a
    b_body = b[2]
    count = 0
    x_min, y_min, x_max, y_max = wa, ha, -1, -1
    stride = wa * 3
    for y in range(ha):
        row_a = a_body[y * stride:(y + 1) * stride]
        row_b = b_body[y * stride:(y + 1) * stride]
        if row_a == row_b:
            continue
        for x in range(wa):
            off = x * 3
            if row_a[off:off + 3] != row_b[off:off + 3]:
                count += 1
                x_min = min(x_min, x)
                x_max = max(x_max, x)
                y_min = min(y_min, y)
                y_max = max(y_max, y)
    if x_max < 0:
        return 0, None
    return count, [x_min, y_min, x_max + 1, y_max + 1]


def diff_bbox(a_path, b_path):
    """Count-free counterpart of diff_pixels: differing-pixel bbox.

    Reads both frames (like diff_pixels) and delegates to
    ppm_diff_bbox; None when the frames are identical or incomparable.
    """
    a, b = Path(a_path).read_bytes(), Path(b_path).read_bytes()
    return ppm_diff_bbox(a, b)


def build_post_click_evidence(baseline, posts):
    """Pure-ish (file reads): per-frame post-click diffs vs one baseline.

    `baseline` is the control-3 frame dict (tag recorded so the
    comparison is auditable), `posts` the post-1..3 frame dicts in
    capture order. Returns the three structured fields surfaced in
    input_causality: per-frame pixel diffs, their max (None when no
    post frame / no baseline), and per-frame bboxes (None per frame
    when that frame is identical to the baseline or incomparable).
    """
    if baseline is None:
        return {'post_click_per_frame_px': [], 'post_click_max_px': None,
                'post_click_bboxes': [], 'post_click_baseline_tag': None}
    per_frame, bboxes = [], []
    for post in posts or []:
        per_frame.append(diff_pixels(baseline['path'], post['path']))
        bboxes.append(diff_bbox(baseline['path'], post['path']))
    return {
        'post_click_per_frame_px': per_frame,
        'post_click_max_px': max(per_frame) if per_frame else None,
        'post_click_bboxes': bboxes,
        'post_click_baseline_tag': baseline.get('tag'),
    }


def preceding_frame(base, control):
    """Pure: the frame captured immediately before probe-1.

    Capture order is pre-1..3, control-1..3, probe-1, so the honest
    baseline is control-3 (the last control frame), falling back to the
    last captured baseline frame when no control frame landed. Diffing
    against the FIRST baseline frame (pre-1) is a false positive factory:
    in the W65 runs the scanout went black between pre-2 and pre-3, so
    pre-1 vs the (black) probe frame reported delta_px=338600 and
    verdict=pointer-visible although nothing moved at all.
    """
    if control:
        return control[-1]
    if base:
        return base[-1]
    return None


def build_pointer_probe(baseline, probe, click_x, click_y):
    """Pure: pointer-probe evidence for one probe frame vs its baseline.

    The delta is computed STRICTLY against `baseline` (the immediately
    preceding captured frame, see preceding_frame); the baseline tag is
    recorded so the comparison is auditable from result.json alone.
    """
    delta = diff_pixels(baseline['path'], probe['path'])
    visible = bool(delta and delta > 0)
    return {
        'from_px': [click_x, click_y],
        'to_px': [POINTER_PROBE_X, POINTER_PROBE_Y],
        'to_abs': [to_abs(POINTER_PROBE_X, 1920),
                   to_abs(POINTER_PROBE_Y, 720)],
        'baseline_tag': baseline.get('tag'),
        'delta_px': delta,
        'verdict': ('pointer-visible' if visible else 'no-change'),
        'detail': ('abs-move alone changed the scanout: the '
                   'compositor drew/moved its cursor (a pointer '
                   'seat owns the hover position)' if visible else
                   'abs-move alone changed nothing: expected on a '
                   'wl_touch-only seat, where hover carries no touch '
                   'point and the MT bridge emits nothing until a '
                   'press; this does not prove non-delivery'),
    }


def follow_text(console_path):
    """Full console text so far."""
    return Path(console_path).read_bytes().decode('utf-8', 'replace')


def wait_home_bus(console_path, proc, budget=65):
    """Diagnostic only, after screenshots. Never extend a failed boot."""
    start = time.monotonic()
    while True:
        text = follow_text(console_path)
        end = re.search(r'^NAC_HOME_BUS_END t_ms=(\d+) closed=([01]) signals=(\d+) '
                        r'ignored=(\d+) changes=(\d+) overflow=(\d+)\r?$', text, re.M)
        armed = re.search(r'^NAC_HOME_BUS_ARMED t_ms=(\d+) deadline_ms=(\d+)', text, re.M)
        failure = re.search(r'^NAC_HOME_BUS_ERROR=(\w+)', text, re.M)
        elapsed = time.monotonic() - start
        result = {'end_seen': bool(end), 'wait_s': round(elapsed, 2)}
        if end:
            result.update(zip(('end_ms', 'closed', 'signals', 'ignored', 'changes', 'overflow'),
                              map(int, end.groups())))
            return result
        if failure:
            reason = 'listener-' + failure[1]
        elif 'nac-home-bus.service: main process exited' in text or (
                'Unit nac-home-bus.service entered failed state' in text):
            reason = 'listener-service-exited'
        elif proc.poll() is not None:
            reason = 'launcher-exited'
        elif not armed:
            reason = 'no-armed-marker-after-captures'
        elif elapsed >= budget:
            reason = 'host-wait-limit'
        else:
            time.sleep(min(0.5, budget - elapsed))
            continue
        result['missing_reason'] = reason
        if armed:
            result['listener_deadline_ms'] = int(armed[2])
        return result


def last_confirmed_stage(text):
    """Pure: the latest known stage marker BY POSITION in the console.

    Returns {'marker', 'line'} or None. A marker split across two UART-wrapped
    console lines is not counted (honest miss).
    """
    best = None
    for marker in STAGE_MARKERS:
        pos = text.rfind(marker)
        if pos < 0:
            continue
        line_start = text.rfind('\n', 0, pos) + 1
        line = text[line_start:].split('\n', 1)[0].strip()
        if best is None or pos > best[0]:
            best = (pos, marker, line)
    return None if best is None else {
        'marker': best[1], 'line': best[2][:200]}


def next_diag_time(count, since_t):
    """Pure schedule: when the next pre-report diagnostic frame is due.

    First snapshot immediate once QMP is reachable, then every DIAG_POLL_S,
    bounded by DIAG_MAX_FRAMES (None = never again).
    """
    if count >= DIAG_MAX_FRAMES:
        return None
    return since_t + (0 if count == 0 else count * DIAG_POLL_S)


def stage_transition(timeline, stage, now_s):
    """Pure: append a stage transition when the confirmed stage changes.

    timeline: mutable list of {'marker','at_s','line'}; returns it.
    """
    if stage and (not timeline or stage['marker'] != timeline[-1]['marker']):
        timeline.append({'marker': stage['marker'],
                         'at_s': round(now_s, 1), 'line': stage['line']})
    return timeline


def parse_report_waits(text):
    """Pure: the guest report-stall trigger evidence — bounded report.sh waits.

    The report can never print NAC_FULLOS_REPORT_DONE inside any witness
    deadline when its serially stacked bounded waits (mock-net 240 s, broker
    master 240 s, master/NSM name wait up to 300 s) all run to their bound;
    every one of them shows as a console 'wait=<n>s' line. Returns the wait
    lines and the max bounded wait seen, so a timeout names its trigger.
    """
    waits = []
    for line in text.splitlines():
        s = line.strip()
        if ('wait=' in s or 'waited=' in s) and (
                s.startswith('NAC_FULLOS_BROKER') or
                s.startswith('NAC_FULLOS_MOCK') or
                s.startswith('NAC_FULLOS_REPORT_WAIT') or
                s.startswith('NAC_MOCK_')):
            waits.append(s[:200])
    max_wait = None
    for line in waits:
        m = re.search(r'wait(?:ed)?=(\d+)s', line)
        if m:
            v = int(m.group(1))
            max_wait = v if max_wait is None else max(max_wait, v)
    return {'lines': waits, 'max_wait_s': max_wait, 'n_waits': len(waits)}


def shoot(qmp, out, tag, pre_report=None):
    p = out / f'{tag}.ppm'
    reply = qmp.screendump(p)
    if 'error' in reply:
        return None
    data = p.read_bytes()
    w, h, lit = ppm_stats(data)
    return {'tag': tag, 'path': str(p), 'w': w, 'h': h, 'nonblack': lit,
            'uniform_white': frame_uniform_white(data),
            'pre_report': pre_report}


def qemu_descendants(root_pid):
    """Live qemu-system-arm descendants of root_pid only: [(pid, argv)].

    Ancestry-scoped: another lane's QEMU can never appear here, whatever its
    state, because its chain does not lead to this run's child pid.
    """
    out = subprocess.run(['ps', '-ww', '-Ao', 'pid=,ppid=,command='],
                         stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL).stdout.decode()
    rows, order = {}, []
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
        walk_ppid, depth = rows[pid][0], 0
        while walk_ppid in rows and depth < 64:
            if walk_ppid == root_pid:
                found.append((pid, rows[pid][1]))
                break
            walk_ppid = rows[walk_ppid][0]
            depth += 1
    return found


def verify_run_cleanup(proc, qmp_path, observed):
    """Verify that the launcher and run-owned processes are no longer live."""
    result = {'verified_no_descendants': False}
    if proc.poll() is None:
        return dict(result, detail='launcher still running')

    # Reparenting preserves the process group. If QEMU moved out of the
    # group, its private QMP argument or previously observed PID can still
    # veto cleanup. A reused PID can veto the verdict but is never signaled.
    observed_pid = observed['pid'] if observed else None
    qmp_arg = re.escape(f'unix:{qmp_path},server=on,wait=off')
    qmp_option = re.compile(rf'(?:^|\s)-qmp\s+{qmp_arg}(?=\s|$)')
    try:
        snapshot = subprocess.run(['ps', '-ww', '-Ao', 'pid=,pgid=,stat=,command='],
                                  capture_output=True, text=True)
        snapshot.check_returncode()
        rows = [line.split(None, 3) for line in snapshot.stdout.splitlines()
                if line.strip()]
        processes = [(int(pid), int(pgid), stat, argv)
                     for pid, pgid, stat, argv in rows]
        if not any(pid == os.getpid() for pid, _, _, _ in processes):
            raise ValueError('process table is missing the witness')
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return dict(result, detail=f'cleanup process scan failed: {exc}')

    remaining = sorted(pid for pid, pgid, stat, argv in processes
                       if not stat.startswith('Z') and
                       (pgid == proc.pid or pid == observed_pid
                        or qmp_option.search(argv)))
    return {'verified_no_descendants': not remaining, 'remaining_pids': remaining,
            'detail': ('run processes still live' if remaining else
                       'launcher exited; no live process with run group, '
                       'QMP argument or observed PID')}


def classify_rendering(facts, frames, snapshot_observed, dispmgr=None,
                       rootfs_integrity=None):
    """Pure rendering verdict ladder; no side effects, no pass fabrication.

    The report gate is FIRST after snapshot: pre-report diagnostic frames are
    recorded evidence but can never produce a pass (fail closed).

    dispmgr: parse_dispmgr() output (may be {} when the lane ran no watch).
    Sustained NAC_DISPMGR readiness is required for a pass — name ownership
    at one instant is NOT sustained readiness.
    """
    dispmgr = dispmgr or {}
    c = {
        'wayland_active': facts['units'].get('wayland.service') == 'active',
        'winston_pid': facts['procs'].get('wayland-viv-compositor', 0),
        'dispmgr_pid': facts['procs'].get('DispMgrDaemon', 0),
        'surfacemgr_pid': facts['procs'].get('SurfaceManager', 0),
        'names_owned': {n: facts['names'].get(n, False) for n in WANT_NAMES},
        'dispmgr_samples': dispmgr.get('samples', 0),
        'dispmgr_active_states': list(dispmgr.get('active_states', [])),
        'dispmgr_sustained': dispmgr_sustained(dispmgr),
        'dispmgr_device_opens': sorted(dispmgr.get('device_opens', set())),
        'dispmgr_done': bool(dispmgr.get('done')),
        'bridge_frame': facts['bridge_frame'],
        'multi_user_active': facts['multi_user_active'],
        'snapshot_observed': bool(snapshot_observed),
        'rootfs_integrity_verified': bool(
            rootfs_integrity
            and rootfs_integrity.get('verified') is True
            and rootfs_integrity.get('sha_match') is True
            and (rootfs_integrity.get('qemu_drive') or {}).get('verified')
            is True),
        'unexpected_failed_units': [u for u in facts['failed_units']
                                    if u not in KNOWN_FAILED_UNITS],
    }
    c['missing_evidence'] = [k for k, v in (
        ('wayland.service unit row', 'wayland.service' in facts['units']),
        ('winston proc row', 'wayland-viv-compositor' in facts['procs'] or
         c['wayland_active']),
        ('DispMgrDaemon proc row', 'DispMgrDaemon' in facts['procs']),
        ('SurfaceManager proc row', 'SurfaceManager' in facts['procs']),
        ('DisplayManager name row', 'com.contiautomotive.DisplayManager' in
         facts['names']),
        ('NAC_DISPMGR sample rows', c['dispmgr_samples'] > 0),
        ('rootfs hash and observed drive identity',
         c['rootfs_integrity_verified']),
    ) if not v]
    accept_frames = [f for f in frames if not f.get('pre_report')]
    eval_frames = accept_frames if accept_frames else frames
    lit_dims = bool(eval_frames) and all(f['w'] == 1920 and f['h'] == 720
                                         for f in eval_frames)
    c['frames_exact_dims'] = lit_dims
    c['frames_lit'] = bool(eval_frames) and all(f['nonblack'] > 0
                                                for f in eval_frames)
    c['frames_uniform_white'] = [f['tag'] for f in eval_frames
                                 if f.get('uniform_white')]
    # the ONE confirmed well-known name (DisplayManager) is required;
    # process evidence is recorded but does not substitute for it, and
    # DisplayConfigurationService is not a well-known name at all (RE:
    # unique connection) and is never required here
    name_ok = all(c['names_owned'].values())

    if not c['snapshot_observed']:
        verdict = R_NO_SNAPSHOT
    elif not facts['report_done']:
        # fail closed: diagnostic/pre-report frames do not substitute
        verdict = R_NO_REPORT
    elif not c['rootfs_integrity_verified']:
        verdict = R_ROOTFS
    elif facts['bridge_frame']:
        verdict = R_BRIDGE
    elif c['multi_user_active'] != 'active':
        verdict = R_NO_MULTIUSER
    elif not c['wayland_active'] and not c['winston_pid']:
        verdict = R_NO_COMPOSITOR
    elif not (c['winston_pid'] and c['dispmgr_pid'] and c['surfacemgr_pid']):
        verdict = R_PARTIAL
    elif not name_ok:
        verdict = R_NAMES
    elif c['dispmgr_sustained'] is not True:
        # one-instant name ownership is not sustained readiness: the
        # NAC_DISPMGR samples must show the unit active across the window
        verdict = R_NOT_SUSTAINED
    elif c['unexpected_failed_units']:
        verdict = R_FAILED_UNITS
    elif not (lit_dims and c['frames_lit']):
        verdict = R_DIMENSIONS
    elif c['frames_uniform_white']:
        # a blank white fill is lit and full-size but is NOT UI compositing
        verdict = R_UNIFORM
    else:
        verdict = R_OK
    c['verdict'] = verdict
    return c


def parse_input_path(text):
    """Pure: the seat-binding evidence a W63 stock-lane console carries.

    Three independent facts are parsed, all from the unmodified stock stack:

    * `NAC_INPUT_SEAT ...` markers from the lane's own seat-binding helper
      (seat -> device, generated compositor config path, state);
    * the client-side seat filter line `seat #N not in filter, ignoring` that
      the patched libwayland-client (WL_SEAT_FILTER, inherited by every stock
      service from /etc/systemd/system.conf DefaultEnvironment) prints for
      every seat it refuses to bind — seat #1 is the one clients do bind;
    * the compositor's own `ignore-evdev: ...` config warnings (its device
      allow/deny list is config-only: the udev input plugin is not loaded);
    * `mt_emits`: the MT touch bridge's `NAC_MT_TOUCH_EMIT press/release`
      lines (up to 10) — delivery evidence at the bridge, still not by
      itself a shipped-client reaction (that remains the causal gate).

    `seat_bound` is the honest "the emulated HID pointer is a device of the
    client-visible seat" statement; it is evidence, never a delivery claim.
    """
    markers = [line.strip() for line in text.splitlines()
               if line.strip().startswith('NAC_INPUT_SEAT')]
    seats, state, config = {}, None, None
    for line in markers:
        if not line.startswith('NAC_INPUT_SEAT '):
            continue
        kv = dict(tok.split('=', 1) for tok in line.split()[1:] if '=' in tok)
        if kv.get('seat'):
            seats[kv['seat']] = kv.get('device')
        if kv.get('state'):
            state = kv['state']
        if kv.get('config'):
            config = kv['config']
    return {
        'markers': markers[:16],
        'seat_devices': seats,
        'seat1_device': seats.get('1'),
        'seat_bound': bool(seats.get('1')),
        'state': state,
        'config': config,
        'client_seat_filter_ignored': [
            line.strip()[:200] for line in text.splitlines()
            if 'not in filter, ignoring' in line][:4],
        'ignore_evdev_warnings': [
            line.strip()[:200] for line in text.splitlines()
            if line.strip().startswith('ignore-evdev:')][:4],
        'mt_emits': [
            line.strip()[:200] for line in text.splitlines()
            if 'NAC_MT_TOUCH_EMIT' in line][:10],
    }


def parse_vuc_persist(text):
    """Pure: summary of the VUC/persist console markers, when present.

    Two marker families ride the same console: the launcher's
    `NAC_STOCK_VUC_PERSIST hook=...` line (host stdout, pumped into
    console.log) and the guest hook's `NAC_VUC_PERSIST_*` lines
    (BEGIN/NTW/VUC/DEVICE/READY/FAIL). Reported verbatim (truncated
    like the other line lists) with family split, total count, and
    the READY/FAIL outcome — evidence only, never a verdict input.
    Absent markers are an explicit present=False, not a guess.
    """
    lines = [line.strip()[:200] for line in text.splitlines()
             if 'NAC_STOCK_VUC_PERSIST' in line
             or 'NAC_VUC_PERSIST' in line]
    stock_lines = [line for line in lines
                   if 'NAC_STOCK_VUC_PERSIST' in line]
    persist_lines = [line for line in lines
                     if 'NAC_VUC_PERSIST' in line]
    return {
        'present': bool(lines),
        'lines': lines,
        'stock_lines': stock_lines,
        'persist_lines': persist_lines,
        'n_lines': len(lines),
        'ready': any('NAC_VUC_PERSIST_READY' in line
                     for line in persist_lines),
        'failed': any('NAC_VUC_PERSIST_FAIL' in line
                      for line in persist_lines),
    }


def classify_input(facts, measured, causal, qmp_errors, path=None, target=None,
                   pointer_probe=None):
    """Pure input verdict, independent of rendering.

    Delivery evidence is layered, and only the last layer can pass:

    * the kernel bind (actual evdev index, any N) + the hid-generic probe line:
      CAPABILITY evidence that the tablet reached the guest input stack;
    * `path.seat_bound`: the tablet is a device of the seat the stock clients
      bind (W63 seat-binding fix) — evidence that events can reach a client at
      all, still not delivery;
    * a causal scanout change (`causal`) — the only pass.
    QMP accepting an event is not delivery, so a measured but non-causal
    (e.g. zero-delta) response stays no-claim, and `reason` names which of the
    two independent causes applies (empty click target vs no UI reaction).
    """
    path = path or {}
    target = target or {}
    delivery = {
        'tablet_device_index': facts.get('tablet_device_index'),
        'kernel_bind': facts.get('tablet_device_index') is not None,
        'hid_generic': bool(facts.get('tablet_hid')),
        'seat_bound': bool(path.get('seat_bound')),
        'seat1_device': path.get('seat1_device'),
        'compositor_config': path.get('config'),
    }
    i = {'delivery_evidence': delivery, 'qmp_errors': list(qmp_errors),
         'click_target': target or None,
         'pointer_probe': pointer_probe or None,
         'path_evidence': path or None}
    if not measured:
        i['verdict'] = I_NOT_MEASURED
        return i
    if not (delivery['kernel_bind'] and delivery['hid_generic']):
        i['verdict'] = I_NO_CLAIM
        i['reason'] = 'tablet-not-kernel-bound'
    elif causal is True:
        i['verdict'] = I_CAUSAL
        i['reason'] = 'scanout changed beyond the no-click animation floor'
    else:
        i['verdict'] = I_NO_CLAIM
        if target.get('on_content') is False:
            i['reason'] = ('click target sampled black/empty in the baseline '
                           'frame: no interactive surface under the pointer')
        elif not delivery['seat_bound'] and not path:
            i['reason'] = ('seat-binding evidence absent: the lane cannot say '
                           'whether the tablet belongs to the client seat')
        elif not delivery['seat_bound']:
            i['reason'] = ('tablet is not a device of the client-visible seat '
                           '(no seat-bound device in the compositor config)')
        elif (target.get('window_nonblack_frac') or 0) > 0.5 and \
                target.get('window_edge_frac') is not None and \
                target.get('window_edge_frac') < 0.001:
            # W68 Slot 4: the target pixel is lit, but only by the smooth
            # sidebar gradient --- no widget edges in the window, so there
            # is nothing interactive to activate and a zero delta cannot
            # distinguish non-delivery from nothing-to-activate.
            i['reason'] = ('click target sits on a smooth rendered '
                           'background (mostly-lit window with no widget '
                           'edges): no interactive surface evidenced under '
                           'the pointer, so delivery cannot be '
                           'distinguished from no reaction')
        else:
            i['reason'] = ('seat-bound but no scanout change: no wl_pointer/'
                           'wl_touch reaction from the shipped client')
    return i


def mark_interrupted(result, exc):
    """Pure: durable interrupted state; explicit unmeasured verdicts.

    Keeps already-measured phase results; anything not measured is marked
    'not-measured' explicitly. Never sets cleanup facts: cleanup is recorded
    only with its real verification outcome.
    """
    result['finalized'] = False
    result['pass'] = False
    result['interrupted'] = {'type': type(exc).__name__,
                             'detail': repr(exc)[:200]}
    for section in ('rendering', 'input'):
        entry = result.get(section)
        if not isinstance(entry, dict):
            result[section] = {'verdict': R_NOT_MEASURED if section ==
                               'rendering' else I_NOT_MEASURED,
                               'detail': 'run interrupted before this '
                                         'phase measured'}
    cleanup = result.get('cleanup')
    if not isinstance(cleanup, dict):
        cleanup = {}
        result['cleanup'] = cleanup
    # cleanup facts are only ever observed (verified) by a real check; an
    # interrupted run leaves the verification explicitly unknown
    cleanup.setdefault('verified_no_descendants', None)
    return result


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
    result_path = out / 'result.json'

    rootfs_path = _find_rootfs_path()
    hash_errors = {}
    rootfs_sha_before = record_hash(rootfs_path, 'before', hash_errors)

    result = {
        'mode': 'stock-os-p0',
        'display': 'none',
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
        'phase': 'starting',
        'finalized': False,
        'interrupted': None,
        'gate': {
            'held': os.environ.get('NAC_QEMU_GATE_HELD') == '1',
            'slot': os.environ.get('NAC_QEMU_SLOT'),
            'slot_pref': os.environ.get('NAC_QEMU_SLOT_PREF'),
            'slots': os.environ.get('NAC_QEMU_SLOTS'),
        },
        'rootfs_integrity': {
            'path': str(rootfs_path) if rootfs_path else None,
            'sha256_before': rootfs_sha_before,
            'hash_errors': hash_errors,
            'sha256_after': None,
            'sha_match': None,
            'qemu_drive': None,
            'verified': None,
        },
        'witness': record_hash(Path(__file__), 'witness', hash_errors),
        'run_native_qemu_sh': record_hash(
            ROOT / 'run-native-qemu.sh', 'launcher', hash_errors),
        'click': {'x': args.click_x, 'y': args.click_y,
                  'abs': [to_abs(args.click_x, 1920),
                          to_abs(args.click_y, 720)],
                  'pointer_probe_px': [POINTER_PROBE_X, POINTER_PROBE_Y],
                  'rationale': 'QMP input-send-event abs+btn on the emulated '
                               'usb-tablet only (kernel-bound evdev node; the '
                               'index is LVDS-dependent and recorded in '
                               'input.delivery_evidence.tablet_device_index). '
                               'Abs values are the usb-tablet 0..0x7FFF range; '
                               'no host-side input shortcut. Whether the pixel '
                               'is interactive is measured, not assumed '
                               '(click_target).'},
        'rendering': {'verdict': R_NOT_MEASURED,
                      'detail': 'durable partial; not classified yet'},
        'input': {'verdict': I_NOT_MEASURED,
                  'detail': 'durable partial; not classified yet'},
        'cleanup': {'sigterm_sent': None, 'verified_no_descendants': None,
                    'detail': 'observed only when verified below'},
    }
    if hash_errors:
        result.update(phase='done', finalized=True)
        result['pass'] = False
        result['rootfs_integrity'].update(verified=False, sha_match=False)
        result['cleanup']['detail'] = 'hash failure before launch'
        atomic_write_json(result_path, result)
        qmp_path.parent.rmdir()
        return 1
    atomic_write_json(result_path, result)  # durable from the very start

    env = build_spawn_env(os.environ, qmp_path)
    trace_path = out.resolve() / 'home-trace.local'
    if env.get('NAC_STOCK_HOME_PLUGIN') == '1':
        env['NAC_HOME_PLUGIN_OUT'] = str(trace_path)
    if env.get('NAC_STOCK_HOME_BUS') == '1':
        result['home_bus'] = {'end_seen': False, 'missing_reason': 'capture-not-complete'}
    result['spawn_dispmgr_trace'] = env['NAC_STOCK_DISPMGR_TRACE']
    cmd = ['sh', str(ROOT / 'run-native-qemu.sh'), '--stock-os']
    console_path = out / 'console.log'
    frames, qmp_errors = [], []
    t0 = time.monotonic()
    proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            stdin=subprocess.DEVNULL, start_new_session=True)

    def pump():
        """Pipe QEMU output into console.log (run-native-qemu uses stdio)."""
        with open(console_path, 'wb') as fh:
            for raw in proc.stdout:
                fh.write(raw)
                fh.flush()

    th = threading.Thread(target=pump, daemon=True)
    th.start()

    def observe_qemu():
        """Record observed QEMU argv and its rootfs-drive identity, or None."""
        desc = qemu_descendants(proc.pid)
        if len(desc) == 1:
            pid, argv = desc[0]
            if not matches_process(pid, argv, qmp_path):
                return None
            drive = inspect_rootfs_drive(argv, rootfs_path)
            return {'pid': pid, 'argv': argv, 'rootfs_drive': drive,
                    'snapshot_on': drive['snapshot_on']}
        return None

    def flush_partial():
        atomic_write_json(result_path, result)

    observed = None
    report_ok = False
    report_timeout = False
    interrupted = None
    causal = None
    input_measured = False
    missing_input_frames = []
    diag_count = 0
    stage_timeline = []   # [{marker, at_s}] first sighting per stage marker

    def _term_to_interrupt(signum, _frame):
        # SIGTERM/SIGINT become catchable so the durable partial state and the
        # own-descendant cleanup still run; a SIGKILL cannot be caught, which
        # is exactly why partial state is written after every step.
        raise KeyboardInterrupt(f'terminated by signal {signum}')

    signal.signal(signal.SIGTERM, _term_to_interrupt)
    try:
        result['phase'] = 'boot-wait'
        deadline_t = t0 + args.deadline
        diag_since = None
        qmp_client = None
        while time.monotonic() < deadline_t and proc.poll() is None:
            if observed is None:
                observed = observe_qemu()
                if observed:
                    result['qemu_observed'] = observed
                    flush_partial()
            text = follow_text(console_path)
            # timestamped stage transitions: the timeout diagnosis is then
            # verifiable against host wall-clock times, not inferred
            stage = last_confirmed_stage(text)
            stage_transition(stage_timeline, stage,
                             time.monotonic() - t0)
            result['stage_timeline'] = stage_timeline
            if 'NAC_FULLOS_REPORT_DONE' in text:
                report_ok = True
                break
            if any(f in text for f in STOCK_FAILURES):
                break
            # periodic RAW FRAMEBUFFER snapshots while the report may stall
            if qmp_client is None and qmp_path.exists() and \
                    qmp_client is not False:
                try:
                    qmp_client = Qmp(qmp_path)
                    diag_since = time.monotonic()
                except (OSError, ValueError, json.JSONDecodeError) as exc:
                    qmp_errors.append(repr(exc))
                    qmp_client = False  # stop retrying this boot
            if isinstance(qmp_client, Qmp):
                due = next_diag_time(diag_count, diag_since)
                if due is not None and time.monotonic() >= due:
                    f = shoot(qmp_client, out, f'diag-{diag_count + 1:02d}',
                              pre_report=True)
                    if f:
                        frames.append(f)
                        diag_count += 1
                        result['frames'] = frames
                        result['phase'] = 'boot-wait+diag'
                        flush_partial()
            time.sleep(2.0)
        if observed is None:
            observed = observe_qemu()
            if observed:
                result['qemu_observed'] = observed
        result['last_confirmed_stage'] = last_confirmed_stage(
            follow_text(console_path))

        if not report_ok and proc.poll() is None and \
                not any(f in follow_text(console_path)
                        for f in STOCK_FAILURES):
            # report stalled while the guest is alive: keep the report gate,
            # record the timeout, and still gather evidence (labelled)
            report_timeout = True
            result['report_timeout'] = True
            result['report_stall'] = parse_report_waits(
                follow_text(console_path))
            result['phase'] = 'report-timeout'
            flush_partial()
        else:
            result['report_timeout'] = False

        run_input_phase = (proc.poll() is None and qmp_path.exists()
                           and isinstance(qmp_client, Qmp)
                           and not any(f in follow_text(console_path)
                                       for f in STOCK_FAILURES))
        if run_input_phase:
            settle = QMP_SETTLE_S if report_ok else QMP_SETTLE_TIMEOUT_S
            result['input_phase_started'] = ('report-done' if report_ok
                                             else 'report-timeout')
            result['settle_s'] = settle
            flush_partial()
            time.sleep(settle)
            # baseline triple + CONTROLLED NO-CLICK comparison triple
            base, control = [], []
            for i in range(3):
                f = shoot(qmp_client, out, f'pre-{i + 1}',
                          pre_report=report_timeout)
                if f:
                    base.append(f)
                time.sleep(FRAME_GAP_S)
            for i in range(3):
                f = shoot(qmp_client, out, f'control-{i + 1}',
                          pre_report=report_timeout)
                if f:
                    control.append(f)
                time.sleep(FRAME_GAP_S)
            # click-TARGET evidence: does the requested target sit on a
            # rendered pixel or on the empty black field? Two independent
            # causes produce a zero delta (never-delivered event vs nothing to
            # activate), and this separates them without weakening the rule.
            click_target = None
            if base:
                try:
                    click_target = click_target_evidence(
                        Path(base[0]['path']).read_bytes(),
                        args.click_x, args.click_y)
                except (OSError, ValueError, TypeError):
                    click_target = None
            if click_target:
                result['click_target'] = click_target
                flush_partial()
            # pointer-delivery probe (diagnostic, never a pass): an abs-move
            # alone changes the scanout only if the compositor actually owns
            # the device and draws its cursor. Two positions are involved
            # (probe target vs click target), so this also exercises the
            # 0..0x7FFF absolute range mapping.
            pointer_probe = None
            probe_frame = None
            try:
                move_ok = True
                for batch in build_pointer_move(POINTER_PROBE_X, POINTER_PROBE_Y,
                                                1920, 720):
                    reply = qmp_client.send(batch)
                    if 'error' in reply:
                        qmp_errors.append(reply['error'])
                        move_ok = False
                if move_ok:
                    time.sleep(POINTER_SETTLE_S)
                    probe_frame = shoot(qmp_client, out, 'probe-1',
                                        pre_report=report_timeout)
                # STRICTLY the immediately preceding captured frame
                # (control-3): diffing against base[0] (pre-1) reported a
                # phantom pointer-visible delta in the W65 runs once the
                # scanout had gone black after pre-2.
                baseline = preceding_frame(base, control)
                if probe_frame and baseline is not None:
                    pointer_probe = build_pointer_probe(
                        baseline, probe_frame, args.click_x, args.click_y)
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                qmp_errors.append(repr(exc))
            if pointer_probe:
                result['pointer_probe'] = pointer_probe
                flush_partial()
            click_sent = True
            for batch in build_click(args.click_x, args.click_y, 1920, 720):
                reply = qmp_client.send(batch)
                if 'error' in reply:
                    qmp_errors.append(reply['error'])
                    click_sent = False
                    break
                time.sleep(CLICK_SETTLE_S)
            post = []
            for i in range(3):
                f = shoot(qmp_client, out, f'post-{i + 1}',
                          pre_report=report_timeout)
                if f:
                    post.append(f)
                time.sleep(FRAME_GAP_S)
            qmp_client.close()
            extra = [probe_frame] if probe_frame else []
            frames = base + control + extra + post + frames  # diag last
            result['frames'] = frames
            captured_tags = {f['tag'] for f in base + control + post}
            missing_input_frames = [f'{window}-{i}'
                                    for window in ('pre', 'control', 'post')
                                    for i in range(1, 4)
                                    if f'{window}-{i}' not in captured_tags]
            if click_sent and not missing_input_frames:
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
                # Diagnostic visibility vs the last no-click control frame.
                post_baseline = control[-1]
                post_evidence = build_post_click_evidence(post_baseline,
                                                          post)
                causal = sustained_causal(post_px, anim_floor)
                input_measured = True
                result['input_causality'] = {
                    'anim_floor_px': anim_floor,
                    'post_click_min_px': post_px,
                    'post_click_per_frame_px':
                        post_evidence['post_click_per_frame_px'],
                    'post_click_max_px':
                        post_evidence['post_click_max_px'],
                    'post_click_bboxes':
                        post_evidence['post_click_bboxes'],
                    'post_click_baseline_tag':
                        post_evidence['post_click_baseline_tag'],
                    'reaction_class': classify_reaction(
                        causal, post_px,
                        post_evidence['post_click_max_px'], anim_floor),
                    'causal': causal,
                    'rule': (f'post-click min diff > max({CAUSAL_MIN_PX}, '
                             f'{CAUSAL_ANIM_FACTOR}x no-click animation '
                             'floor over pre+control windows)'),
                    'comparison': 'controlled no-click window (pre + '
                                  'control triples) vs post-click triple; '
                                  'per-frame diffs/bboxes vs control-3 '
                                  '(post_click_baseline_tag)'}
            result['phase'] = 'input-done'
            flush_partial()
        elif qmp_client is not None and qmp_client is not False:
            # failure token or dead guest: one final diagnostic frame only
            try:
                f = shoot(qmp_client, out, 'diag-final', pre_report=True)
                if f:
                    frames.append(f)
                    result['frames'] = frames
            except (OSError, ValueError, json.JSONDecodeError):
                pass
            qmp_client.close()
            flush_partial()
        if 'home_bus' in result:
            result['home_bus'] = wait_home_bus(console_path, proc, 65 if report_ok else 0)
            flush_partial()
    except BaseException as exc:  # catchable early exits keep durable state
        mark_interrupted(result, exc)
        flush_partial()
        interrupted = result['interrupted']
    finally:
        # start_new_session makes proc.pid the original PGID. Signal only
        # while Popen has not reaped its child, preventing PGID reuse.
        cleanup = result['cleanup']
        try:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                cleanup['sigterm_sent'] = True
                flush_partial()
                try:
                    proc.wait(30)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait(10)
        except ProcessLookupError:
            pass
        except (OSError, subprocess.TimeoutExpired) as exc:
            cleanup['signal_error'] = str(exc)
        th.join(10)
        cleanup.update(verify_run_cleanup(proc, qmp_path, observed))
        result['wall_s'] = round(time.monotonic() - t0, 1)
        flush_partial()

    if interrupted is not None:
        # durable interrupted state only: no runtime verdict is claimed
        print(json.dumps(result, indent=2))
        return 130

    text = follow_text(console_path)
    if env.get('NAC_STOCK_HOME_PLUGIN') == '1':
        from native_home_trace import summarize
        try:
            trace = trace_path.read_text(encoding='ascii')
        except (OSError, UnicodeError):
            trace = ''
        result['home_trace'] = summarize(trace, text, observed)
    if 'home_bus' in result and not result['home_bus']['end_seen']:
        # A terminal line may have arrived between the poll and pump shutdown.
        final_bus = wait_home_bus(console_path, proc, 0)
        if final_bus['end_seen']:
            final_bus['wait_s'] = result['home_bus']['wait_s']
            result['home_bus'] = final_bus
    facts = parse_p0_console(text)
    if observed is None:
        observed = {'pid': None, 'argv': None, 'snapshot_on': False,
                    'rootfs_drive': inspect_rootfs_drive(None, rootfs_path)}
    rootfs_after = record_hash(rootfs_path, 'after', hash_errors)
    integrity = assess_rootfs_integrity(
        rootfs_path, rootfs_sha_before, rootfs_after, observed.get('argv'))
    integrity['verified'] &= observed['rootfs_drive']['verified']
    result['rootfs_integrity'].update(integrity)
    rendering = classify_rendering(facts, frames, observed.get('snapshot_on'),
                                   parse_dispmgr(text), integrity)
    inp = classify_input(facts, input_measured, causal, qmp_errors,
                         path=parse_input_path(text),
                         target=result.get('click_target'),
                         pointer_probe=result.get('pointer_probe'))
    if missing_input_frames:
        inp.update(reason='incomplete-capture-window',
                   missing_frames=missing_input_frames)
    for f in frames:
        ppm_path = Path(f['path'])
        if not ppm_path.is_absolute():
            ppm_path = out / ppm_path
        png_path = out / (Path(f['tag']).name + '.png')
        try:
            ppm_to_png(ppm_path.read_bytes(), png_path)
            f['png_path'] = str(png_path)
            f['path'] = str(png_path)
            ppm_path.unlink()
        except (ValueError, OSError):
            pass

    result.update(
        qemu_observed=observed,
        markers={'report_done': facts['report_done']},
        report_timeout=report_timeout,
        report_stall=parse_report_waits(text),
        report_watch=parse_report_watch(text),
        vuc_persist=parse_vuc_persist(text),
        last_confirmed_stage=result.get('last_confirmed_stage'),
        multi_user_active=facts['multi_user_active'],
        hmi_unit_failure={   # observation: report-ordering blocker evidence;
                             # the loader diagnosis is the runtime worker's
            'status_127_lines': facts['hmi_status_127'],
            'broker_hmi_wait_line': facts['broker_hmi_wait']},
        units=facts['units'], procs=facts['procs'], names=facts['names'],
        failed_units=facts['failed_units'],
        bridge_frame_marker=facts['bridge_frame'],
        frames=frames,
        first_genuine_ui_frame=find_first_genuine_ui_frame(frames),
        wall_s=round(time.monotonic() - t0, 1),
        rendering=rendering, input=inp)
    result['finalized'] = True
    result['pass'] = bool(rendering['verdict'] == R_OK
                          and inp['verdict'] == I_CAUSAL
                          and result['rootfs_integrity']['verified']
                          and result['cleanup']['verified_no_descendants'] is True
                          and not result['interrupted'])
    result['phase'] = 'done'
    atomic_write_json(result_path, result)
    print(json.dumps(result, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
