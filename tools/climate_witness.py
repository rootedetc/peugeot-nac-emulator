#!/usr/bin/env python3
"""Climate (AC) witness: open the shipped ClimateApplication through its stock
service entry point and capture the real frame + the D-Bus/sensor call list.

One QEMU boot through tools/qemu_gate.sh. No host-drawn UI: the only pixels are
the shipped ClimateApplication's own QML streamed by libNacStreamBridge.so.

Service contract (static RE, notes/re/climate-service-ownership-2026-12-06.md):
the shipped adaptor REGISTERS the bus name com.ovip.hmi.ClimateService and
exports /OClimateHMIService with interface com.ovip.hmi.ClimateHMIService.
The latter is the interface / activation alias, never an owned name.

Usage (repo root, one QEMU at a time):
  sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
      --out evidence/climate-2026-11-28/run1 --secs 420

What it does in the guest (console commands, data/control only):
  1. wait for NAC_RT_COMBINED_CAROUSEL_READY
  2. sh /tmp/nac/nac-tile-apps.sh start climate
     -> launches /usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication on
        port 5562 and calls the stock
        com.ovip.hmi.ClimateService /OClimateHMIService
        com.ovip.hmi.ClimateHMIService.sltShowClimateScreen(0) entry point
  3. snapshot the 5562 stream, the console, the app log, and every
     NAC_MOCK_VEHICLE_REGISTER / NAC_MOCK_VEHICLE_CALL / NAC_DBUS_CALL line
  4. before teardown, one more read-only guest round trip: the G4 owner-pid
     evidence (launch pid vs D-Bus owner pid, /proc cmdline/comm/status) and
     the B13/B19 framed export of the climate app log + mock logs (collected by
     tools/guest_artifact_export.py into <out>/app-logs/ and <out>/guest-logs/).
  5. opt-in --control: ONE NACI click at an already-measured point, then the
     fail-closed verdict from the verified app-log export (named hit) plus a
     fresh, different frame. Queued alone is never a claim; the control state
     is never derived from pixels.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_slots  # noqa: E402
import run_visible_emu  # noqa: E402
import climate_g4_readout  # noqa: E402
import climate_state_delta  # noqa: E402
import guest_artifact_export as GA  # noqa: E402


def _print_readout(own, temps, idmap, tag):
    """Print the R1/R2/R3 lines computed by tools/climate_g4_readout.py.

    The same text is saved as climate-readout-<tag>.txt, so the verdict lines
    can be read from the evidence directory without re-running the tool.
    Nothing here decides a claim: it reports what the console contains.
    """
    for line in climate_g4_readout.format_lines(own, temps, idmap, tag):
        print(line, flush=True)


# Ports come from tools/qemu_slots.py (one source of truth): an explicit
# CLIMATE_HMI_PORT / CLIMATE_PORT env wins, then the slot the gate assigned or
# the lane pinned (NAC_QEMU_SLOT / NAC_QEMU_SLOT_PREF), then the historic 5555
# base. The old constants 5655/5662 were literally the slot-2 window, so a
# slot-2 lane used to collide with this witness; now the lane and the witness
# cannot both claim the same window.
CLIMATE_SLOT = qemu_slots.resolve_slot()
HMI_PORT = (qemu_slots.explicit_port(os.environ.get('CLIMATE_HMI_PORT'))
            or qemu_slots.port_for('hmi', CLIMATE_SLOT))
CLIMATE_PORT = (qemu_slots.explicit_port(os.environ.get('CLIMATE_PORT'))
                or qemu_slots.port_for('climate', CLIMATE_SLOT))
# The tile launcher derives its dial ports from NAC_TILE_PORT_BASE, which is
# the HMI port (nac-tile-apps.sh: media = base+1 ... climate = base+7; the same
# default rt-start.sh uses), and it prefers the explicit
# NAC_TILE_CLIMATE_PORT for the climate tile. State BOTH so the app bridge and
# this witness agree in every slot: qemu_rt3 forwards these BARE names
# verbatim, while NAC_RT_TILE_* is read by nothing in the guest (B21,
# 2026-12-09: slot 6 dialled 5562 against the host's 6062).
TILE_PORT_BASE = qemu_slots.port_for('hmi', CLIMATE_SLOT)


def nonblack(frame):
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def save_stream_pngs(out_dir, server, tag):
    """Save the G4 frame evidence: both raw stream frames + the rule verdict.

    The G4 frame rule (climate_g4_readout.frame_rule) needs the climate frame
    AND the same-poll HMI frame - one climate PNG alone cannot prove it is not
    the carousel mirror. The witness therefore saves both raw stream frames
    (``climate-frame-<tag>.png`` / ``hmi-frame-<tag>.png``, PNG so the repo
    stays small) plus ``frame-rule-<tag>.json`` with the rule's own live
    answer, so tools/climate_g4_readout.py frame_evidence() can re-derive the
    verdict offline from the pixels. Both frames are read from
    ``server.stream_frames`` (the same objects the rule always judged).
    Returns the rule's (ok, reason).
    """
    import rt_viewer  # noqa: PLC0415 - already imported by run_visible_emu
    frames = getattr(server, 'stream_frames', {}) or {}
    saved = {}
    for name in ('climate', 'hmi'):
        fr = frames.get(name)
        if fr is None:
            continue
        png = Path(out_dir) / f'{name}-frame-{tag}.png'
        try:
            rt_viewer.save_png(fr, png)
            saved[name] = png.name
        except OSError as exc:
            print(f'CLIMATE FRAME_PNG save failed {name}: {exc}', flush=True)
    ok, why = climate_g4_readout.frame_rule(
        frames['climate'].pixels if frames.get('climate') is not None else None,
        frames['hmi'].pixels if frames.get('hmi') is not None else None)
    (Path(out_dir) / f'frame-rule-{tag}.json').write_text(json.dumps(
        {'tag': tag,
         'climate_png': saved.get('climate'),
         'hmi_png': saved.get('hmi'),
         'accepted': bool(ok), 'reason': why,
         'vehicle_tested': False, 'installable': False}, indent=2) + '\n')
    return ok, why


def _climate_reports(lines):
    """The guest's NAC_TILE_CLIMATE_REPORT blocks, verbatim and in order.

    nac-tile-apps.sh prints one block on every climate outcome (miss, pre-show,
    post-show), so the console carries the app log tail, STREAM_CONNECTED,
    Received-signal lines and the bus-name filter even when no host command can
    reach the shell.
    """
    out, inside = [], False
    for line in lines:
        if 'NAC_TILE_CLIMATE_REPORT begin' in line:
            inside = True
        if inside:
            out.append(line)
        if inside and 'NAC_TILE_CLIMATE_REPORT end' in line:
            inside = False
    return out


def _climate_service(lines):
    """The decisive ownership lines from the guest report, verbatim."""
    keys = ('NAC_TILE_CLIMATE_BUS', 'NAC_TILE_CLIMATE_OWNER',
            'NAC_TILE_CLIMATE_OWNER_PID', 'NAC_TILE_START_BEGIN',
            'NAC_TILE_APP_LAUNCH tile=climate', 'NAC_TILE_APP_SHOW tile=climate',
            'NAC_TILE_APP_NO_OWNER tile=climate',
            'NAC_TILE_APP_DIED tile=climate',
            'NAC_TILE_APP_TIMEOUT tile=climate')
    return [l for l in lines if any(k in l for k in keys)]


# The app's own ownership-step lines (libClimateHMILib / libClimateHMIService
# Adaptor). The guest report prints them under its "--- clhm" section, so they
# reach the host even when the serial mailbox is starved. Kept separate from
# the launcher markers so the G3/G6 split can be read from a file that carries
# nothing the launcher wrote.
CLHM_LINES = (
    'Interface found', 'accessGranted',
    'invoking method createAdaptor',
    'm_pClimateAdaptorPlugin is NULL', 'm_ServiceDbusServer is null',
    'm_pServiceImpl is NULL',
    'Service was registered over systemBus',
    'DBus service config OK',
)


def _climate_clhm(lines):
    return [l for l in lines if any(k in l for k in CLHM_LINES)]


def _service_verdict(lines):
    """(expected_owned, alias_owned) from the guest report, or (None, None).

    The guest prints one NAC_TILE_CLIMATE_OWNER line per name; anything else
    (missing report, master stall) is a no-claim, never a False.
    """
    expected = alias = None
    for line in lines:
        # Only the ownership line ITSELF. NAC_TILE_CLIMATE_OWNER_PID contains
        # 'NAC_TILE_CLIMATE_OWNER' as a substring and carries a name= token but
        # no owned=, so the old substring match overwrote a real owned=1 with
        # None == '1' -> False (B21 repro:
        # evidence/wave5-climate-b4-a2-2026-12-09/service-verdict-repro.txt).
        if not line.startswith('NAC_TILE_CLIMATE_OWNER '):
            continue
        name = value = None
        for token in line.split():
            if token.startswith('name='):
                name = token.split('=', 1)[1]
            elif token.startswith('owned='):
                value = token.split('=', 1)[1]
        # A line without both fields is not an ownership answer: it must never
        # overwrite one that was.
        if name is None or value is None:
            continue
        if name == 'com.ovip.hmi.ClimateService':
            expected = value == '1'
        elif name == 'com.ovip.hmi.ClimateHMIService':
            alias = value == '1'
    return expected, alias


# ---- end-of-run guest evidence (B13 export + G4 owner pid) -----------------
# The guest's own logs (the receiver's DLT capture, the climate app log, the
# mock logs) live in guest /tmp and are discarded at teardown, and the evidence
# directory is a HOST path the guest cannot write (B13,
# tools/guest_artifact_export.py). The established channel streams each file
# over the serial console as framed base64 records; nac-evidence.sh's
# `climate` mode adds the read-only owner-PID evidence in the same round trip:
#
#   SIX_CLIMATE_OWNER_BLOCK .. _END   launch pid + D-Bus owner pid, and for each
#                                     the /proc cmdline, comm and status lines
#   SIX_APP_LOG_* / SIX_GUEST_LOG_*   framed app log (B19) + mock logs
#   SIX_CLIMATE_LOGS_DONE                     the ack this witness waits for
#
# A missing or truncated frame stays a named no-data in the collector's
# manifest; an owner cmdline is never inferred from the pid numbers.
OWNER_BLOCK_RE = re.compile(
    r'^SIX_CLIMATE_OWNER_BLOCK\s*$.*?^SIX_CLIMATE_OWNER_BLOCK_END\s*$',
    re.M | re.S)
OWNER_PID_RE = re.compile(
    r'^NAC_TILE_CLIMATE_OWNER_PID\b.*?\buint32\s+(\d+)\s*$', re.M)
DONE_MARKER = 'SIX_CLIMATE_LOGS_DONE'


def owner_pid(text):
    """The D-Bus owner pid from the newest OWNER_PID line, or None.

    The line is `NAC_TILE_CLIMATE_OWNER_PID name=<bus>    uint32 <pid>` (the
    tail of dbus-send's reply on the guest report). An unowned boot or a
    truncated console is None - never 0 and never the launcher pid.
    """
    hits = OWNER_PID_RE.findall(text or '')
    return int(hits[-1]) if hits else None


def owner_block(text):
    """The newest COMPLETE SIX_CLIMATE_OWNER_BLOCK, or None.

    A BEGIN without its END is a truncated console read; returning None makes
    the caller record no-data instead of writing half a block as evidence.
    """
    hits = OWNER_BLOCK_RE.findall(text or '')
    return hits[-1].splitlines() if hits else None


def climate_evidence_command(pid=None):
    """The one short guest command that answers with both evidence kinds.

    $2 is the D-Bus owner pid (read-only /proc probe); the tile for the app-log
    export rides SIX_APP_LOG_TILES because the mode's $2 is not a tile name.
    """
    cmd = 'SIX_APP_LOG_TILES=climate sh /tmp/nac/nac-evidence.sh climate'
    return cmd + (' %d' % pid if pid else '')


def _guest_alive(poll_child):
    if poll_child is None:
        return True
    try:
        return poll_child() is None
    except Exception:  # noqa: BLE001 - a dead child must not raise here
        return False


def _wait_marker(console, marker, timeout, poll_child):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if marker in (console() or '').splitlines():
                return True
        except Exception:  # noqa: BLE001
            pass
        if not _guest_alive(poll_child):
            break
        time.sleep(0.5)
    try:
        return marker in (console() or '').splitlines()
    except Exception:  # noqa: BLE001
        return False


def collect_guest_evidence(console, send_cmd, out_dir, poll_child, tag,
                           wait=None, retry_wait=None):
    """B13 guest-log export + owner PID/cmdline, before the guest is gone.

    One mailbox round trip, sent only while the guest is alive; a lost ack is
    retried once with the same command. Whatever the console really carries is
    then collected fail-closed (verified framed files only, absent = no file).
    Collector errors are reported without changing the witness verdict.
    """
    out_dir = Path(out_dir)
    if wait is None:
        wait = float(os.environ.get('SIX_LOGS_WAIT', '45'))
    if retry_wait is None:
        retry_wait = float(os.environ.get('SIX_LOGS_RETRY_WAIT', '20'))
    baseline = console() or ''
    pid = owner_pid(baseline)
    ack = False

    def new_console():
        return (console() or '')[len(baseline):]

    if _guest_alive(poll_child):
        command = climate_evidence_command(pid)
        print('CLIMATE CMD ->', command, flush=True)
        send_cmd(command)
        ack = _wait_marker(new_console, DONE_MARKER, wait, poll_child)
        if not ack and _guest_alive(poll_child):
            send_cmd(command)
            ack = _wait_marker(new_console, DONE_MARKER, retry_wait, poll_child)
    print(f'CLIMATE GUEST_DUMP tag={tag} ack={int(ack)} pid={pid}', flush=True)
    text = console() or ''
    block = owner_block(text)
    if block:
        (out_dir / ('climate-owner-%s.txt' % tag)).write_text(
            '\n'.join(block) + '\n')
        print(f'CLIMATE OWNER_EVIDENCE tag={tag} status=exported pid={pid}',
              flush=True)
    else:
        print(f'CLIMATE OWNER_EVIDENCE tag={tag} status=no-data pid={pid}',
              flush=True)
    try:
        manifest = GA.collect_finish_artifacts(text, out_dir)
    except Exception as exc:  # noqa: BLE001 - never mask the verdict
        print('CLIMATE guest artifact export failed: %r' % (exc,), flush=True)
        return {}
    print('CLIMATE GUEST_ARTIFACTS ' + json.dumps(
        {k: manifest.get(k) for k in ('guest_logs', 'app_logs')
         if k in manifest}, sort_keys=True), flush=True)
    return manifest


def bands(frame):
    """Non-black pixel count per layout region of the frame.

    The owner's real-unit photos (evidence/reference-real-ui-2026-11-28/04,05)
    put the fan control and setpoint in the centre, the three seat-heat buttons
    in the right column and the OPTIONS / A/C / AUTO bar along the bottom, with
    the status line's two side bands kept. This is a measurement, not a verdict:
    it says which regions carry pixels so the reference layout can be matched.
    """
    if frame is None:
        return {}
    w, h = frame.width, frame.height
    p = frame.pixels
    regions = {
        'left': (0.00, 0.30, 0.0, 1.0),
        'centre': (0.30, 0.70, 0.0, 1.0),
        'right': (0.70, 1.00, 0.0, 1.0),
        'bottom': (0.0, 1.0, 0.85, 1.0),
        'top': (0.0, 1.0, 0.0, 0.15),
    }
    out = {}
    for name, (x0, x1, y0, y1) in regions.items():
        n = 0
        for y in range(int(y0 * h), int(y1 * h)):
            row = y * w * 3
            for x in range(int(x0 * w), int(x1 * w)):
                i = row + x * 3
                if p[i:i + 3] != b'\x00\x00\x00':
                    n += 1
        out[name] = n
    return out


# ---- one named control (opt-in, diagnostic only) ---------------------------
# Until 2026-12-16 the witness could OPEN the AC screen but had no way to touch
# it: the frame rule accepts the app's own stream, and the run then ends. The
# guest bridge already carries the host's NACI input to the app window (the
# climate tile is started with libNacStreamBridge.so and
# NAC_RT_STREAM=<host>:<port>), and the host viewer already routes a burst to a
# named stream (`queue_click_burst_stream`), so the missing piece was purely
# host-side and climate-specific. The point is NEVER defaulted here: it is read
# from the raw climate-frame PNG and checked against the QML tree. The
# PrimaryScreen placement in the window manager is not necessarily the
# origin in the raw app buffer. Never add a fixed compositor offset.
#
# FAIL-CLOSED CONTRACT (2026-12-16 review): queuing a burst is not a control.
# The first version exited 0 whenever the host accepted the burst, even with no
# named hit, no fresh frame and identical pixels. A control run now claims ONLY
# when all three are attested:
#
#   1. the burst was queued to a live climate stream (host side);
#   2. the app's OWN log, exported and sha256-verified by the finish dump
#      (app-logs/climate.log from /tmp/nac-tile-apps/climate.log), carries a
#      delivered release at the requested point followed by a NAC_RT_HIT for
#      the requested name/class with vis=1 en=1;
#   3. a NEW frame arrived after the click and it differs from the pre-click
#      frame.
#
# The console is deliberately NOT the source: its NAC_TILE_CLIMATE_REPORT
# `applog` tail is taken BEFORE the click, so console `NAC_RT_*` lines are
# stale by construction. The response is recorded as a REPAINT observation; the
# control STATE is never claimed, because no pixel change identifies a state
# (the shipped ClimateApplication's QML items are also mostly anonymous, so a
# hit that names neither the requested objectName nor the requested class is a
# no-claim, not a pass). Anything short of the three facts exits 2 with an
# explicit CONTROL_NO_CLAIM and keeps the screen/export evidence of the run.

# The bridge's own lines, verbatim (`NAC_RT_HIT x=.. y=.. depth=.. cls=..
# name=.. vis=.. en=..`, emulator-rt/guest-src/nac_stream_bridge.c).
CONTROL_HIT_RE = re.compile(
    r'^NAC_RT_HIT x=(?P<x>-?\d+) y=(?P<y>-?\d+) depth=(?P<depth>-?\d+) '
    r'cls=(?P<cls>\S+) name=(?P<name>\S+) vis=(?P<vis>-?\d+) '
    r'en=(?P<en>-?\d+)\s*$')
CONTROL_RELEASE_RE = re.compile(
    r'^NAC_RT_INJECT type=2 x=(?P<x>\d+) y=(?P<y>\d+)\b')
CONTROL_NO_WINDOW = 'NAC_RT_INJECT_NO_WINDOW'
# The guest names the climate app's stderr source in the export manifest; the
# attested file is the launcher's per-tile log, never the combined-app log.
CLIMATE_APP_LOG = 'climate.log'
CLIMATE_APP_SOURCE = '/tmp/nac-tile-apps/climate.log'


def parse_control(text):
    """'NAME=X,Y' -> (NAME, X, Y); None for "no control requested".

    Raises ValueError (argparse turns it into a usage error) for anything else,
    so a malformed --control fails before QEMU starts. NAME is one token: an
    objectName (`obj:` in the run's dumpQmlTree rows) or a QML class (`cls` in a
    hit line). Coordinates are the climate stream's frame space and must be
    non-negative; an out-of-frame point is refused at click time instead of
    being clamped onto a different control.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        raise ValueError('--control is empty (expected NAME=X,Y)')
    name, sep, point = text.partition('=')
    name = name.strip()
    xs, comma, ys = point.partition(',')
    if not sep or not name or not comma or not ys.strip():
        raise ValueError('--control expects NAME=X,Y (got %r)' % text)
    if name == '-' or any(c.isspace() for c in name):
        raise ValueError('--control NAME must be one non-empty token, not %r'
                         % name)
    try:
        x, y = int(xs), int(ys)
    except ValueError:
        raise ValueError(
            '--control coordinates must be integers (got %r)' % text)
    if x < 0 or y < 0:
        raise ValueError(
            '--control coordinates must be non-negative (got %d,%d)' % (x, y))
    return name, x, y


def hit_probe_default(control, env):
    """'1' when a control click needs the hit probe and the caller left it unset.

    NAC_RT_HIT_PROBE makes the bridge log the QQuick item under the delivered
    release (`NAC_RT_HIT ... cls=... name=...`). That line, in the app's own
    log, is the only record of WHICH item the click reached, so a named control
    click is a measured fact rather than a coordinate claim. An explicit caller
    value always wins; no control means no change to the run's environment.
    """
    if control is None or env.get('NAC_RT_HIT_PROBE'):
        return None
    return '1'


def pixel_diff(before, after):
    """Changed-pixel count between two climate frames, None when incomparable.

    Absent or differently sized frames stay None (unknown), never 0: a run that
    lost the stream must not read as "the control did nothing".
    """
    out = {'before_nb': None, 'after_nb': None, 'changed': None,
           'frame_changed': None}
    if before is not None:
        out['before_nb'] = nonblack(before)
    if after is not None:
        out['after_nb'] = nonblack(after)
    if (before is None or after is None
            or (before.width, before.height) != (after.width, after.height)):
        return out
    a, b = before.pixels, after.pixels
    if len(a) != len(b):
        return out
    out['changed'] = sum(1 for i in range(0, len(a), 3)
                         if a[i:i + 3] != b[i:i + 3])
    out['frame_changed'] = 0 if a == b else 1
    return out


def drain_settle(server, seconds, *, clock=time.monotonic, sleep=time.sleep):
    """Keep reading NACF during settle, before sampling the click baseline."""
    # The guest's SO_SNDTIMEO is 3s, shorter than the default 8s settle.
    deadline = clock() + seconds
    while clock() < deadline:
        server.poll()
        sleep(max(0.0, min(0.05, deadline - clock())))


def control_step(server, out, control, *, poll=None, settle=6.0,
                 sleep=None, tag='control'):
    """Queue ONE NACI click at a named, already-visible climate control.

    Data/input only: the guest receives the same move/press/release burst a
    mouse produces and the shipped QML decides what happens. Nothing here
    writes to the screen, calls a D-Bus slot directly or names a screen. The
    return value keeps only raw facts (queued flag, fresh-frame flag,
    before/after pixel diff); it is NEVER a pass on its own - control_verdict()
    decides, and only the attested app export can prove delivery.

    A point outside the stream frame is refused instead of handed to the
    viewer: ``map_input`` clamps, so an out-of-bounds point would silently land
    on a different control at the frame edge.
    """
    name, x, y = control
    if poll is None:
        poll = lambda: None  # noqa: E731 - test hook
    if sleep is None:
        sleep = time.sleep

    def frames():
        return getattr(server, 'stream_frames', {}) or {}

    # Prime the reader first: drain any frame rendered before the click, so the
    # "before" sample is the newest pre-click picture and a frame that arrives
    # after the burst is attributable to the click window.
    try:
        poll()
    except Exception:  # noqa: BLE001 - a poll error must not hide the diff
        pass
    before = frames().get('climate')
    queued = False
    reason = None
    if before is None:
        reason = 'no_frame'
    elif not (0 <= x < before.width and 0 <= y < before.height):
        reason = 'point_out_of_frame'
    else:
        queue = getattr(server, 'queue_click_burst_stream', None)
        if queue is None:
            reason = 'no_burst_api'
        elif not queue('climate', x, y):
            reason = 'naci_burst_rejected'
        else:
            queued = True
    deadline = time.monotonic() + max(0.0, settle)
    # At least one poll always runs, so a zero settle still samples the frame
    # the click produced (the stream is only updated by poll()).
    while True:
        try:
            poll()
        except Exception:  # noqa: BLE001 - a poll error must not hide the diff
            pass
        if time.monotonic() >= deadline:
            break
        sleep(0.05)
    after = frames().get('climate')
    fresh = before is not None and after is not None and after.sequence > before.sequence
    d = pixel_diff(before, after)
    lines = [
        f'CLIMATE CONTROL name={name} stream=climate x={x} y={y} '
        f'queued={int(queued)}' + (f' reason={reason}' if reason else ''),
        f'CLIMATE CONTROL_DIFF before_nb={d["before_nb"]} '
        f'after_nb={d["after_nb"]} changed={d["changed"]} '
        f'frame_changed={d["frame_changed"]} fresh_frame={int(fresh)}',
    ]
    Path(out).mkdir(parents=True, exist_ok=True)
    # Persist the actual samples after polling, never stall the socket between
    # taking the baseline and queuing the burst.
    import rt_viewer
    for side, sample in (('before', before), ('after', after)):
        if isinstance(sample, rt_viewer.Frame):
            rt_viewer.save_png(sample, Path(out) / f'control-{tag}-{side}.png')
    (Path(out) / f'climate-control-{tag}.txt').write_text(
        '\n'.join(lines) + '\n')
    for line in lines:
        print(line, flush=True)
    return {'name': name, 'x': x, 'y': y, 'queued': queued,
            'queued_reason': reason, 'fresh_frame': fresh, **d}


def _control_name_matches(expected, hit_name, hit_cls):
    """Strict control-name match: exact objectName/class, or a bare QML class
    prefix matching Qt's per-run dynamic `<Prefix>_QMLTYPE_<digits>` suffix."""
    if expected in (hit_name, hit_cls):
        return True
    if '_QMLTYPE_' not in expected and hit_cls.startswith(expected + '_QMLTYPE_'):
        suffix = hit_cls[len(expected) + len('_QMLTYPE_'):]
        return suffix.isdigit()
    return False


def attested_hit(manifest, control):
    """The named hit as attested by the VERIFIED climate app-log export.

    The only trustworthy record of what the click reached is the app's own
    stderr: the bridge writes NAC_RT_INJECT/NAC_RT_HIT there, the launcher
    keeps it at /tmp/nac-tile-apps/climate.log, and the finish dump exports it
    as a sha256-verified frame. The console is not used (its applog tail is
    pre-click and therefore stale). Returns a dict whose ``status`` is
    ``verified`` only for a release at the exact point followed by a
    ``NAC_RT_HIT`` naming the requested objectName or class with vis=1 en=1.
    Everything else is a named no-claim.
    """
    name, x, y = control
    files = ((manifest or {}).get('app_logs') or {}).get('files') or {}
    rec = files.get(CLIMATE_APP_LOG) or {}
    out = {'status': 'no-export', 'source': rec.get('source'),
           'path': rec.get('path'), 'hit': None, 'release': None,
           'no_window': 0, 'hits': []}
    if rec.get('status') != 'exported':
        out['status'] = 'export_%s' % (rec.get('status') or 'no-data')
        return out
    if not rec.get('path'):
        out['status'] = 'export_no-path'
        return out
    source = rec.get('source') or ''
    if source != CLIMATE_APP_SOURCE:
        out['status'] = 'export_wrong_source'
        return out
    try:
        data = Path(rec['path']).read_bytes()
    except OSError:
        out['status'] = 'export_unreadable'
        return out
    if (rec.get('truncated') or len(data) != rec.get('file_bytes')
            or hashlib.sha256(data).hexdigest() != rec.get('sha256')):
        out['status'] = 'export_unverified'
        return out
    lines = data.decode('utf-8', errors='replace').splitlines()
    out['no_window'] = sum(1 for l in lines if l.startswith(CONTROL_NO_WINDOW))
    release = None
    hits = []
    reason = None
    saw_point_hit = False
    for line in lines:
        m = CONTROL_RELEASE_RE.match(line)
        if m:
            release = (int(m.group('x')), int(m.group('y')))
            continue
        h = CONTROL_HIT_RE.match(line)
        if not h:
            continue
        hits.append(line)
        hx, hy = int(h.group('x')), int(h.group('y'))
        if (hx, hy) != (x, y):
            continue
        saw_point_hit = True
        out['hit'] = line
        if release != (x, y):
            reason = 'hit_unattributed'
            continue
        if not _control_name_matches(name, h.group('name'), h.group('cls')):
            reason = 'hit_mismatch'
            continue
        if h.group('vis') != '1' or h.group('en') != '1':
            reason = 'hit_not_visible'
            continue
        out['status'] = 'verified'
        out['release'] = 'NAC_RT_INJECT type=2 x=%d y=%d' % (x, y)
        out['hits'] = hits[-5:]
        return out
    out['hits'] = hits[-5:]
    if not hits:
        out['status'] = 'hit_not_observed'
    elif not saw_point_hit:
        out['status'] = 'hit_elsewhere'
    else:
        out['status'] = reason or 'hit_not_observed'
    return out


def control_verdict(step, attest):
    """Raw click facts + the attested export -> an explicit claim or no-claim.

    ``state`` is ALWAYS ``no-claim``: a repaint is a response observation, not a
    control state (identical pixels are not "nothing happened" either, and any
    pixel change could be an unrelated repaint). ``claim=delivered`` therefore
    means exactly: the burst was accepted, the app's attested log proves the
    release reached the named item, and a fresh, different frame followed.
    """
    step = step or {}
    attest = attest or {}
    status = attest.get('status')
    delivered = bool(step.get('queued') and status == 'verified'
                     and step.get('fresh_frame') and step.get('frame_changed'))
    if not step.get('queued'):
        reason = step.get('queued_reason') or 'naci_burst_rejected'
    elif status != 'verified':
        reason = 'delivery_%s' % (status or 'unproven')
    elif not step.get('fresh_frame'):
        reason = 'no_fresh_frame'
    elif step.get('changed') is None:
        reason = 'frame_incomparable'
    elif not step.get('frame_changed'):
        reason = 'no_repaint'
    else:
        reason = 'named_hit_attested_and_repaint'
    if not step.get('fresh_frame'):
        response = 'no_fresh_frame'
    elif step.get('frame_changed'):
        response = 'repaint_observed'
    else:
        response = 'frame_unchanged'
    return {'claim': 'delivered' if delivered else 'no-claim',
            'delivery': 'verified' if status == 'verified' else 'unproven',
            'response': response, 'state': 'no-claim', 'reason': reason}


def finish_control(step, attest, out, tag):
    """Append the export attestation + verdict to the control evidence file."""
    attest = attest or {}
    verdict = control_verdict(step, attest)
    lines = [
        'CLIMATE CONTROL_EXPORT status=%s source=%s path=%s' % (
            attest.get('status') or 'no-data',
            attest.get('source') or '-', attest.get('path') or '-'),
        'CLIMATE CONTROL_RELEASE %s' % (attest.get('release') or '-'),
        'CLIMATE CONTROL_HIT %s' % (attest.get('hit') or '-'),
        'CLIMATE CONTROL_NO_WINDOW count=%d' % (attest.get('no_window') or 0),
    ]
    for line in (attest.get('hits') or []):
        lines.append('CLIMATE CONTROL_HIT_TAIL ' + line)
    lines.append(
        'CLIMATE CONTROL_VERDICT name=%s claim=%s delivery=%s response=%s '
        'state=%s reason=%s' % (
            (step or {}).get('name'), verdict['claim'], verdict['delivery'],
            verdict['response'], verdict['state'], verdict['reason']))
    path = Path(out) / f'climate-control-{tag}.txt'
    with path.open('a') as fh:
        fh.write('\n'.join(lines) + '\n')
    for line in lines:
        print(line, flush=True)
    return verdict


def finish_state_delta(before_text, after_text, out, tag):
    """Append the setSignals write-delta observation to the control evidence.

    Observation only (tools/climate_state_delta.py): whether NEW state writes
    went through the real com.contiautomotive.sensor setSignals interface
    inside the click window. It never changes the control verdict and never
    claims a control state; an absent marker is unobserved, not "no writes".
    """
    obs = climate_state_delta.observe_delta(before_text, after_text)
    lines = climate_state_delta.format_lines(obs, tag)
    lines.extend(climate_state_delta.value_lines(before_text, after_text, tag))
    path = Path(out) / f'climate-control-{tag}.txt'
    with path.open('a') as fh:
        fh.write('\n'.join(lines) + '\n')
    for line in lines:
        print(line, flush=True)
    return obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--secs', type=float, default=420,
                    help='total budget after the viewer starts')
    ap.add_argument('--settle', type=float, default=8)
    ap.add_argument('--show-retries', type=int, default=3,
                    help='bounded sltShowClimateScreen retries while the app '
                         'is up but has not swapped a frame')
    ap.add_argument('--luc-unit', default='ovip-sys-veh-climate',
                    help='Last User Context app unit seeded for the master at '
                         'boot (hmi-ovip-luc-application.txt). The app only '
                         'builds its HMI after the master starts it as the LUC '
                         'app, and the master only does that when this id '
                         'matches the app unit (notes/RE-LUC-CHAIN-2026-11-26).')
    ap.add_argument('--mode', choices=('combined', 'app'), default='combined',
                    help='combined: HMI + tile launcher (stock show path); '
                         'app: the ClimateApplication binary alone (HMI start '
                         'gating experiment)')
    ap.add_argument('--hmi-port', type=int, default=None,
                    help='explicit HMI stream port; overrides the slot window '
                         '(same as CLIMATE_HMI_PORT). Use only when a bind test '
                         'shows the slot window busy.')
    ap.add_argument('--climate-port', type=int, default=None,
                    help='explicit climate stream port; overrides the slot '
                         'window (same as CLIMATE_PORT). Default: slot window.')
    ap.add_argument('--probe-mode', choices=('none', 'serial'), default='none',
                    help='none (default): no guest probes at all - the guest '
                         'prints its own NAC_TILE_CLIMATE_REPORT (nac-tile-apps.sh '
                         'climate_report), which is the only channel that '
                         'survived runs 5 and 6 (the serial shell stops reading '
                         'extra.cmd while the console is busy). serial: the old '
                         'tail/grep probes; keep them off unless a run has '
                         'console room to spare.')
    ap.add_argument('--control', default=None, metavar='NAME=X,Y',
                    help='OPT-IN DIAGNOSTIC: after the accepted climate frame, '
                         'click ONE named visible control through the real NACI '
                         'path. X,Y are the climate stream frame coordinates '
                         '(verify raw glyph and QML placement against NAC_HIT_PATH) '
                         'and must be inside the frame (out-of-frame points are '
                         'refused, never clamped). NAME is the item\'s objectName '
                         '(`obj:` in the run\'s dumpQmlTree rows) or its QML '
                         'class (`cls` in a hit line) - take both from the run\'s '
                         'own dump; this option never guesses. Switches the '
                         'bridge hit probe on. The run exits 0 only when the '
                         'sha256-verified climate app log shows a delivered '
                         'release at that point followed by a NAC_RT_HIT naming '
                         'NAME with vis=1 en=1 AND a fresh, different frame '
                         'followed; otherwise it exits 2 with CONTROL_NO_CLAIM. '
                         'The control STATE is never claimed from pixels; the '
                         'captured screen and export evidence is always kept.')
    a = ap.parse_args()
    try:
        control = parse_control(a.control)
    except ValueError as exc:
        ap.error(str(exc))
    if control is not None and a.mode == 'app':
        ap.error('--control needs the combined lane: the stock show marker and '
                 'the climate stream frame are what make the click a claim')
    # Explicit CLI ports win over the slot window (qemu_slots is the source of
    # truth for everything else). Kept as globals because the module-level
    # constants are computed at import, before argparse runs.
    global HMI_PORT, CLIMATE_PORT
    if a.hmi_port:
        HMI_PORT = a.hmi_port
    if a.climate_port:
        CLIMATE_PORT = a.climate_port
    elif a.hmi_port:
        CLIMATE_PORT = HMI_PORT + 107
    if a.hmi_port or a.climate_port:
        print(f'CLIMATE PORTS override hmi={HMI_PORT} climate={CLIMATE_PORT}',
              flush=True)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    run_dir = Path('/tmp') / ('nac-climate-' + out.name.replace('/', '-'))
    if run_dir.exists():
        shutil.rmtree(run_dir)

    state = {'t0': None, 'stage': 0, 'sent_start': 0.0, 'show_retry': 0,
             'saved': 0, 'cmds': 0, 'diag_sent': False, 'probe': 0}

    # Short guest probes after the launch. The serial console mangles long
    # command lines (the boot's REGREPLY/mock traffic interleaves the input),
    # so each probe is one short command and they are spaced out. Together
    # they answer the only question a miss leaves open: did the master run
    # the app's onStartApplication (the LUC context matched), and what did the
    # app itself log?
    probes = (
        (6, 'ls /usr/lib/qt5/qml/Wave2; echo RCP=$?'),
        (8, 'ls /media/datastore/ui/HMIApplications/Vehicle/ClimateHMILib/qml'),
        (11, 'cat /Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/node/'
             'hmi-ovip-luc-application.txt'),
        (14, 'tail -14 /tmp/nac-tile-start.log'),
        (26, 'tail -40 /tmp/nac-tile-apps/climate.log'),
        (40, 'tail -6 /tmp/nac-tile-app-watch.log'),
        (55, 'tail -20 /tmp/nac-tile-start.log'),
        (70, 'tail -60 /tmp/nac-dbus-watch.log'),
        (90, 'tail -60 /tmp/nac-tile-apps/climate.log'),
        (110, 'tail -20 /tmp/nac-tile-start.log'),
        (135, 'tail -6 /tmp/nac-tile-app-watch.log'),
        (160, 'tail -80 /tmp/nac-tile-apps/climate.log'),
        (175, 'grep -a Received /tmp/nac-dlt-receive.log | tail -24'),
        (190, 'grep -ai presence /tmp/nac-dlt-receive.log | tail -12'),
        (197, 'grep -ai diagnos /tmp/nac-dlt-receive.log | tail -12'),
        (205, 'grep -ac Received /tmp/nac-dlt-receive.log'),
        (200, 'tail -30 /tmp/nac-tile-start.log'),
        (250, 'tail -100 /tmp/nac-tile-apps/climate.log'),
        (300, 'tail -40 /tmp/nac-tile-exit.log'),
        (360, 'tail -30 /tmp/nac-tile-start.log'),
    )
    if a.probe_mode == 'none':
        probes = ()

    def console():
        try:
            return (run_dir / 'console.log').read_text(errors='replace')
        except OSError:
            return ''

    def send_cmd(text):
        target = run_dir / 'extra.cmd'
        staged = run_dir / ('extra.cmd.new.%d' % os.getpid())
        staged.write_text(text + '\n')
        os.replace(staged, target)
        state['cmds'] += 1
        print('CLIMATE CMD ->', text, flush=True)

    def snapshot(server, frame, tag):
        if frame is not None:
            (out / f'{tag}.ppm').write_bytes(frame.ppm())
            server.save_png(out / f'{tag}.png')
        con = console()
        (out / f'console-{tag}.log').write_text(con)
        lines = con.splitlines()
        (out / f'markers-{tag}.txt').write_text('\n'.join(
            l for l in lines if (
                'NAC_MOCK_VEHICLE' in l or 'NAC_DBUS_CALL' in l or
                'NAC_TILE_' in l or 'NAC_RT_' in l or 'Climate' in l or
                'climate' in l)) + '\n')
        # Split the two evidence streams the owner asked for.
        (out / f'sensor-register-{tag}.txt').write_text('\n'.join(
            l for l in lines if 'NAC_MOCK_VEHICLE_REGISTER' in l or
            'NAC_MOCK_VEHICLE_CALL' in l or 'NAC_MOCK_VEHICLE_SET' in l) + '\n')
        # The guest's own report (nac-tile-apps.sh climate_report): the only
        # diagnostic channel that reaches the host even when the serial shell
        # is busy. Saved verbatim so a miss can be read without the console.
        (out / f'climate-report-{tag}.txt').write_text('\n'.join(
            _climate_reports(lines)) + '\n')
        # Service-contract evidence: the expected owned name vs the activation
        # alias, plus the launcher's launch/show verdicts. Read from the guest
        # report; never synthesised.
        (out / f'climate-service-{tag}.txt').write_text('\n'.join(
            _climate_service(lines)) + '\n')
        # The app's OWN ownership-step lines, on their own: this file is what
        # splits G3 (no adaptor plugin -> createAdaptor never invoked) from G6
        # (createAdaptor ran, registerService failed).
        (out / f'climate-clhm-{tag}.txt').write_text('\n'.join(
            _climate_clhm(lines)) + '\n')
        expected, alias = _service_verdict(lines)
        print(f'CLIMATE SERVICE tag={tag} expected=com.ovip.hmi.ClimateService '
              f'owned_expected={expected} alias=com.ovip.hmi.ClimateHMIService '
              f'owned_alias={alias}', flush=True)
        (out / f'received-signal-{tag}.txt').write_text('\n'.join(
            l for l in lines if 'Received signal' in l or
            'Received SIG_ID_' in l) + '\n')
        (out / f'dbus-calls-{tag}.txt').write_text('\n'.join(
            l for l in lines if 'NAC_DBUS_CALL' in l) + '\n')
        b = bands(frame)
        print(f'CLIMATE SNAPSHOT {tag} nonblack={nonblack(frame)} '
              f'size={frame.width if frame else 0}x{frame.height if frame else 0} '
              + ' '.join(f'{k}={v}' for k, v in b.items()),
              flush=True)
        # The frame rule, stated as a verdict on the two frames this run
        # actually captured: a climate frame equal to the HMI frame is the
        # bridge mirroring the carousel, not the AC screen. The raw frames +
        # the verdict are saved next to it (save_stream_pngs) so the readout
        # can re-derive the rule offline.
        ok, why = save_stream_pngs(out, server, tag)
        print(f'CLIMATE FRAME_RULE tag={tag} accepted={int(ok)} reason={why}',
              flush=True)
        own = climate_g4_readout.ownership(lines)
        t = climate_g4_readout.temperature_surface(lines)
        m = climate_g4_readout.id_map(lines)
        (out / f'climate-readout-{tag}.txt').write_text('\n'.join(
            climate_g4_readout.format_lines(own, t, m, tag)) + '\n')
        _print_readout(own, t, m, tag)

    def witness(server, binary, *, scale, snapshot_path, poll_child):
        del binary
        state['t0'] = time.monotonic()
        print('CLIMATE VIEWER_START', flush=True)
        if a.mode == 'app':
            while True:
                elapsed = time.monotonic() - state['t0']
                try:
                    server.poll()
                except Exception as exc:  # noqa: BLE001
                    print('CLIMATE poll error', exc, flush=True)
                if elapsed > 20 and not state.get('dump_sent'):
                    state['dump_sent'] = True
                    send_cmd('NAC_SHMSHOW_ACTION=dump NAC_SHMSHOW_ALL=1 '
                             'LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so '
                             '/bin/busybox true')
                if elapsed > 40 and not state.get('show_sent'):
                    state['show_sent'] = True
                    send_cmd('NAC_SHMSHOW_ACTION=show NAC_SHMSHOW_NAME=CLIMATE '
                             'NAC_SHMSHOW_WAIT_SECS=30 '
                             'LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so '
                             '/bin/busybox true')
                frame = (getattr(server, 'stream_frames', {}) or {}).get('hmi')
                if frame is not None and not state['saved'] and elapsed > 5:
                    nb = nonblack(frame)
                    print(f'CLIMATE APP FRAME nb={nb}', flush=True)
                    if nb > 4000:
                        state['saved'] = 1
                        snapshot(server, frame, '01-climate-app')
                        send_cmd('grep -a "ClimateApplication" '
                                 '/tmp/nac-combined-app-1.log | tail -20')
                        time.sleep(a.settle)
                        snapshot(server, frame, '02-climate-app-final')
                        collect_guest_evidence(console, send_cmd, out,
                                               poll_child, '02-climate-app-final')
                        return 0
                if elapsed > a.secs:
                    snapshot(server, frame, 'timeout')
                    print('CLIMATE APP TIMEOUT', flush=True)
                    collect_guest_evidence(console, send_cmd, out,
                                           poll_child, 'timeout')
                    return 1
                if poll_child() is not None:
                    snapshot(server, frame, 'child-exit')
                    print('CLIMATE APP CHILD_EXIT', flush=True)
                    collect_guest_evidence(console, send_cmd, out,
                                           poll_child, 'child-exit')
                    return 1
                time.sleep(0.05)
        while True:
            elapsed = time.monotonic() - state['t0']
            try:
                server.poll()
            except Exception as exc:  # noqa: BLE001
                print('CLIMATE poll error', exc, flush=True)
            frame = getattr(server, 'stream_frames', {}).get('climate')
            con = console()
            carousel = 'NAC_RT_COMBINED_CAROUSEL_READY' in con
            launched = 'NAC_TILE_APP_LAUNCH tile=climate' in con
            shown = 'NAC_TILE_APP_SHOW tile=climate' in con
            # B8 (master never owns org.ovip.uifwk) makes the LUC show path
            # impossible: the boot is a labelled no-claim, not a climate result.
            # Abort early instead of burning the slot; tools/climate_run.sh
            # retries a boot that produced no verdict.
            if 'NAC_MASTER_START_FAILED' in con and not state.get('stall_reported'):
                state['stall_reported'] = 1
                frame = (getattr(server, 'stream_frames', {}) or {}).get('climate')
                snapshot(server, frame, 'master-stall')
                # 2026-12-07 lead: measure block G (the NAC_MASTER_* trace at
                # stall) instead of leaving it absent.
                try:
                    con_now = con if callable(getattr(con, '__call__', None)) else None
                except Exception:
                    con_now = None
                try:
                    text = con() if callable(con) else ''
                except Exception:
                    text = ''
                import re as _re
                tail = _re.findall(r'NAC_MASTER_[A-Z_]+[^\n]*', text or '')
                print('SIX_MASTER_TAIL')
                for line in tail[-40:]:
                    print(line, flush=True)
                print('SIX_MASTER_TAIL_END')
                print('CLIMATE MASTER_STALL outcome=no-claim '
                      'reason=master_never_owned_org.ovip.uifwk', flush=True)
                collect_guest_evidence(console, send_cmd, out, poll_child,
                                       'master-stall')
                return 1

            if state['stage'] == 0 and carousel:
                state['stage'] = 1
                state['sent_start'] = elapsed

            if state['stage'] == 1 and elapsed - state['sent_start'] >= 5:
                # Run the launcher in the BACKGROUND and keep its verbose log
                # in a RAM file. The interactive shell must return immediately
                # (run3: a foreground pipeline held the console open and every
                # queued diagnostic was stuck behind it). The decisive markers
                # (START_BEGIN/LAUNCH/SHOW/OWNER) are mirrored to /dev/console
                # by the launcher, and climate_report() writes there too, so a
                # RAM redirect can no longer hide the ownership verdict.
                send_cmd('sh /tmp/nac/nac-tile-apps.sh start climate '
                         '>/tmp/nac-tile-start.log 2>&1 & echo CLIMATE_START_BG')
                state['stage'] = 2
                state['t_app'] = elapsed

            # Run8 (2026-12-06): a delivered start whose launcher printed
            # nothing at all is ambiguous - a corrupted serial line vs an early
            # exit before the first marker. The launcher now writes
            # NAC_TILE_START_BEGIN to /dev/console before any gate; one short
            # labelled re-delivery decides it if that line never appears.
            if (state['stage'] == 2 and not launched
                    and not state.get('restart_sent')
                    and elapsed - state['t_app'] >= 90
                    and 'NAC_TILE_START_BEGIN' not in con):
                state['restart_sent'] = 1
                print('CLIMATE START_RESTART after 90s with no launcher trace',
                      flush=True)
                send_cmd('sh /tmp/nac/nac-tile-apps.sh start climate& '
                         'echo NAC_DIAG_RESTART')

            if state['stage'] == 2 and launched:
                age = elapsed - state['t_app']
                while (state['probe'] < len(probes)
                       and age >= probes[state['probe']][0]):
                    print(f'CLIMATE PROBE {probes[state["probe"]][0]}s',
                          flush=True)
                    send_cmd(probes[state['probe']][1])
                    state['probe'] += 1
                # The domain show is idempotent; retry it while the app is up
                # but the screen did not swap (a lost console command or a
                # slow QML load). Bounded by --show-retries.
                due = state.get('next_retry', state['t_app'] + 90)
                if (age >= due and not shown
                        and state['show_retry'] < a.show_retries):
                    state['show_retry'] += 1
                    send_cmd('sh /tmp/nac/nac-tile-apps.sh show climate')
                    state['next_retry'] = elapsed + 45

            if frame is not None and not state['saved'] and state['stage'] >= 2:
                nb = nonblack(frame)
                hmi = (getattr(server, 'stream_frames', {}) or {}).get('hmi')
                same = bool(hmi is not None and frame.pixels == hmi.pixels)
                # The app's bridge streams the current root (the master's
                # carousel) until the app draws its own screen. Run1 and run2
                # both "captured" that mirror: same 6181 non-black pixels,
                # same picture as the HMI. So a frame only counts as the AC
                # screen after the shipped show landed AND it is not the HMI
                # frame.
                stock_show = 'NAC_TILE_APP_SHOW tile=climate' in con
                print(f'CLIMATE FRAME nb={nb} same_as_hmi={same} '
                      f'stock_show={stock_show}', flush=True)
                if not state.get('mirror_saved') and nb > 4000:
                    state['mirror_saved'] = 1
                    snapshot(server, frame, '00-before-show')
                if stock_show and not same and nb > 4000:
                    state['saved'] = 1
                    snapshot(server, frame, '01-climate')
                    send_cmd('grep -aE "Interface found|DBus service config OK'
                             '|ClimateService" /tmp/nac-tile-apps/climate.log')
                    drain_settle(server, a.settle)
                    # Opt-in: click ONE named visible control, then capture the
                    # frame the click produced. Without --control the run's
                    # behaviour and evidence are unchanged.
                    if control is not None:
                        # Baseline for the setSignals write-delta observation:
                        # the console up to (not including) the click.
                        state['pre_click_console'] = console()
                        state['control'] = control_step(
                            server, out, control, poll=server.poll,
                            settle=a.settle, tag='02-climate')
                        state['post_click_console'] = console()
                        # The pre-click frame object is stale by design; the
                        # final capture must be the frame the click produced.
                        frame = ((getattr(server, 'stream_frames', {}) or {})
                                 .get('climate')) or frame
                    snapshot(server, frame, '02-climate-final')
                    manifest = collect_guest_evidence(
                        console, send_cmd, out, poll_child, '02-climate-final')
                    # The verdict needs the attested export, so it is decided
                    # only after the finish dump: queued is not a control.
                    if control is not None:
                        verdict = finish_control(
                            state['control'], attested_hit(manifest, control),
                            out, '02-climate')
                        finish_state_delta(
                            state.get('pre_click_console') or '', state['post_click_console'],
                            out, '02-climate')
                        print(
                            'CLIMATE CONTROL_%s name=%s claim=%s delivery=%s '
                            'response=%s state=%s reason=%s open=accepted' % (
                                'CLAIM' if verdict['claim'] == 'delivered'
                                else 'NO_CLAIM',
                                control[0], verdict['claim'],
                                verdict['delivery'], verdict['response'],
                                verdict['state'], verdict['reason']),
                            flush=True)
                        if verdict['claim'] != 'delivered':
                            return 2
                    return 0

            if elapsed > a.secs:
                snapshot(server, frame, 'timeout')
                print('CLIMATE TIMEOUT', flush=True)
                collect_guest_evidence(console, send_cmd, out, poll_child,
                                       'timeout')
                return 1
            if poll_child() is not None:
                snapshot(server, frame, 'child-exit')
                print('CLIMATE CHILD_EXIT before capture', flush=True)
                collect_guest_evidence(console, send_cmd, out, poll_child,
                                       'child-exit')
                return 1
            time.sleep(0.05)

    # The guest entry line is typed into the serial console shell, whose input
    # buffer is ~1024 bytes; run5 aborted at 1108 ("serial echo stalled") and
    # the real cap enforced by qemu_rt3.ENTRY_LINE_LIMIT is 1015. NAC_TILE_*
    # keys ride a separate export preamble, so only the inline keys count.
    forwarded = sum(len(k) + len(v) + 3 for k, v in os.environ.items()
                    if k.startswith(('NAC_RT_', 'NAC_MOCK_'))
                    or k in ('NAC_W1_BROKER_HOOK', 'NAC_W1_ONCE',
                             'NAC_TILE_MASTER_LUC'))
    if forwarded > 900:
        print(f'CLIMATE WARNING guest entry ~{forwarded} bytes '
              '(serial shell input buffer ~1024); trim env before booting',
              flush=True)

    run_visible_emu.run_headless_viewer = witness
    run_visible_emu.run_native_viewer = witness

    env_backup = dict(os.environ)
    os.environ.update({
        'NAC_RT_MODE': 'combined',
        # Same combined-lane defaults as tools/six_tile_witness.py: the
        # carousel-ready marker needs the stock carousel test + compose and
        # the HMI trace; without them the lane times out before any click.
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1',
        # NAC_RT_SCREEN_DEBUG and NAC_RT_DBUS_WATCH are off: the entry line is
        # capped at ~1024 bytes and the DLT capture carries the same events.
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_HMI_TAIL': '0',
        'NAC_RT_SKIP_BUILD': '1',
        'NAC_RT_SMP': '1',
        'NAC_RT_TCG_THREAD': 'multi',
        'NAC_RT_SYSTEMD_SHIM': '1',
        'NAC_RT_SEED_LUC': '1',
        'NAC_RT_LUC_SESSION': '1',
        'NAC_RT_FAKE_UNITS': '1',
        'NAC_RT_SEED_HMI_LUC': '1',
        # The master only runs CClimateAppLogicMain::onStartApplication() (and
        # with it the ClimateHMIService adaptor) when its Last User Context app
        # id matches this unit. The default boot seed names the internet app,
        # which is why the 2026-11-28 run1 app was alive and registered but
        # never owned com.ovip.hmi.ClimateHMIService.
        'NAC_RT_SEED_HMI_LUC_UNIT': a.luc_unit,
        'NAC_RT_SEED_RCT': '1',
        # Gives ovip-sys-veh-climate a valid RCT (factory tag if generated,
        # else the empty one) so libDiagnosisService's PCL init has a real
        # table. No climate telecoding value exists in the shipped factory
        # document, so nothing is invented for this unit.
        'NAC_RT_SEED_RCT_FACTORY': '1',
        # PCL factory fixture through the real client (17-pcl-fixture.sh):
        # internet gets its nine shipped values; climate seeds nothing because
        # the shipped factory document has no climate key, but the run proves
        # the unit's RCT + PCL init path (the DiagnosisService plugin uses it).
        'NAC_RT_PCL_FIXTURE': '1',
        'NAC_TILE_CLIMATE_WAIT_SECS': '150',
        # The fast-fail check in wait_owner kills the 150 s budget if the
        # binary is not in ps 3 s after launch; under TCG the exec alone takes
        # ~20 s for this app (run1: sensors registered 20 s after launch).
        'NAC_TILE_FAIL_FAST_SECS': '60',
        'NAC_RT_APP_SERVICES': '1',
        'NAC_W1_BROKER_HOOK': '1',
        'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1',
        'NAC_RT_DLT': '1',
        'NAC_RT_DBUS_TRACE': '1',
        # Data-only: every registered-but-unmodelled sensor id returns a
        # plausible byte (10 = mid climate level for 600..699, 1 otherwise).
        # Explicit NAC_MOCK_VEHICLE_SIGNALS entries override it.
        # Value-tagged publish: the mock gives every id a client registers the
        # value of its position in that registration (1..n), so the app's own
        # DLT line "Received signal <NAME> with value: N" measures the
        # id -> signal mapping instead of us guessing an enum. All values are
        # non-zero, so the CFG flags read as present. Kept as a short env word:
        # the guest entry line must stay under the serial shell's ~1024-byte
        # input buffer (run5 aborted at 1108 bytes with the explicit id list).
        'NAC_MOCK_VEHICLE_TAGIDS': '1',
        # run5 was drowned by ~7000 verbose CALL/UNHANDLED lines (the guest
        # shell never got to run a probe). Register lines are unconditional,
        # so the id list is still captured; the call flood is not.
        'NAC_MOCK_VEHICLE_VERBOSE': '0',
        'NAC_MOCK_VEHICLE_DEFAULT': '1',
        # Crash reporter stays OFF: the guest entry line must stay under the
        # serial shell's ~1024-byte input buffer (run6 attempt 1: 1038 bytes),
        # and the app has never died by signal in this lane. Turn it on only
        # for a dedicated crash hunt.
        # QML/plugin tracing is deliberately NOT enabled here: the guest entry
        # line must stay inside the serial shell's ~1024-byte input buffer, and
        # the app's own qDebug/qWarning lines already land in the DLT capture.
        # Enable NAC_RT_APP_QML_TRACE/NAC_RT_APP_QT_DEBUG only when a run has
        # room to spare.
        'NAC_TILE_CLIMATE_PORT': str(CLIMATE_PORT),
        'NAC_TILE_PORT_BASE': str(TILE_PORT_BASE),
        'NAC_RT_HMI_PORT': str(HMI_PORT),
        # Fleet rule (main 09f378e): this is a non-instant lane, so it must not
        # arm the parked-capture machinery. Its redundant hostfwd collided with
        # other lanes (run7 was SIGKILLed in a 3-guest + build window that had
        # driven swap to 2.6 GiB of 4 GiB). The park only exists for
        # savevm/loadvm lanes.
        'NAC_RT_STREAM_PARK': '0',
    })
    # The three persistence-seed entries above are lane DEFAULTS, not forces.
    # The b4-run3 variant (b) measures the UNSEEDED store by passing
    # NAC_RT_SEED_RCT=0 NAC_RT_SEED_RCT_FACTORY=0 NAC_RT_PCL_FIXTURE=0, and
    # hmi-start.sh reads those values from the guest entry line: without this
    # restore the update above would silently rewrite them to 1 and the
    # variant would be INERT (measured on the seeded store, not the unseeded
    # one). A caller-provided value wins; the defaults stay when unset.
    for _seed in ('NAC_RT_SEED_RCT', 'NAC_RT_SEED_RCT_FACTORY',
                  'NAC_RT_PCL_FIXTURE'):
        if _seed in env_backup:
            os.environ[_seed] = env_backup[_seed]
    # A --control run needs the bridge's own record of WHICH QQuick item the
    # release landed on (see hit_probe_default): without it the click is an
    # unreviewable coordinate. No --control, or a caller-set value => untouched.
    _probe = hit_probe_default(control, env_backup)
    if _probe is not None:
        os.environ['NAC_RT_HIT_PROBE'] = _probe
    if a.mode == 'app':
        os.environ['NAC_RT_APP'] = ('/usr/bin/ovip/Vehicle/ClimateApplication/'
                                    'ClimateApplication')
        sys.argv = ['run_visible_emu.py', '--mode', 'app',
                    '--port', str(CLIMATE_PORT),
                    '--headless', '--skip-build', '--console-commands',
                    '--run-dir', str(run_dir)]
    else:
        sys.argv = ['run_visible_emu.py', '--mode', 'combined',
                    '--ports', f'{HMI_PORT},{CLIMATE_PORT}',
                    '--stream-names', f'{HMI_PORT}=hmi,{CLIMATE_PORT}=climate',
                    '--headless', '--skip-build', '--console-commands',
                    '--run-dir', str(run_dir)]
    try:
        rc = run_visible_emu.main()
    finally:
        (out / 'console-exit.log').write_text(console())
        os.environ.clear()
        os.environ.update(env_backup)
    print('CLIMATE RUNNER_RC', rc, 'run_dir', run_dir, flush=True)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
