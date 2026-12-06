#!/usr/bin/env python3
"""Focused app-switch / relaunch witness for the combined NAC lane.

One boot drives a short, fixed sequence of real transitions, e.g. the default

    media -> HOME -> settings -> HOME -> media -> HOME

and fails closed unless *each* transition has

  * a FRESH frame from the shipped stream that owns the new state
    (new stream generation, or a strictly newer frame sequence on the same
    generation, first observed after the click/command that started the
    transition, 1920x720, at least the tile's pixel threshold, SHA-256
    recorded);
  * a COUNTED guest-side marker that the transition happened:
      - open: a strictly larger count of ``NAC_TILE_APP_SHOW_SENT tile=<t>``
        (the launcher's own marker after the stock show method replied), plus
        the router/launcher markers and the app log's in-process
        ``NAC_RT_BRIDGE_LOADED`` / ``NAC_RT_GLDIAG swap#`` counts;
      - HOME: a strictly larger count of the shipped HMI's own
        ``NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml``
        after the stock HOME input command (``nac-home-cmd.sh`` ->
        ClientBroker ``sltForceInputNotification`` 0x20).

This is deliberately NOT a full-OS acceptance matrix. It aggregates nothing
outside this one sequence and does not import ``full_os_witness``. It only
uses inputs that already exist in the lane:

  * ``tools/nac_tile_router.py`` / ``nac-tile-apps.sh start <tile>``
  * ``emulator-rt/guest/nac-home-cmd.sh`` (stock 0x20/0x24 input command)
  * ``emulator-rt/guest/nac-evidence.sh home <tile>`` (bounded recount)

No guest/HMI instrumentation is changed, no pixel is drawn, and the host
viewer's focus is recorded but never accepted as proof. ``vehicle_tested`` and
``installable`` are always false.

Run gated (never directly):

    ASW_EVIDENCE=evidence/app-switch-2026-12-06/run1 \
    NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 \
    sh tools/qemu_gate.sh python3 -u tools/app_switch_witness.py

Optional knobs: ``ASW_SEQUENCE`` (default media,settings,media),
``ASW_HOME_CMDS`` (default 36,32), ``ASW_DEADLINE``, ``ASW_APP_WAIT``,
``ASW_HOME_WAIT``, ``ASW_BOOT_WAIT``, ``ASW_PREFLIGHT_WAIT``,
``ASW_BOOT_RETRIES`` (default 2), ``ASW_ALLOW_NO_RELAUNCH``.
"""
from __future__ import annotations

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

import run_visible_emu  # noqa: E402
from headless_witness import run_headless_viewer as HEADLESS_LOOP  # noqa: E402
from nac_tile_router import whd_center  # noqa: E402
from rt_viewer import save_png  # noqa: E402

TILES = ('media', 'nav', 'settings', 'phone', 'apps', 'drive')
THRESHOLD = {
    'media': 8000, 'nav': 3000, 'settings': 3000,
    'phone': 2000, 'apps': 2000, 'drive': 3000,
}
CAROUSEL_MIN = int(os.environ.get('ASW_CAROUSEL_MIN', '1000'))
BOOT_MARKER = 'NAC_RT_COMBINED_CAROUSEL_READY'
HMI_LOG = '/tmp/nac-combined-hmi.log'
HOME_SHOW_MARKER = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
# The stock ladder the existing opt-in master shim (libNacHomeTrace.so) prints
# on the HOME path. It is recorded as evidence, never used as the HOME verdict.
HOME_CHAIN = (
    ('broker_entry', 'NAC_HOME_TRACE broker_entry '),
    ('force_input', 'NAC_HOME_TRACE force_input '),
    ('hks_enable', 'NAC_HOME_TRACE hks_enable '),
    ('trigger_keyboard', 'NAC_HOME_TRACE trigger_keyboard '),
    ('trigger_command', 'NAC_HOME_TRACE trigger_command '),
    ('trigger_filters', 'NAC_HOME_TRACE trigger_filters '),
    ('filter_ret', 'NAC_HOME_TRACE filter_ret '),
    ('emit_words', 'NAC_HOME_TRACE emit_words '),
)
GUARD_DROP = 'HKs disabled because of event guard'
# Guest script paths already installed in every combined-lane boot.
HOME_CMD = '/tmp/nac/nac-home-cmd.sh'
EVIDENCE_CMD = '/tmp/nac/nac-evidence.sh'
TILE_APPS_LOG = '/tmp/nac-tile-apps/%s.log'
APP_SWAP_MARKER = 'NAC_RT_GLDIAG swap#'
APP_BRIDGE_MARKER = 'NAC_RT_BRIDGE_LOADED'


# --------------------------------------------------------------------------
# pure helpers (offline-tested; no QEMU)
# --------------------------------------------------------------------------
def parse_sequence(spec: str) -> list[str]:
    """Validate an app sequence. At least two tiles are required."""
    tiles = [tile.strip().lower() for tile in (spec or '').split(',')
             if tile.strip()]
    bad = [tile for tile in tiles if tile not in TILES]
    if bad:
        raise ValueError('unknown tile(s) %s; choose from %s'
                         % (','.join(bad), ','.join(TILES)))
    if len(tiles) < 2:
        raise ValueError('sequence needs at least two tiles (switch or relaunch)')
    return tiles


