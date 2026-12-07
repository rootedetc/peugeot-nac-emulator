#!/usr/bin/env python3
"""Open every reachable screen of one app in one gated run, fail-closed.

This is the per-app half of the "every screen openable" deliverable
(``GOALS.md`` G2/G7/D9): after the tiles open, one boot per app walks the plan
from :mod:`screen_tour_plan` through **real shipped-UI input** — coordinates
calibrated from the shipped QML, sent through the same NACI path the tile
witness uses — and writes one verdict per screen plus a tour summary.

Verdict rules (every one is fail-closed; nothing is inferred)
-------------------------------------------------------------
``open``
    The screen's exact QML filename appeared in the app's **post-click** guest
    log window (a fresh ``NAC_HMI_TRACE requestShow name=<file> id=<non-null>``
    line, window opened by a guest-side line count taken before the click), a
    raw 1920x720 frame was captured from the app stream *after* that show, the
    saved PPM re-verifies (dimensions + SHA-256 of the RGB bytes) against the
    in-memory frame, the PNG exists, and the non-black pixel count clears the
    app threshold. A frame that only repeats the parent's pixels is
    ``stale_frame``, not ``open``.
``no_claim``
    Anything else, with a named reason (``no_show``, ``missing_png``,
    ``missing_marker``, ``ppm_mismatch``, ``no_rect``, ``no_stream``,
    ``click_not_queued``, ``guest_capture_or_process_failure``, ...).
    A missing PNG, a missing marker, a missing coordinate or a run that never
    reached the screen is always ``no_claim`` — never skipped silently.

A screen only reachable through a host-drawn page, or an app port that does
not exist in this lane, is listed in the summary as ``exception`` with a
ticket (G8), never attempted and never counted as open.

Structure: :class:`AppTour` is a pure state machine over four injected
callables (``ask``, ``click``, ``frame``, ``capture``), so the whole walk and
every verdict are unit-tested offline in ``tests/test_screen_tour_run.py``
without QEMU. ``tools/six_tile_witness.py --run-app`` supplies the callables
from the live guest.

Honesty: ``vehicle_tested=false``, ``installable=false``.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Non-black thresholds per app (same values as six_tile_witness.THRESHOLD).
DEFAULT_THRESHOLD = 2000
THRESHOLD = {'media': 8000, 'nav': 3000, 'settings': 3000,
             'phone': 2000, 'apps': 2000, 'drive': 3000}
SHOW = re.compile(r'^NAC_HMI_TRACE requestShow name=(\S+) id=(\S+)$', re.M)
GL = re.compile(r'^NAC_TOUR_GL_FRAME seq=(\d+)$', re.M)
BAD_LOG = re.compile(r'NAC_RT_CAPTURE_SKIP|NAC_PAYLOAD_MENU_ENABLED|NAC_RT_WHDSHELL_REQUEST=1'
                     r'|PORTAL_MENU|NAC_TILE_APP_EXIT|Segmentation fault|Aborted')
APP_W, APP_H = 1280, 720
FRAME_W, FRAME_H = 1920, 720
CONTENT_X0 = 320

STATUS_ORDER = ('open', 'stale_frame', 'no_show', 'missing_png',
                'missing_marker', 'ppm_mismatch', 'bad_frame_dimensions',
                'below_threshold', 'click_not_queued', 'no_rect',
                'guest_capture_or_process_failure', 'not_attempted',
                'exception')
OPEN = 'open'
EXCEPTION = 'exception'
# Reasons that describe a *captured* screen (the frame existed, the verdict
# is about it) vs reasons that never produced one. Used only for reporting.
NO_FRAME_REASONS = ('no_show', 'missing_png', 'missing_marker',
                    'click_not_queued', 'no_rect', 'no_stream',
                    'not_attempted')


# --------------------------------------------------------------------------
# Click geometry
# --------------------------------------------------------------------------
class Step:
    """One planned click: a shipped-UI control that raises a screen."""

    def __init__(self, *, screen, title, parent, control_id, rect, action,
                 visible=True, level='primary', reach='observe_only',
                 reviewed_xy=None):
        self.screen = screen
        self.title = title
        self.parent = parent
        self.control_id = control_id
        self.rect = rect              # app-local [x, y, w, h] or None
        self.action = action
        self.visible = visible
        self.level = level            # primary | secondary
        self.reach = reach
        # A manifest-REVIEWED WHD point (notes/settings-0014-calibration-…).
        # Used only when the plan could not calibrate the control; the step
        # then says `reviewed` so the evidence names the rectangle's origin.
        self.reviewed_xy = reviewed_xy

    def whd_xy(self):
        """Click point in WHD frame space, or None when uncalibrated."""
        if self.reviewed_xy:
            return tuple(self.reviewed_xy)
        if not self.rect:
            return None
        left, top, width, height = self.rect
        return (CONTENT_X0 + left + width // 2, top + height // 2)

    def item_ok(self):
        """The app-local rectangle rule (content zone, inside the surface)."""
        if self.reviewed_xy:
            x, y = self.reviewed_xy
            return (CONTENT_X0 <= x < CONTENT_X0 + APP_W and 0 <= y < APP_H)
        if not self.rect or len(self.rect) != 4:
            return False
        left, top, width, height = self.rect
        x, y = self.whd_xy()
        return (0 <= left < left + width <= APP_W and 0 <= top < top + height <= APP_H
                and width > 0 and height > 0
                and CONTENT_X0 <= x < CONTENT_X0 + APP_W)

    def as_dict(self):
        return {'screen': self.screen, 'title': self.title, 'parent': self.parent,
                'control': self.control_id, 'rect': self.rect,
                'whd_xy': self.whd_xy(), 'action': self.action,
                'visible': self.visible, 'level': self.level, 'reach': self.reach,
                'rect_source': 'reviewed' if self.reviewed_xy else 'calibrated'}


def _action_known(control):
    """A click is attempted only when the shipped QML says what it does."""
    return (bool(control.get('action') or control.get('api_call'))
            and control.get('visible', True))


def _manifest_controls(app_plan, qml):
    """Calibrated controls of the app plan's screen(s) that match a manifest step.

    A manifest-resolved step names an *action* (``requestShow(prScreenID_X)``
    or a reviewed click). The control that performs it can live on the child
    screen itself or on its parent (the shipped pattern: the parent's button
    raises the child's screen). Both are searched, and only a control whose
    action is exactly that string may be clicked, so the step never borrows
    an unrelated button's rectangle.
    """
    for entry in app_plan['screens']:
        if entry['qml'] != qml:
            continue
        sources = [entry]
        edge = entry.get('edge') or {}
        parent = edge.get('parent')
        if parent:
            sources += [candidate for candidate in app_plan['screens']
                        if candidate['qml'] == parent]
        controls = []
        for source in sources:
            controls.extend(c for c in (source.get('controls') or [])
                            if c.get('rect') and _action_known(c))
        return controls
    return []


def steps_from_plan(app_plan, manifest, *, max_secondary=32):
    """Plan steps for one app: tile root, primary, then secondary.

    Primary: the boundaries the app itself raises (tile root, then the
    manifest-resolved subpages), each clicked through the calibrated control
    that performs its own action. Secondary: the shipped ``onClicked`` edges
    whose destination only the guest can name.
    """
    del manifest
    steps, skipped = [], []
    root_qml = app_plan['roots'][0] if app_plan['roots'] else None
    for entry in app_plan['screens']:
        if not root_qml or entry['qml'] == root_qml:
            continue
        if entry['reach'] != 'reachable':
            continue
        action = (entry.get('edge') or {}).get('action') or ''
        if 'tile(' in action:
            # The manifest edge IS the carousel tile click that booted this
            # app: the screen is already open, so there is nothing to click.
            skipped.append({'screen': entry['qml'], 'title': entry['title'],
                            'reason': 'already open: the manifest edge is the '
                                      'carousel tile click this boot used',
                            'action': action, 'opened_by': 'tile',
                            'ticket': 'T-TOUR-ALREADY-OPEN'})
            continue
        match = [c for c in _manifest_controls(app_plan, entry['qml'])
                 if action and (c.get('action') == action or c.get('api_call') == action)]
        if not match:
            # A REVIEWED manifest rectangle is a second, already-reviewed
            # calibration of the same control (notes/settings-0014-calibration-
            # 2026-11-29.md). It is used only when the plan could not calibrate
            # the control itself, and the step records that it was reviewed, so
            # the evidence says which rectangle was clicked.
            edge = entry.get('edge') or {}
            xy = edge.get('xy')
            if (edge.get('body') == 'manifest' and isinstance(xy, list)
                    and len(xy) == 2):
                steps.append(Step(screen=entry['qml'], title=entry['title'],
                                  parent=root_qml, control_id='reviewed',
                                  rect=None, action=action, level='primary',
                                  reach='reachable', reviewed_xy=list(xy)))
                continue
            skipped.append({'screen': entry['qml'], 'title': entry['title'],
                            'reason': 'resolved edge, but its control has no '
                                      'calibrated rectangle',
                            'action': action})
            continue
        control = match[0]
        steps.append(Step(screen=entry['qml'], title=entry['title'],
                          parent=root_qml, control_id=control['id'],
                          rect=control['rect'],
                          action=control.get('action') or control.get('api_call'),
                          visible=control.get('visible', True),
                          level='primary', reach='reachable'))
    secondary = 0
    primary_files = {step.screen for step in steps}
    for entry in app_plan['screens']:
        if entry['reach'] != 'observe_only':
            continue
        if entry['qml'] == root_qml or entry['qml'] in primary_files:
            continue
        usable = [c for c in (entry.get('controls') or []) if c.get('rect')
                  and _action_known(c)]
        if not usable:
            skipped.append({'screen': entry['qml'], 'title': entry['title'],
                            'reason': 'no calibrated control',
                            'basis': entry.get('basis'),
                            'uncalibrated': bool(entry.get('uncalibrated'))})
            continue
        for control in usable:
            if secondary >= max_secondary:
                skipped.append({'screen': entry['qml'], 'title': entry['title'],
                                'reason': 'secondary budget reached'})
                break
            steps.append(Step(screen=entry['qml'], title=entry['title'],
                              parent=root_qml, control_id=control['id'],
                              rect=control['rect'],
                              action=control.get('action') or control.get('api_call'),
                              visible=control.get('visible', True),
                              level='secondary'))
            secondary += 1
    levels = {'primary': 0, 'secondary': 1}
    steps.sort(key=lambda step: (levels[step.level], step.screen))
    return {'root': root_qml, 'steps': steps, 'skipped': skipped,
            'primary': sum(1 for s in steps if s.level == 'primary'),
            'secondary': sum(1 for s in steps if s.level == 'secondary')}


# --------------------------------------------------------------------------
# Per-screen verdict (pure)
# --------------------------------------------------------------------------
def nonblack(pixels: bytes) -> int:
    return sum(1 for i in range(0, len(pixels) - 2, 3)
               if pixels[i:i + 3] != b'\x00\x00\x00')


def nonblack_ppm(path) -> int:
    """Non-black pixel count of a P6 PPM, or -1 when unreadable."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return -1
    if not data.startswith(b'P6'):
        return -1
    fields, index = [], 2
    while len(fields) < 3 and index < len(data):
        while index < len(data) and data[index:index + 1].isspace():
            index += 1
        if data[index:index + 1] == b'#':
            while index < len(data) and data[index:index + 1] != b'\n':
                index += 1
            continue
        start = index
        while index < len(data) and not data[index:index + 1].isspace():
            index += 1
        try:
            fields.append(int(data[start:index]))
        except ValueError:
            return -1
    if len(fields) != 3:
        return -1
    index += 1
    width, height, _maxval = fields
    return nonblack(data[index:index + width * height * 3])


def ppm_sha256(path):
    """(w, h, sha256 of RGB bytes) of a P6 PPM, or None."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    if not data.startswith(b'P6'):
        return None
    fields, index = [], 2
    while len(fields) < 3 and index < len(data):
        while index < len(data) and data[index:index + 1].isspace():
            index += 1
        if data[index:index + 1] == b'#':
            while index < len(data) and data[index:index + 1] != b'\n':
                index += 1
            continue
        start = index
        while index < len(data) and not data[index:index + 1].isspace():
            index += 1
        try:
            fields.append(int(data[start:index]))
        except ValueError:
            return None
    if len(fields) != 3:
        return None
    index += 1
    width, height, _maxval = fields
    rgb = data[index:index + width * height * 3]
    if len(rgb) != width * height * 3:
        return None
    return width, height, hashlib.sha256(rgb).hexdigest()


def frame_error(*, screen, show_names, frame, previous, threshold,
                queued=True, capture=None, log=''):
    """The single decide-point of one step: ``None`` when open, else a reason.

    ``show_names``: ``requestShow`` filenames in this step's post-click log
    window. ``frame``: the app-stream frame at decision time. ``capture``:
    what :meth:`AppTour._capture` produced (``png``, ``sha256``, ``nonblack``,
    ``ppm_sha256``). A missing PNG, a mismatching PPM hash or a repeated frame
    is a no-claim, never an open.
    """
    capture = capture or {}
    if not queued:
        return 'click_not_queued'
    if bad_log(log):
        return 'guest_capture_or_process_failure'
    want = Path(screen).name
    if want not in show_names:
        return 'no_show'
    if frame is None:
        return 'missing_png'
    if (frame.width, frame.height) != (FRAME_W, FRAME_H) \
            or len(frame.pixels) != FRAME_W * FRAME_H * 3:
        return 'bad_frame_dimensions'
    if previous is not None and (frame.sequence <= previous.sequence
                                 or frame.pixels == previous.pixels):
        return 'stale_frame'
    if not capture.get('png'):
        return 'missing_png'
    if capture.get('sha256') != hashlib.sha256(frame.pixels).hexdigest():
        return 'ppm_mismatch'
    if capture.get('ppm_sha256') != capture.get('sha256'):
        return 'ppm_mismatch'
    if capture.get('nonblack', 0) < threshold:
        return 'below_threshold'
    return None


def bad_log(text: str) -> bool:
    return bool(BAD_LOG.search(text or ''))


# --------------------------------------------------------------------------
# Driver (pure state machine, injected callables)
# --------------------------------------------------------------------------
class AppTour:
    """Walk one app's steps; one screen in flight at a time.

    Callables (all supplied by the witness, all cheap and non-blocking):

    ``ask(kind, argument)``
        -> answer text or ``None``. ``kind='lines'`` with the log path returns
        the guest's current line count; ``kind='tail'`` with ``(path, first)``
        returns the log lines from ``first``. A guest that never answers is a
        bounded timeout, never a pass.
    ``click(x, y)``
        -> ``True`` when the NACI press/release was queued to the guest.
    ``frame()``
        -> the app stream's current frame object (``.pixels``, ``.sequence``,
        ``.width``, ``.height``, ``.ppm()``) or ``None``.
    ``capture(step, frame)``
        -> dict written next to the step's PNG; must carry ``png`` (path or
        name) only when a non-empty PNG was really written.

    ``tick(now)`` advances the machine; it returns ``False`` once every step
    has a verdict. Wall-clock bounds per step keep a silent guest from hanging
    the walk.
    """

    def __init__(self, *, app, tile, steps, evidence, ask, click, frame,
                 capture, threshold=None, clock=time.monotonic,
                 baseline_wait=12.0, show_wait=20.0, previous=None):
        self.app = app
        self.tile = tile
        self.steps = list(steps)
        self.evidence = Path(evidence)
        self.ask = ask
        self.click = click
        self.frame = frame
        self.capture = capture
        self.clock = clock
        self.threshold = threshold if threshold is not None \
            else THRESHOLD.get(tile, DEFAULT_THRESHOLD)
        self.log_path = f'/tmp/nac-tile-apps/{tile}.log'
        self.baseline_wait = baseline_wait
        self.show_wait = show_wait
        self.previous = previous
        self.index = 0
        self.phase = 'baseline'
        self.deadline = None
        self.log_start = None
        self.pending_click = None
        self.queued = False
        self.results = []
        self.error = None

    # -- public ------------------------------------------------------------
    def done(self):
        return self.index >= len(self.steps)

    def tick(self, now=None):
        now = self.clock() if now is None else now
        if self.done():
            return False
        step = self.steps[self.index]
        if self.phase == 'baseline':
            return self._baseline(step, now)
        return self._capture(step, now)

    def run(self, tick_sleep=1.0, max_ticks=20000):
        """Blocking convenience loop for the witness (bounded)."""
        while not self.done() and max_ticks > 0:
            self.tick()
            max_ticks -= 1
            if not self.done():
                time.sleep(tick_sleep)
        return self.results

    # -- phases ------------------------------------------------------------
    def _baseline(self, step, now):
        if self.deadline is None:
            if not step.item_ok():
                self._verdict(step, 'no_rect',
                              {'detail': 'rectangle missing or outside the app surface'})
                return True
            if not step.visible:
                self._verdict(step, 'not_attempted',
                              {'detail': 'control is not visible in the shipped QML'})
                return True
            self.deadline = now + self.baseline_wait
        answer = self.ask('lines', self.log_path)
        if answer is None:
            if now >= self.deadline:
                self._verdict(step, 'missing_marker',
                              {'detail': 'no guest log baseline; click not sent'})
                return True
            return True
        digits = [line.strip() for line in str(answer).splitlines()
                  if line.strip().isdigit()]
        if not digits:
            self._verdict(step, 'missing_marker',
                          {'detail': 'guest app log missing (no line count)'})
            return True
        self.log_start = int(digits[-1]) + 1
        xy = step.whd_xy()
        self.pending_click = xy
        self.queued = bool(self.click(*xy))
        if not self.queued:
            self._verdict(step, 'click_not_queued', {'whd_xy': xy})
            return True
        self.phase = 'capture'
        self.deadline = now + self.show_wait
        return True

    def _capture(self, step, now):
        answer = self.ask('tail', (self.log_path, self.log_start))
        log = answer or ''
        shows = [match[1] for match in SHOW.finditer(log)]
        frame = self.frame()
        fresh = frame is not None and (self.previous is None
                                       or frame.sequence > self.previous.sequence)
        want = Path(step.screen).name
        # Decide as soon as the step's own screen is shown on a fresh frame,
        # or when the window closes (then the missing piece is the reason).
        if (want in shows and fresh) or now >= self.deadline:
            capture = {}
            if frame is not None:
                capture = self.capture(step, frame) or {}
                if 'sha256' not in capture:
                    # A capture that cannot name the bytes it saved is not
                    # evidence: the frame_error rule below will reject it.
                    capture['detail'] = capture.get('detail') or 'capture did not hash the frame'
            reason = frame_error(screen=step.screen, show_names=shows, frame=frame,
                                 previous=self.previous, threshold=self.threshold,
                                 queued=self.queued, capture=capture, log=log)
            extra = {'whd_xy': self.pending_click, 'capture': capture}
            for key in ('sha256', 'nonblack', 'sequence'):
                if capture.get(key) is not None:
                    extra[key] = capture[key]
            if shows:
                extra['shows'] = shows[-4:]
            self._verdict(step, reason, extra)
            if reason is None:
                self.previous = frame
            return True
        return True

    def _verdict(self, step, reason, extra):
        row = {'screen': step.screen, 'title': step.title,
               'level': step.level, 'parent': step.parent,
               'control': step.control_id, 'rect': step.rect,
               'status': OPEN if reason is None else 'no_claim',
               'verdict': OPEN if reason is None else reason}
        if reason is not None:
            row['reason'] = reason
        row.update(extra)
        self.results.append(row)
        self.index += 1
        self.phase = 'baseline'
        self.deadline = None
        self.log_start = None
        self.pending_click = None


# --------------------------------------------------------------------------
# Summary (fail-closed roll-up)
# --------------------------------------------------------------------------
def summarise(app, results, skipped, plan_steps, *, extra_exceptions=()):
    """Roll per-screen verdicts into the app's tour summary.

    ``open`` is only counted from a verdict that says so; every other row is
    ``no_claim`` with its reason, and the plan's uncalibrated / unported rows
    are appended as ``exception`` with a ticket so the denominator is the
    app's whole manifest slice.
    """
    counts = {name: 0 for name in STATUS_ORDER}
    screens = []
    for row in results:
        verdict = row.get('verdict')
        key = verdict if verdict in counts else 'no_claim'
        counts[key] = counts.get(key, 0) + 1
        screens.append({k: row.get(k) for k in (
            'screen', 'title', 'level', 'parent', 'control', 'rect', 'whd_xy',
            'status', 'verdict', 'reason', 'sha256', 'nonblack', 'sequence',
            'shows', 'capture', 'detail')
            if k in row})
    for entry in skipped:
        screens.append({'screen': entry['screen'], 'title': entry.get('title'),
                        'level': 'secondary', 'status': 'no_claim',
                        'verdict': 'exception', 'reason': entry['reason'],
                        'ticket': entry.get('ticket', 'T-TOUR-SCREENID')})
        counts['exception'] = counts.get('exception', 0) + 1
    for entry in extra_exceptions:
        screens.append(entry)
        counts['exception'] = counts.get('exception', 0) + 1
    attempted = sum(counts[name] for name in STATUS_ORDER
                    if name not in ('exception', 'not_attempted'))
    summary = {
        'schema_version': 1,
        'kind': 'screen-tour-app-summary',
        'app': app,
        'root': plan_steps.get('root'),
        'planned': {'primary': plan_steps.get('primary', 0),
                    'secondary': plan_steps.get('secondary', 0),
                    'skipped': len(skipped)},
        'counts': counts,
        'attempted': attempted,
        'open': counts[OPEN],
        'no_claim': len(results) - counts[OPEN],
        'screens': screens,
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
    }
    # Pass only when the plan really had steps, every one of them opened for
    # real, and NOTHING was skipped or excepted: a validated skip is not an
    # open screen, so it can never sit inside a passing tour.
    summary['pass'] = (bool(results) and counts[OPEN] == len(results)
                       and counts.get('exception', 0) == 0
                       and counts.get('not_attempted', 0) == 0)
    return summary


def write_summary(path, summary):
    Path(path).write_text(json.dumps(summary, indent=2) + '\n')


def read_summary(path):
    return json.loads(Path(path).read_text())
