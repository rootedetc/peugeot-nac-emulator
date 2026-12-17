#!/usr/bin/env python3
"""Run one opt-in screen route through six_tile_witness and its HOME check.

Every run writes ``route.json`` and a machine-readable ``tour-run.json`` with
one explicit step status (captured/attempted/not_attempted) even when it fails;
``tools/screen_tour_coverage.py`` re-verifies those records against the
manifest. No failed run is ever promoted to coverage by its own status string.
"""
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
COMBINED_HMI_LOG = '/tmp/nac-combined-hmi.log'
TOUR_LOG_GREP = ("grep -aE '^(NAC_HMI_TRACE requestShow|NAC_TOUR_GL_FRAME|"
                 "NAC_RT_CAPTURE_SKIP|NAC_TILE_APP_EXIT)|Segmentation fault|Aborted'")


def tour_log_sources(stream):
    """Ordered log files one TOUR_LOG poll reads (never empty).

    ``NAC_HMI_TRACE requestShow`` is printed by the bridge preloaded into the
    HMI process (stderr = the combined HMI log) and into the app process
    (stderr = that tile's log); ``NAC_TOUR_GL_FRAME`` only exists in the tile
    log. Reading both makes the poll independent of which process raised the
    screen. The 2026-12-09 L5 run polled the tile log only, so HMI-side shows
    were invisible by construction, and the source was never recorded.
    """
    sources = [COMBINED_HMI_LOG]
    if stream in ROOTS:
        tile = f'/tmp/nac-tile-apps/{stream}.log'
        if tile not in sources:
            sources.append(tile)
    return sources


def log_line_counts(paths):
    """Guest command: one line count per source, in source order."""
    return '; '.join(f'wc -l < {path} 2>/dev/null' for path in paths)


def log_window(paths, starts):
    """Guest command: the bounded marker window of every source.

    Each source is read from its own baseline: a single shared line offset
    would skip or replay lines once the files grow at different rates. One
    grep then keeps only the markers the tour verdict reads.
    """
    tails = '; '.join(f'tail -n +{start} {path} 2>/dev/null'
                      for path, start in zip(paths, starts))
    # The subshell is required: `a; b | grep` would filter only b and spill a.
    return f'( {tails} ) | {TOUR_LOG_GREP} | tail -180'


# The app's own surface: the WHD frame (1920x720) minus the 320-px sidebars.
APP_W, APP_H = 1280, 720
BAD_LOG = re.compile(r'NAC_RT_CAPTURE_SKIP|NAC_PAYLOAD_MENU_ENABLED|NAC_RT_WHDSHELL_REQUEST=1'
                     r'|PORTAL_MENU|NAC_TILE_APP_EXIT|Segmentation fault|Aborted')
RUN_RECORD = 'tour-run.json'


def inherited_gate(env=None):
    """The outer gate this process inherited, or None.

    This tool always runs its ``six_tile_witness`` child through
    ``tools/qemu_gate.sh``, so being started from inside another gate is a
    configuration error: the child gate would wait for the very slot its
    parent already holds (or, unpinned, take a second slot while this process
    computed ports for the first). Reject it instead of trusting the inherited
    slot environment or skipping the child gate.
    """
    value = (os.environ if env is None else env).get('NAC_QEMU_GATE_HELD')
    return value if value and value != '0' else None