def transition_plan(sequence) -> list[tuple[str, str]]:
    """Alternate the stock app show and the stock HOME return for each tile."""
    plan = []
    for tile in sequence:
        plan.append(('open', tile))
        plan.append(('home', tile))
    return plan


def has_relaunch(sequence) -> bool:
    """True when the sequence opens a tile that was already opened."""
    return len(set(sequence)) < len(sequence)


def count_prefix(text: str, marker: str) -> int:
    """Count complete output lines that START with ``marker``.

    The console echoes the typed extra.cmd line too. A compound command such as
    ``sh ...; echo NAC_TILE_ROUTER_QUEUED ...`` therefore contains the marker in
    its echo but does not start with it, so this count cannot be satisfied by
    the command text alone.
    """
    return sum(1 for line in (text or '').splitlines()
               if line.strip().startswith(marker))


def count_substring(text: str, marker: str) -> int:
    return (text or '').count(marker)


def nonblack(frame) -> int:
    pixels = frame.pixels
    return sum(1 for i in range(0, len(pixels), 3)
               if pixels[i:i + 3] != b'\x00\x00\x00')


def frame_key(capture) -> tuple[int, int] | None:
    if not capture:
        return None
    return (int(capture.get('generation') or 0),
            int(capture.get('sequence') or 0))


def frame_fresh(before, after, *, allow_new_generation: bool = True) -> bool:
    """Fail-closed freshness: a new generation or a newer sequence.

    A re-sent cached frame on a reconnected socket can bump the generation
    without a new render. Callers must pair ``allow_new_generation=True`` with
    the app log's swap-count delta; HMI freshness never allows a new process
    (an HMI relaunch is not a HOME return).
    """
    if not after:
        return False
    after_gen = int(after.get('generation') or 0)
    after_seq = int(after.get('sequence') or 0)
    if not before:
        return after_seq >= 1
    before_gen = int(before.get('generation') or 0)
    before_seq = int(before.get('sequence') or 0)
    if after_gen < before_gen:
        return False
    if after_gen > before_gen:
        return bool(allow_new_generation and after_seq >= 1)
    return after_seq > before_seq


def frame_ok(capture, stream: str, threshold: int, *, not_before=None) -> bool:
    """A usable raw stream frame, optionally first seen after a trigger."""
    if not capture:
        return False
    if capture.get('stream') != stream:
        return False
    if capture.get('width') != 1920 or capture.get('height') != 720:
        return False
    if len(str(capture.get('sha256') or '')) != 64:
        return False
    try:
        if int(capture.get('nonblack') or 0) < int(threshold):
            return False
    except (TypeError, ValueError):
        return False
    if not_before is not None:
        try:
            if float(capture.get('first_seen_at') or 0) < float(not_before):
                return False
        except (TypeError, ValueError):
            return False
    return True


def open_verdict(*, tile, router_delta, launch_delta, already_delta, show_delta,
                 baseline, frame, swaps, bridge, baseline_swaps, focus,
                 not_before) -> dict:
    """Fail-closed verdict for one app-show transition (pure)."""
    generation_changed = (frame_key(frame) is not None and
                          (frame_key(baseline) is None or
                           frame_key(frame)[0] > frame_key(baseline)[0]))
    fresh = (frame_fresh(baseline, frame, allow_new_generation=True)
             and frame_ok(frame, tile, THRESHOLD[tile],
                          not_before=not_before))
    try:
        swaps = int(swaps)
    except (TypeError, ValueError):
        swaps = 0
    try:
        bridge = int(bridge)
    except (TypeError, ValueError):
        bridge = 0
    baseline_swaps = int(baseline_swaps or 0)
    # A new process resets its log and swap counter, so a positive count is the
    # strongest statement available; the same process must have advanced.
    swap_ok = swaps >= 1 and (generation_changed or swaps > baseline_swaps)
    checks = {
        'router_command': router_delta > 0,
        'launcher_marker': (launch_delta > 0) or (already_delta > 0),
        'show_marker': show_delta > 0,
        'fresh_frame': fresh,
        'bridge_marker': bridge >= 1,
        'swap_after_show': swap_ok,
        'focus': focus == tile,
    }
    missing = [name for name, ok in checks.items() if not ok]
    return {'kind': 'open', 'tile': tile, 'pass': not missing,
            'checks': checks, 'missing': missing,
            'proof': ('guest-app-show+frame' if not missing else 'none'),
            'generation_changed': generation_changed,
            'swaps': swaps, 'baseline_swaps': baseline_swaps,
            'bridge': bridge}


