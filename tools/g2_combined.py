#!/usr/bin/env python3
"""G2 combined witness: per tile, ONE gated boot proves OPEN and HOME together.

Why this module exists
----------------------
G2 (GOALS.md) needs, per carousel tile, ``open=true`` on real frame pixels AND
``home=true`` from the stock vehicle input command 0x20, proved by a *counted
new carousel requestShow*. Today those two facts come from different lanes:
``tools/six_tile_witness.py`` walks tiles and its HOME stage is the token-paired
``tools/home_witness.py`` proof, but a run that already opened a tile can lose
the whole boot to one host-side wobble (a stage exception, a stall, a missing
console line for one tile) and a tile that opens on the second attempt is hard
to read out. This module makes the G2 question *one question per boot*:

    open tile frame  ->  HOME via the stock 0x20  ->  {open, home, evidence}

and nothing else. There is no second tile, no retry, no tile router fallback
and no alternative HOME rule; a boot either produces one tile's two fields or
it fails closed with a named reason.

What is reused, unchanged
-------------------------
* ``home_witness`` — the whole HOME proof: token-paired guest records
  (BASELINE / DISPATCH / VERIFY), the single-dispatch injector around the
  stock ``emulator-rt/guest/nac-home-cmd.sh``, the counted requestShow delta
  and the crash gates. This module only *drives* it (stage 3/4 wiring is the
  same sequence ``six_tile_witness`` uses) and adds the tile report around it.
* ``six_tile_witness`` — the OPEN rule (``open_verdict``), the pixel readers
  (``nonblack`` / ``region_nonblack``), the HMI frame provenance
  (``hmi_frame_stats``), the crash-window helper (``hw_crash_since``) and the
  carousel readiness gate. Imported as a module, so there is ONE definition of
  every rule; nothing is copied.
* ``run_visible_emu`` / ``headless_witness`` — the QEMU boot and the viewer
  loop, exactly as ``six_tile_witness`` uses them (still only launched through
  ``tools/qemu_gate.sh``).

Verdict (fail-closed)
---------------------
``open``  real app-stream frame: non-black pixels >= the tile threshold, the
          bridge's own NAC_RT_BRIDGE_LOADED + eglSwap NAC_RT_GLDIAG markers in
          the shipped app's log, no NAC_RT_CAPTURE_SKIP, a 1920x720 frame whose
          ``stream`` is this tile, a sha256 of the raw RGB bytes, and a PNG
          written for that exact frame.
``home``  ``home_witness.prove_home`` green: exactly one stock dispatch
          (sent=1 reply=ok, injector invoked once, no probe marker), a counted
          requestShow delta >= 1 over the whole HMI log, a carousel frame
          delivered at or after the dispatch, the carousel screenshot really
          written for this run, and zero crash lines.
``PASS``  open AND home. Anything else is no-claim with the reasons named.

Navigation is reported as ``separate:nav`` (its holder lane may still abort);
it can never pass with a foreign reason and can never mask — or be masked by —
the other five tiles. The all-six summary in ``g2-verdicts.json`` is green only
when all six tiles have BOTH fields green in their own per-tile JSON.

Exit code (D9 style): 0 only when the report for this run is green
(``g2_pass``), 1 when the run produced a red verdict, 2 when the run could not
produce a verdict at all (boot, preflight, exception, CLI misuse).

2026-12-08 wave fix: every boot pins the current rt-start W1 lane env
(``LANE_ENV``: ``NAC_W1_BROKER_HOOK=1``, ``NAC_W1_ONCE=1``,
``NAC_W1_BROKER_SECS=150``) for EVERY tile, and a boot that ends before the
witness sends anything is tagged ``guest-exit-hmi`` / ``gate-giveup`` instead
of a bare ``guest-exit`` (``early_exit_tag``). ``NAC_MOCK_BROKER_GATE_GIVEUP``
is a normal line on a healthy lane - it is a NO-CLAIM tag here, never a
staging marker.

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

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

TILES = ('media', 'nav', 'settings', 'phone', 'apps', 'drive')
HELD_OUT = ('nav',)
REPORT_NAME = 'g2-verdicts.json'
# QMP sockets are bound relative to QEMU's cwd, so a run directory under a long
# temp path can exceed the 104-byte unix-socket limit. Say so before booting.
MAX_RUN_DIR_BYTES = 70

# --------------------------------------------------------------------------
# 2026-12-08 wave: WHY the harness died before its own first command
# --------------------------------------------------------------------------
# The six-boot g2 batch ended every tile with ``tag=guest-exit`` and
# ``sent_commands=0``, and the console's last relevant line was
# ``NAC_MOCK_BROKER_GATE_GIVEUP``. Root cause (two independent facts, both
# readable in `/tmp/g2-*-<slot>/console-guest-exit.log`):
#
#   1. **Guest-lane knobs were missing.** The batch's launcher passed
#      ``NAC_RT_AFW_NATIVE=1`` instead of the current rt-start W1 set. The
#      W1 broker hook (``emulator-rt/guest/services.d/15-app-services.sh``) is
#      opt-in and ``NAC_W1_ONCE=1`` is what stops its background re-registering
#      loop from resetting the broker descriptor. The W2 mock vehicle helper
#      (``services.d/20-vehicle-status.sh``) prints
#      ``NAC_MOCK_BROKER_GATE master/broker/hmi`` and
#      ``NAC_MOCK_BROKER_GATE_GIVEUP`` after 40 rounds *whenever a gate leg is
#      missing* - so the GIVEUP line appears on EVERY lane whose HMI internal
#      application never owns ``com.ovip.uifwk.internalApplicationService``,
#      including healthy ones (``evidence/w6-app-lucshow-5`` has
#      ``BROKER_ROUND n=1`` AND ``GIVEUP`` in the same boot).
#   2. **The combined lane can exit on its own.** ``rt-start.sh`` combined runs
#      ``wait $combined_pids`` over the HMI pid only (apps are on demand). If
#      the HMI process ends, rt-start prints ``NAC_RT_COMBINED_EXIT=`` and
#      exits 0; the witness loop then sees the guest child exit and writes
#      ``tag=guest-exit``. Nothing was ever *sent*, so the helpers were never
#      staged.
#
# The fix is therefore (a) one lane env pinned for EVERY tile (the W1 set in
# `_boot`, `NAC_W1_BROKER_SECS` bounded, the inner boot retry disabled), and
# (b) two named, fail-closed exit tags so the next run reads its own failure
# instead of a bare ``guest-exit``:
#
#   ``guest-exit-hmi``      ``NAC_RT_COMBINED_EXIT=`` before any command
#   ``gate-giveup``         ``NAC_MOCK_BROKER_GATE_GIVEUP`` before any command
#
# Neither tag is a verdict about the tile: both are harness no-claims and both
# still write ``g2-verdicts.json`` with ``open=false home=false``.
LANE_ENV = {
    # rt-start W1: register the HMI internal app on the stock ClientBroker.
    # ONCE: the background re-registration resets the broker descriptor type
    # and races the router's own sltMainScreenActive (15-app-services.sh §106).
    # SECS bounds that background loop so a stalled boot cannot keep a helper
    # alive after the witness has given up on the tile.
    'NAC_W1_BROKER_HOOK': '1',
    'NAC_W1_ONCE': '1',
    'NAC_W1_BROKER_SECS': '150',
}
# A watchdog would blur "the app is slow" with "the app is gone"; the tile
# waits are the bound instead (SIX_APP_WAIT / SIX_PREFLIGHT_WAIT).
LANE_ENV_PINNED = {
    'SIX_BOOT_RETRIES': '0',
    'SIX_TILE_RETRIES': '0',
}
HMI_EXIT_MARKER = 'NAC_RT_COMBINED_EXIT='
GATE_GIVEUP_MARKER = 'NAC_MOCK_BROKER_GATE_GIVEUP'


def early_exit_tag(console: str, sent_commands: int) -> str | None:
    """The named no-claim tag for a boot that ended BEFORE any command.

    Only applies while ``sent_commands == 0``: once the witness has staged the
    helpers (or sent anything at all) the run is a real run and a guest exit is
    reported as-is. A failure of a *staged* helper set keeps its own tag
    (``helpers-not-staged``); this function never relaxes that rule.
    """
    if sent_commands:
        return None
    text = console or ''
    if HMI_EXIT_MARKER in text:
        return 'guest-exit-hmi'
    if GATE_GIVEUP_MARKER in text:
        return 'gate-giveup'
    return None


def lane_env(base=None) -> dict:
    """The guest-lane knobs pinned for every g2 boot (missing keys only).

    ``base`` is the environment to render (defaults to ``os.environ`` in
    ``apply_lane_env``); this pure function returns what the boot WOULD set, so
    the offline tests can check the pinned set without touching the process.
    """
    src = dict(os.environ if base is None else base)
    out: dict = {}
    for key, value in LANE_ENV.items():
        if src.get(key) in (None, ''):
            out[key] = value
    for key, value in LANE_ENV_PINNED.items():
        if src.get(key) != value:
            out[key] = value
    return out


def apply_lane_env(base=None) -> dict:
    """Pin the lane env in ``os.environ`` and return what was set."""
    out = lane_env(base)
    os.environ.update(out)
    return out


# --------------------------------------------------------------------------
# verdict shaping (pure; the unit tests drive exactly these functions)
# --------------------------------------------------------------------------
def _int(value):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def tile_outcome(*, open_ok: bool, open_reasons, home_verdict, helper_stage_ok):
    """One tile's {open, home, evidence} row. Fail-closed on every doubt.

    ``open_ok``/``open_reasons`` come from `open_report`, ``home_verdict`` is
    `home_witness.prove_home`'s dict (or None when the stage never got there).
    """
    open_reasons = [r for r in (open_reasons or []) if r]
    home = bool(home_verdict and home_verdict.get('home'))
    home_reasons = list((home_verdict or {}).get('fail_closed') or [])
    if not helper_stage_ok and not home:
        home_reasons.append('home_witness helpers not staged')
    elif not helper_stage_ok:
        home = False
        home_reasons.append('home_witness helpers not staged')
    if home_verdict is None:
        home = False
        home_reasons.append('home proof never ran for this tile')
    row = {
        'open': bool(open_ok),
        'home': bool(home),
        'open_reasons': open_reasons,
        'home_reasons': home_reasons,
        'home_proof': (home_verdict or {}).get('home_proof', 'none'),
        'show_delta': (home_verdict or {}).get('show_delta'),
        'home_via': (home_verdict or {}).get('home_via'),
        'dispatch': (home_verdict or {}).get('dispatch'),
        'frame': (home_verdict or {}).get('frame'),
        'vehicle_tested': False,
        'installable': False,
    }
    row['pass'] = bool(row['open'] and row['home'])
    return row


def run_report(tile: str, row: dict, *, evidence: dict | None = None) -> dict:
    """The per-boot verdict, D9-style exit code included.

    A held-out tile (nav) is reported as ``separate:nav`` when it is not green
    and can never make the report green on its own; every other tile must be
    ``open AND home`` for the boot to pass.
    """
    green = bool(row.get('open') and row.get('home'))
    status = 'pass' if green else 'no-claim'
    separate = False
    if not green and tile in HELD_OUT:
        status = 'separate:' + tile
        separate = True
    return {
        'tile': tile,
        'verdict': status,
        'separate': separate,
        'g2_pass': bool(green and not separate),
        'open': bool(row.get('open')),
        'home': bool(row.get('home')),
        'open_reasons': list(row.get('open_reasons') or []),
        'home_reasons': list(row.get('home_reasons') or []),
        'evidence': evidence or {},
        'vehicle_tested': False,
        'installable': False,
    }


def exit_code(report: dict) -> int:
    """0 = green, 1 = a red verdict exists, 2 = no verdict at all."""
    if report.get('g2_pass'):
        return 0
    if report.get('verdict') in ('pass',) or 'open' in report:
        return 1
    return 2


def combined_summary(tile_rows: dict, *, tiles=TILES) -> dict:
    """The all-six summary: PASS only when every tile has open AND home green.

    Input is ``{tile: row}`` where a row is the per-tile JSON (``open``,
    ``home``, ``verdict``). A missing tile, a row whose status is not ``pass``,
    or a row whose two fields disagree with its status is NOT green. The nav
    tile is listed as ``separate:nav`` when it is not green, and still blocks
    the all-six pass.
    """
    per: dict = {}
    all_green = True
    for tile in tiles:
        row = tile_rows.get(tile)
        if not row:
            per[tile] = {'status': ('separate:' + tile) if tile in HELD_OUT
                         else 'missing',
                         'open': False, 'home': False}
            all_green = False
            continue
        green = (row.get('open') is True and row.get('home') is True and
                 row.get('verdict') == 'pass' and row.get('g2_pass') is True)
        per[tile] = {
            'status': 'pass' if green else (
                ('separate:' + tile) if tile in HELD_OUT else 'no-claim'),
            'open': bool(row.get('open')),
            'home': bool(row.get('home')),
            'home_proof': row.get('home_proof'),
            'show_delta': row.get('show_delta'),
            'evidence': row.get('evidence'),
        }
        all_green = all_green and green
    return {
        'pass': bool(all_green),
        'tiles': per,
        'separate': [t for t in tiles if per[t]['status'].startswith('separate')],
        'vehicle_tested': False,
        'installable': False,
    }


# --------------------------------------------------------------------------
# OPEN: the tile frame, read from the bridge's own stream
# --------------------------------------------------------------------------
def open_report(*, pixels: int, threshold: int, bridge_loaded: bool,
                gl_swap: bool, capture_skip: bool, frame: dict, tile: str) -> dict:
    """`six_tile_witness.open_verdict` plus a NAMED reason for every refusal."""
    ok = bool(pixels >= threshold and bridge_loaded and gl_swap
              and not capture_skip
              and frame.get('w') == 1920 and frame.get('h') == 720
              and frame.get('stream') == tile
              and frame.get('sha256'))
    reasons: list[str] = []
    if pixels < threshold:
        reasons.append('frame nonblack=%d below open threshold=%d'
                       % (pixels, threshold))
    if not bridge_loaded:
        reasons.append('no NAC_RT_BRIDGE_LOADED marker in the app log')
    if not gl_swap:
        reasons.append('no NAC_RT_GLDIAG swap# marker in the app log')
    if capture_skip:
        reasons.append('app log carries NAC_RT_CAPTURE_SKIP')
    if frame.get('w') != 1920 or frame.get('h') != 720:
        reasons.append('frame is not 1920x720 (got %rx%r)'
                       % (frame.get('w'), frame.get('h')))
    if frame.get('stream') != tile:
        reasons.append('frame stream=%r is not this tile' % (frame.get('stream'),))
    if not frame.get('sha256'):
        reasons.append('frame has no sha256 of its raw RGB bytes')
    return {'open': ok, 'reasons': reasons, 'frame': frame}


def capture_stream_png(frame, stream: str, path: Path) -> dict | None:
    """Write ONE stream's own raw frame (not the composite) as PNG + PPM.

    ``server.save_png`` dumps the composited frame; for a per-tile OPEN claim
    the caller supplies the same app-stream frame it measured.
    """
    if frame is None:
        return None
    import rt_viewer  # noqa: PLC0415 - heavy import, only needed at run time
    path.parent.mkdir(parents=True, exist_ok=True)
    ppm = path.with_suffix('.ppm')
    rt_viewer.save_ppm(frame, ppm)
    rt_viewer.save_png(frame, path)
    if not path.exists():
        return None
    return {'png': str(path), 'ppm': str(ppm),
            'sha256': hashlib.sha256(frame.pixels).hexdigest(),
            'w': frame.width, 'h': frame.height,
            'sequence': getattr(frame, 'sequence', None), 'stream': stream}


def png_problems(path: Path, sha256: str | None, *, min_bytes: int = 1024) -> list[str]:
    """Machine checks a per-tile PNG must pass before it is called evidence."""
    problems: list[str] = []
    if sha256 is None:
        return ['frame has no sha256']
    if not path.exists():
        return ['PNG %s missing' % path]
    raw = path.read_bytes()
    if len(raw) < min_bytes:
        problems.append('PNG %s is %d bytes (< %d): not a 1920x720 frame'
                        % (path, len(raw), min_bytes))
    if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
        problems.append('PNG %s has no PNG signature' % path)
    return problems


def png_file_problems(path: Path, *, label: str = 'PNG',
                      min_bytes: int = 1024) -> list[str]:
    """Machine checks on the bytes of a saved PNG (never writes the path)."""
    try:
        raw = path.read_bytes()
    except OSError:
        return ['%s %s missing' % (label, path)]
    problems: list[str] = []
    if len(raw) < min_bytes:
        problems.append('%s %s is %d bytes (< %d): not a 1920x720 frame'
                        % (label, path, len(raw), min_bytes))
    if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
        problems.append('%s %s has no PNG signature' % (label, path))
    return problems


def png_problems(path: Path, sha256: str | None, *, min_bytes: int = 1024) -> list[str]:
    """Machine checks a per-tile PNG must pass before it is called evidence."""
    if sha256 is None:
        return ['frame has no sha256']
    return png_file_problems(path, min_bytes=min_bytes)


def carousel_png_problems(path: Path, *, min_bytes: int = 1024) -> list[str]:
    """Machine checks the post-HOME carousel screenshot must pass.

    ``server.save_png`` is best-effort: with no composited frame it returns
    silently and writes NOTHING. A positive HOME verdict therefore cannot trust
    that the call did anything; the file itself is checked.
    """
    return png_file_problems(path, label='HOME carousel screenshot',
                             min_bytes=min_bytes)


def capture_home_png(server, path: Path) -> list[str]:
    """Save the post-HOME carousel frame; return why it is not evidence.

    An empty list means THIS call really wrote a PNG. An existing file is
    earlier evidence: it is REFUSED, never overwritten or re-used, because the
    repo keeps no-claim artifacts. The reason tells the operator to rerun with
    a fresh evidence dir.
    """
    if os.path.lexists(path):
        return ['HOME carousel screenshot %s already exists: refusing to '
                'overwrite earlier evidence; rerun with a fresh evidence dir'
                % path]
    try:
        server.save_png(path)
    except Exception as exc:  # noqa: BLE001 - a missing PNG is not evidence
        return ['HOME carousel screenshot not saved: %r' % (exc,)]
    return carousel_png_problems(path)


# --------------------------------------------------------------------------
# the witness stage machine (one tile per boot)
# --------------------------------------------------------------------------
class G2Witness:
    """Drive one tile: wait for carousel -> preflight -> click -> OPEN -> HOME.

    Every external call is a plain method so the offline tests can drive the
    stages with a fake server/console and no QEMU (see
    ``tests/test_g2_combined.py``). The class owns no boot logic: ``main``
    hands it to ``run_visible_emu`` exactly as ``six_tile_witness`` does.
    """

    def __init__(self, *, tile: str, ev: Path, reverse_home: bool = False):
        import six_tile_witness as SIX  # noqa: PLC0415 (needs env at import)
        import home_witness as HW  # noqa: PLC0415
        if tile not in TILES:
            raise ValueError('unknown tile %r' % (tile,))
        self.SIX, self.HW = SIX, HW
        self.tile = tile
        self.ev = Path(ev)
        self.reverse_home = bool(reverse_home)
        self.server = None
        self.run_dir: str | None = None
        # HOME-stage state (the same keys six_tile_witness stage 3/4 uses)
        self.hw_token: str | None = None
        self.hw_dispatch_n = 0
        self.hw_stage_ok = False
        # set once the stage has DECIDED (staged, or gave up staging): the
        # staging loop must not re-run while the markers are still arriving
        self.hw_stage_done = False
        # Every tile this boot ran: the finish `logs` dump exports ALL of their
        # app logs, never one hardcoded tile (B20). One boot = one tile today;
        # a multi-tile g2 appends here instead of replacing.
        self.tiles_run: list[str] = [tile]
        self.home_verdict: dict | None = None
        self.open_info: dict | None = None
        self.open_report_row: dict | None = None
        self.open_ready = False
        self.sent: list[str] = []
        # frame accounting: how many HMI frames were DELIVERED before the
        # dispatch and how many after it (a fresh carousel must be a frame
        # that arrived after the stock command, not a re-read of an old one)
        self.sent_frames: dict = {'hmi_before_dispatch': None,
                                  'hmi_after_dispatch': None}
        self.notes: list[str] = []
        self.report: dict | None = None
        self.finished = False
        self.rc = 2

    # -- guest console / mailbox -------------------------------------------
    def console(self) -> str:
        if self.run_dir is None:
            return ''
        try:
            return (Path(self.run_dir) / 'console.log').read_text(
                errors='replace')
        except OSError:
            return ''

    def send_cmd(self, text: str) -> None:
        self.sent.append(text)
        d = self.run_dir or self.SIX.STATE.get('run_dir')
        if not d:
            self.notes.append('send_cmd without a run dir: %r' % text[:60])
            return
        target = Path(d) / 'extra.cmd'
        staged = Path(d) / ('extra.cmd.g2.%d' % os.getpid())
        staged.write_text(text + '\n')
        os.replace(staged, target)

    # -- evidence ----------------------------------------------------------
    def write_report(self, *, tag: str, artifacts: dict | None = None) -> dict:
        """Write ``g2-verdicts.json`` (this boot's tile) and return it."""
        frame = self.open_info or {}
        home_png = ((self.home_verdict or {}).get('frame') or {}).get('png')
        evidence = {
            'dir': str(self.ev),
            'tag': tag,
            'open_png': frame.get('png'),
            'open_png_sha256': frame.get('sha256'),
            'open_ppm': frame.get('ppm'),
            'home_png': home_png,
            'home_png_checked': bool(
                home_png and not carousel_png_problems(Path(home_png))),
            'console': None,
            'sent_commands': len(self.sent),
            'notes': self.notes[:20],
        }
        row = tile_outcome(
            open_ok=bool(self.open_ready and self.open_report_row and
                         self.open_report_row.get('open')),
            open_reasons=(self.open_report_row or {}).get('reasons'),
            home_verdict=self.home_verdict,
            helper_stage_ok=self.hw_stage_ok)
        evidence['open_png_checked'] = png_problems(
            Path(frame['png']) if frame.get('png') else Path('/nonexistent'),
            frame.get('sha256')) == [] if frame else False
        report = run_report(self.tile, row, evidence=evidence)
        report.update({
            'open_frame': frame or None,
            'home_proof': row['home_proof'],
            'show_delta': row['show_delta'],
            'home_verdict': self.home_verdict,
            'sent_commands': len(self.sent),
            'notes': self.notes[:20],
            'vehicle_tested': False,
            'installable': False,
            'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
        })
        try:  # keep the console next to the verdict it produced
            console_path = self.ev / ('console-%s.log' % tag)
            shutil.copyfile(Path(self.run_dir) / 'console.log', console_path)
            evidence['console'] = str(console_path)
        except (OSError, TypeError):
            pass
        if artifacts:
            # What the guest log/Media DB export really produced: verified
            # files only; absent/no-data stays visible here, never as a file.
            evidence['guest_artifacts'] = {
                'guest_logs': artifacts.get('guest_logs'),
                'app_logs': artifacts.get('app_logs'),
                'media_db': artifacts.get('media_db'),
                'profile_stub': artifacts.get('profile_stub'),
            }
        (self.ev / REPORT_NAME).write_text(
            json.dumps(report, indent=2, sort_keys=True) + '\n')
        self.report = report
        return report

    def _drain_mailbox(self, wait: float = 8.0) -> bool:
        """Wait (bounded) until the last staged command was echoed.

        The mailbox is a single slot: sending the log dump while the final
        kill command is still unconsumed would silently drop it.  The echo is
        the only observable ack; a timeout is recorded, not fatal.
        """
        if not self.sent:
            return True
        key = self.SIX._cmd_echo_key(self.sent[-1])
        if not key:
            return True
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            if key in self.console():
                return True
            time.sleep(0.5)
        self.notes.append('mailbox not drained before log dump: %r' % key)
        return False

    def finish(self, tag: str) -> int:
        if self.finished:
            return self.rc
        self.finished = True
        artifacts = None
        try:
            poll = getattr(self, 'poll_child', None)
            if poll is not None and poll() is None:
                self._drain_mailbox()
            artifacts = self.SIX.guest_logs_dump(
                self.send_cmd, self.console, self.ev, poll_child=poll,
                tiles=self.tiles_run)
        except Exception as exc:  # noqa: BLE001 - never mask the verdict
            print('G2 guest artifact export skipped: %r' % (exc,), flush=True)
        report = self.write_report(tag=tag, artifacts=artifacts)
        self.rc = exit_code(report)
        print('G2 ' + json.dumps(report, sort_keys=True), flush=True)
        print('G2 DONE tile=%s pass=%s exit=%d tag=%s'
              % (self.tile, report['g2_pass'], self.rc, tag), flush=True)
        return self.rc

    # -- stages ------------------------------------------------------------
    def frame(self):
        frames = getattr(self.server, 'stream_frames', {}) or {}
        return frames.get(self.tile)

    def step_open(self, now: float, st: dict, con: str, frames: dict):
        """Stage 2 for this module: capture the tile frame once it is real."""
        rec = st['tile']
        frame = frames.get(self.tile)
        px = self.SIX.nonblack(frame)
        rec['pixels'] = max(rec['pixels'], px)
        rec['launched'] = rec['launched'] or (
            'NAC_TILE_APP_LAUNCH tile=%s' % self.tile) in con
        log = self.home_app_log(con)
        rec['app_log'] = log[-4000:]
        rec['connected'] = rec['connected'] or (
            'NAC_RT_STREAM_CONNECTED' in log or frame is not None)
        rec['bridge_loaded'] = rec['bridge_loaded'] or (
            'NAC_RT_BRIDGE_LOADED' in log)
        rec['gl_swap'] = rec['gl_swap'] or ('NAC_RT_GLDIAG swap#' in log)
        if 'NAC_RT_CAPTURE_SKIP' in log:
            rec['capture_skip'] = True
        if (frame is not None and px >= rec['threshold']
                and now - st['t0'] > 8):
            self.server.set_focus(self.tile)
            time.sleep(1.5)
            # ONE extra.cmd per poll (single-slot mailbox), then wait a beat
            # for the bridge markers before the verdict is read.
            self.send_cmd('echo G2_LOG_%s; /bin/busybox grep -aE '
                          '"NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#" '
                          '/tmp/nac-tile-apps/%s.log 2>/dev/null | tail -6; '
                          'tail -60 /tmp/nac-tile-apps/%s.log; '
                          'echo G2_LOG_END_%s'
                          % (self.tile, self.tile, self.tile, self.tile))
            st['stage'] = 20
            st['t0'] = now
            return None
        if now - st['t0'] > st['app_wait']:
            print('G2 %s APP TIMEOUT pixels=%d' % (self.tile, px), flush=True)
            return self.finish('app-timeout')
        return None

    def step_open_done(self, now: float, st: dict, con: str, frames: dict):
        rec = st['tile']
        if now - st['t0'] < float(os.environ.get('G2_LOG_WAIT', '12')):
            return None
        log = self.home_app_log(con)
        if log:
            rec['app_log'] = log[-4000:]
            rec['bridge_loaded'] = rec['bridge_loaded'] or (
                'NAC_RT_BRIDGE_LOADED' in log)
            rec['gl_swap'] = rec['gl_swap'] or ('NAC_RT_GLDIAG swap#' in log)
            rec['capture_skip'] = rec['capture_skip'] or 'NAC_RT_CAPTURE_SKIP' in log
        frame = frames.get(self.tile)
        pixels = self.SIX.nonblack(frame)
        frame_info = (capture_stream_png(
            frame, self.tile, self.ev / ('01-%s-open.png' % self.tile))
            or {})
        self.open_info = frame_info
        rep = open_report(pixels=pixels, threshold=rec['threshold'],
                          bridge_loaded=rec['bridge_loaded'],
                          gl_swap=rec['gl_swap'],
                          capture_skip=rec['capture_skip'],
                          frame=frame_info, tile=self.tile)
        problems = png_problems(
            Path(frame_info['png']) if frame_info.get('png')
            else Path('/nonexistent'), frame_info.get('sha256'))
        if problems:
            rep['open'] = False
            rep['reasons'] = list(rep['reasons']) + problems
        self.open_report_row = rep
        self.open_ready = bool(rep['open'])
        print('G2 %s open=%s pixels=%d frame_sha256=%s reasons=%s'
               % (self.tile, rep['open'], pixels,
                 frame_info.get('sha256'), rep['reasons']), flush=True)
        st['stage'] = 3
        st['t0'] = now
        return None

    def home_app_log(self, con: str) -> str:
        marker = 'G2_LOG_%s' % self.tile
        legacy = 'SIX_LOG_%s' % self.tile
        for m in (marker, legacy):
            if m in con:
                start = con.rfind(m)
                tail = con[start:]
                for end in ('G2_LOG_END_%s' % self.tile,
                            'SIX_LOG_END_%s' % self.tile):
                    if end in tail:
                        return tail.split(end, 1)[0]
                return tail
        return ''

    # -- HOME: the home_witness sequence, one dispatch ---------------------
    def step_home(self, now: float, st: dict, con: str, frames: dict):
        """Stage 3: baseline -> ONE stock dispatch -> verify -> verdict."""
        HW, SIX = self.HW, self.SIX
        server = self.server
        if self.hw_token is None:
            self.hw_token = HW.new_token()
        # 1. stage the guest helpers (never carries record text)
        if not self.hw_stage_done:
            # The mailbox holds one command. Wait for the shared staging
            # helper to finish both ACKs (or exhaust its bounded retries).
            if not SIX.hw_ready(st, now, self.send_cmd, self.tile):
                return None
            self.hw_stage_ok = bool(st.get('hw_stage_ok'))
            self.hw_stage_done = True
            if not self.hw_stage_ok:
                print('G2 %s FAIL_CLOSED home_witness helpers not staged; no '
                      'dispatch sent' % self.tile, flush=True)
                return self.finish('helpers-not-staged')
            return None
        disp_t = st.get('hw_disp_sent')
        # 2. pre-dispatch baseline block. The --reverse-home discriminator
        # dispatches FIRST (below) and only then reads the count, so the delta
        # cannot be attributed to the HOME command; such a run is no-claim by
        # construction and is labelled as a discriminator, never a G2 proof.
        if self.reverse_home and disp_t is None:
            self._dispatch(st, now)
            return None
        if not self.reverse_home and 'hw_base_sent' not in st:
            self.send_cmd(HW.baseline_command(self.hw_token))
            st['hw_base_sent'] = now
            return None
        if 'hw_base_sent' in st:
            base = HW.blocks(HW.parse_records(con, self.hw_token), HW.BASELINE)
            if not base and now - st['hw_base_sent'] < SIX.HOME_HW_BASELINE_WAIT:
                return None
            st['home_show_baseline'] = SIX.hw_count(base)
        # 3. Exactly one stock dispatch, after the normal baseline.
        if 'hw_disp_sent' not in st:
            if not self.hw_stage_ok:
                return self.finish('helpers-not-staged')
            self._dispatch(st, now)
            return None
        disp = HW.blocks(HW.parse_records(con, self.hw_token), HW.DISPATCH)
        if not disp or not (disp[0].get('ended') and not disp[0].get('duplicate_speak')
                            and disp[0].get('spoke')):
            # No COMPLETE dispatch block yet: either the record is still on its
            # way or the console lost it. Wait inside the SAME bound HOME_BLOCK_WAIT
            # (bash semantics: same tick as `not disp`), then move on and let
            # the verdict name the missing block.
            if now - st['hw_disp_sent'] < HW.HOME_BLOCK_WAIT:
                return None
        elif 'hw_disp_ack' not in st:
            # a COMPLETE dispatch block carries the injector's answer (ok,
            # no-output, error…). The stage moves on either way: an unanswered
            # dispatch is exactly what the verify block and frame tests measure.
            ack = HW._injector_ack(HW.values(disp[0]))
            st['hw_disp_ack'] = ack
            print('G2 %s HOME command ok=%s sent=%s command=%s reply=%s'
                  % (self.tile, ack.get('sent') == '1'
                     and ack.get('reply') == 'ok', ack.get('sent'),
                     ack.get('command'), ack.get('reply')), flush=True)
            if (ack.get('sent') == '1'
                    and (ack.get('reply') == 'ok'
                         or (ack.get('vuc_frame') == '0f01240501'
                             and ack.get('vuc_write_rc') == '0'))):
                server.set_focus('hmi')
        if self.reverse_home and 'hw_base_sent' not in st:
            self.send_cmd(HW.baseline_command(self.hw_token))
            st['hw_base_sent'] = now
            return None
        # 4. verify block + fresh carousel frame
        if 'hw_ver_sent' not in st:
            self.send_cmd(HW.verify_command(self.hw_token))
            st['hw_ver_sent'] = now
            return None
        text_now = self.console()
        ver = HW.blocks(HW.parse_records(text_now, self.hw_token), HW.VERIFY)
        shows = SIX.hw_count(ver)
        frame = SIX.hmi_frame_stats(server)
        fresh = bool(frame.get('frame_t') is not None and disp_t is not None
                     and frame['frame_t'] >= disp_t)
        frame['fresh'] = fresh
        shown = (shows is not None
                 and st.get('home_show_baseline') is not None
                 and shows - st['home_show_baseline'] >= 1)
        # The VERIFY block is delivered line by line: a verdict taken as soon
        # as show_count arrives is a read race (2026-12-09 drive boot). Wait
        # for the COMPLETE block (or the bounded settle), then read the console
        # once more and let the verdict use THAT text only.
        verify_done = HW.verify_complete(text_now, self.hw_token)
        if (now - st['hw_ver_sent'] < HW.HOME_SETTLE + SIX.HOME_WAIT
                and not (verify_done and shown and fresh
                         and frame['nonblack']
                         >= SIX.home_threshold(self.tile))):
            return None
        final = self.console()
        crash_since = SIX.hw_crash_since(disp_t, final)
        v = HW.prove_home(
            text=final, token=self.hw_token, tile=self.tile,
            dispatch_index=self.hw_dispatch_n,
            frame_t=frame.get('frame_t'), dispatch_t=disp_t,
            nonblack=frame.get('nonblack') or 0,
            home_threshold=SIX.home_threshold(self.tile),
            carousel_nonblack=frame.get('carousel'),
            crash_since_dispatch=crash_since, open_ok=self.open_ready)
        home_png = self.ev / ('01-%s-home.png' % self.tile)
        png_reasons = capture_home_png(server, home_png)
        if not isinstance(v.get('frame'), dict):
            v['frame'] = {}
        if png_reasons:
            # A green HOME without THIS run's carousel screenshot would be a
            # claim whose evidence does not exist: fail closed, keep every
            # reason the stock proof already produced, and name the gap.
            v['frame'].pop('png', None)
            v['home'] = False
            v['fail_closed'] = list(v.get('fail_closed') or []) + png_reasons
            if str(v.get('home_proof') or '').startswith('counted-requestShow'):
                v['home_proof'] = 'missing-carousel-png (rejected)'
            self.notes.extend(png_reasons)
        else:
            v['frame']['png'] = str(home_png)
        st_hmi = getattr(server, '_streams', {}).get('hmi')
        self.sent_frames['hmi_after_dispatch'] = getattr(
            st_hmi, 'connection_frames', None)
        v['frames'] = dict(self.sent_frames)
        v['blocks'] = {'baseline': len(HW.blocks(
                           HW.parse_records(final, self.hw_token), HW.BASELINE)),
                       'dispatch': len(HW.blocks(
                           HW.parse_records(final, self.hw_token), HW.DISPATCH)),
                       'verify': len(HW.blocks(
                           HW.parse_records(final, self.hw_token), HW.VERIFY))}
        v['threshold'] = SIX.home_threshold(self.tile)
        before, after = (self.sent_frames.get('hmi_before_dispatch'),
                         self.sent_frames.get('hmi_after_dispatch'))
        if before is not None and after is not None and after <= before:
            # A frame "timestamped after the dispatch" that the bridge already
            # had before it is not a carousel RETURN: it is a re-read of an old
            # frame (or a clock that never advanced). Fail closed and say which.
            v['fail_closed'] = list(v.get('fail_closed') or []) + [
                'no HMI frame DELIVERED after the dispatch '
                '(connection_frames before=%s after=%s)' % (before, after)]
            v['home'] = False
            v['home_proof'] = 'stale-frame (rejected)'
        # diagnostics for a FAILED run: which blocks this token produced
        try:
            print('G2 %s BLOCKS ' % self.tile + ' '.join(
                '%s=%d' % (tag, len(HW.blocks(
                    HW.parse_records(final, self.hw_token), tag)))
                for tag in (HW.BASELINE, HW.DISPATCH, HW.VERIFY))
                + ' token=%s sent=%d' % (self.hw_token, len(self.sent)),
                flush=True)
        except Exception:  # noqa: BLE001 - diagnostics must never mask a verdict
            pass
        if self.reverse_home:
            v['fail_closed'] = list(v.get('fail_closed') or []) + [
                'reverse-order discriminator (dispatch before baseline): '
                'not a G2 proof']
            v['home'] = False
            v['home_proof'] = 'reverse-order (rejected)'
        self.home_verdict = v
        print('G2 %s home=%s home_proof=%s delta=%s frame_nonblack=%s '
              'carousel=%s fresh=%s reasons=%s'
              % (self.tile, v['home'], v['home_proof'], v.get('show_delta'),
                 frame.get('nonblack'), frame.get('carousel'), fresh,
                 v['fail_closed']), flush=True)
        self.send_cmd('sh /tmp/nac/nac-tile-apps.sh kill %s 2>/dev/null; '
                      'echo G2_KILLED_%s' % (self.tile, self.tile))
        return self.finish('final')

    def _dispatch(self, st: dict, now: float) -> None:
        HW, SIX = self.HW, self.SIX
        HW.assert_single_dispatch(self.hw_dispatch_n, self.tile)
        cmd = SIX.HOME_CMD_CANDIDATES[0]
        st_hmi = getattr(self.server, '_streams', {}).get('hmi')
        self.sent_frames['hmi_before_dispatch'] = getattr(
            st_hmi, 'connection_frames', None)
        self.send_cmd(HW.dispatch_command(self.hw_token, cmd))
        self.hw_dispatch_n += 1
        st['hw_disp_sent'] = now
        print('G2 %s HOME dispatch=%s (single) frames_before=%s'
              % (self.tile, cmd, self.sent_frames['hmi_before_dispatch']),
              flush=True)


# --------------------------------------------------------------------------
# CLI / boot
# --------------------------------------------------------------------------
def _run_dir_bytes(ev: Path) -> int:
    return len(str(ev).encode())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--tile', required=True, choices=TILES)
    ap.add_argument('--evidence', default=None,
                    help='evidence dir (default $G2_EVIDENCE or evidence/g2-<tile>)')
    ap.add_argument('--reverse-home', action='store_true',
                    help='DISCRIMINATOR: dispatch HOME before the baseline read; '
                         'always no-claim (see the plan note)')
    args = ap.parse_args(argv)

    ev = Path(args.evidence or os.environ.get('G2_EVIDENCE')
              or (ROOT / 'evidence' / ('g2-' + args.tile))).resolve()
    skip_boot = os.environ.get('G2_SKIP_BOOT') == '1'
    if _run_dir_bytes(ev) > MAX_RUN_DIR_BYTES:
        print('G2 REFUSED evidence dir is %d bytes (max %d): QEMU binds its QMP '
              'socket relative to the run dir and a long path breaks the boot. '
              'Use a short /tmp path, e.g. /tmp/g2-%s-<slot>.'
              % (_run_dir_bytes(ev), MAX_RUN_DIR_BYTES, args.tile),
              file=sys.stderr)
        return 2
    try:
        ev.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print('G2 REFUSED evidence dir %s is not writable: %s' % (ev, exc),
              file=sys.stderr)
        return 2
    # The witness needs exactly one tile; six_tile_witness's SELECTED and its
    # per-tile thresholds are read from the environment at import.
    os.environ['SIX_TILES'] = args.tile
    os.environ.setdefault('SIX_EVIDENCE', str(ev))
    # NO implicit boot/tile retry and NO HOME re-press: a retried tile starts a
    # second dispatch (the apps-run1 139 artefact) and a retried boot would
    # blur which evidence dir the verdict came from.
    os.environ.setdefault('SIX_BOOT_RETRIES', '0')
    os.environ.setdefault('SIX_TILE_RETRIES', '0')
    os.environ.setdefault('SIX_STALL', '600')
    os.environ.setdefault('G2_APP_WAIT', os.environ.get('SIX_APP_WAIT', '300'))
    # A second press of HOME is forbidden at the harness level: the witness's
    # own `assert_single_dispatch` is the real gate, and this keeps the legacy
    # (SIX_HOME_WITNESS=0) path from issuing one as well. 2026-12-08 wave-4:
    # an explicit lane value now wins (NAC_HOME_CMD_RETRIES=0 = strictly a
    # single dispatch) instead of being silently overwritten; the default
    # stays 1, which already forbids the re-press (attempts=1 < 1 is false),
    # so the lane label reaches the witness honestly.
    os.environ.setdefault('NAC_HOME_CMD_RETRIES', '1')

    if skip_boot:
        print('G2 SKIP_BOOT=1: no QEMU was started, nothing is claimed',
              flush=True)
        return 2

    import six_tile_witness as SIX  # noqa: PLC0415
    if args.tile not in SIX.SELECTED:
        print('G2 internal: SIX_TILES=%r does not select %r'
              % (SIX.SELECTED, args.tile), file=sys.stderr)
        return 2
    w = G2Witness(tile=args.tile, ev=ev, reverse_home=args.reverse_home)

    def witness(server, binary, *, scale, snapshot_path, poll_child):
        del binary, scale, snapshot_path
        w.server = server
        # finish() needs it to skip the guest log dump on a dead guest
        w.poll_child = poll_child
        st = {'stage': 0, 'start': None, 't0': 0.0,
              'app_wait': float(os.environ.get('G2_APP_WAIT', '300')),
              'preflight_wait': float(os.environ.get('SIX_PREFLIGHT_WAIT', '300')),
              'deadline': float(os.environ.get('SIX_DEADLINE', '1800')),
              'tile': {'pixels': 0, 'threshold': SIX.THRESHOLD[args.tile],
                       'launched': False, 'connected': False,
                       'bridge_loaded': False, 'gl_swap': False,
                       'capture_skip': False, 'app_log': ''}}

        def console():
            return w.console()

        def observe():
            con = console()
            now = time.monotonic()
            if st['start'] is None:
                st['start'] = now
            elapsed = now - st['start']
            frames = getattr(server, 'stream_frames', {}) or {}
            try:
                if st['stage'] == 0:
                    if (frames.get('hmi') is not None
                            and 'NAC_RT_COMBINED_CAROUSEL_READY' in con):
                        print('G2 carousel ready', flush=True)
                        st['stage'] = 9
                        st['t0'] = now
                    elif 'NAC_MASTER_START_FAILED attempts=' in con:
                        print('G2 master startup exhausted before carousel',
                              flush=True)
                        return w.finish('no-master')
                    elif elapsed > st['deadline']:
                        print('G2 TIMEOUT before carousel', flush=True)
                        return w.finish('timeout-carousel')
                elif st['stage'] == 9:
                    if 'pre_deadline' not in st:
                        st['pre_deadline'] = now + st['preflight_wait']
                        st['pre_poll_at'] = 0.0
                        st['pre_owned'] = None
                        print('G2 PREFLIGHT window=%ds'
                              % st['preflight_wait'], flush=True)
                    if now >= st['pre_deadline']:
                        print('G2 PREFLIGHT DEADLINE: master did not take '
                              'org.ovip.uifwk; no click, no-claim', flush=True)
                        return w.finish('no-master')
                    preflight_step(st, now, console, w.send_cmd)
                    if st.get('pre_owned') is True:
                        x, y = SIX.whd_center(args.tile)
                        can = getattr(server, 'can_queue', None)
                        wait_until = now + float(os.environ.get('SIX_QUEUE_WAIT',
                                                                '45'))
                        while can is not None and not can(x, y) and now < wait_until:
                            time.sleep(1.0)
                            now = time.monotonic()
                        ok = click(server, x, y)
                        print('G2 %s click=(%d,%d) queued=%s'
                              % (args.tile, x, y, ok), flush=True)
                        st['stage'] = 2
                        st['t0'] = now
                elif st['stage'] == 2:
                    return w.step_open(now, st, con, frames)
                elif st['stage'] == 20:
                    return w.step_open_done(now, st, con, frames)
                elif st['stage'] == 3:
                    if now - st['t0'] < 4:
                        return None
                    return w.step_home(now, st, con, frames)
            except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
                print('G2 witness exception: %r' % (exc,), flush=True)
                return w.finish('exception')
            if elapsed > st['deadline']:
                print('G2 TIMEOUT stage=%d' % st['stage'], flush=True)
                return w.finish('timeout')
            return poll_child()

        from headless_witness import run_headless_viewer
        return run_headless_viewer(server, None, scale=1, snapshot_path=None,
                                   poll_child=observe)

    RUN_T0 = time.monotonic()
    return _boot(w, ev, witness, RUN_T0)


def preflight_step(st, now, console, send_cmd) -> None:
    """Master-owned gate, ACK-paced (same probe as six_tile_witness stage 9)."""
    if not st.get('pre_outstanding', False) and now >= st.get('pre_poll_at', 0.0):
        st['pre_prev'] = len(re.findall(r'PRE_MASTER_STATE=(OWNED|ABSENT)',
                                        console()))
        send_cmd('echo PRE_PROBE_BEGIN; o=$(DBUS_SYSTEM_BUS_ADDRESS='
                 'unix:path=/run/dbus/system_bus_socket /usr/bin/dbus-send '
                 '--system --print-reply --reply-timeout=1500 '
                 '--dest=org.freedesktop.DBus /org/freedesktop/DBus '
                 'org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk '
                 '2>/dev/null | /bin/busybox grep -o "boolean true"); '
                 'y=OWNED; n=ABSENT; if [ -n "$o" ]; then '
                 'echo PRE_MASTER_STATE=$y; else echo PRE_MASTER_STATE=$n; fi; '
                 'echo PRE_PROBE_END')
        st['pre_outstanding'] = True
        st['pre_poll_sent'] = now
        return
    if st.get('pre_outstanding'):
        hits = re.findall(r'PRE_MASTER_STATE=(OWNED|ABSENT)', console())
        if len(hits) > st.get('pre_prev', -1):
            st['pre_outstanding'] = False
            if hits[-1] == 'OWNED':
                st['pre_owned'] = True
                st['pre_t0'] = now
                print('G2 PREFLIGHT master_owned=yes', flush=True)
            else:
                st['pre_owned'] = False
                st['pre_poll_at'] = now + 4
        elif now - st['pre_poll_sent'] > 20:
            st['pre_outstanding'] = False
            st['pre_poll_at'] = now
        return
def click(server, x: int, y: int) -> bool:
    ok = True
    for kind in (0, 1, 2):
        ok = server.queue_input(kind, x, y) and ok
        time.sleep(0.06)
    return ok


def _boot(w: G2Witness, ev: Path, witness, run_t0: float) -> int:
    """Boot through run_visible_emu with the witness loop in place of the viewer."""
    import run_visible_emu  # noqa: PLC0415
    import six_tile_witness as SIX  # noqa: PLC0415
    import qemu_slots  # noqa: PLC0415

    def spy(cmd, *a, **k):
        try:
            w.run_dir = cmd[cmd.index('--run-dir') + 1]
            SIX.STATE['run_dir'] = w.run_dir
        except (ValueError, TypeError):
            pass
        return SIX.REAL_POPEN(cmd, *a, **k)

    # default lane env exactly as the six-tile lane sets it (same dict)
    for key, value in {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_DBUS_TRACE': '1', 'NAC_RT_AEC_DEBUG': '1',
        'NAC_RT_DBUS_WATCH': '1',
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal',
        'NAC_RT_HMI_TAIL': '0', 'NAC_RT_DLT': '0',
        'NAC_TILE_MAX_APPS': '2',
        'NAC_RT_SEED_RCT': '1', 'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1',
    }.items():
        os.environ.setdefault(key, value)
    # 2026-12-08 wave: the W1 broker hook and the ONCE/SECS bounds belong to
    # EVERY tile, not only `apps`. The six-boot batch ran with the wrong knob
    # (NAC_RT_AFW_NATIVE) and every tile ended before its first command (see
    # LANE_ENV at the top of this module). setdefault, so an explicit lane
    # override still wins.
    lane = apply_lane_env()
    if lane:
        print('G2 LANE_ENV ' + ' '.join('%s=%s' % kv for kv in
                                        sorted(lane.items())), flush=True)
    if w.tile == 'apps':
        os.environ.setdefault('NAC_RT_APP_SERVICES', '1')
        os.environ.setdefault('NAC_W1_BROKER_HOOK', '1')
    if os.environ.get('SIX_HOME_TRACE', '0') not in ('', '0'):
        os.environ['NAC_HOME_TRACE'] = '1'

    run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    slot = qemu_slots.resolve_slot()
    # Same argv shape as the six-tile lane: the witness function replaces the
    # viewer loop, so on macOS `--headless` skips the AppKit build entirely.
    sys.argv = (['g2-combined', '--mode', 'combined', '--skip-build',
                 '--console-commands', '--tile-router']
                + qemu_slots.lane_args(
                    slot,
                    explicit_ports=os.environ.get('SIX_PORTS'),
                    explicit_names=os.environ.get('SIX_PORT_NAMES'))
                + ['--scale', '1', '--headless'])
    SIX.RUN_T0 = run_t0
    try:
        rc = run_visible_emu.main()
    except SystemExit as exc:  # a CLI/env refusal inside the boot
        print('G2 boot refused: %r' % (exc,), flush=True)
        return w.finish('boot-refused')
    if not w.finished:
        # The boot ended (guest exit, killed QEMU) with no verdict: the report
        # is written anyway, with open/home false and the exit path named.
        # A boot that ended before the witness sent ANYTHING gets the named
        # harness tag (see `early_exit_tag`), never a bare 'guest-exit'.
        tag = early_exit_tag(w.console(), len(w.sent)) or 'guest-exit'
        print('G2 guest exited before a verdict (rc=%r tag=%s)'
              % (rc, tag), flush=True)
        return w.finish(tag)
    return w.rc if rc in (None, 0) else 1


if __name__ == '__main__':
    raise SystemExit(main())

