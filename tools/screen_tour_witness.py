#!/usr/bin/env python3
"""Run one opt-in screen route through six_tile_witness and its HOME check."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from build_screen_tour import MANIFEST, ROOTS
from full_os_witness import ppm_sha256
from nac_tile_router import whd_center
from nac_multistream import transform_click_x
from rt_viewer import save_png

ROOT = Path(__file__).resolve().parents[1]
READY = 'existing_tile_route'
CALIBRATED = 'reviewed_coordinates'
SHOW = re.compile(r'^NAC_HMI_TRACE requestShow name=(\S+) id=(\S+)$', re.M)
GL = re.compile(r'^NAC_TOUR_GL_FRAME seq=(\d+)$', re.M)
# First line of every per-step guest.log: names the step whose own evidence the
# rest of the file is, so a replayed TOUR_LOG block from another step cannot be
# read as this step's proof.
STEP_MARK = 'NAC_SCREEN_TOUR_STEP'
# The app's own surface: the WHD frame (1920x720) minus the 320-px sidebars.
APP_W, APP_H = 1280, 720
BAD_LOG = re.compile(r'NAC_RT_CAPTURE_SKIP|NAC_PAYLOAD_MENU_ENABLED|NAC_RT_WHDSHELL_REQUEST=1'
                     r'|PORTAL_MENU|NAC_TILE_APP_EXIT|Segmentation fault|Aborted')


def click_in_item(entry, transform):
    """Check WHD input against the reviewed app-local hit rectangle.

    ``item_bounds`` is ``[x, y, width, height]`` in the app's own 1280x720
    surface (the 1600-px-wide WHD frame minus the 320-px sidebars), so it is
    compared with the click after the viewer's ``subtract320`` transform and
    only a click in the content zone (320 <= x < 1600) can pass. A fallback
    placement is validated against its own rectangle, never the primary one.
    """
    xy = entry.get('xy')
    rect = entry.get('item_bounds')
    if (entry.get('status') != CALIBRATED or transform != 'subtract320'
            or not isinstance(xy, list) or len(xy) != 2
            or not isinstance(rect, list) or len(rect) != 4
            or any(type(value) is not int for value in xy + rect)):
        return False
    x, y = xy
    left, top, width, height = rect
    # transform_click_x() already subtracts the 320-px sidebar, so the
    # content-zone test uses the frame coordinate while the rectangle test
    # uses the app-local one.
    local_x = x - 320
    return (320 <= x < 1600 and width > 0 and height > 0
            and 0 <= left < left + width <= APP_W
            and 0 <= top < top + height <= APP_H
            and left <= local_x < left + width and top <= y < top + height)


def reviewed_attempt_check(entry, server):
    """Pure verdict for one reviewed step: (ok, reason).

    Kept outside Tour.step so the rule is testable without a guest and so the
    step loop only consumes a boolean.
    """
    if entry.get('status') == READY:
        return True, 'tile entry'
    transform = getattr(server, 'click_transform', None)
    if transform != 'subtract320':
        return False, 'wrong WHD click transform'
    if not click_in_item(entry, transform):
        return False, 'reviewed click outside its item'
    return True, None


def reviewed_attempts(entry):
    """The clicks to try in order: the reviewed primary, then its fallbacks.

    Every returned attempt is a complete reviewed entry (status, target,
    action, source carried over), so it can be checked with click_in_item()
    exactly like the manifest row it came from.
    """
    base = {k: v for k, v in entry.items() if k != 'xy_attempts'}
    first = dict(base, placement='primary', xy=entry.get('xy'),
                 item_bounds=entry.get('item_bounds'))
    fallbacks = [dict(base, placement=a.get('placement'), xy=a.get('xy'),
                      item_bounds=a.get('item_bounds'))
                 for a in entry.get('xy_attempts') or ()
                 if isinstance(a, dict) and a.get('xy')]
    return [first] + fallbacks


def attempt_in_cell(entry, placement, transform):
    """Check one reviewed attempt (by placement) against its own rectangle."""
    for attempt in reviewed_attempts(entry):
        if attempt['placement'] == placement:
            return click_in_item(dict(entry, status=CALIBRATED,
                                      xy=attempt['xy'],
                                      item_bounds=attempt['item_bounds']),
                                 transform)
    return False


def validate_manifest(manifest):
    if not isinstance(manifest, dict) or manifest.get('schema_version') != 1:
        raise ValueError('unsupported manifest schema')
    rows = manifest.get('screens')
    if not isinstance(rows, dict) or not rows:
        raise ValueError('missing screens')
    skin_total = 0
    for key, row in rows.items():
        path = Path(key)
        if (not isinstance(row, dict) or row.get('qml') != key or path.is_absolute()
                or '..' in path.parts or path.suffix != '.qml'):
            raise ValueError(f'invalid QML path {key!r}')
        if not isinstance(row.get('title'), str) or not row['title'].strip():
            raise ValueError(f'{key}: missing title')
        if type(row.get('skin_logic')) is not bool:
            raise ValueError(f'{key}: missing SkinLogic classification')
        skin_total += row['skin_logic']
        if (not isinstance(row.get('data'), list) or not row['data']
                or not all(isinstance(item, str) and item.strip() for item in row['data'])):
            raise ValueError(f'{key}: missing data dependencies')
        if row.get('scope') not in ('tour', 'adjacent'):
            raise ValueError(f'{key}: unknown scope')
        if row.get('parent') is not None and row['parent'] not in rows:
            raise ValueError(f'{key}: unknown parent')
        if not isinstance(row.get('entries'), list) or not row['entries']:
            raise ValueError(f'{key}: missing entry classification')
        for entry in row['entries']:
            if not isinstance(entry, dict) or not {
                'status', 'kind', 'parent', 'source', 'action', 'target', 'xy'
            } <= entry.keys():
                raise ValueError(f'{key}: invalid entry')
            status, kind, parent, xy = (entry[f] for f in ('status', 'kind', 'parent', 'xy'))
            if parent is not None and (parent not in rows or parent == key):
                raise ValueError(f'{key}: invalid entry parent')
            if kind not in ('tile', 'click', 'service', 'loader', 'startup', 'unresolved'):
                raise ValueError(f'{key}: unknown entry kind')
            if xy is not None and (not isinstance(xy, list) or len(xy) != 2
                                   or any(type(v) is not int for v in xy)
                                   or not (0 <= xy[0] < 1920 and 0 <= xy[1] < 720)):
                raise ValueError(f'{key}: invalid WHD coordinate')
            stream = row.get('stream')
            if status == READY:
                if (kind != 'tile' or stream not in ROOTS or entry['target'] != stream
                        or parent is None or Path(parent).name != 'MenuPopup_GeneralMenuLogic.qml'
                        or xy != list(whd_center(stream))):
                    raise ValueError(f'{key}: invalid existing tile route')
            elif status == CALIBRATED:
                # A reviewed entry is either an in-app control click (parent
                # is an app screen of the same stream) or an app-entry click
                # on the carousel: the app's primary panel is raised by the
                # tile click itself, so the carousel parent carries the hmi
                # stream while the entry drives the app stream.
                carousel_parent = (Path(parent or '').name
                                   == 'MenuPopup_GeneralMenuLogic.qml')
                if (kind != 'click' or stream not in ROOTS or parent is None
                        or (rows[parent].get('stream') != stream
                            and not (carousel_parent
                                     and 'tile(' in entry['action']
                                     and stream in ROOTS))
                        or not entry['target'] or not entry['action']
                        or not entry['source'] or not click_in_item(entry, 'subtract320')):
                    raise ValueError(f'{key}: invalid reviewed app coordinate')
                # Fallback placements are part of the reviewed entry: each one
                # must hit its own rectangle and must not repeat the primary
                # or another placement, or the runtime could send the same
                # unproven click twice and call it two attempts.
                seen = {'primary'}
                for attempt in entry.get('xy_attempts') or ():
                    placement = (attempt.get('placement') or ''
                                 if isinstance(attempt, dict) else '')
                    if (not placement or not placement.isidentifier()
                            or placement in seen or not attempt.get('xy')
                            or not attempt_in_cell(entry, placement, 'subtract320')):
                        raise ValueError(f'{key}: invalid reviewed click fallback')
                    seen.add(placement)
            elif status != 'unproven':
                raise ValueError(f'{key}: unknown entry status')
    if manifest.get('skin_logic_total') != skin_total:
        raise ValueError('SkinLogic denominator mismatch')


def match_screen(rows, needle):
    """Resolve one manifest row by exact path or unique basename."""
    matches = [key for key in rows if needle in (key, Path(key).name)]
    if not matches:
        raise ValueError(f'no screen matches {needle!r}')
    if len(matches) != 1:
        raise ValueError(f'{len(matches)} screens match {needle!r}; use the exact path')
    return matches[0]


def route(manifest, screen):
    """Find a unique runnable path or fail before booting."""
    rows = manifest['screens']
    path = []
    seen = set()
    while screen not in seen:
        seen.add(screen)
        row = rows.get(screen)
        if row is None or row['scope'] != 'tour':
            raise ValueError(f'{screen}: unknown or adjacent screen')
        options = [e for e in row['entries'] if e['status'] in (READY, CALIBRATED)]
        if len(options) != 1:
            raise ValueError(f'{screen}: needs one reviewed NACI entry, found {len(options)}')
        entry = options[0]
        path.append((row, entry))
        if entry['status'] == READY:
            return list(reversed(path))
        if (Path(entry['parent']).name == 'MenuPopup_GeneralMenuLogic.qml'
                and 'tile(' in entry['action']):
            # App-entry click: the tile route IS the drive for the app's
            # primary panel (nac-tile-apps.sh show_one starts the app and its
            # domain show), so the path ends at the tile root and this click is
            # sent to the already-running app afterwards.
            return list(reversed(path))
        screen = entry['parent']
    raise ValueError(f'{screen}: cycle in reviewed routes')


def frame_sha(frame):
    return hashlib.sha256(frame.pixels).hexdigest()


def frame_error(*, row, frame, previous, stream, log, threshold, queued,
                previous_step=False):
    """Why this step is not proved yet, or None when it is.

    ``previous`` is the frame the step started from. For the FIRST step of a
    tile route it is the tile's own open frame (or nothing, when the tile
    click delivered the screen and the tour started from it), so a "must be
    newer" test could never pass; ``previous_step`` (set only when an earlier
    tour step produced ``previous``) keeps that strict test for in-app steps.
    """
    if not queued or stream != row['stream']:
        return 'NACI click rejected or wrong stream'
    if (frame is None or (frame.width, frame.height) != (1920, 720)
            or len(frame.pixels) != 1920 * 720 * 3):
        return 'missing 1920x720 raw frame'
    if (previous_step and previous is not None
            and (frame.sequence <= previous.sequence
                 or frame.pixels == previous.pixels)):
        return 'stale or unchanged frame'
    if BAD_LOG.search(log):
        return 'guest capture or process failure'
    shows = list(SHOW.finditer(log))
    if (not shows or shows[-1][1] != Path(row['qml']).name
            or shows[-1][2] in ('(nil)', '0x0')):
        return 'no current guest requestShow for exact QML filename'
    if str(frame.sequence) not in GL.findall(log, shows[-1].end()):
        return 'no matching post-show guest GL capture sequence'
    if sum(frame.pixels[i:i + 3] != b'\0\0\0' for i in range(0, len(frame.pixels), 3)) < threshold:
        return 'insufficient nonblack pixels'
    return None


def ppm_matches(path, digest, threshold):
    w, h, sha, nonblack = ppm_sha256(path)
    return (w, h, sha) == (1920, 720, digest) and nonblack >= threshold


HOME_PROOFS = ('guest-hmi-carousel-show', 'guest-marker')
# The stock HOME ladder, in order, as the master shim logs it (the marker
# strings tools/home_bar_witness.py already parses; emit_words is
# CommandManager::sgnInputCmdReceived actually firing). The LAST stage the
# master logged names where HOME stopped.
HOME_LADDER = (
    ('broker_entry', 'NAC_HOME_TRACE broker_entry '),
    ('force_input', 'NAC_HOME_TRACE force_input '),
    ('hks_enable', 'NAC_HOME_TRACE hks_enable '),
    ('trigger_keyboard', 'NAC_HOME_TRACE trigger_keyboard '),
    ('trigger_command', 'NAC_HOME_TRACE trigger_command '),
    ('trigger_filters', 'NAC_HOME_TRACE trigger_filters '),
    ('filter_ret', 'NAC_HOME_TRACE filter_ret '),
    ('emit_words', 'NAC_HOME_TRACE emit_words '),
)
# The app's primary panel a tile route starts from: raised by the tile click
# itself, not by a HOME return. SETTINGS_0006 is the Settings primary panel
# (notes/settings-0014-calibration-2026-11-29.md §5, step 1).
TILE_ENTRY_SCREENS = ('MEDIA_0001SkinLogic.qml', 'SETTINGS_0006SkinLogic.qml',
                      'SETTINGS_0001SkinLogic.qml')
HOME_STOP_MARKERS = ('NAC_TILE_HOME_CMD_MISSING', 'HKs disabled because of event guard')


def home_accessibility(step_tokens, show_count, *, path, console=''):
    """Can this run's HOME verdict reach the guest, for THIS screen?

    The tour and the home bar both prove HOME by the guest's own carousel
    ``requestShow``, so that needs HOME to dispatch in the guest. This is
    evidence describing a failed HOME leg, never a substitute for the count.

    * ``home_dispatch`` — the swappable HOME stage: ``emit_words`` logged and a
      carousel show count exists.
    * ``home_stop`` — the last ladder stage the master logged.
    * ``home_blocker`` — the exact reason the screen's own HOME proof cannot
      exist here, or None.
    * ``accepted`` — every captured screen was a direct tile-entry screen (no
      HOME return needed) or was shown after the carousel actually returned.
    """
    ladder = {name: console.count(marker) for name, marker in HOME_LADDER}
    stop = [name for name, _ in HOME_LADDER if ladder[name]]
    dispatched = bool(ladder['emit_words']) and show_count is not None
    blocker = None
    if show_count is None:
        blocker = 'no carousel show count: HOME command was never counted'
    elif not dispatched:
        for marker in HOME_STOP_MARKERS:
            if marker in console:
                blocker = 'HOME blocked: ' + marker
                break
        else:
            stage = stop[-1] if stop else 'broker_entry'
            blocker = f'HOME stops before the carousel command at {stage}'
    else:
        accepted = True
        first = path[0][0]['qml']
        for token in step_tokens:
            name = Path(token['screen']).name
            if name in TILE_ENTRY_SCREENS or token['screen'] == first:
                continue
            shown_after = (token.get('home_baseline_after') is not None
                           and show_count > token['home_baseline_after'])
            if not shown_after:
                accepted = False
                blocker = (f'{name}: captured before the carousel returned, '
                           'no counted HOME show above its baseline')
                break
        return {'home_dispatch': True, 'home_stop': 'emit_words',
                'home_blocker': blocker, 'accepted': accepted,
                'ladder': ladder, 'show_count': show_count}
    accepted = all(Path(t['screen']).name in TILE_ENTRY_SCREENS
                   for t in step_tokens) and bool(step_tokens)
    return {'home_dispatch': False, 'home_stop': stop[-1] if stop else None,
            'home_blocker': blocker, 'accepted': accepted, 'ladder': ladder,
            'show_count': show_count}



def summary_verdict(summary, path):
    """Accept a run only with captured screens and a guest-observed HOME.

    HOME is the stock input command (ClientBroker sltForceInputNotification
    0x20), so the witness must report the guest's reply and a counted
    `requestShow name=MenuPopup_GeneralMenuLogic.qml` above the pre-command
    baseline. `guest-marker` is the alternative; host focus alone is never
    accepted.
    """
    captured = [r['screen'] for r in summary['screen_tour']['captured']]
    if captured != [row['qml'] for row, _ in path] or summary['screen_tour'].get('error'):
        return False, 'captured screens do not match the requested route'
    if summary.get('pass') is not True or summary.get('drawn_page'):
        return False, 'run did not pass or drew an emulator page'
    if not summary.get('detail'):
        return False, 'no tile detail in summary'
    for stream, detail in summary['detail'].items():
        if not (detail.get('home') and detail.get('home_queued')):
            return False, f'{stream}: HOME command not acknowledged by the guest'
        if detail.get('home_proof') not in HOME_PROOFS:
            return False, f'{stream}: HOME not observed by the guest'
    return True, None


class Tour:
    """Drive a linear route inside the already-running tile witness."""
    def __init__(self, path, evidence, threshold, click, send_cmd):
        self.path = path
        self.evidence = evidence
        self.threshold = threshold
        self.click = click
        self.send_cmd = send_cmd
        self.index = 0
        self.results = []
        self.error = None
        self.phase = 'capture'
        self.previous = None
        self.queued = False
        self.request = None
        self.next_request = 0
        self.deadline = None
        self.candidate = None
        self.log_start = 1
        target = path[-1][0]
        self.log_path = (f'/tmp/nac-tile-apps/{target["stream"]}.log'
                         if target["stream"] in ROOTS else '/tmp/nac-combined-hmi.log')
        # Reviewed click fallbacks (e.g. SETTINGS_0014 was calibrated for a
        # grid with and without the Time/Date button). Tried in order, each
        # only while the current screen's exact QML was not shown yet.
        self.attempt = 0
        self.attempts = []
        self.attempt_at = 0.0
        self.attempt_wait = float(os.environ.get('TOUR_ATTEMPT_WAIT', '12'))
        self.attempts_used = []
        self.last_error = None
        # Evidence records (one per captured step) and the carousel-show count
        # taken before the run's first reviewed click, filled by six_tile's
        # capture hook: the HOME verdict compares against it, so the run that
        # captured these screens can itself say whether HOME dispatched.
        self.step_tokens = []
        self.home_baseline_after = None
        # True once a captured step supplied self.previous, i.e. previous is a
        # real earlier screen and not the tile's own open frame.
        self.previous_step = False

    def tile_root_step(self, entry):
        """A tile route's first step is delivered by six_tile's own click."""
        return self.index == 0 and entry.get('status') == READY

    def tile_click(self, frame, queued):
        self.previous, self.queued = frame, queued

    def poll_log(self, now, console, command):
        if self.request is not None:
            token = f'TOUR_LOG_{self.request}'
            block = re.search(rf'^{token}\n(.*?)^{token}_END$', console, re.M | re.S)
            if block:
                self.request = None
                return block[1]
            if now < self.next_request:
                return None
        self.next_request = now + 2
        self.request = time.monotonic_ns()
        token = f'TOUR_LOG_{self.request}'
        self.send_cmd(f'echo {token}; {command}; echo {token}_END')
        return None

    def step(self, server, now, console):
        """Return True when finished or failed, otherwise let the viewer poll."""
        if self.index == len(self.path) or self.error:
            return True
        if self.deadline is None:
            self.deadline = now + 25
        row, entry = self.path[self.index]
        stream = row['stream']
        frame = server.stream_frames.get(stream)
        if now >= self.deadline or server.focus != stream:
            self.error = getattr(self, 'last_error', None) or 'timeout or app lost focus'
            return True
        if self.phase == 'baseline':
            if self.tile_root_step(entry):
                # The tile route's own root: six_tile_witness already sent the
                # reviewed tile click, so nothing is clicked a second time
                # into the running app. Its proof is that click's ack plus the
                # app's own open-stage `requestShow` and frame, so the log
                # window starts at the app log's first line (the show happened
                # before the tour started).
                if not self.queued:
                    self.error = 'NACI tile click rejected'
                    return True
                self.log_start = 1
                self.previous = None
                self.previous_step = False
                self.attempts = [dict(entry, placement='tile-entry')]
                self.attempt = 0
                self.attempt_at = now
                self.phase = 'capture'
                return False
            # A reviewed app click must land inside its own item_bounds cell
            # (a tile root has no rectangle: six_tile_witness clicks it).
            if not click_in_item(entry, getattr(server, 'click_transform', None)):
                self.error = 'unproven click, incompatible WHD transform or click outside item'
                return True
            baseline = self.poll_log(now, console, f'wc -l < {self.log_path}')
            if baseline is None:
                return False
            if not baseline.strip().isdigit() or frame is None:
                self.error = 'missing guest log baseline or parent frame'
                return True
            self.log_start = int(baseline.strip()) + 1
            self.previous = frame
            self.attempts = reviewed_attempts(entry)
            self.attempt = 0
            if not self.attempts[0].get('xy'):
                # A tile root is clicked by the tile witness itself; the entry
                # only names it, so its own xy is the click coordinate.
                self.attempts[0]['xy'] = entry.get('xy')
            self.queued = self.click(server, *self.attempts[0]['xy'])
            self.attempt_at = now
            self.phase = 'capture'
            if not self.queued:
                self.error = 'NACI click rejected'
                return True
            return False

        # Capture phase only: every reviewed placement has been tried and
        # none produced the target screen.
        if self.attempts and self.attempt >= len(self.attempts):
            self.error = self.last_error or 'no reviewed click place was accepted'
            return True

        if self.request is None or now >= self.next_request:
            self.candidate = frame
        log = self.poll_log(now, console, f'tail -n +{self.log_start} {self.log_path} | '
                            "grep -aE '^(NAC_HMI_TRACE requestShow|NAC_TOUR_GL_FRAME|"
                            "NAC_RT_CAPTURE_SKIP|NAC_TILE_APP_EXIT)|Segmentation fault|Aborted' | tail -180")
        if log is None:
            return False
        frame = self.candidate
        self.last_error = frame_error(row=row, frame=frame, previous=self.previous,
                                      stream=stream, log=log, threshold=self.threshold,
                                      queued=self.queued,
                                      previous_step=self.previous_step)
        if self.last_error:
            if (self.last_error == 'no current guest requestShow for exact QML filename'
                    and self.attempt + 1 < len(self.attempts)
                    and now - self.attempt_at >= self.attempt_wait):
                # The click reached the app but the next screen's exact QML
                # never showed: try the next reviewed placement, from the
                # same panel, and keep the log window open (a late show from
                # the previous attempt still counts for this step).
                self.attempts_used.append({
                    'placement': self.attempts[self.attempt]['placement'],
                    'xy': self.attempts[self.attempt]['xy'],
                    'outcome': 'no show of ' + Path(row['qml']).name,
                    'wait_s': round(now - self.attempt_at, 1)})
                self.attempt += 1
                self.queued = self.click(server, *self.attempts[self.attempt]['xy'])
                self.attempt_at = now
                if not self.queued:
                    self.error = 'NACI click rejected'
                    return True
            return False
        dest = self.evidence / f'{self.index + 1:02d}-{Path(row["qml"]).stem}'
        dest.mkdir()
        ppm = dest / 'screen.ppm'
        ppm.write_bytes(frame.ppm())
        sha = frame_sha(frame)
        if not ppm_matches(ppm, sha, self.threshold):
            self.error = 'saved raw PPM failed dimension, hash or nonblack validation'
            return True
        save_png(frame, dest / 'screen.png')
        (dest / 'guest.log').write_text(
            f'{STEP_MARK} index={self.index + 1} screen={Path(row["qml"]).name} '
            f'stream={stream} sequence={frame.sequence} sha256={sha}\n' + log)
        self.step_tokens.append({
            'index': self.index + 1, 'screen': row['qml'], 'stream': stream,
            'sequence': frame.sequence, 'sha256': sha,
            'previous_sequence': (self.previous.sequence
                                  if self.previous is not None else None),
            'cross_step_stale_check': self.previous_step,
            'home_baseline_after': self.home_baseline_after})
        placement = (self.attempts[self.attempt] if self.attempts
                     else {'xy': entry.get('xy'), 'placement': 'direct-capture'})
        if self.tile_root_step(entry):
            # Delivered by six_tile's own reviewed tile click (recorded on the
            # run, not a second click sent into the running app).
            placement = dict(entry, placement='tile-entry')
        record = {'screen': row['qml'], 'naci_queued': bool(self.queued),
                  'xy': placement['xy'],
                  'placement': placement['placement'],
                  'attempts_used': self.attempts_used,
                  'pixel_proof': {'source': 'glReadPixels', 'stream': stream,
                                  'sequence': frame.sequence, 'sha256': sha,
                                  'w': frame.width, 'h': frame.height}}
        (dest / 'screen.json').write_text(json.dumps(record, indent=2) + '\n')
        self.results.append(record)
        self.previous_step = True
        self.index += 1
        self.deadline = None
        self.attempt = 0
        self.attempts = []
        self.attempts_used = []
        self.phase = 'baseline'
        return self.index == len(self.path)


def child_env(path, ev, base=None):
    """The environment for the six_tile child, without pinning a slot.

    The gate assigns the slot only when it starts six_tile_witness, so the
    stream ports must be resolved THERE (`qemu_slots.resolve_slot()` ->
    ``NAC_QEMU_SLOT``). Computing slot 1 here would pin a slot-2/3 run onto
    slot 1's ports and collide with the lane that owns them; an explicit
    ``SIX_PORTS``/``SIX_PORT_NAMES`` from the caller is still forwarded.
    """
    return dict(os.environ if base is None else base,
                SIX_TILES=path[0][0]['stream'], SIX_EVIDENCE=str(ev),
                SIX_SCREEN_TOUR=str(ev / 'route.json'),
                # Per-tile open retries stay off: a tour step's click must be
                # the one the route declares, not a re-click from a retry.
                SIX_TILE_RETRIES='0',
                NAC_RT_TRACE_HMI='1', NAC_RT_DBUS_TRACE='0')


def final_evidence(ev):
    """The attempt directory whose summary decides this run.

    six_tile_witness retries a B8 ``no-master`` boot into ``<ev>-attempt<n>``
    (each attempt keeps its own labelled evidence). The LAST attempt is the one
    that carries a verdict, so the tour must read that summary and console, not
    the first attempt's no-claim one.
    """
    candidates = [(0, Path(ev))]
    if Path(ev).parent.is_dir():
        for child in Path(ev).parent.glob(Path(ev).name + '-attempt*'):
            match = re.search(r'-attempt(\d+)$', child.name)
            if match and child.is_dir():
                candidates.append((int(match.group(1)), child))
    best = None
    for _, directory in sorted(candidates, key=lambda item: item[0]):
        if (directory / 'summary.json').is_file():
            best = directory
    return best or Path(ev)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / MANIFEST)
    parser.add_argument('--screen', help='exact QML path from the manifest, or a unique basename')
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--run', action='store_true', help='explicitly opt in to a guest boot')
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text())
        validate_manifest(manifest)
        if not args.screen and not args.run:
            print(f'{len(manifest["screens"])} rows, {manifest["skin_logic_total"]} SkinLogic files')
            return 0
        path = route(manifest, match_screen(manifest['screens'], args.screen))
        if not args.run:
            print(' -> '.join(row['qml'] for row, _ in path))
            return 0
        if args.evidence is None:
            raise ValueError('--run requires a fresh --evidence directory')
        ev = args.evidence.resolve()
        ev.mkdir(parents=True, exist_ok=False)
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))

    (ev / 'route.json').write_text(json.dumps(path, indent=2) + '\n')
    env = child_env(path, ev)
    child = subprocess.run(['sh', str(ROOT / 'tools/qemu_gate.sh'), sys.executable,
                            str(ROOT / 'tools/six_tile_witness.py')], cwd=ROOT, env=env)
    # The capture data the verdict uses survives a non-zero child exit too (a
    # step can fail inside the witness while the frames it captured are real),
    # so it is read and classified before the return code short-circuits.
    decided = final_evidence(ev)
    home_blocker = None
    try:
        summary = json.loads((decided / 'summary.json').read_text())
    except (OSError, ValueError, TypeError):
        summary = None
    if summary is not None:
        tour = summary.get('screen_tour') or {}
        # The console carries the master's HOME ladder and the stop markers.
        console = ''
        for name in ('console.log', 'console-final-end.log', 'console-final.log'):
            if (decided / name).is_file():
                console = (decided / name).read_text(errors='replace')
                break
        access = home_accessibility(
            tour.get('steps') or [], tour.get('home_baseline_after'),
            path=path, console=console)
        access['route'] = [row['qml'] for row, _ in path]
        access['evidence_dir'] = str(decided)
        (ev / 'home-access.json').write_text(json.dumps(access, indent=2) + '\n')
        home_blocker = access['home_blocker']
        print('screen tour HOME ' + json.dumps(
            {k: access[k] for k in ('home_dispatch', 'home_stop',
                                    'home_blocker', 'accepted')}), flush=True)
    if child.returncode != 0:
        if home_blocker:
            print('screen tour blocked: ' + home_blocker, file=sys.stderr)
        return child.returncode
    if summary is None:
        print('screen tour failed: missing or incomplete successful run summary',
              file=sys.stderr)
        return 1
    try:
        ok, reason = summary_verdict(summary, path)
        if ok:
            return 0
        print(f'screen tour failed: {reason}', file=sys.stderr)
    except (OSError, ValueError, TypeError, KeyError):
        print('screen tour failed: missing or incomplete successful run summary',
              file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