def home_verdict(*, tile, cmd_acked, cmd_reply_ok, show_before, show_after,
                 baseline, frame, focus, not_before) -> dict:
    """Fail-closed verdict for one HOME transition (pure).

    The only accepted proof is a strictly larger guest-side carousel
    ``requestShow`` count. Host focus can make the viewer show the frame but is
    never evidence; without the count the label is explicitly rejected.
    """
    counted = (show_before is not None and show_after is not None and
               int(show_after) > int(show_before))
    fresh = (baseline is not None and
             frame_fresh(baseline, frame, allow_new_generation=False) and
             frame_ok(frame, 'hmi', CAROUSEL_MIN, not_before=not_before))
    checks = {
        'stock_home_command': bool(cmd_acked and cmd_reply_ok),
        'counted_carousel_show': bool(counted),
        'fresh_hmi_frame': bool(fresh),
        'focus_hmi': focus == 'hmi',
    }
    missing = [name for name, ok in checks.items() if not ok]
    if counted:
        proof = 'guest-hmi-carousel-show'
    elif cmd_acked and focus == 'hmi':
        proof = 'host-focus-only (rejected)'
    else:
        proof = 'none'
    return {'kind': 'home', 'tile': tile, 'pass': not missing,
            'checks': checks, 'missing': missing, 'proof': proof,
            'show_before': show_before, 'show_after': show_after}


def home_chain(text: str) -> dict:
    """Which existing stock HOME stages the master's own trace shows."""
    text = text or ''
    stages = {name: text.count(marker) for name, marker in HOME_CHAIN}
    return {'stages': stages, 'guard_drop': GUARD_DROP in text,
            'complete': all(stages[name] for name, _ in HOME_CHAIN)}


def summary_template(sequence, evidence) -> dict:
    return {
        'sequence': list(sequence),
        'plan': [{'kind': kind, 'tile': tile}
                 for kind, tile in transition_plan(sequence)],
        'legs': [],
        'pass': False,
        'no_claim': False,
        'tag': 'running',
        'relaunch': has_relaunch(sequence),
        'home_proof': 'none',
        'evidence': str(evidence),
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
    }


def _jsonable(value):
    """Drop private runtime handles (raw Frame objects) from evidence JSON."""
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()
                if not str(key).startswith('_')}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return value


def write_summary(out: Path, summary: dict) -> None:
    staged = Path(out) / 'summary.json.new'
    staged.write_text(json.dumps(_jsonable(summary), indent=2,
                                 sort_keys=True) + '\n')
    os.replace(staged, Path(out) / 'summary.json')