def manifest_fingerprint(manifest):
    """Canonical parsed-content hash (formatting changes never fake a match)."""
    payload = json.dumps(manifest, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(payload.encode()).hexdigest()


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
    tile_owner = {}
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
            # One tile click per stream: the app's tile root is the only entry
            # that may be driven from the carousel. A second row claiming the
            # same tile click is a duplicate that can never raise its screen
            # (the 2026-12-09 L5 no-claim: SETTINGS_0006 repeated the
            # SETTINGS_0003 tile click and waited forever for the Options panel).
            if (status == READY or
                    (Path(parent or '').name == 'MenuPopup_GeneralMenuLogic.qml'
                     and 'tile(' in (entry.get('action') or ''))):
                stream = row.get('stream')
                if stream in tile_owner:
                    raise ValueError(
                        f'{key}: duplicate tile entry for stream {stream!r} '
                        f'(already {tile_owner[stream]})')
                tile_owner[stream] = key
    if manifest.get('skin_logic_total') != skin_total:
        raise ValueError('SkinLogic denominator mismatch')


def qml_edge_problems(manifest, ui_root):
    """Check every reviewed in-app hop against the shipped QML it claims.

    A reviewed click entry whose parent is an app screen must be a real
    navigation that parent can perform: the exact ``requestShow(...)`` call is
    in the parent file, and the destination is evidenced as this child either
    by a nearby ``//`` comment naming the child's screen number or by the
    child's own ``requestHide(<same id>)`` round trip. Returns a list of
    problems (empty is good); the caller decides whether a missing UI tree is
    a skip or a failure. Offline only: reads QML text, runs nothing.
    """
    problems = []
    rows = (manifest or {}).get('screens') or {}
    ui_root = Path(ui_root)
    for key, row in rows.items():
        for entry in row.get('entries', ()):
            if entry.get('status') != CALIBRATED:
                continue
            parent = entry.get('parent')
            if not parent or Path(parent).name == 'MenuPopup_GeneralMenuLogic.qml':
                continue
            action = entry.get('action') or ''
            show = re.fullmatch(r'requestShow\((\w+)\)', action)
            parent_path, child_path = ui_root / parent, ui_root / key
            if not parent_path.is_file():
                problems.append(f'{key}: parent QML {parent} is missing')
                continue
            if show is None:
                problems.append(f'{key}: {action!r} is not a requestShow hop')
                continue
            text = parent_path.read_text(encoding='utf-8', errors='replace')
            if action not in text:
                problems.append(f'{key}: {action} is not in {Path(parent).name}')
                continue
            lines = text.splitlines()
            at = next(i for i, line in enumerate(lines) if action in line)
            child_id = re.search(r'[A-Z]+_\d+', Path(key).stem)
            commented = child_id is not None and any(
                child_id[0] in line for line in lines[max(0, at - 3):at + 1]
                if line.strip().startswith('//'))
            child_text = (child_path.read_text(encoding='utf-8', errors='replace')
                          if child_path.is_file() else '')
            hides = re.search(r'requestHide\(\s*' + re.escape(show[1]) + r'\s*\)',
                              child_text) is not None
            if not (commented or hides):
                problems.append(
                    f'{key}: no evidence that {action} in {Path(parent).name} '
                    f'raises it (no nearby comment, no requestHide round trip)')
    return problems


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


def frame_error(*, row, frame, previous, stream, log, threshold, queued):
    if not queued or stream != row['stream']:
        return 'NACI click rejected or wrong stream'
    if (frame is None or (frame.width, frame.height) != (1920, 720)
            or len(frame.pixels) != 1920 * 720 * 3):
        return 'missing 1920x720 raw frame'
    if previous is not None and (frame.sequence <= previous.sequence or frame.pixels == previous.pixels):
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
        self.settings_tour = (os.environ.get('NAC_RT_SETTINGS_TOUR') == '1'
                              and path[0][0]['stream'] == 'settings'
                              and Path(path[0][0]['qml']).name == 'SETTINGS_0003SkinLogic.qml')
        self.profile_at = None
        self.results = []
        self.error = None
        self.phase = 'capture'
        self.previous = None
        self.queued = False
        self.request = None
        self.request_at = None
        # One outstanding TOUR_LOG round trip at a time: the token is only
        # retired by its own complete block or by an explicit, recorded
        # timeout. It is never silently replaced (2026-12-09 L5: a fresh
        # token every 2 s meant no emitted block ever matched).
        self.request_timeout = float(os.environ.get('TOUR_LOG_TIMEOUT', '8'))
        self.log_timeouts = []
        self.log_error = None
        self.deadline = None
        self.candidate = None
        target = path[-1][0]
        self.log_sources = tour_log_sources(target['stream'])
        # The terminal step is captured from the already-open screen, before
        # any baseline: read every source from its first line then (index 0
        # is the only step that can run in the initial capture phase).
        self.log_starts = [1] * len(self.log_sources)
        # Reviewed click fallbacks (e.g. SETTINGS_0014 was calibrated for a
        # grid with and without the Time/Date button). Tried in order, each
        # only while the current screen's exact QML was not shown yet.
        self.attempt = 0
        self.attempts = []
        self.attempt_at = 0.0
        self.attempt_wait = float(os.environ.get('TOUR_ATTEMPT_WAIT', '12'))
        self.attempts_used = []
        self.last_error = None
        # Machine-readable attempt record. It is written before the guest is
        # booted and updated at every step transition, so even a killed run
        # leaves explicit per-step unattempted/attempted/no-claim facts for
        # tools/screen_tour_coverage.py. The parent process fills in the
        # manifest fingerprint and final verdict after six_tile_witness exits.
        self.record_path = self.evidence / RUN_RECORD
        self.record_status = 'no_claim'
        self.record_reason = 'witness booted; awaiting verdict'
        self.steps = [{'qml': row['qml'], 'status': 'not_attempted',
                       'reason': 'not reached'}
                      for row, _entry in path]
        self.write_record()

    def current_step(self):
        return self.steps[self.index] if self.index < len(self.steps) else None

    def write_record(self, *, status=None, reason=None):
        """Atomically publish the current attempt record (best-effort)."""
        if status is not None:
            self.record_status = status
        if reason is not None:
            self.record_reason = reason
        record = {
            'schema_version': 1,
            'kind': 'screen-tour-run',
            'route': [row['qml'] for row, _entry in self.path],
            'target': self.path[-1][0]['qml'],
            'log_sources': list(self.log_sources),
            'steps': self.steps,
            'status': self.record_status,
            'reason': self.record_reason,
            'vehicle_tested': False,
            'installable': False,
            'witness': 'six_tile_witness.py',
        }
        temporary = self.record_path.with_name(self.record_path.name + '.tmp')
        try:
            temporary.write_text(json.dumps(record, indent=2) + '\n')
            os.replace(temporary, self.record_path)
        except OSError:
            # The run verdict must not depend on this bookkeeping file; a
            # missing record only makes coverage underclaim (unattempted).
            pass

    def mark_step(self, *, status, reason):
        step = self.current_step()
        if step is not None:
            step['status'] = status
            step['reason'] = reason
            if self.log_timeouts:
                step['log_timeouts'] = list(self.log_timeouts)
        # Keep the run-level reason in step with the latest failing step, so a
        # killed process still leaves an honest no-claim reason.
        self.write_record(reason=reason)

    def tile_click(self, frame, queued):
        self.previous, self.queued = frame, queued

    @staticmethod
    def name_row_ink(frame, *, raw_app=False):
        """B9 profile-name row measurement for the Settings tile root frame.

        Only meaningful for the Settings stream; every other app returns
        ``None`` so its captures are untouched. The region + thresholds live in
        ``tools/settings_b9_witness.py`` (one definition, re-derived by the
        host checker from the raw PPM). A failure here never changes the tour's
        structural verdict: it is a label on the frame, not a gate.
        """
        if frame is None or frame.width != 1920 or frame.height != 720:
            return None
        try:
            import settings_b9_witness as b9
        except ImportError:  # tools/ not on sys.path in an odd caller
            return None
        try:
            return b9.region_stats(frame.pixels, frame.width, frame.height, raw_app=raw_app)
        except (ValueError, TypeError):
            return None

    def poll_log(self, now, console, command):
        """One outstanding TOUR_LOG round trip; never re-token silently.

        The console is cumulative and the guest round trip takes seconds, so
        the only block that can be trusted is the one for the token still in
        flight. A request is retired on its own complete block, or after
        ``request_timeout`` seconds with the timeout recorded as the step's
        reason before a new token is issued.
        """
        if self.request is not None:
            token = f'TOUR_LOG_{self.request}'
            block = re.search(rf'^{token}\n(.*?)^{token}_END$', console, re.M | re.S)
            if block:
                self.request = None
                self.request_at = None
                self.log_error = None
                return block[1]
            if now - self.request_at < self.request_timeout:
                return None
            self.log_timeouts.append({'token': self.request,
                                      'after_s': round(now - self.request_at, 1)})
            self.log_error = (
                f'tour log timeout: no TOUR_LOG block for token {self.request} '
                f'within {self.request_timeout:g}s '
                f'({len(self.log_timeouts)} timeout(s))')
            print(f'TOUR LOG TIMEOUT token={self.request} '
                  f'after={now - self.request_at:.1f}s', flush=True)
            self.request = None
            self.request_at = None
        self.request = time.monotonic_ns()
        self.request_at = now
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
            self.error = (self.log_error or getattr(self, 'last_error', None)
                          or 'timeout or app lost focus')
            step = self.current_step()
            if step is not None and step['status'] == 'not_attempted':
                self.mark_step(status='not_attempted',
                               reason=f'not attempted: {self.error}')
            else:
                self.mark_step(status='attempted', reason=self.error)
            return True
        if self.index == 0 and self.profile_at is not None and now - self.profile_at < 2:
            return False
        if self.phase == 'baseline':
            # A reviewed app click must land inside its own item_bounds cell
            # (a tile root has no rectangle: six_tile_witness clicks it).
            if not click_in_item(entry, getattr(server, 'click_transform', None)):
                self.error = 'unproven click, incompatible WHD transform or click outside item'
                self.mark_step(status='attempted', reason=self.error)
                return True
            baseline = self.poll_log(now, console, log_line_counts(self.log_sources))
            if baseline is None:
                return False
            counts = baseline.split()
            if (len(counts) != len(self.log_sources)
                    or not all(count.isdigit() for count in counts)
                    or frame is None):
                # A source that did not answer its line count is an explicit
                # failure: a silently missing log is how the L5 poller could
                # round-trip empty forever.
                self.error = 'missing guest log baseline or parent frame'
                self.mark_step(status='attempted', reason=self.error)
                return True
            self.log_starts = [int(count) + 1 for count in counts]
            self.previous = frame
            self.attempts = reviewed_attempts(entry)
            self.attempt = 0
            if not self.attempts[0].get('xy'):
                # A tile root is clicked by the tile witness itself; the entry
                # only names it, so its own xy is the click coordinate.
                self.attempts[0]['xy'] = entry.get('xy')
            self.mark_step(status='attempted', reason='click not queued')
            self.queued = self.click(server, *self.attempts[0]['xy'])
            self.attempt_at = now
            self.phase = 'capture'
            if not self.queued:
                self.error = 'NACI click rejected'
                self.mark_step(status='attempted', reason=self.error)
                return True
            self.mark_step(status='attempted', reason='click queued')
            return False

        # Capture phase only: every reviewed placement has been tried and
        # none produced the target screen.
        if self.attempts and self.attempt >= len(self.attempts):
            self.error = self.last_error or 'no reviewed click place was accepted'
            self.mark_step(status='attempted', reason=self.error)
            return True

        if (self.request is None or self.request_at is None
                or now - self.request_at >= self.request_timeout):
            # Snapshot the frame when a new poll request is (about to be)
            # issued; poll_log re-issues only on a recorded timeout.
            self.candidate = frame
        log = self.poll_log(now, console,
                            log_window(self.log_sources, self.log_starts))
        if log is None:
            return False
        frame = self.candidate
        self.last_error = frame_error(row=row, frame=frame, previous=self.previous,
                                      stream=stream, log=log, threshold=self.threshold,
                                      queued=self.queued)
        if self.last_error:
            self.mark_step(status='attempted', reason=self.last_error)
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
                    self.mark_step(status='attempted', reason=self.error)
                    return True
                self.mark_step(
                    status='attempted',
                    reason='click queued (fallback %s)' % self.attempts[self.attempt]['placement'])
            return False
        # Common has no name. After proving 0003, select Profile 1 once
        # (raw x=400 plus the viewer sidebar). Re-poll the same show window
        # after the 1 s profile timer. An unchanged frame remains useful
        # structural evidence, never proof that the profile changed.
        if self.settings_tour and self.index == 0:
            if self.profile_at is None:
                self.profile_at = now
                queued = self.click(server, 720, 670)
                self.steps[0]['profile_1'] = {'xy': [720, 670], 'queued': queued,
                                              'before_sequence': frame.sequence}
                self.write_record()
                self.deadline = now + 25
                return False
        dest = self.evidence / f'{self.index + 1:02d}-{Path(row["qml"]).stem}'
        dest.mkdir()
        ppm = dest / 'screen.ppm'
        ppm.write_bytes(frame.ppm())
        sha = frame_sha(frame)
        if not ppm_matches(ppm, sha, self.threshold):
            self.error = 'saved raw PPM failed dimension, hash or nonblack validation'
            self.mark_step(status='attempted', reason=self.error)
            return True
        save_png(frame, dest / 'screen.png')
        (dest / 'guest.log').write_text(log)
        placement = (self.attempts[self.attempt] if self.attempts
                     else {'xy': entry.get('xy'), 'placement': 'direct-capture'})
        record = {'screen': row['qml'], 'naci_queued': True,
                  'xy': placement['xy'],
                  'placement': placement['placement'],
                  'attempts_used': self.attempts_used,
                  'pixel_proof': {'source': 'glReadPixels', 'stream': stream,
                                  'sequence': frame.sequence, 'sha256': sha,
                                  'w': frame.width, 'h': frame.height}}
        (dest / 'screen.json').write_text(json.dumps(record, indent=2) + '\n')
        nonblack = sum(1 for i in range(0, len(frame.pixels), 3)
                       if frame.pixels[i:i + 3] != b'\x00\x00\x00')
        step = self.current_step()
        if step is not None:
            step.update({'status': 'captured', 'reason': None,
                         'dir': dest.name, 'sha256': sha,
                         'sequence': frame.sequence, 'nonblack': nonblack,
                         'placement': placement['placement'],
                         'attempts_used': list(self.attempts_used),
                         'log_sources': list(self.log_sources),
                         'log_starts': list(self.log_starts),
                         'tile_root': self.index == 0})
        self.write_record()
        self.results.append(record)
        # The app's primary panel is captured by the tile root (index 0). The
        # G7/B9 profile-name check is a *content* assertion on that frame, so
        # keep its region measurement next to the capture. It never changes
        # this tour's (structural) verdict; tools/settings_b9_witness.py
        # re-derives it from the raw PPM and decides the claim.
        if self.index == 0:
            if self.settings_tour:
                record['pixel_proof']['layout'] = 'settings-raw-left'
                record['profile_1'] = self.steps[0]['profile_1']
            record['name_row'] = self.name_row_ink(frame, raw_app=self.settings_tour)
            (dest / 'screen.json').write_text(json.dumps(record, indent=2) + '\n')
        self.index += 1
        self.deadline = None
        self.attempt = 0
        self.attempts = []
        self.attempts_used = []
        self.log_timeouts = []
        self.log_error = None
        self.phase = 'baseline'
        if self.index == len(self.path):
            # Terminal step (see route(): the last reviewed hop is not clicked).
            self.write_record(reason='route complete (terminal step is not clicked)')
            return True
        self.write_record()
        return False


def final_evidence_dir(ev):
    """Follow six_tile_witness's labelled boot-retry evidence directory.

    A ``no_master`` boot retry creates ``<ev>-attemptN`` and writes the real
    summary/step record there. The parent must finalize that directory, not
    the stalled first attempt; both stay on disk so the first attempt remains
    an explicit no-claim. No retry directory means the original ``ev``.
    """
    candidates = [ev]
    try:
        candidates += sorted(
            (path for path in ev.parent.iterdir()
             if path.is_dir() and path.name.startswith(ev.name + '-attempt')),
            key=lambda path: path.name)
    except OSError:
        pass
    for candidate in reversed(candidates):
        if ((candidate / 'summary.json').is_file()
                or (candidate / RUN_RECORD).is_file()):
            return candidate
    return ev


def finalize_run_record(record, manifest, path, summary, returncode):
    """Combine the child's per-step record with the host's final verdict.

    The child writes step facts while it drives the guest; only this process
    has the manifest and the full summary, so the final status is decided
    here. A missing/malformed child record is replaced by explicit
    ``not_attempted`` steps: coverage must underclaim, never infer captures.
    """
    expected = [row['qml'] for row, _entry in path]
    steps = record.get('steps') if isinstance(record, dict) else None
    if (not isinstance(steps, list)
            or [step.get('qml') if isinstance(step, dict) else None
                for step in steps] != expected):
        steps = [{'qml': qml, 'status': 'not_attempted',
                  'reason': 'witness record missing or malformed; no step evidence'}
                 for qml in expected]
    else:
        steps = [dict(step) for step in steps]
    result = {
        'schema_version': 1,
        'kind': 'screen-tour-run',
        'manifest_sha256': manifest_fingerprint(manifest),
        'target': expected[-1],
        'route': expected,
        'steps': steps,
        'status': 'no_claim',
        'reason': None,
        'summary_verdict': None,
        'witness_exit': returncode,
        'vehicle_tested': False,
        'installable': False,
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    if isinstance(record, dict) and record.get('reason'):
        result['witness_reason'] = record['reason']
    if isinstance(record, dict) and record.get('log_sources'):
        # Which log files the poller read is part of the evidence: a run that
        # polled the wrong source must be visible in the final record.
        result['log_sources'] = list(record['log_sources'])
    if returncode != 0:
        result['reason'] = f'witness exit {returncode}'
        return result
    if summary is None:
        result['reason'] = 'missing summary.json'
        return result
    try:
        ok, reason = summary_verdict(summary, path)
    except (KeyError, TypeError, ValueError) as exc:
        result['reason'] = f'summary verdict could not be read: {exc}'
        return result
    result['summary_verdict'] = {'ok': bool(ok), 'reason': reason}
    if not ok:
        result['reason'] = reason or 'summary did not pass'
    elif any(step.get('status') != 'captured' for step in steps):
        result['reason'] = 'summary passed but not every route step was captured'
    else:
        result['status'] = 'verified'
        result['reason'] = None
    return result


def run_app(parser, args):
    """One gated boot that opens every planned screen of one app.

    The plan (``tools/screen_tour_plan.json``) is regenerated first so the run
    always uses the committed geometry; then six_tile_witness boots the tile
    with ``SIX_TOUR_APP`` and walks the steps. The child writes
    ``screen-tour-<app>.json``; this process prints the fail-closed table and
    exits non-zero unless every planned screen opened for real.
    """
    import screen_tour_plan as PLAN  # noqa: PLC0415 - tools/ is on sys.path
    plan_path = ROOT / PLAN.PLAN_JSON
    try:
        manifest = json.loads((ROOT / MANIFEST).read_text())
        validate_manifest(manifest)
        if not PLAN.ui_tree_present(ROOT / PLAN.UI):
            parser.error(f'{PLAN.UI}: shipped QML tree absent (set NAC_ASSETS '
                         f'to the pinned checkout); refusing to regenerate '
                         f'{plan_path} from a degraded rebuild')
        plan = PLAN.build_plan(manifest, ROOT / PLAN.UI)
        plan_path.write_text(json.dumps(plan, indent=2) + '\n')
        app_plan = plan['apps'][args.run_app]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    steps = __import__('screen_tour_run').steps_from_plan(app_plan, manifest)
    if not steps['root']:
        parser.error(f'{args.run_app}: no tile root in the plan')
    if args.evidence is None:
        parser.error('--run-app requires a fresh --evidence directory')
    ev = args.evidence.resolve()
    ev.mkdir(parents=True, exist_ok=False)
    (ev / 'plan.json').write_text(json.dumps(app_plan, indent=2) + '\n')
    print(f'screen tour {args.run_app}: root={Path(steps["root"]).name} '
          f'primary={steps["primary"]} secondary={steps["secondary"]} '
          f'skipped={len(steps["skipped"])}', flush=True)
    # six_tile_witness resolves every stream port (host and guest) from the
    # slot the child gate assigns via tools/qemu_slots.py. Do not precompute
    # them here from NAC_QEMU_SLOT: before the gate runs there is no validated
    # slot, and a stale or inherited value would put this lane on another
    # lane's port window.
    env = dict(os.environ, SIX_TILES=app_plan['stream'], SIX_EVIDENCE=str(ev),
               SIX_TOUR_APP=args.run_app, SIX_TOUR_PLAN=str(plan_path),
               SIX_TILE_RETRIES=os.environ.get('SIX_TILE_RETRIES', '0'),
               NAC_RT_TRACE_HMI='1', NAC_RT_DBUS_TRACE='0')
    child = subprocess.run(['sh', str(ROOT / 'tools/qemu_gate.sh'), sys.executable,
                            str(ROOT / 'tools/six_tile_witness.py')], cwd=ROOT, env=env)
    final_ev = final_evidence_dir(ev)
    summary = None
    try:
        summary = json.loads((final_ev / f'screen-tour-{args.run_app}.json').read_text())
    except (OSError, ValueError, TypeError):
        pass
    if summary is None:
        print(f'screen tour {args.run_app}: NO-CLAIM (no screen-tour summary; '
              f'witness exit {child.returncode})', file=sys.stderr)
        return child.returncode or 1
    print(f'screen tour {args.run_app}: open={summary["open"]}/'
          f'{len(summary["screens"])} pass={summary["pass"]}')
    for row in summary['screens']:
        print(f'  {row["status"].upper():9s} {row["verdict"]:32s} '
              f'{Path(row["screen"]).name}'
              + ('' if row['status'] == 'open' else f'  -- {row.get("reason") or ""}'))
    if child.returncode != 0:
        return child.returncode
    return 0 if summary.get('pass') else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / MANIFEST)
    parser.add_argument('--screen', help='exact QML path from the manifest, or a unique basename')
    parser.add_argument('--run-app', choices=('media', 'phone', 'settings', 'drive',
                                              'apps', 'nav'),
                        help='one boot that walks every planned screen of this app')
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--run', action='store_true', help='explicitly opt in to a guest boot')
    args = parser.parse_args()
    if args.run or args.run_app:
        held = inherited_gate()
        if held:
            parser.error(
                'already inside tools/qemu_gate.sh '
                f'(NAC_QEMU_GATE_HELD={held}): screen_tour_witness.py gates its own '
                'six_tile_witness child; run it directly with NAC_QEMU_SLOTS / '
                'NAC_QEMU_SLOT_PREF instead of wrapping it')
    if args.run_app:
        return run_app(parser, args)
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
    # The child gate assigns the slot; six_tile_witness derives every stream
    # port (host and guest) from it via tools/qemu_slots.py. This process must
    # not precompute ports from NAC_QEMU_SLOT: before the gate runs there is no
    # validated slot, and a stale or inherited value would put this lane on
    # another lane's port window.
    env = dict(os.environ, SIX_TILES=path[0][0]['stream'], SIX_EVIDENCE=str(ev),
               SIX_SCREEN_TOUR=str(ev / 'route.json'), SIX_TILE_RETRIES='0',
               NAC_RT_TRACE_HMI='1', NAC_RT_DBUS_TRACE='0')
    child = subprocess.run(['sh', str(ROOT / 'tools/qemu_gate.sh'), sys.executable,
                            str(ROOT / 'tools/six_tile_witness.py')], cwd=ROOT, env=env)
    final_ev = final_evidence_dir(ev)
    if final_ev != ev:
        print(f'screen tour: final evidence in retry dir {final_ev}', flush=True)
    child_record = None
    try:
        child_record = json.loads((final_ev / RUN_RECORD).read_text())
    except (OSError, ValueError, TypeError):
        pass
    summary = None
    try:
        summary = json.loads((final_ev / 'summary.json').read_text())
    except (OSError, ValueError, TypeError):
        pass
    # Always publish the final record, including the failed/no-claim cases.
    # tools/screen_tour_coverage.py reads this file and ignores anything that
    # does not pass its own independent byte/log checks.
    record = finalize_run_record(child_record, manifest, path, summary,
                                 child.returncode)
    try:
        (final_ev / RUN_RECORD).write_text(json.dumps(record, indent=2) + '\n')
    except OSError as exc:
        print(f'screen tour: could not write {RUN_RECORD}: {exc}', file=sys.stderr)
    if child.returncode != 0:
        return child.returncode
    if record['status'] == 'verified':
        return 0
    print(f'screen tour failed: {record["reason"]}', file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