# --------------------------------------------------------------------------
# runtime witness
# --------------------------------------------------------------------------
class Witness:
    """One gated boot; a small state machine over the fixed transition plan."""

    S_BOOT = 0
    S_PREFLIGHT = 1
    S_BEGIN = 2
    S_OPEN_WAIT = 3
    S_OPEN_EVIDENCE = 4
    S_HOME_BASE = 5
    S_HOME_WAIT = 6
    S_HOME_EVIDENCE = 7
    S_DONE = 8

    def __init__(self, out: Path, sequence, *, home_cmds=('36', '32'),
                 run_dir=None):
        self.out = Path(out)
        self.out.mkdir(parents=True, exist_ok=True)
        self.sequence = list(sequence)
        self.plan = transition_plan(self.sequence)
        self.home_cmds = tuple(home_cmds) or ('36', '32')
        self.summary = summary_template(self.sequence, self.out)
        self.summary['run_dir'] = str(run_dir) if run_dir else ''
        self.results = []
        self.stage = self.S_BOOT
        self.index = 0
        self.state = 'hmi'
        self.finished = False
        self.run_dir = Path(run_dir) if run_dir else None
        self.track = {}
        self.track_at = {}
        self.last_capture = {}
        self.swaps_seen = {}
        self.bridge_seen = {}
        self.active = {}
        self.probe_sent = None
        self.probe_answers = 0
        self.preflight_until = None
        self.last_activity = time.monotonic()
        self.last_console = ''
        self.t0 = time.monotonic()
        self.deadline = float(os.environ.get('ASW_DEADLINE', '1800'))
        self.app_wait = float(os.environ.get('ASW_APP_WAIT', '260'))
        self.home_wait = float(os.environ.get('ASW_HOME_WAIT', '60'))
        self.evidence_wait = float(os.environ.get('ASW_EVIDENCE_WAIT', '40'))
        self.boot_wait = float(os.environ.get('ASW_BOOT_WAIT', '600'))
        self.preflight_wait = float(os.environ.get('ASW_PREFLIGHT_WAIT', '120'))
        self.stall = float(os.environ.get('ASW_STALL', '600'))
        self.require_relaunch = (os.environ.get('ASW_ALLOW_NO_RELAUNCH', '0')
                                 not in ('1', 'yes', 'true'))

    # -- evidence plumbing -------------------------------------------------
    def write(self):
        self.summary['legs'] = self.results
        self.summary['home_proof'] = next(
            (leg['proof'] for leg in reversed(self.results)
             if leg.get('kind') == 'home' and leg.get('proof')), 'none')
        write_summary(self.out, self.summary)

    def console(self) -> str:
        if self.run_dir is None:
            return ''
        try:
            return (self.run_dir / 'console.log').read_text(errors='replace')
        except OSError:
            return ''

    def send_cmd(self, text: str) -> bool:
        if self.run_dir is None:
            return False
        try:
            target = self.run_dir / 'extra.cmd'
            staged = self.run_dir / ('extra.cmd.new.%d' % os.getpid())
            staged.write_text(text + '\n')
            os.replace(staged, target)
            return True
        except OSError as exc:  # noqa: BLE001 - dead guest/run dir
            print('ASW mailbox write failed: %r' % (exc,), flush=True)
            return False

    def dump_console(self, tag: str):
        if self.run_dir is None:
            return
        try:
            shutil.copy(self.run_dir / 'console.log',
                        self.out / ('console-%s.log' % tag))
        except OSError:
            pass

    def note(self, message: str):
        print('ASW %s' % message, flush=True)

    def save_capture(self, capture, name: str, *, composite=False) -> dict:
        """Save the raw stream frame (proof) and record its provenance."""
        frame = capture.get('_frame')
        if frame is None:
            return capture
        png = self.out / ('%s.png' % name)
        save_png(frame, png)
        (self.out / ('%s.ppm' % name)).write_bytes(frame.ppm())
        saved = {key: capture[key] for key in capture if not key.startswith('_')}
        saved['png'] = str(png)
        saved['composite'] = bool(composite)
        return saved

    def track_frame(self, stream: str, now: float):
        frames = getattr(self.server, 'stream_frames', None) or {}
        frame = frames.get(stream)
        if frame is None:
            return None
        try:
            generation = self.server.stream_generation(stream)
        except (AttributeError, TypeError):
            generation = 0
        key = (generation, frame.sequence)
        if self.track.get(stream) != key:
            self.track[stream] = key
            self.track_at[stream] = now
            self.last_activity = now
        capture = {
            'stream': stream, 'generation': generation,
            'sequence': frame.sequence, 'width': frame.width,
            'height': frame.height,
            'sha256': hashlib.sha256(frame.pixels).hexdigest(),
            'nonblack': nonblack(frame),
            'first_seen_at': self.track_at[stream],
            '_frame': frame,
        }
        self.last_capture[stream] = capture
        return capture

    def save_current(self, stream: str, name: str) -> dict:
        capture = self.track_frame(stream, time.monotonic())
        if capture is None:
            return {}
        saved = self.save_capture(capture, name)
        self.last_capture[stream] = capture
        return saved

    # -- parsing -----------------------------------------------------------
    def parse_int(self, text: str, name: str):
        hits = re.findall(r'%s=(\d+)' % re.escape(name), text or '')
        return int(hits[-1]) if hits else None

    def home_cmd_events(self, text: str, start: int):
        """The NAC_TILE_HOME_CMD output lines after ``start`` occurrences."""
        lines = [line.strip() for line in (text or '').splitlines()
                 if line.strip().startswith('NAC_TILE_HOME_CMD ')]
        return lines[start:]

    # -- verdict / finish --------------------------------------------------
    def finish(self, tag: str, ok: bool, *, no_claim: bool = False,
               reason: str = '') -> int:
        if self.finished:
            return 0 if self.summary.get('pass') else 1
        self.finished = True
        legs_ok = (len(self.results) == len(self.plan) and
                   all(leg.get('pass') for leg in self.results))
        relaunch_ok = (not self.require_relaunch) or has_relaunch(self.sequence)
        passed = bool(ok and legs_ok and relaunch_ok)
        if not reason and not relaunch_ok:
            reason = 'sequence has no relaunch and ASW_ALLOW_NO_RELAUNCH is off'
        self.summary.update({
            'pass': passed,
            'no_claim': bool(no_claim),
            'tag': tag,
            'reason': reason,
            'legs': self.results,
            'home_chain': home_chain(self.console()),
            'relaunch': has_relaunch(self.sequence),
            'require_relaunch': self.require_relaunch,
            'missing_legs': [leg['index'] for leg in self.results
                             if not leg.get('pass')],
            'seconds': round(time.monotonic() - self.t0, 1),
            'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'vehicle_tested': False,
            'installable': False,
            'installability_verified': False,
        })
        self.write()
        self.dump_console(tag)
        for leg in self.results:
            self.note('LEG %d kind=%s tile=%s pass=%s missing=%s proof=%s'
                      % (leg['index'], leg['kind'], leg['tile'],
                         leg['pass'], ','.join(leg['missing']),
                         leg.get('proof', 'none')))
        self.note('DONE pass=%s tag=%s home_proof=%s evidence=%s'
                  % (passed, tag, self.summary['home_proof'], self.out))
        return 0 if passed else 1

    def record(self, leg: dict):
        leg['index'] = self.index
        leg['pass'] = not leg.get('missing')
        self.results.append(leg)
        self.write()
        self.note('leg %d kind=%s tile=%s pass=%s missing=%s'
                  % (leg['index'], leg['kind'], leg['tile'], leg['pass'],
                     ','.join(leg['missing'])))

    # -- main state machine ------------------------------------------------
    def step(self, now: float, con: str) -> int | None:
        if con != self.last_console:
            self.last_console = con
            self.last_activity = now
        if now - self.t0 > self.deadline:
            return self.finish('deadline', False, no_claim=True,
                               reason='global deadline exceeded')
        if (self.stage > self.S_BOOT and
                now - self.last_activity > self.stall):
            return self.finish('stalled', False, no_claim=True,
                               reason='console and frame streams silent')
        if not hasattr(self, 'server'):
            return None
        # Track continuously, not only while waiting for a leg: a frame that
        # arrived before the trigger must never be stamped as post-trigger.
        self.track_frame('hmi', now)
        if self.state in TILES:
            self.track_frame(self.state, now)

        if self.stage == self.S_BOOT:
            frame = self.track_frame('hmi', now)
            if frame is not None and BOOT_MARKER in con:
                self.t0 = now
                saved = self.save_capture(frame, '00-carousel')
                self.note('boot carousel frame=%s' % saved)
                self.stage = self.S_PREFLIGHT
                self.preflight_until = now + self.preflight_wait
            elif now - self.t0 > self.boot_wait:
                return self.finish('boot-timeout', False, no_claim=True,
                                   reason='carousel not reached in %ss'
                                          % int(self.boot_wait))
            return None

        if self.stage == self.S_PREFLIGHT:
            if self.probe_sent is None:
                self.probe_done_before = count_substring(con, 'ASW_MASTER_DONE')
                self.probe_hits_before = len(re.findall(
                    r'ASW_MASTER_STATE=(OWNED|ABSENT)', con))
                self.send_cmd(
                    'echo ASW_MASTER_PROBE; '
                    'o=$(DBUS_SYSTEM_BUS_ADDRESS='
                    'unix:path=/run/dbus/system_bus_socket '
                    '/usr/bin/dbus-send --system --print-reply '
                    '--reply-timeout=1500 --dest=org.freedesktop.DBus '
                    '/org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner '
                    'string:org.ovip.uifwk 2>/dev/null | '
                    '/bin/busybox grep -o "boolean true"); '
                    'if [ -n "$o" ]; then echo ASW_MASTER_STATE=OWNED; '
                    'else echo ASW_MASTER_STATE=ABSENT; fi; '
                    'echo ASW_MASTER_DONE')
                self.probe_sent = now
                return None
            if count_substring(con, 'ASW_MASTER_DONE') <= self.probe_done_before:
                return None
            hits = re.findall(r'ASW_MASTER_STATE=(OWNED|ABSENT)', con)
            if len(hits) > self.probe_hits_before:
                self.probe_answers += 1
                if hits[-1] == 'OWNED':
                    self.note('preflight master_owned=yes')
                    self.stage = self.S_BEGIN
                    return None
            if now >= self.preflight_until:
                return self.finish(
                    'no-master', False, no_claim=True,
                    reason='org.ovip.uifwk not owned (probes=%d)'
                           % self.probe_answers)
            # Re-send a bounded probe if the mailbox lost the first one.
            if now - self.probe_sent > 15:
                self.probe_sent = None
            return None

        if self.stage == self.S_BEGIN:
            if self.index >= len(self.plan):
                return self.finish('final', True)
            kind, tile = self.plan[self.index]
            if kind == 'open':
                if self.state != 'hmi':
                    return self.finish(
                        'state-mismatch', False,
                        reason='open %s while %s is current'
                               % (tile, self.state))
                # Record the current tile frame BEFORE the click, so a cached
                # frame already on the stream is the baseline, not a "fresh"
                # frame stamped after the trigger.
                self.track_frame(tile, now)
                self.active = {
                    'kind': 'open', 'tile': tile,
                    'router': count_prefix(con,
                                           'NAC_TILE_ROUTER_QUEUED tile=' + tile),
                    'launch': count_prefix(con,
                                           'NAC_TILE_APP_LAUNCH tile=' + tile),
                    'already': count_prefix(con,
                                            'NAC_TILE_APP_ALREADY tile=' + tile),
                    'show': count_prefix(con,
                                         'NAC_TILE_APP_SHOW_SENT tile=' + tile),
                    'frame': self.last_capture.get(tile),
                    'swaps': self.swaps_seen.get(tile, 0),
                    'bridge': self.bridge_seen.get(tile, 0),
                    'queue_until': now + 45,
                }
                self.stage = self.S_OPEN_WAIT
                return None
            if self.state != tile:
                return self.finish(
                    'state-mismatch', False,
                    reason='home %s while %s is current'
                           % (tile, self.state))
            self.active = {
                'kind': 'home', 'tile': tile,
                'frame': self.last_capture.get('hmi'),
                'show_before': None,
                'cmd_lines': len(self.home_cmd_events(con, 0)),
                'attempt': 0,
                'show_count_queries': len(re.findall(
                    r'SIX_HMI_HOME_COUNT=', con)),
            }
            self.active['base_key'] = 'ASW_HOME_BASE_%d' % self.index
            self.send_cmd(
                'echo ASW_HOME_BASE_BEGIN; '
                'echo ' + self.active['base_key'] + '=$('
                '/bin/busybox grep -ac "' + HOME_SHOW_MARKER + '" '
                + HMI_LOG + ' 2>/dev/null); '
                'echo ASW_HOME_BASE_END')
            self.active['base_sent'] = now
            self.stage = self.S_HOME_BASE
            return None

        if self.stage == self.S_OPEN_WAIT:
            active = self.active
            tile = active['tile']
            frame = self.track_frame(tile, now)
            if 'click_at' not in active:
                x, y = whd_center(tile)
                can = getattr(self.server, 'can_queue', None)
                if can is not None and not can(x, y) and now < active['queue_until']:
                    return None
                active['click_at'] = now

                def baseline_now():
                    # The router launches on the release event. Any frame
                    # already on the stream before that release is the
                    # baseline, never a post-show frame.
                    self.track_frame(tile, time.monotonic())
                    active['frame'] = self.last_capture.get(tile)

                active['click_ok'] = click(self.server, x, y,
                                           before_release=baseline_now)
                self.note('%s click=(%d,%d) queued=%s'
                          % (tile, x, y, active['click_ok']))
            deltas = {
                'router_delta': count_prefix(
                    con, 'NAC_TILE_ROUTER_QUEUED tile=' + tile) - active['router'],
                'launch_delta': count_prefix(
                    con, 'NAC_TILE_APP_LAUNCH tile=' + tile) - active['launch'],
                'already_delta': count_prefix(
                    con, 'NAC_TILE_APP_ALREADY tile=' + tile) - active['already'],
                'show_delta': count_prefix(
                    con, 'NAC_TILE_APP_SHOW_SENT tile=' + tile) - active['show'],
            }
            if (frame is not None and deltas['show_delta'] > 0
                    and frame_fresh(active['frame'], frame)
                    and frame_ok(frame, tile, THRESHOLD[tile],
                                 not_before=active['click_at'])):
                self.server.set_focus(tile)
                saved = self.save_capture(frame, '%02d-%s-open'
                                          % (self.index + 1, tile))
                active.update(deltas)
                active['frame_after'] = saved
                active['evidence_sent'] = now
                active['swaps_key'] = 'ASW_SWAPS_%d' % self.index
                active['bridge_key'] = 'ASW_BRIDGE_%d' % self.index
                self.send_cmd(
                    'echo ASW_APP_BEGIN; '
                    'echo ' + active['swaps_key'] + '=$('
                    '/bin/busybox grep -ac "' + APP_SWAP_MARKER + '" '
                    + TILE_APPS_LOG % tile + ' 2>/dev/null); '
                    'echo ' + active['bridge_key'] + '=$('
                    '/bin/busybox grep -ac "' + APP_BRIDGE_MARKER + '" '
                    + TILE_APPS_LOG % tile + ' 2>/dev/null); '
                    'echo ASW_APP_END')
                self.stage = self.S_OPEN_EVIDENCE
                return None
            if now - active['click_at'] > self.app_wait:
                saved = self.save_current(tile, '%02d-%s-open-timeout'
                                          % (self.index + 1, tile))
                active.update(deltas)
                active['frame_after'] = saved
                active['missing'] = ['app not shown before the wait']
                self.record(active)
                return self.finish('open-timeout', False,
                                   reason='%s did not show or render in %ss'
                                          % (tile, int(self.app_wait)))
            return None

        if self.stage == self.S_OPEN_EVIDENCE:
            active = self.active
            tile = active['tile']
            swaps = self.parse_int(con, active['swaps_key'])
            bridge = self.parse_int(con, active['bridge_key'])
            if (swaps is None or bridge is None) and \
                    now - active['evidence_sent'] < self.evidence_wait:
                return None
            verdict = open_verdict(
                tile=tile,
                router_delta=active['router_delta'],
                launch_delta=active['launch_delta'],
                already_delta=active['already_delta'],
                show_delta=active['show_delta'],
                baseline=active['frame'],
                frame=active['frame_after'],
                swaps=swaps,
                bridge=bridge,
                baseline_swaps=active['swaps'],
                focus=getattr(self.server, 'focus', None),
                not_before=active['click_at'])
            active.update(verdict)
            active['frame_after'] = active.get('frame_after')
            self.record(active)
            if not active['pass']:
                return self.finish('open-not-proven', False,
                                   reason='missing %s'
                                          % ','.join(active['missing']))
            self.swaps_seen[tile] = active['swaps']
            self.bridge_seen[tile] = active['bridge']
            self.state = tile
            self.index += 1
            self.stage = self.S_BEGIN
            return None

        if self.stage == self.S_HOME_BASE:
            active = self.active
            base = self.parse_int(con, active['base_key'])
            if base is None and now - active['base_sent'] < self.evidence_wait:
                return None
            if base is None:
                active['missing'] = ['HMI carousel-show baseline unavailable']
                active.update(kind='home', tile=active['tile'])
                self.record(active)
                return self.finish('home-baseline-missing', False,
                                   reason='could not count the pre-HOME shows')
            active['show_before'] = base
            self.note('%s home baseline=%d' % (active['tile'], base))
            self.send_home_command(now)
            self.stage = self.S_HOME_WAIT
            return None

        if self.stage == self.S_HOME_WAIT:
            active = self.active
            tile = active['tile']
            events = self.home_cmd_events(con, active['cmd_lines'])
            acked = [line for line in events
                     if line.startswith('NAC_TILE_HOME_CMD sent=1')
                     and 'reply=ok' in line]
            failed = [line for line in events
                      if line.startswith('NAC_TILE_HOME_CMD sent=0')]
            if acked:
                active['cmd_acked'] = True
                active['cmd_reply_ok'] = True
                active['cmd_line'] = acked[-1]
                self.server.set_focus('hmi')
            elif failed and active['attempt'] >= len(self.home_cmds):
                active['cmd_acked'] = False
                active['cmd_reply_ok'] = False
                active['cmd_line'] = failed[-1]
                active['missing'] = ['stock HOME command refused: ' + failed[-1]]
                active.update(kind='home', tile=tile)
                self.record(active)
                return self.finish('home-command-refused', False,
                                   reason=failed[-1])
            frame = self.track_frame('hmi', now)
            fresh = (frame is not None and
                     frame_fresh(active['frame'], frame,
                                 allow_new_generation=False) and
                     frame_ok(frame, 'hmi', CAROUSEL_MIN,
                              not_before=active['cmd_at']))
            if acked and fresh and now - active['cmd_at'] > 1.0:
                active['frame_after'] = self.save_capture(
                    frame, '%02d-%s-home' % (self.index + 1, tile))
                active['evidence_sent'] = now
                active['query_before'] = len(re.findall(
                    r'SIX_HMI_HOME_COUNT=', con))
                self.send_cmd('sh %s home %s' % (EVIDENCE_CMD, tile))
                self.stage = self.S_HOME_EVIDENCE
                return None
            if now - active['cmd_at'] > self.home_wait:
                # A real user may press HOME again; try the next stock candidate
                # while there is no counted show yet. The proof baseline stays
                # the first pre-command count.
                if active['attempt'] < len(self.home_cmds):
                    self.send_home_command(now)
                    return None
                saved = self.save_current('hmi', '%02d-%s-home-timeout'
                                          % (self.index + 1, tile))
                active['frame_after'] = saved
                active['missing'] = ['no fresh HMI frame / acked HOME']
                active.update(kind='home', tile=tile)
                self.record(active)
                return self.finish('home-timeout', False,
                                   reason='HOME did not render in %ss'
                                          % int(self.home_wait))
            return None

        if self.stage == self.S_HOME_EVIDENCE:
            active = self.active
            tile = active['tile']
            hits = re.findall(r'SIX_HMI_HOME_COUNT=(\d+)', con)
            if len(hits) <= active['query_before'] and \
                    now - active['evidence_sent'] < self.evidence_wait:
                return None
            show_after = int(hits[-1]) if len(hits) > active['query_before'] else None
            active.update(home_verdict(
                tile=tile,
                cmd_acked=active.get('cmd_acked', False),
                cmd_reply_ok=active.get('cmd_reply_ok', False),
                show_before=active.get('show_before'),
                show_after=show_after,
                baseline=active.get('frame'),
                frame=active.get('frame_after'),
                focus=getattr(self.server, 'focus', None),
                not_before=active['cmd_at']))
            active['attempts'] = active.get('attempt', 1)
            if not active['pass'] and active['attempt'] < len(self.home_cmds):
                # Bounded re-press with the next stock candidate; the counted
                # baseline does not move, so only a NEW show can pass.
                self.send_home_command(now)
                self.stage = self.S_HOME_WAIT
                return None
            self.record(active)
            if not active['pass']:
                return self.finish('home-not-proven', False,
                                   reason='missing %s'
                                          % ','.join(active['missing']))
            self.state = 'hmi'
            self.index += 1
            self.stage = self.S_BEGIN
            return None

        return None

    def send_home_command(self, now: float):
        active = self.active
        cand = self.home_cmds[active['attempt'] % len(self.home_cmds)]
        active['attempt'] += 1
        active['cmd_at'] = now
        active['cmd_acked'] = False
        active['cmd_reply_ok'] = False
        active['cmd_lines'] = len(self.home_cmd_events(self.console(), 0))
        self.send_cmd('sh %s %s' % (HOME_CMD, cand))
        self.note('%s HOME command=%s attempt=%d'
                  % (active['tile'], cand, active['attempt']))

    def drive(self, server, *, poll_child) -> int:
        self.server = server

        def observe():
            try:
                value = self.step(time.monotonic(), self.console())
            except Exception as exc:  # noqa: BLE001 - never orphan QEMU
                print('ASW witness exception: %r' % (exc,), flush=True)
                return self.finish('exception', False, no_claim=True,
                                   reason=repr(exc))
            return value if value is not None else poll_child()

        rc = HEADLESS_LOOP(server, None, scale=1, snapshot_path=None,
                           poll_child=observe)
        if not self.finished:
            self.note('guest exited before a verdict (rc=%r)' % (rc,))
            return self.finish('guest-exit', False, no_claim=True,
                               reason='viewer/guest exited rc=%r' % (rc,))
        return 0 if self.summary.get('pass') else (1 if rc == 0 else rc or 1)


def click(server, x: int, y: int, *, before_release=None) -> bool:
    """Move, press, baseline, release: the release is the show trigger."""
    ok = True
    for kind in (0, 1):
        ok = server.queue_input(kind, x, y) and ok
        time.sleep(0.06)
    if before_release is not None:
        before_release()
    ok = server.queue_input(2, x, y) and ok
    time.sleep(0.06)
    return ok


# --------------------------------------------------------------------------
# launch / lane environment
# --------------------------------------------------------------------------
def lane_env(sequence) -> dict:
    """The combined lane's existing knobs; no new guest instrumentation."""
    env = {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        # This witness counts launcher/HMI-log markers, not D-Bus trace lines;
        # keep the UART quiet so the single-slot extra.cmd mailbox keeps its
        # bandwidth. The read-only watch still records the stock signals.
        'NAC_RT_DBUS_TRACE': '0', 'NAC_RT_AEC_DEBUG': '0',
        'NAC_RT_DBUS_WATCH': '1',
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal',
        'NAC_RT_HMI_TAIL': '0', 'NAC_RT_DLT': '0',
        'NAC_TILE_MAX_APPS': '2',
        'NAC_RT_SEED_RCT': '1', 'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1',
        # Existing opt-in HOME shims: the trace is evidence only, and
        # NAC_HOME_HKS performs the stock setHksEnabled(true) the car's runup
        # does. Neither changes the HMI surface; no SSW workaround is enabled.
        'NAC_HOME_TRACE': '1', 'NAC_HOME_HKS': '1',
    }
    if 'apps' in sequence:
        env.update({'NAC_RT_APP_SERVICES': '1', 'NAC_W1_BROKER_HOOK': '1'})
    return env


def build_argv(run_dir, sequence, *, slot=None) -> list[str]:
    import qemu_slots
    slot = qemu_slots.resolve_slot() if slot is None else slot
    argv = ['app-switch-witness', '--mode', 'combined', '--skip-build',
            '--console-commands', '--tile-router',
            '--run-dir', str(run_dir), '--scale', '1']
    argv += qemu_slots.lane_args(
        slot,
        explicit_ports=os.environ.get('ASW_PORTS'),
        explicit_names=os.environ.get('ASW_PORT_NAMES'))
    if sys.platform != 'darwin':
        argv.append('--headless')
    return argv


def main() -> int:
    try:
        sequence = parse_sequence(os.environ.get(
            'ASW_SEQUENCE', 'media,settings,media'))
        home_cmds = tuple(c.strip() for c in os.environ.get(
            'ASW_HOME_CMDS', '36,32').split(',') if c.strip())
        for cmd in home_cmds:
            if not cmd.isdigit() or not 0 <= int(cmd) <= 255:
                raise ValueError('invalid HOME command %r' % cmd)
    except ValueError as exc:
        raise SystemExit('app-switch-witness: %s' % exc)
    if not home_cmds:
        raise SystemExit('app-switch-witness: ASW_HOME_CMDS is empty')

    base = Path(os.environ.get('ASW_EVIDENCE',
                               ROOT / 'evidence' / 'app-switch'))
    print('ASW ACCEPTANCE sequence=%s home_cmds=%s evidence=%s'
          % (','.join(sequence), ','.join(home_cmds), base), flush=True)
    print('ASW criterion=each transition needs a fresh real stream frame and '
          'its counted guest marker (app show / carousel requestShow).',
          flush=True)
    for key, value in lane_env(sequence).items():
        os.environ.setdefault(key, value)
    # Skip the Swift/AppKit build; the witness replaces the viewer loop.
    run_visible_emu.build_native_viewer = lambda *a, **k: 'witness-headless'

    retries = int(os.environ.get('ASW_BOOT_RETRIES', '2'))
    rc = 1
    for attempt in range(1, retries + 2):
        run_dir = Path('/tmp') / ('nac-app-switch-%d-%d'
                                  % (os.getpid(), attempt))
        # A fresh run dir per attempt; QEMU refuses a stale qmp.sock.
        shutil.rmtree(run_dir, ignore_errors=True)
        out = base if attempt == 1 else base.parent / (
            '%s-attempt%d' % (base.name, attempt))
        sys.argv = build_argv(run_dir, sequence)
        print('ASW attempt=%d out=%s run_dir=%s'
              % (attempt, out, run_dir), flush=True)
        # The loop closure needs this attempt's out dir.
        if sys.platform == 'darwin':
            def loop(server, binary=None, *, scale=1, snapshot_path=None,
                     poll_child=None, _out=out, _run_dir=run_dir, **_kw):
                del binary, scale, snapshot_path
                witness = Witness(_out, sequence, home_cmds=home_cmds,
                                  run_dir=_run_dir)
                witness.t0 = time.monotonic()
                return witness.drive(server, poll_child=poll_child)
            run_visible_emu.run_native_viewer = loop
        else:
            def loop(server, binary=None, *, scale=1, snapshot_path=None,
                     poll_child=None, _out=out, _run_dir=run_dir, **_kw):
                del binary, scale, snapshot_path
                witness = Witness(_out, sequence, home_cmds=home_cmds,
                                  run_dir=_run_dir)
                witness.t0 = time.monotonic()
                return witness.drive(server, poll_child=poll_child)
            run_visible_emu.run_headless_viewer = loop
        rc = run_visible_emu.main()
        if rc == 0:
            break
        try:
            summary = json.loads((out / 'summary.json').read_text())
        except (OSError, ValueError):
            break
        if summary.get('tag') != 'no-master':
            break
        if attempt > retries:
            break
        print('ASW_BOOT_RETRY reason=no_master attempt=%d next=%d'
              % (attempt, attempt + 1), flush=True)
    return 0 if rc == 0 else (rc or 1)


if __name__ == '__main__':
    raise SystemExit(main())
