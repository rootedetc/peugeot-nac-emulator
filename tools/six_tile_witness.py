#!/usr/bin/env python3
"""Six-tile runtime witness for the combined NAC lane.

One QEMU boot; every tile is clicked through the real NACI path, the real
shipped app is started by the host tile router, its real stream is captured,
then the stock HOME input command (ClientBroker sltForceInputNotification 0x20)
returns the carousel and the app is killed before the next tile.

Evidence (default evidence/r25): 00-carousel.png, NN-<tile>-open.png,
NN-<tile>-home.png, per-tile app logs, console logs, summary.json.

This is a witness, not a screenshot generator: PASS requires the router
marker, a real app-stream frame above a tile threshold, the app log's
NAC_RT_STREAM_CONNECTED, and a HOME return proven by a strictly larger counted
`NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` total in the
shipped HMI log after the stock command. Visual review of the PNGs is still
required before claiming a screen is correct.

HOME proof lane (2026-12-07, `notes/home-witness-2026-12-08.md`): the counted
proof is delegated to `tools/home_witness.py`, which pairs every block with a
per-tile token and reads only guest-emitted records (no console substring
sampling), dispatches the stock `0x20` command exactly once per tile, and
requires a fresh carousel frame. `SIX_HOME_WITNESS=0` restores the older
console-sampling rule for comparison runs; the token-based rule is the default
and the only rule that can produce `home=true` from a counted delta.

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402
import home_witness as HW  # noqa: E402
import guest_artifact_export as GA  # noqa: E402
from headless_witness import run_headless_viewer as HEADLESS_LOOP  # noqa: E402
from nac_tile_router import PORTS, whd_center  # noqa: E402
from owner_map_result import owner_map_result  # noqa: E402
from screen_tour_witness import Tour  # noqa: E402
import screen_tour_run as TOUR_RUN  # noqa: E402

TILES = ('media', 'nav', 'settings', 'phone', 'apps', 'drive')
SELECTED = tuple(t for t in os.environ.get('SIX_TILES', ','.join(TILES)).split(',') if t)
BAD = [t for t in SELECTED if t not in TILES]
if BAD:
    raise SystemExit(f'six-tile-witness: unknown tile(s) {BAD}; choose from {TILES}')

EV = Path(os.environ.get('SIX_EVIDENCE', ROOT / 'evidence' / 'r25'))
EV.mkdir(parents=True, exist_ok=True)
STATE: dict = {}
# Monotonic time the QEMU process is spawned (set in main, just before
# run_visible_emu.main()). boot_time_s in the per-run summary is measured from
# here to the guest's own NAC_RT_COMBINED_CAROUSEL_READY marker.
RUN_T0: float | None = None
REAL_POPEN = run_visible_emu.subprocess.Popen
DEADLINE = float(os.environ.get('SIX_DEADLINE', '1800'))
# Stall watchdog (T-APPS-2): witness runs occasionally hang after a tile
# launch with a silent console and no stage progress. Abort early with an
# explicit 'stalled' no-claim label instead of burning the full deadline.
STALL = float(os.environ.get('SIX_STALL', '600'))
APP_WAIT = float(os.environ.get('SIX_APP_WAIT', '260'))
SETTLE = float(os.environ.get('SIX_SETTLE', '5'))
THRESHOLD = {
    'media': 8000, 'nav': 3000, 'settings': 3000,
    'phone': 2000, 'apps': 2000, 'drive': 3000,
}
# The stock HMI's own show trace for the carousel screen. HOME is only proven
# when the counted occurrences of this line in the HMI log are STRICTLY larger
# after the stock HOME input command: the host viewer also sets focus to 'hmi'
# (that is routing, not evidence), so host focus alone must never turn a HOME
# verdict true. See notes/fidelity-2026-11-28.md and notes/apps-2026-11-28.md.
HOME_SHOW_MARKER = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
HOME_GUEST_MARKER = 'NAC_TILE_HOME_GUEST'
HOME_WAIT = float(os.environ.get('SIX_HOME_WAIT', '25'))
# ---- home_witness lane (2026-12-07, notes/home-witness-2026-12-08.md) -------
# The counted HOME proof itself lives in tools/home_witness.py: per-tile token,
# guest-emitted records, one dispatch per tile. This witness drives it.
# SIX_HOME_WITNESS=0 falls back to the pre-2026-12-07 console sampling.
def dispatch_home_once(st, tile, send_cmd):
    counts = st['hw_dispatches']
    HW.assert_single_dispatch(counts.get(tile, 0), tile)
    command = HW.dispatch_command(st['hw_token'], HOME_CMD_CANDIDATES[0])
    # Reserve before I/O, since a failed write may have reached the guest.
    counts[tile] = 1
    send_cmd(command)


def home_witness_off() -> bool:
    """SIX_HOME_WITNESS=0/no/false disables the token-paired HOME proof.

    Unset and empty mean ON (the token rule is the default).
    """
    value = os.environ.get('SIX_HOME_WITNESS')
    if value is None:
        return False
    return value.strip().lower() in ('0', 'no', 'false')
HOME_HW_BASELINE_WAIT = float(os.environ.get('SIX_HOME_BASELINE_WAIT', '60'))
# How long the guest's `HOME_WIT_STAGE_*_OK` marker may take (one re-send).
HW_STAGE_WAIT = float(os.environ.get('SIX_HOME_STAGE_WAIT', '45'))
# A HOME return must render a carousel: these are the minimum non-black pixels
# of the post-HOME HMI frame per tile (the carousel alone measured 129706 in
# apps-run1, a full WHD carousel 466755 in the same run's 00-carousel). The
# margin covers the app stream still being composited for a few frames.
def home_threshold(tile: str) -> int:
    return int(os.environ.get('SIX_HOME_PIXELS_' + tile.upper(),
                              os.environ.get('SIX_HOME_PIXELS', '100000')))
# The carousel's own 320..1600 content region must be non-empty as well.
HOME_CAROUSEL_X0, HOME_CAROUSEL_X1 = 320, 1600


def hw_stage_marker(idx: int) -> str:
    return 'HOME_WIT_STAGE_WIT_OK' if idx == 0 else 'HOME_WIT_STAGE_INJ_OK'


def hw_ready(st, now, send, tile: str) -> bool:
    """Stage the home_witness guest helpers (one send each, bounded re-send).

    Returns True once both `HOME_WIT_STAGE_*_OK` markers are on the console.
    The staging commands carry no token and no record text, so a lost or torn
    staging send can never be mistaken for a block. A staging failure sets
    `st['hw_stage_ok']=False`, and every HOME verdict then fails closed with
    the missing block named.
    """
    st.setdefault('hw_stage_at', {})
    st.setdefault('hw_retried', set())
    for idx in (0, 1):
        key = str(idx)
        if hw_stage_marker(idx) in console():
            continue
        sent = st['hw_stage_at'].get(key)
        if sent is None:
            send(HW.stage_commands()[idx])
            st['hw_stage_at'][key] = now
            return False
        if now - sent < HW_STAGE_WAIT:
            return False
        if idx in st['hw_retried']:
            st['hw_stage_ok'] = False
            st['hw_stage_failed'] = key
            print(f'SIX {tile} home_witness helper stage {key} not confirmed '
                  'twice; HOME proof fails closed', flush=True)
            return True
        st['hw_retried'].add(idx)
        st['hw_stage_at'].pop(key, None)
        return False
    st['hw_stage_ok'] = True
    return True


def hw_count(blocks_) -> int | None:
    """`show_count` of the newest block, or None when absent/garbled."""
    if not blocks_:
        return None
    raw = HW.values(blocks_[-1]).get('show_count')
    try:
        return int(str(raw).strip())
    except (TypeError, ValueError):
        return None


def legacy_hmi_base(st, text: str, now: float, send) -> bool:
    """One tick of the legacy SIX_HMI_BASE_COUNT baseline.

    Only the pre-home_witness path (``SIX_HOME_WITNESS=0``) sends and parses
    this marker. The token-paired proof settles its baseline from its own
    record and never sends the marker, so there is nothing to parse while it
    is active: this function is a no-op then. Returns True when the baseline
    is settled (``st['hmi_base_ok']`` carries the outcome), False while the
    counted marker is still in flight.

    B10 (2026-12-09): the old inline copy of this parsing ran in BOTH modes.
    In home_witness mode ``hmi_base_sent`` was already set but
    ``hmi_base_prev`` was not, so ``len(base_hits) > st.get('hmi_base_prev',
    -1)`` was true for an EMPTY hit list and ``int(base_hits[-1])`` raised
    ``IndexError``. An empty hit list is never fresh, and this marker is not
    parsed at all in witness mode.
    """
    if not home_witness_off():
        return True
    if 'hmi_base_sent' not in st:
        st['hmi_base_prev'] = len(
            re.findall(r'SIX_HMI_BASE_COUNT=(\d+)', text))
        send('echo SIX_HMI_BASE_BEGIN; '
             'echo "SIX_HMI_BASE_COUNT=$('
             '/bin/busybox grep -ac "' + HOME_SHOW_MARKER + '" '
             '/tmp/nac-combined-hmi.log 2>/dev/null)"; '
             'echo SIX_HMI_BASE_END')
        st['hmi_base_sent'] = now
        return False
    base_hits = re.findall(r'SIX_HMI_BASE_COUNT=(\d+)', text)
    # bool(base_hits): no hit is never "fresh", whatever hmi_base_prev holds.
    fresh = bool(base_hits) and len(base_hits) > st.get('hmi_base_prev', -1)
    if fresh:
        st['hmi_base'] = int(base_hits[-1])
        st['hmi_base_ok'] = True
    elif now - st['hmi_base_sent'] < 20:
        return False
    else:
        st['hmi_base'] = None   # no baseline: the proof fails closed
        st['hmi_base_ok'] = False
    st['home_show_baseline'] = st.get('hmi_base') or 0
    return True


def hw_crash_since(dispatch_t, text: str) -> int:
    """`NAC_RT_CRASH sig=` lines printed after the dispatch block.

    The console is cumulative, so the crash window is everything from the
    newest DISPATCH record onward; a crash before it (an earlier tile's app
    aborting) is not charged to this HOME.
    """
    text = text or ''
    marker = '\n' + HW.MARK + ' '
    idx = text.rfind(marker)
    if idx >= 0:
        tail = text[idx:]
        # start after the whole dispatch block when one is present
        end = tail.find(HW.MARK + ' END DISPATCH')
        if end >= 0:
            tail = tail[end:]
        return HW.count_crash_lines(tail)
    return HW.count_crash_lines(text)


def hw_write(tile: str, verdict: dict) -> Path:
    """Write the per-tile machine-checkable verdict and the run accumulator.

    `<NN>-<tile>-home.json` is the D9 artifact for THIS tile;
    `home-verdicts.json` accumulates every tile of the run so far (rewritten,
    never appended, so it can never hold two contradictory copies).
    """
    n = len(list(EV.glob('*-%s-home.json' % tile)))
    path = EV / ('%02d-%s-home.json' % (n + 1, tile))
    path.write_text(json.dumps(verdict, indent=2, sort_keys=True) + '\n')
    acc = EV / 'home-verdicts.json'
    try:
        data = json.loads(acc.read_text())
    except (OSError, ValueError):
        data = {}
    data[tile] = verdict
    acc.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')
    return path


def hmi_frame_stats(server) -> dict:
    """Real pixel stats of the viewer's newest HMI frame (bridge frames only).

    ``frame_t`` is the monotonic time the HMI stream DELIVERED its newest
    complete frame (``StreamState.frame_t``, not ``last_rx``: the bridge also
    sends a 1 Hz NACP ping, so "bytes arrived" cannot order a frame against the
    HOME dispatch). Comparing it with the dispatch time is what makes a stale
    carousel still unable to satisfy the proof. ``carousel`` counts the content
    region (320..1600) only.
    """
    st = getattr(server, '_streams', {}).get('hmi')
    frame = getattr(st, 'latest', None) if st is not None else None
    if frame is None:
        frame = getattr(server, 'latest_frame', None)
        st = None
    if frame is None:
        return {'frame_t': None, 'nonblack': 0, 'carousel': None}
    frame_t = getattr(st, 'frame_t', None) if st is not None else None
    return {'frame_t': frame_t or None,
            'nonblack': nonblack(frame),
            'carousel': region_nonblack(frame, HOME_CAROUSEL_X0,
                                        HOME_CAROUSEL_X1)}


def no_frame_home_guard(st, rec, tile: str, server, now: float) -> dict | None:
    """Fail-closed stage-4 outcome for a tile that never staged a dispatch.

    A tile that timed out (``APP TIMEOUT pixels=0``) with its retries spent
    reaches stage 4 without ever running stage 3: no home_witness token was
    issued and no BASELINE/DISPATCH/VERIFY command was sent. The old code read
    ``st['hw_token']`` there and died with ``KeyError('hw_token')`` (B14,
    L7-B rerun 2026-12-09), turning the real app-timeout no-claim into
    ``tag=exception``.

    This records the explicit no-claim verdict instead: it never invents a
    token, never sends a HOME/VERIFY command and never relaxes a pass rule
    (HOME stays False, with the missing frame/token named). The caller moves
    on to the next tile; `final_tag` labels the run ``app-timeout``.
    ``None`` means the normal HOME sequence applies (a dispatch was staged).
    """
    if 'hw_disp_sent' in st:
        return None
    frame = hmi_frame_stats(server)
    open_ok = open_verdict(
        pixels=rec['pixels'], threshold=rec['threshold'],
        bridge_loaded=rec['bridge_loaded'], gl_swap=rec['gl_swap'],
        capture_skip=rec['capture_skip'], frame=rec.get('frame') or {},
        tile=tile)
    v = HW.no_frame_verdict(tile=tile, pixels=rec['pixels'],
                           threshold=home_threshold(tile), frame=frame,
                           open_ok=open_ok, text=console())
    rec['open'] = open_ok
    v['open'] = open_ok
    info = save(server, f'{st["idx"] + 1:02d}-{tile}-noframe')
    v['frame']['png'] = info.get('png')
    rec['home'] = False
    rec['home_queued'] = False
    rec['home_guest'] = False
    rec['home_proof'] = v['home_proof']
    rec['home_focus'] = getattr(server, 'focus', None)
    rec['home_verdict'] = v
    rec['home_blocks'] = {'baseline': 0, 'dispatch': 0, 'verify': 0,
                          'frame': frame, 'threshold': home_threshold(tile)}
    hw_write(tile, v)
    rec['errors'].append('HOME fail-closed: '
                         + '; '.join(v['fail_closed'])[:400])
    print(f'SIX {tile} home=False home_proof={v["home_proof"]} '
          f'open={open_ok} delta=None frame_nonblack={frame.get("nonblack")} '
          f'carousel={frame.get("carousel")} reasons={v["fail_closed"]} {info}',
          flush=True)
    send_cmd(f'sh /tmp/nac/nac-tile-apps.sh kill {tile} 2>/dev/null; '
             f'echo SIX_KILLED_{tile}')
    st['app_timeout'] = True
    st['idx'] += 1
    st['stage'] = 5
    st['t0'] = now
    return v


def final_tag(st, passed: bool) -> str:
    """The run tag after a normal tile walk.

    A run where a tile never delivered a frame is an ``app-timeout`` no-claim
    (B14), not an anonymous ``final`` failure; a pass is always ``final``.
    """
    if passed:
        return 'final'
    return 'app-timeout' if st.get('app_timeout') else 'final'


# HOME input candidates, in order: 0x24 is the press code of the HMI's own
# registered carousel line (SInputLine(0xf,0,0x24,5,0) -> SOutputLine(0x20));
# 0x20 is the HMI command CCarouselHandler maps to requestShow(HMI_2115).
HOME_CMD_CANDIDATES = ('36', '32')


def home_verdict(*, home_queued: bool, focus_now, guest_home: bool) -> bool:
    """Fail-closed HOME rule.

    ``home_queued`` now means the guest acknowledged the stock HOME input
    command (ClientBroker sltForceInputNotification 0x20, reply=ok), not a
    host-only focus switch. Host focus is still necessary for the viewer to
    show the HMI stream, but it is not evidence. A PASS therefore needs a
    guest-observed show of the stock carousel after the command.
    """
    return bool(home_queued and focus_now == 'hmi' and guest_home)


def home_proof(*, home_queued: bool, focus_now, guest_marker: bool,
               guest_shows: int, baseline: int) -> str:
    if guest_marker:
        return 'guest-marker'
    if guest_shows > baseline:
        return 'guest-hmi-carousel-show'
    if home_queued and focus_now == 'hmi':
        return 'host-focus-only (rejected)'
    return 'none'


def open_verdict(*, pixels: int, threshold: int, bridge_loaded: bool,
                 gl_swap: bool, capture_skip: bool, frame: dict, tile: str) -> bool:
    """A tile is OPEN only with a real app-stream frame from a GL swap.

    The markers are produced inside the shipped process by the preloaded
    bridge (NAC_RT_BRIDGE_LOADED, eglSwapBuffers -> NAC_RT_GLDIAG), so a
    host-drawn page or a pre-rendered PNG cannot satisfy them.
    """
    frame = frame or {}
    return bool(pixels >= threshold and bridge_loaded and gl_swap
                and not capture_skip
                and frame.get('w') == 1920 and frame.get('h') == 720
                and frame.get('stream') == tile
                and frame.get('sha256'))


def app_log_marker_dump_command(tile: str) -> str:
    """ONE extra.cmd that dumps the bounded app-log facts for one tile.

    The marker counts are read from the WHOLE app log (``grep -c``), never
    from a fixed tail window: the 2026-12-09 L5 run scanned the last 60 lines
    and lost ``NAC_RT_BRIDGE_LOADED`` behind later ``NAC_RT_GLDIAG swap#``
    lines. The tail below is bounded context for the evidence only.
    """
    log = f'/tmp/nac-tile-apps/{tile}.log'
    return (f'echo SIX_LOG_{tile}; /bin/busybox grep -aE '
            f'"NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#" {log} 2>/dev/null | tail -6; '
            f'tail -400 {log}; '
            f'echo SIX_LOG_END_{tile}; '
            f'echo SIX_MARK_{tile} '
            f'bridge=$(/bin/busybox grep -ac NAC_RT_BRIDGE_LOADED {log} 2>/dev/null) '
            f'gl=$(/bin/busybox grep -ac "NAC_RT_GLDIAG swap#" {log} 2>/dev/null) '
            f'skip=$(/bin/busybox grep -ac NAC_RT_CAPTURE_SKIP {log} 2>/dev/null)')


def app_log_marker_counts(console_text: str, tile: str) -> dict | None:
    """The whole-log marker counts dumped for one tile, or None.

    Fail-closed: a missing or garbled SIX_MARK line yields None and the
    caller keeps its default (False) instead of inferring a marker from
    pixels alone. Counts, not a tail, so a marker can never be evicted.
    """
    matches = re.findall(
        rf'^SIX_MARK_{re.escape(tile)} bridge=(\d+) gl=(\d+) skip=(\d+)$',
        console_text, re.M)
    if not matches:
        return None
    bridge, gl, skip = matches[-1]
    return {'bridge_loaded': int(bridge) > 0, 'gl_swap': int(gl) > 0,
            'capture_skip': int(skip) > 0}


# ---- attested marker facts from the run's own app-log export ---------------
# The in-run whole-log read rides the single-slot serial mailbox. When that
# command is lost, check_tile can only see the bounded ``tail -400`` block. The
# nav det run 2026-12-16 showed the consequence: nav.log wrote
# ``NAC_RT_BRIDGE_LOADED`` and ``NAC_RT_STREAM_CONNECTED=10.0.2.2:5557`` on
# lines 1-4 of 589, the marker dump never ran (the console echoed
# ``... timeout n`` with the tile name interleaved and no ``SIX_MARK_nav``),
# the tail block had evicted both lines, and the summary recorded
# bridge_loaded=false / connected=false for a log that attested both.
#
# The finish dump streams the WHOLE guest app log framed with file_bytes /
# sha256 / status=ok (tools/guest_artifact_export.py). That frame - produced
# from THIS run's console, one name per tile source - is the earliest point
# the same boot attests those bytes, so the facts are merged right after the
# export and before summary.json is written. The patterns accept only the
# bridge's own emitted lines (emulator-rt/guest-src/nac_stream_bridge.c), never
# a command echo, a viewer composite or another run's file: the on-disk bytes
# are re-hashed and must equal the frame's sha256, size and source tile.
APP_LOG_MARKER_PATTERNS = {
    'bridge_loaded': re.compile(r'^NAC_RT_BRIDGE_LOADED\r?$', re.M),
    'stream_connected': re.compile(
        r'^NAC_RT_STREAM_CONNECTED=(?:\d{1,3}\.){3}\d{1,3}:\d+\r?$', re.M),
    # same full in-process line tools/frame_provenance.py accepts: a
    # prefixed viewer/command echo never matches the ``^`` anchor
    'gl_swap': re.compile(
        r'^NAC_RT_GLDIAG swap#\d+ draw_fb=\d+ read_fb=\d+ exposed=\d+ '
        r'renderer=\S+\r?$', re.M),
    'capture_skip': re.compile(r'^NAC_RT_CAPTURE_SKIP ', re.M),
}


def exported_marker_facts(manifest: dict, tile: str, evidence_dir) -> dict:
    """Whole-log marker counts from this run's attested app-log export.

    Fail-closed: only a frame that GA verified (status=exported, not
    truncated) whose on-disk bytes still hash to the frame's sha256, whose
    size matches and whose guest source is ``/tmp/nac-tile-apps/<tile>.log``
    yields counts. Everything else returns a named status and no facts, so a
    caller can record why nothing was merged instead of guessing.
    """
    out: dict = {'tile': tile, 'source': 'exported-app-log'}
    files = ((manifest or {}).get('app_logs') or {}).get('files') or {}
    entry = files.get(f'{tile}.log')
    if not entry:
        out['status'] = 'no-data'
        out['reason'] = 'this run export has no app-log entry for the tile'
        return out
    out['frame'] = {k: entry.get(k) for k in (
        'status', 'source', 'file_bytes', 'bytes', 'truncated', 'sha256',
        'chunks')}
    if entry.get('status') != 'exported':
        out['status'] = str(entry.get('status') or 'not-exported')
        out['reason'] = 'app log was not exported (%s)' % out['status']
        return out
    if entry.get('truncated'):
        out['status'] = 'truncated'
        out['reason'] = ('export kept only the tail; the load/connect lines '
                         'may have been cut, so no marker is claimed')
        return out
    source = str(entry.get('source') or '')
    if source != f'/tmp/nac-tile-apps/{tile}.log':
        out['status'] = 'source-mismatch'
        out['reason'] = 'guest source is not the tile app log: %r' % source
        return out
    try:
        want = Path(evidence_dir).resolve() / 'app-logs' / f'{tile}.log'
        path = Path(str(entry.get('path') or '')).resolve()
    except (OSError, RuntimeError) as exc:
        out['status'] = 'bad-path'
        out['reason'] = repr(exc)
        return out
    if path != want:
        out['status'] = 'path-outside-evidence'
        out['reason'] = 'export path %s is not %s' % (path, want)
        return out
    try:
        data = path.read_bytes()
    except OSError as exc:
        out['status'] = 'unreadable'
        out['reason'] = repr(exc)
        return out
    got = hashlib.sha256(data).hexdigest()
    if (got != entry.get('sha256') or len(data) != entry.get('bytes')
            or len(data) != entry.get('file_bytes')):
        out['status'] = 'hash-mismatch'
        out['reason'] = ('on-disk bytes do not match the frame attestation '
                         '(sha256=%s bytes=%d)' % (got, len(data)))
        return out
    text = data.decode('utf-8', 'replace')
    out['status'] = 'attested'
    out['sha256'] = got
    out['file_bytes'] = len(data)
    out['counts'] = {key: len(rx.findall(text))
                     for key, rx in APP_LOG_MARKER_PATTERNS.items()}
    return out


def merge_exported_marker_facts(st: dict, manifest: dict, evidence_dir) -> None:
    """Merge attested marker facts into the per-tile records.

    Only the four marker booleans move (and only False -> True), plus the
    contradicted ``no stream connect marker`` error string, which is removed
    and recorded under the facts. pixels, frame, open_verdict inputs and the
    HOME fields are deliberately untouched: a log line is provenance for the
    bridge, never proof that the shipped UI drew a Nav frame (G8), and a
    viewer composite cannot reach this path because the export is the guest
    app's own /tmp/nac-tile-apps/<tile>.log, re-hashed here.
    """
    for tile in SELECTED:
        rec = (st.get('tiles') or {}).get(tile)
        if not isinstance(rec, dict):
            # SELECTED is fixed at import time from SIX_TILES, so a state built
            # for a narrower selection (a reused module, a partial summary, a
            # single-tile rerun) has no record for every selected tile. That is
            # not an error and nothing is claimed for the missing tile: skip it
            # explicitly instead of aborting the whole merge with a KeyError.
            print('SIX %s exported marker facts not merged: no-tile-record '
                  '(summary has no record for this tile)' % tile, flush=True)
            continue
        facts = exported_marker_facts(manifest, tile, evidence_dir)
        rec['marker_facts'] = facts
        if facts.get('status') != 'attested':
            print('SIX %s exported marker facts not merged: %s (%s)'
                  % (tile, facts.get('status'), facts.get('reason', '-')),
                  flush=True)
            continue
        counts = facts['counts']
        merged = {}
        for key in ('bridge_loaded', 'gl_swap', 'capture_skip'):
            if counts.get(key) and not rec.get(key):
                rec[key] = True
                merged[key] = counts[key]
        if counts.get('stream_connected') and not rec.get('connected'):
            rec['connected'] = True
            merged['connected'] = counts['stream_connected']
        facts['merged'] = merged
        if rec.get('connected'):
            stale = [e for e in rec['errors'] if e == 'no stream connect marker']
            if stale:
                rec['errors'] = [e for e in rec['errors']
                                 if e != 'no stream connect marker']
                facts['errors_reconciled'] = stale
        print('SIX %s exported marker facts status=attested merged=%s '
              'sha256=%s' % (tile, json.dumps(merged, sort_keys=True),
                             facts['sha256']), flush=True)


def console_block(text: str, start: str, end: str) -> str:
    """The newest `<start> ... <end>` block in the serial console, or ''."""
    if start not in text:
        return ''
    return text.rsplit(start, 1)[-1].split(end, 1)[0]


def console() -> str:
    d = STATE.get('run_dir')
    try:
        return (Path(d) / 'console.log').read_text(errors='replace') if d else ''
    except OSError:
        return ''


def phone_knob_problems(block: str, want_mode: str) -> list[str]:
    """Named reasons the phone fixture knobs did not reach the guest.

    Reads the guest's own `PRE_PHONE_DIAG` dump (the diag switch file the
    launcher will read). Empty list = the run may proceed. Reuses the marker
    vocabulary of tools/phone_preflight.py so the offline classifier and the
    live gate cannot drift.
    """
    import phone_preflight as PP
    problems: list[str] = []
    seen: dict[str, str] = {}
    for line in block.splitlines():
        line = line.strip()
        if line.startswith('PRE_PHONE_DIAG=nofile'):
            problems.append('diag switch file absent in the guest '
                            '(/tmp/nac-tile-diag.env)')
            continue
        if '=' not in line or not line.startswith(('NAC_TILE_PHONE', 'NAC_PHONE_MOCK')):
            continue
        name, _, value = line.partition('=')
        seen[name] = value
    for name in PP.EXPECTED:
        if name not in seen:
            problems.append(f'{name} absent from the guest diag file')
    if seen.get('NAC_TILE_PHONE_MODE') not in (None, want_mode):
        problems.append('NAC_TILE_PHONE_MODE=%s in the guest, asked %s'
                        % (seen['NAC_TILE_PHONE_MODE'], want_mode))
    return problems


def send_cmd(text: str) -> None:
    d = STATE.get('run_dir')
    if d:
        target = Path(d) / 'extra.cmd'
        staged = Path(d) / ('extra.cmd.new.%d' % os.getpid())
        staged.write_text(text + '\n')
        os.replace(staged, target)
        # The guest mailbox is a SINGLE slot: qemu_rt3.py reads extra.cmd
        # wholesale, and two sends inside one poll window lose the first.
        # nav run4 lost its whole evidence dump that way (the console shows
        # `sh /tmp/nac/nac-evidence.sh nav nav` echoed but none of its
        # output blocks: no SIX_LOG_nav, no SIX_NAV_HOLDER, no SIX_NAV_FDT).
        # Remember what should come back so the caller can re-stage it once.
        PENDING_CMD['text'] = text
        PENDING_CMD['sent'] = time.time()
        PENDING_CMD['retried'] = False


PENDING_CMD = {'text': None, 'sent': 0.0, 'retried': False}


def _cmd_echo_key(text: str) -> str:
    """A substring of the command that the guest shell echoes back verbatim.

    The guest echoes the delivered line (run4: the interleaved `echo SIX_DIAG;
    for p in $(/bin/busybox pidof …` text), so a distinctive tail is enough.
    Short commands that carry no unique word return '' and are never retried.
    """
    for token in reversed(text.replace('\n', ' ').split()):
        cleaned = token.strip(';"\'`')
        if len(cleaned) >= 8 and cleaned.isascii():
            return cleaned
    return ''


def retry_lost_cmd(console_text: str, window: float = 12.0) -> bool:
    """Re-stage the last send_cmd ONCE if the guest never echoed it.

    Returns True when a retry was staged. Caller prints the marker; this
    function only acts on evidence (the echo is absent) and never invents one.
    """
    text = PENDING_CMD.get('text')
    if not text or PENDING_CMD.get('retried'):
        return False
    if time.time() - PENDING_CMD.get('sent', 0.0) < window:
        return False
    key = _cmd_echo_key(text)
    if not key:
        return False
    if key in console_text:
        PENDING_CMD['text'] = None
        return False
    d = STATE.get('run_dir')
    if not d:
        return False
    PENDING_CMD['retried'] = True
    PENDING_CMD['sent'] = time.time()
    target = Path(d) / 'extra.cmd'
    staged = Path(d) / ('extra.cmd.new.%d' % os.getpid())
    staged.write_text(text + '\n')
    os.replace(staged, target)
    return True


def dump_console(tag: str) -> None:
    d = STATE.get('run_dir')
    if d:
        try:
            shutil.copy(Path(d) / 'console.log', EV / f'console-{tag}.log')
        except OSError:
            pass


def finish_artifact_options() -> dict:
    """The media-DB knobs of the current lane, for the finish collector."""
    return {
        'media_db_enabled': os.environ.get('NAC_TILE_MEDIA_DB_EXPORT') == '1',
        'media_db_name': ((os.environ.get('NAC_TILE_MMS_INDEX_UUID')
                           or 'jukebox') + '.db'),
    }


# ---- app-log export tile selection (B20) -----------------------------------
# The finish dump used to send `nac-evidence.sh finish` with the current tile
# or a hardcoded 'apps' fallback. Once the single-tile loop had advanced,
# current() was None, so the B19 app-log export globbed
# /tmp/nac-tile-apps/apps.log even though the boot had run, e.g., drive (L4
# drive run3b): drive.log was never exported and a 0-line grep was not a
# negative. The tile that really ran is tracked in st['app_log_tile'];
# SIX_APP_LOG_TILE (forwarded verbatim by qemu_rt3.py) is an explicit override
# that wins EVEN WHEN EMPTY - it then records an explicit no-tile absence,
# never another tile's log.
def app_log_tiles(st, env=None) -> list:
    """The tile(s) whose app logs this finish must export; never a fallback."""
    src = os.environ if env is None else env
    if 'SIX_APP_LOG_TILE' in src:
        raw = src.get('SIX_APP_LOG_TILE') or ''
        return [t for t in (p.strip() for p in re.split(r'[,\s]+', raw)) if t]
    tile = st.get('app_log_tile')
    return [tile] if tile else []


def app_log_dump_command(mode: str, tiles) -> str:
    """The short guest command that exports ``tiles``' app logs.

    SIX_APP_LOG_TILES is an inline argument, not a lane knob: it carries the
    exact list (possibly empty), so the guest can tell "no tile" from "unset"
    and records the former as an absent group. The primary tile (last one)
    stays the argument for the other dump sections; with no tile it is
    ``unknown`` - never a hardcoded ``apps``.
    """
    tiles = [str(t) for t in tiles if str(t)]
    primary = tiles[-1] if tiles else 'unknown'
    return ('SIX_APP_LOG_TILES=%s sh /tmp/nac/nac-evidence.sh %s %s'
            % (shlex.quote(','.join(tiles)), mode, shlex.quote(primary)))


def collect_guest_artifacts(text: str, evidence_dir, **kw) -> dict:
    """Reassemble guest logs/Media DB from the console; never raises.

    Guest /tmp files (the phone/wifi/profile mock logs and the jukebox DB) are
    only reachable over the serial console.  The finish dump streams them
    framed; this writes the verified ones into the evidence dir.  A missing or
    unverified frame is recorded as absent/no-data - no file and no row count
    is ever invented - and an export failure is printed, never allowed to mask
    the run verdict.  B19 adds the full per-tile app logs on the same channel
    (``<evidence>/app-logs/``, 4 MiB cap per file, tail-preserving).
    """
    try:
        opts = finish_artifact_options()
        opts.update(kw)
        manifest = GA.collect_finish_artifacts(text, evidence_dir, **opts)
        print('SIX GUEST_ARTIFACTS ' + json.dumps(
            {k: manifest.get(k) for k in ('guest_logs', 'app_logs',
                                          'media_db') if k in manifest},
            sort_keys=True), flush=True)
        return manifest
    except Exception as exc:  # noqa: BLE001 - evidence must never mask a verdict
        print('SIX guest artifact export failed: %r' % (exc,), flush=True)
        return {}


def guest_logs_dump(send, console_text, evidence_dir, *, poll_child=None,
                    tiles=(), **kw) -> dict:
    """One bounded guest round-trip that surfaces the /tmp mock logs.

    Used by witnesses that do not run nac-evidence.sh's full `finish` dump
    (the combined g2 witness).  Sends the short `logs` mode, waits for its
    SIX_LOGS_DONE ack, re-sends once, then collects whatever the console really
    carries.  No ack is not an error: the manifest then says no-data, never a
    fabricated file.  The send is skipped when the guest is already gone.

    ``tiles`` is EVERY tile this boot ran: all of their app logs are exported
    in the one round trip.  An empty list is sent as an explicit empty list
    (the guest records a no-tile absence), never as another tile's log.
    """
    def wait_done(timeout: float) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if 'SIX_LOGS_DONE' in (console_text() or ''):
                return True
            time.sleep(0.5)
        return 'SIX_LOGS_DONE' in (console_text() or '')

    text = console_text() or ''
    alive = poll_child is not None and poll_child() is None
    if 'SIX_LOGS_DONE' not in text and alive:
        command = app_log_dump_command('logs', tiles)
        send(command)
        if (not wait_done(float(os.environ.get('SIX_LOGS_WAIT', '20')))
                and poll_child() is None):
            send(command)
            wait_done(float(os.environ.get('SIX_LOGS_RETRY_WAIT', '10')))
    return collect_guest_artifacts(console_text() or '', evidence_dir, **kw)


def nonblack(frame) -> int:
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def region_nonblack(frame, x0: int, x1: int) -> int:
    if frame is None:
        return 0
    p, w = frame.pixels, frame.width
    n = 0
    for y in range(frame.height):
        row = y * w * 3
        for x in range(x0, x1):
            i = row + x * 3
            if p[i] or p[i + 1] or p[i + 2]:
                n += 1
    return n


def save(server, name: str) -> dict:
    f = server.latest_frame
    if f is None:
        return {'nonblack': 0}
    server.save_png(EV / f'{name}.png')
    (EV / f'{name}.ppm').write_bytes(f.ppm())
    return {'nonblack': nonblack(f), 'w': f.width, 'h': f.height,
            'left': region_nonblack(f, 0, 320),
            'right': region_nonblack(f, 1600, 1920),
            # Machine-checkable pixel provenance for tools/full_os_witness.py:
            # the exact stream/sequence and a hash of the raw RGB bytes that
            # produced this PNG. A still captured by any other path cannot
            # reproduce these fields.
            'stream': getattr(server, 'focus', None) or 'hmi',
            'sequence': f.sequence,
            'sha256': hashlib.sha256(f.pixels).hexdigest(),
            'png': str(EV / f'{name}.png'),
            'ppm': str(EV / f'{name}.ppm')}


def click(server, x: int, y: int) -> bool:
    ok = True
    for kind in (0, 1, 2):
        ok = server.queue_input(kind, x, y) and ok
        time.sleep(0.06)
    return ok


def tab_probe(server, tile: str, st: dict, rec: dict) -> None:
    """W89 opt-in sub-panel click probe (default off, evidence only).

    SIX_TAB_CLICKS="x,y;x,y;..." queues real NACI input bursts at each
    coordinate on the focused tile stream (centre x-zones route to the focused
    app), saving a PNG before the first click and after each click, and
    recording the nonblack delta vs the tile's open frame. Written for the
    DRIVE_3515 TabView tabs (coordinates calibrated from the rendered W88
    run B frame: tab centres x~670/1040/1420, y~670). It never changes a
    verdict rule; a click that produces no frame delta is recorded as such.
    """
    raw = os.environ.get('SIX_TAB_CLICKS') or ''
    points = []
    for part in raw.split(';'):
        part = part.strip()
        if not part:
            continue
        try:
            xs, ys = part.split(',')
            points.append((int(xs), int(ys)))
        except ValueError:
            print(f'SIX {tile} tab probe: bad coordinate {part!r}', flush=True)
            return
    if not points:
        return
    base = (rec.get('frame') or {}).get('nonblack', 0)
    delay = float(os.environ.get('SIX_TAB_CLICK_DELAY', '2.0'))
    save(server, f'{st["idx"] + 1:02d}-{tile}-tab0-before')
    results = []
    for n, (x, y) in enumerate(points, 1):
        ok = click(server, x, y)
        time.sleep(delay)
        info = save(server, f'{st["idx"] + 1:02d}-{tile}-tab{n}-after-{x}-{y}')
        nonblack = info.get('nonblack', 0)
        delta = nonblack - base
        results.append({'xy': [x, y], 'queued': bool(ok),
                        'nonblack': nonblack, 'delta_vs_open': delta,
                        'png': info.get('png')})
        print(f'SIX {tile} tab click #{n} xy=({x},{y}) queued={ok} '
              f'nonblack={nonblack} delta_vs_open={delta}', flush=True)
    rec['tab_clicks'] = results


# ---- per-app screen tour (notes/screen-tour-2026-12-08.md) ----------------
# SIX_TOUR_APP=<app> turns one boot into "open every reachable screen of this
# app" (tools/screen_tour_run.py). The plan comes from the committed
# tools/screen_tour_plan.json; every click is real NACI input at coordinates
# calibrated from the shipped QML. Every screen gets one verdict; the summary
# is `screen-tour-<app>.json` in the evidence dir and is fail-closed.
TOUR_SEND: dict = {'request': None, 'answer': None, 'sent_at': 0.0}


def tour_app() -> str:
    return (os.environ.get('SIX_TOUR_APP') or '').strip()


def tour_plan_path() -> Path:
    return Path(os.environ.get('SIX_TOUR_PLAN')
                or (ROOT / 'tools' / 'screen_tour_plan.json'))


def build_app_tour(app: str, tile: str):
    """Steps for ``app`` from the committed plan; fail closed when empty."""
    plan = json.loads(tour_plan_path().read_text())
    manifest = json.loads((ROOT / 'tools' / 'screen_tour_manifest.json').read_text())
    app_plan = (plan.get('apps') or {}).get(app)
    if not app_plan:
        raise ValueError(f'SIX_TOUR_APP={app}: app missing from the tour plan')
    if app_plan.get('stream') != tile:
        raise ValueError(f'SIX_TOUR_APP={app}: plan stream {app_plan.get("stream")!r} '
                         f'does not match the booted tile {tile!r}')
    steps = TOUR_RUN.steps_from_plan(app_plan, manifest)
    if not steps['root']:
        raise ValueError(f'SIX_TOUR_APP={app}: no tile root in the plan')
    return steps, app_plan


class AppTourAsk:
    """Token-paired non-blocking guest reads for screen_tour_run.AppTour.

    ``ask(kind, argument)`` returns an answer only when THIS witness's token
    block came back complete on the guest console; otherwise ``None`` and the
    caller keeps ticking. Each command is echoed as an unparsable line
    (``echo TOURAPP...``), so a console echo can never be read as output.
    """

    def __init__(self, send_cmd, console):
        self.send = send_cmd
        self.console = console
        self.outstanding = None
        self.seq = 0

    def __call__(self, kind, argument):
        if self.outstanding is not None:
            token, _kind = self.outstanding
            block = re.search(rf'^{token}\n(.*?)^{token}_END$',
                              self.console(), re.M | re.S)
            if block:
                self.outstanding = None
                return block[1]
            return None
        self.seq += 1
        token = f'TOURAPP_{kind}_{os.getpid()}_{self.seq}'
        if kind == 'lines':
            command = f'wc -l < {argument} 2>/dev/null'
        else:
            path, first = argument
            command = (f'tail -n +{first} {path} 2>/dev/null '
                       '| grep -aE "^NAC_HMI_TRACE requestShow|^NAC_TOUR_GL_FRAME" '
                       '| tail -60')
        self.send(f'echo {token}; {command}; echo {token}_END')
        self.outstanding = (token, kind)
        return None


def app_tour_capture(evidence, step, frame, index):
    """Write the step's PPM + PNG and return what was really saved.

    ``png`` is set only when a non-empty PNG exists AND the saved PPM's RGB
    bytes re-hash to the in-memory frame, so the verdict cannot pass on a
    capture that was not written.
    """
    dest = Path(evidence) / f'{index:02d}-{Path(step.screen).stem}'
    dest.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(frame.pixels).hexdigest()
    ppm = dest / 'screen.ppm'
    ppm.write_bytes(frame.ppm())
    saved = TOUR_RUN.ppm_sha256(ppm)
    record = {'dir': dest.name, 'sha256': sha, 'sequence': frame.sequence,
              'nonblack': TOUR_RUN.nonblack(frame.pixels),
              'ppm_sha256': saved[2] if saved else None,
              'png': None}
    if saved and saved[2] == sha:
        try:
            from rt_viewer import save_png
            save_png(frame, dest / 'screen.png')
            if (dest / 'screen.png').is_file() and (dest / 'screen.png').stat().st_size:
                record['png'] = 'screen.png'
        except Exception as exc:  # noqa: BLE001 - a missing PNG is no-claim
            record['detail'] = f'png write failed: {exc!r}'
    else:
        record['detail'] = 'saved PPM does not re-hash to the captured frame'
    (dest / 'screen.json').write_text(json.dumps(record, indent=2) + '\n')
    return record



def witness(server, binary, *, scale, snapshot_path, poll_child):
    del binary, scale, snapshot_path
    st = {
        'start': None, 'stage': 0, 't0': 0.0, 'idx': 0,
        'tiles': {t: {'attempted': False, 'clicked': False, 'open': False,
                      'home': False, 'pixels': 0, 'threshold': THRESHOLD[t],
                      'queued': False, 'launched': False, 'connected': False,
                      'connected_frame': False, 'retries': 0,
                      'home_queued': False, 'home_focus': None,
                      'home_seen': False, 'home_guest': False,
                      'home_proof': 'none',
                      'bridge_loaded': False, 'gl_swap': False,
                      'capture_skip': False, 'frame': None,
                      'app_log_markers': 'unread', 'marker_facts': None,
                      'attempt_errors': [],
                      'app_log': '', 'errors': []} for t in SELECTED},
        'pass': False,
    }
    st['hw_dispatches'] = {}
    total = len(SELECTED)
    tour_path = os.environ.get('SIX_SCREEN_TOUR')
    tour = None
    if tour_path:
        path = json.loads(Path(tour_path).read_text())
        if len(SELECTED) != 1 or not path or any(row['stream'] != SELECTED[0] for row, _ in path):
            raise ValueError('screen tour requires one matching app stream')
        tour = Tour(path, EV, THRESHOLD[SELECTED[0]], click, send_cmd)
    # Per-app screen tour: one boot, every reachable screen of SIX_TOUR_APP.
    app_tour = None
    app_tour_plan = None
    if tour_app():
        if len(SELECTED) != 1:
            raise ValueError('SIX_TOUR_APP requires exactly one SIX_TILES entry')
        if tour is not None:
            raise ValueError('SIX_TOUR_APP and SIX_SCREEN_TOUR are exclusive')
        app_tour_plan, app_tour_meta = build_app_tour(tour_app(), SELECTED[0])
        st['app_tour_state'] = {'app': tour_app(), 'tile': SELECTED[0],
                                'meta': {k: v for k, v in app_tour_meta.items()
                                         if k in ('stream', 'binary', 'roots', 'counts')}}
        st['app_tour_plan'] = app_tour_plan
        st['app_tour_steps'] = list(app_tour_plan['steps'])
        st['app_tour_skipped'] = list(app_tour_plan['skipped'])

    def current():
        return SELECTED[st['idx']] if st['idx'] < total else None

    def finish(tag: str, ok: bool) -> int:
        if st.get('finished'):
            return 0 if st.get('pass') else 1
        st['finished'] = True
        st['pass'] = bool(ok)
        dump_console(tag)
        save(server, 'zz-final')
        dump_before = console().count('SIX_DONE')
        # The tile(s) that really ran - never the old hardcoded 'apps' fallback
        # (B20: after the single-tile loop current() is None and the app-log
        # export globbed apps.log although the boot ran drive).
        dump_cmd = app_log_dump_command('finish', app_log_tiles(st))
        try:
            send_cmd(dump_cmd)
            # Ack-based: one re-send if the guest did not finish the dump within
            # the wait (a 288 s boot still had the shell busy in apps-m19).
            time.sleep(float(os.environ.get('SIX_DUMP_WAIT', '25')))
            if console().count('SIX_DONE') <= dump_before:
                send_cmd(dump_cmd)
                time.sleep(float(os.environ.get('SIX_DUMP_RETRY_WAIT', '15')))
        except OSError as exc:  # noqa: BLE001 - dead guest/run dir
            print(f'SIX evidence dump skipped: {exc!r}', flush=True)
        dump_console(tag + '-end')
        # The finish dump above also streamed the guest /tmp mock logs and the
        # Media DB frame; write the verified files next to the console copy.
        manifest = collect_guest_artifacts(console(), EV)
        # G6 (Internet/apps tile + NAC_WIFI_MOCK=1): write the fail-closed
        # internet-verdict.json from THIS evidence dir's own console copy, so
        # tools/acceptance_aggregate.py's g6 lane always finds a verdict file
        # beside the summary. Fail-closed judge; it never changes this run's
        # pass flag, and SIX_INTERNET_VERDICT=0 opts out.
        if ('apps' in SELECTED
                and os.environ.get('NAC_WIFI_MOCK') == '1'
                and os.environ.get('SIX_INTERNET_VERDICT', '1').strip().lower()
                not in ('0', 'no', 'false')):
            try:
                import internet_verdict as IV
                verdict = IV.judge(EV, console_name='console-%s-end.log' % tag)
                (EV / IV.VERDICT_NAME).write_text(
                    json.dumps(verdict, indent=2, sort_keys=True) + '\n')
                print('SIX_INTERNET_VERDICT '
                      + json.dumps(verdict, sort_keys=True), flush=True)
            except Exception as exc:  # noqa: BLE001 - a verdict gap never masks the run
                print('SIX internet verdict failed: %r' % (exc,), flush=True)
        # Earliest point this boot attests whole app-log bytes: the framed
        # export just written. Merge the marker facts it proves into the tile
        # records BEFORE summary.json is built, so a lost serial marker dump
        # can no longer publish bridge_loaded=false/connected=false for a log
        # that says otherwise. Frame/HOME verdicts are not recomputed here.
        merge_exported_marker_facts(st, manifest, EV)
        rcu_stall = 'rcu_preempt detected stalls on CPUs/tasks:' in console()
        # Fail closed on any emulator-drawn page: the payload page
        # (NAC_RT_PAYLOAD_MENU) and the WHD shell sidebars are bridge-rendered
        # diagnostics, never acceptable as infotainment-screen evidence (G8).
        con_all = console()
        drawn_page = ('NAC_PAYLOAD_MENU_ENABLED' in con_all
                      or 'NAC_RT_WHDSHELL_REQUEST=1' in con_all
                      or 'PORTAL_MENU' in con_all)
        if drawn_page:
            ok = False
        if tour is not None:
            ok = ok and not tour.error and len(tour.results) == len(tour.path)
        summary = {'tiles': SELECTED, 'pass': ok,
                   'drawn_page': drawn_page,
                   'no_claim': not ok and (tag in ('stalled', 'no-master',
                                                   'owner-map-refused',
                                                   'phone-knob-missing',
                                                   'app-timeout')
                                           or rcu_stall),
                   'rcu_stall': rcu_stall,
                   'smp': os.environ.get('NAC_RT_SMP') or '1',
                   'tcg_thread': os.environ.get('NAC_RT_TCG_THREAD') or 'multi',
                   'detail': {t: {k: st['tiles'][t][k] for k in (
                       'open', 'home', 'pixels', 'threshold', 'queued',
                       'launched', 'connected', 'connected_frame', 'retries',
                       'home_queued', 'home_focus', 'home_seen', 'home_guest',
                       'home_proof', 'bridge_loaded', 'gl_swap', 'capture_skip',
                       'app_log_markers', 'marker_facts',
                       'frame', 'attempt_errors', 'errors')} for t in SELECTED},
                   'evidence': str(EV), 'vehicle_tested': False,
                   'installable': False,
                   # the verdict tag itself, so a reader (and the one-shot
                   # boot retry below) never has to infer it from proxies
                   'tag': tag,
                   'finished': time.strftime('%Y-%m-%dT%H:%M:%S')}
        if st.get('owner_map_ready') is not None:
            summary['owner_map'] = {
                'ready': bool(st.get('owner_map_ready')),
                'refused': bool(st.get('owner_map_refused')),
                'manifest_sha256': st.get('owner_map_manifest_sha256'),
            }
        if st.get('preflight'):
            summary['preflight'] = st['preflight'][-2000:]
        if st.get('phone_knobs') is not None:
            summary['phone_knobs'] = st['phone_knobs']
        if st.get('media_open_trigger'):
            # The open-trigger discriminator verdict (notes/
            # media-open-trigger-run-2026-12-07.md). Recorded alongside the
            # tile verdicts; it never turns a tile OPEN into a row claim.
            summary['media_open_trigger'] = st['media_open_trigger']
        if tour is not None:
            summary['screen_tour'] = {'captured': tour.results,
                                      'requested': [row['qml'] for row, _ in tour.path],
                                      'error': tour.error or (None if ok else tag)}
        if tour_app():
            # Per-app tour verdict (notes/screen-tour-2026-12-08.md). Recorded
            # whether or not it finished: an unfinished walk keeps its partial
            # verdicts and the remaining steps are not_attempted, never skipped.
            result = st.get('app_tour_result')
            if result is None:
                walker = st.get('walker')
                done = walker.results if walker is not None else []
                todo = (walker.steps[len(done):] if walker is not None else [])
                skipped = [dict(entry, ticket='T-TOUR-SCREENID')
                           for entry in st.get('app_tour_skipped', ())]
                result = TOUR_RUN.summarise(tour_app(), done, skipped,
                                            st.get('app_tour_plan') or {})
                for step in todo:
                    result['screens'].append({
                        'screen': step.screen, 'title': step.title,
                        'level': step.level, 'status': 'no_claim',
                        'verdict': 'not_attempted',
                        'reason': f'run ended before this step ({tag})'})
                    result['counts']['not_attempted'] += 1
                result['pass'] = False
                result['incomplete'] = True
                TOUR_RUN.write_summary(EV / f'screen-tour-{tour_app()}.json',
                                       result)
            summary['app_tour'] = result
            # D9: an app tour that did not open every planned screen never
            # passes, whatever the tile/HOME verdict says.
            ok = bool(ok and result.get('pass'))
        # ---- home_witness run verdict (D9 wording, nav separate) -----------
        if not home_witness_off():
            per = {t: st['tiles'][t].get('home_verdict') for t in SELECTED}
            hw = HW.summary_verdict(per, tiles=SELECTED)
            # a run that could not even stage its helpers says so explicitly
            if not st.get('hw_stage_ok', False):
                for row in hw['tiles'].values():
                    if row.get('verdict') == 'pass':
                        row['verdict'] = 'no-claim'
                        row.setdefault('fail_closed', []).append(
                            'home_witness helpers not staged')
                hw['pass'] = False
                hw['helper_stage_failed'] = st.get('hw_stage_failed')
            hw['token'] = st.get('hw_token')
            hw['witness_dispatches_total'] = sum(st['hw_dispatches'].values())
            summary['home_witness'] = hw
            summary['home_verdicts'] = {t: per[t] for t in SELECTED}
            # D9: the run exits 0 only when the home_witness verdict is green;
            # otherwise the legacy `ok` alone can never produce a pass.
            ok = bool(ok and hw['pass'])
        (EV / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        for t in SELECTED:
            print(run_summary(t), flush=True)
        print('SIX SUMMARY ' + json.dumps(summary['detail'], sort_keys=True), flush=True)
        if 'home_witness' in summary:
            print('SIX_HOME_WITNESS_SUMMARY '
                  + json.dumps(summary['home_witness'], sort_keys=True), flush=True)
        nav_acceptance = (nav_acceptance_verdict(console())
                          if 'nav' in SELECTED else None)
        if nav_acceptance is not None:
            summary['nav_acceptance'] = nav_acceptance
            summary['nav_holder'] = nav_holder_observation(console())
            (EV / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
            print('SIX_NAV_ACCEPTANCE ' + json.dumps(nav_acceptance,
                                                    sort_keys=True), flush=True)
            print('SIX_NAV_HOLDER_OBS ' + json.dumps(summary['nav_holder'],
                                                     sort_keys=True), flush=True)
        print(f'SIX DONE pass={ok}', flush=True)
        return 0 if ok else 1

    def run_summary(tile: str) -> str:
        """One console line per tile with the facts a 3/3 verdict is read from.

        Deliberately built from the same markers the verdicts use, so the line
        cannot claim more than the evidence: slt_msa_replies counts real
        `reply=ok` answers (the pre-launch gate also prints its own ok=N),
        app_launch is the launcher marker, slt_alive is the app's own log line,
        swap is the in-process NAC_RT_GLDIAG marker, stream_connected is the
        app log's NAC_RT_STREAM_CONNECTED (or a delivered frame), pixels is the
        captured non-black count of the app stream.
        """
        rec = st['tiles'][tile]
        con_all = console()
        msa_ok = msa_other = 0
        for line in con_all.splitlines():
            if f'NAC_TILE_SLT_MSA tile={tile} ' not in line:
                continue
            low = line.lower()
            if 'reply=ok' in low:
                msa_ok += 1
            elif 'reply=' in low:
                msa_other += 1
        for line in con_all.splitlines():
            if f'NAC_TILE_LUC_SET_APP tile={tile} ' not in line:
                continue
            m = re.search(r'\bok=(\d+)', line)
            if m:
                msa_ok = max(msa_ok, int(m.group(1)))
        applog = (rec.get('app_log') or '') + con_all[-40000:]
        # Persistence discriminator: CKey::save(...) : TRUE/FALSE decides
        # whether writeLastUserContext set mRequestedAppId. 'prct-fail' when
        # PCL refused a key, 'na' when neither line was captured.
        ck = re.findall(r'CKey::save\(([^)]*)\)\s*:\s*(TRUE|FALSE)', con_all)
        if ck:
            ckey_save = ck[-1][1].lower()
        elif 'resource not in PRCT' in con_all:
            ckey_save = 'prct-fail'
        else:
            ckey_save = 'na'
        fields = {
            'tile': tile,
            'boot_time_s': st.get('boot_s', 'na'),
            'master_owned': st.get('master_owned', 'na'),
            'ckey_save': ckey_save,
            'tile_click_queued': rec.get('clicked', False),
            'slt_msa_replies': msa_ok,
            'slt_msa_non_ok': msa_other,
            'app_launch': rec.get('launched', False),
            'slt_alive': ('method=sltAlive' in applog),
            'swap': rec.get('gl_swap', False),
            'stream_connected': rec.get('connected', False),
            'pixels': rec.get('pixels', 0),
            'home_proof': rec.get('home_proof', 'none'),
            'home_cmd': rec.get('home_queued', False),
            'home_guest': rec.get('home_guest', False),
            'open': rec.get('open', False),
            'home': rec.get('home', False),
        }
        hwv = rec.get('home_verdict') or {}
        if hwv:
            # the machine-checkable HOME facts (home_witness.prove_home)
            fields['hw_delta'] = hwv.get('show_delta')
            fields['hw_reply'] = hwv.get('dispatch', {}).get('reply')
            fields['hw_via'] = hwv.get('home_via', 'na')
        order = ('tile', 'boot_time_s', 'master_owned', 'ckey_save',
                 'tile_click_queued', 'slt_msa_replies',
                 'slt_msa_non_ok', 'app_launch', 'slt_alive', 'swap',
                 'stream_connected', 'pixels', 'home_proof', 'home_cmd',
                 'home_guest', 'open', 'home')
        order = order + tuple(k for k in ('hw_delta', 'hw_reply', 'hw_via')
                              if k in fields)
        return 'SIX RUN SUMMARY ' + ' '.join(f'{k}={fields[k]}' for k in order)

    def app_log_tail(tile: str) -> str:
        con = console()
        marker = f'SIX_LOG_{tile}'
        if marker not in con:
            return ''
        return con.rsplit(marker, 1)[-1].split(f'SIX_LOG_END_{tile}')[0]

    def check_tile(tile: str) -> None:
        rec = st['tiles'][tile]
        con = console()
        rec['queued'] = any(line.strip().startswith(f'NAC_TILE_ROUTER_QUEUED tile={tile}')
                            for line in con.splitlines())
        rec['launched'] = any(f'NAC_TILE_APP_LAUNCH tile={tile}' in line
                              for line in con.splitlines())
        log = app_log_tail(tile) or rec['app_log']
        rec['app_log'] = log[-4000:]
        rec['launched'] = rec['launched'] or (f'NAC_TILE_APP_LAUNCH tile={tile}' in log)
        # A stream that delivered real frames counts as connected even if the
        # connect marker scrolled out of the tailed app-log window.
        rec['connected'] = rec.get('connected') or ('NAC_RT_STREAM_CONNECTED' in log)
        # Pixel provenance: only the shipped binary, with the bridge preloaded,
        # can emit these markers. `NAC_RT_GLDIAG swap#` is printed from inside
        # eglSwapBuffers after glReadPixels; a host-side or pre-rendered image
        # cannot produce it in the app's own log.
        rec['bridge_loaded'] = rec.get('bridge_loaded') or ('NAC_RT_BRIDGE_LOADED' in log)
        rec['gl_swap'] = rec.get('gl_swap') or ('NAC_RT_GLDIAG swap#' in log)
        rec['capture_skip'] = rec.get('capture_skip') or ('NAC_RT_CAPTURE_SKIP' in log)
        # Whole-log counts from the stage-2 dump: independent of the bounded
        # tail above, so a marker behind later lines still counts.
        counts = app_log_marker_counts(con, tile)
        rec['app_log_markers'] = 'counted' if counts is not None else 'unread'
        if counts is not None:
            rec['bridge_loaded'] = rec['bridge_loaded'] or counts['bridge_loaded']
            rec['gl_swap'] = rec['gl_swap'] or counts['gl_swap']
            rec['capture_skip'] = rec['capture_skip'] or counts['capture_skip']
        for bad in ('Aborted', 'Segmentation fault', 'NAC_TILE_APP_START_FAIL',
                    'NAC_TILE_APP_TIMEOUT', 'NAC_TILE_APP_NO_BUS'):
            if bad in log:
                rec['errors'].append(bad)
        if f'NAC_TILE_APP_TIMEOUT tile={tile}' in con:
            rec['errors'].append('launcher timeout')
        if not rec['connected']:
            rec['errors'].append('no stream connect marker')

    def step(now: float, con: str):
        if st['start'] is None:
            st['start'] = now
        elapsed = now - st['start']
        frames = getattr(server, 'stream_frames', {}) or {}
        tile = current()
        # Track which app tiles ever owned focus. `focus` is None before any
        # app takes it, so the HOME verdict must never read "no app has taken
        # focus yet" as "we are back at the HMI" (STATUS-2026-11-27 B2 caveat).
        focus_now = getattr(server, 'focus', None)
        if focus_now and focus_now != 'hmi':
            st.setdefault('focus_seen', set()).add(focus_now)

        # ---- stall watchdog: no console output AND no stage change ------
        con_hash = hash(con)
        if con_hash != st.get('con_hash'):
            st['con_hash'] = con_hash
            st['con_t'] = now
        if st['stage'] != st.get('stage_prev'):
            st['stage_prev'] = st['stage']
            st['stage_t'] = now
        if (st['stage'] >= 2
                and now - st.get('con_t', now) > STALL
                and now - st.get('stage_t', now) > STALL):
            print(f'SIX STALLED stage={st["stage"]} tile={current()} '
                  f'console silent {STALL:.0f}s', flush=True)
            return finish('stalled', False)

        if st['stage'] == 0:
            if frames.get('hmi') is not None and 'NAC_RT_COMBINED_CAROUSEL_READY' in con:
                if tour is not None and not re.search(r'^TOUR_TRACE_READY$', con, re.M):
                    if now >= st.get('tour_trace_next', 0):
                        send_cmd('touch /tmp/nac/screen-tour-trace && echo TOUR_TRACE_READY')
                        st['tour_trace_next'] = now + 2
                    if elapsed > DEADLINE:
                        return finish('timeout-tour-trace', False)
                    return None
                print('SIX carousel ready', flush=True)
                st['boot_s'] = round(now - (RUN_T0 if RUN_T0 is not None
                                            else st['start']), 1)
                st['idx'] = 0
                st['stage'] = 9   # preflight, then 1
                st['t0'] = now
            elif elapsed > DEADLINE:
                print('SIX TIMEOUT before carousel', flush=True)
                return finish('timeout-carousel', False)

        elif st['stage'] == 9:
            # Pre-tile preflight (mailbox free: no tile command yet).
            #
            # GATE: the app cannot be shown unless the master owns
            # org.ovip.uifwk when the tile's pre-launch sltMainScreenActive
            # calls arrive. Poll from the HOST, not with a guest sleep loop:
            # under TCG a guest 'sleep 10' can take 20-30 s, so a guest-side
            # 120 s loop outlives the witness's wait and returns nothing
            # (apps-m4). One short probe per tick keeps a real 120 s bound.
            # Absent after the bound = no-claim, without clicking.
            pre_wait = int(os.environ.get('SIX_PREFLIGHT_WAIT', '120'))
            if 'pre_deadline' not in st:
                st['pre_deadline'] = now + pre_wait
                st['pre_poll_at'] = 0.0
                st['pre_owned'] = None
                print('SIX PREFLIGHT window=%ds' % pre_wait, flush=True)
            if st['pre_owned'] is None and now >= st['pre_deadline']:
                # HARD wall-clock cap: a slept/starved host or a lost probe
                # answer must never keep the witness in the preflight for
                # hours (apps-m12 hung mid-boot when the Mac slept). The one
                # conclusion available at the cap is the absence of the master.
                st['pre_owned'] = False
                st['master_owned'] = False
                print('SIX PREFLIGHT DEADLINE after %ds (probes=%d, no OWNED); '
                      'no click, no-claim'
                      % (pre_wait, st.get('pre_answers', 0)), flush=True)
                return finish('no-master', False)
            if st['pre_owned'] is None:
                # ACK-PACED probe: one short NameHasOwner command at a time.
                # Sending every 6 s overwrote unread probes in the single-slot
                # mailbox (apps-m7: 2 answers in 120 s), which weakens the
                # no-master conclusion. Wait for the answer (or 20 s) first.
                outstanding = st.get('pre_outstanding', False)
                if not outstanding and now >= st.get('pre_poll_at', 0.0):
                    # The state token must NOT appear literally in the command
                    # text (the echoed command would then match): build it from
                    # variables, so only the guest output matches the regex.
                    st['pre_owned_prev'] = len(
                        re.findall(r'PRE_MASTER_STATE=(OWNED|ABSENT)',
                                   console()))
                    send_cmd('echo PRE_PROBE_BEGIN; '
                             'o=$(DBUS_SYSTEM_BUS_ADDRESS='
                             'unix:path=/run/dbus/system_bus_socket '
                             '/usr/bin/dbus-send --system --print-reply '
                             '--reply-timeout=1500 --dest=org.freedesktop.DBus '
                             '/org/freedesktop/DBus org.freedesktop.DBus.'
                             'NameHasOwner string:org.ovip.uifwk 2>/dev/null | '
                             '/bin/busybox grep -o "boolean true"); '
                             'y=OWNED; n=ABSENT; '
                             'if [ -n "$o" ]; then echo PRE_MASTER_STATE=$y; '
                             'else echo PRE_MASTER_STATE=$n; fi; '
                             'echo PRE_PROBE_END')
                    st['pre_outstanding'] = True
                    st['pre_poll_sent'] = now
                    return None
                if outstanding:
                    hits = re.findall(r'PRE_MASTER_STATE=(OWNED|ABSENT)',
                                      console())
                    answered = len(hits) > st.get('pre_owned_prev', -1)
                    if answered:
                        st['pre_outstanding'] = False
                        st['pre_answers'] = st.get('pre_answers', 0) + 1
                        if hits[-1] == 'OWNED':
                            st['pre_owned'] = True
                            st['master_owned'] = True
                            print('SIX PREFLIGHT master_owned=yes after %.0fs'
                                  ' (probes=%d)'
                                  % (now - (st['pre_deadline'] - pre_wait),
                                     st['pre_answers']), flush=True)
                        elif now >= st['pre_deadline']:
                            st['pre_owned'] = False
                            st['master_owned'] = False
                            print('SIX PREFLIGHT NO-MASTER after %ds '
                                  '(probes=%d, all ABSENT); no click, no-claim'
                                  % (pre_wait, st['pre_answers']), flush=True)
                            return finish('no-master', False)
                        else:
                            st['pre_poll_at'] = now + 4
                        return None
                    if now - st['pre_poll_sent'] > 20:
                        st['pre_outstanding'] = False   # probe lost; re-send
                    return None
                return None
            # Master owned: one evidence command (master log + DLT/CKey::save).
            #
            # The guest-side phone knob dump rides the same single-slot
            # mailbox: a phone run that never armed is caused by a knob that
            # never reached the guest (run13), and that question must be
            # answerable BEFORE the carousel wait, not after a no-claim.
            if 'pre_evidence_sent' not in st:
                send_cmd('echo SIX_PREFLIGHT_BEGIN; '
                         'echo PRE_MASTER_OWNED=boolean true; '
                         'echo PRE_MASTER_PID=$(/bin/busybox pidof '
                         'UIFwkMasterProcess 2>/dev/null); '
                         'echo PRE_MASTER_LOG; wc -l /tmp/nac-hmi-master.log '
                         '2>&1; tail -n 20 /tmp/nac-hmi-master.log 2>/dev/null; '
                         'echo PRE_DLT; /bin/busybox grep -aE '
                         '"not in PRCT|CKey::save|startLUCApp|notifyAlive|'
                         'mRequestedAppId|ERG_OVIP_HMI_LAST_APP" '
                         '/tmp/nac-dlt-receive.log 2>/dev/null | tail -25; '
                         'echo PRE_PHONE_DIAG; '
                         'if [ -f /tmp/nac-tile-diag.env ]; then '
                         '/bin/busybox grep -aE "^NAC_(TILE_PHONE|PHONE_MOCK)" '
                         '/tmp/nac-tile-diag.env 2>/dev/null; '
                         'else echo PRE_PHONE_DIAG=nofile; fi; '
                         'echo SIX_PREFLIGHT_END')
                st['pre_evidence_sent'] = now
                return None
            if console().count('SIX_PREFLIGHT_END') == 0 and now - st['pre_evidence_sent'] < 40:
                return None
            block = console_block(console(), 'SIX_PREFLIGHT_BEGIN',
                                  'SIX_PREFLIGHT_END')
            st['preflight'] = block[-4000:]
            lines = [line.strip() for line in block.splitlines()
                     if line.strip().startswith(
                         ('PRE_MASTER', 'not in PRCT', 'CKey::save',
                          'startLUCApp'))]
            print('SIX PREFLIGHT ' + ' | '.join(lines)[:1200], flush=True)
            # FAIL CLOSED on a phone run whose knobs did not reach the guest
            # (run13, 2026-12-07: 40 min to a NO_DATA that said nothing about
            # D6). The diag file is written during boot, so its content at
            # preflight is the same facts the launcher will read. A missing
            # knob, an `off` mode when paired was asked, or a missing diag file
            # stops the run here with a named cause.
            want_mode = os.environ.get('NAC_TILE_PHONE_MODE', '')
            if 'phone' in SELECTED and want_mode not in ('', 'off'):
                problems = phone_knob_problems(block, want_mode)
                st['phone_knobs'] = problems
                if problems:
                    for p in problems:
                        print('SIX PHONE KNOB FAIL ' + p, flush=True)
                    print('SIX phone knobs did not reach the guest (mode=%s); '
                          'no click, no-claim' % want_mode, flush=True)
                    return finish('phone-knob-missing', False)
                print('SIX PREFLIGHT phone knobs present mode=%s' % want_mode,
                      flush=True)
            st['stage'] = 1
            st['t0'] = 0.0

        elif st['stage'] == 1:
            tile = current()
            if tile is None:
                passed = all(
                    r['open'] and r['home'] and r['queued'] and r['launched']
                    and r['connected'] and not r['errors']
                    for r in st['tiles'].values())
                return finish(final_tag(st, passed), passed)
            # Remember the tile this boot really started: the finish dump
            # exports its app log (B20). The last tile wins; a run that ends
            # here exports the one it was working on.
            st['app_log_tile'] = tile
            if st['t0'] == 0.0:
                if st['idx'] == 0:
                    info = save(server, '00-carousel')
                    print(f'SIX 00-carousel {info}', flush=True)
                st['t0'] = now
            elif now - st['t0'] >= SETTLE:
                rec = st['tiles'][tile]
                rec['attempted'] = True
                if (tile == 'nav'
                        and os.environ.get('NAC_RT_OWNER_MAP') == '1'
                        and not st.get('owner_map_staged')):
                    # W16/OD1 (CEO 2026-12-06): stage the canonical map-tar
                    # payload (read-only USB/ext4 transport) BEFORE the
                    # carousel click reaches the guest tile router, so the
                    # helper runs before NavKitApp/GenKit/NavigationApp start
                    # (attempt 1 proved the transport works but fired after the
                    # router's start: NAC_OWNER_MAP_REFUSED nav_already_running).
                    # Host-side opt-in only; no guest file change, no rebuild.
                    st['owner_map_staged'] = True
                    label = os.environ.get('NAC_OWNER_MAP_LABEL', 'NAC_OWNER_NAV')
                    manifest = os.environ.get(
                        'NAC_OWNER_MAP_MANIFEST',
                        '/mnt/owner-nav/owner-map-sentinel.sha256')
                    send_cmd(
                        # Guest-local lock also covers a delayed original send.
                        'mkdir /tmp/six-owner-map-once || exit 1; '
                        'echo SIX_OWNER_MAP_BEGIN; '
                        'modprobe sd_mod; modprobe usb-storage; modprobe ext4; '
                        'mkdir -p /mnt/owner-nav /media/datastore_rw/nav/navengine/etc; '
                        'cp -a /etc/navkit/. /media/datastore_rw/nav/navengine/etc/ '
                        '2>/dev/null; '
                        'd=""; i=0; '
                        'while [ -z "$d" ] && [ "$i" -lt 15 ]; do '
                        f'd=$(/sbin/blkid -L {label} 2>/dev/null '
                        f'|| blkid -L {label} 2>/dev/null); '
                        '[ -n "$d" ] || sleep 1; i=$((i+1)); done; '
                        'echo SIX_OWNER_DISK "$d"; '
                        'mount -t ext4 -o ro,noload "$d" /mnt/owner-nav '
                        '&& echo SIX_OWNER_MOUNTED || echo SIX_OWNER_MOUNT_FAIL; '
                        f'sh /tmp/nac/nac-owner-map.sh /mnt/owner-nav {manifest}; '
                        'rc=$?; echo; echo SIX_OWNER_MAP_RC=$rc; echo SIX_OWNER_MAP_END')
                    print(f'SIX nav owner-map staging issued label={label} '
                          f'manifest={manifest}', flush=True)
                    # The click must not beat the single-slot mailbox: wait
                    # (bounded) for the staging result before queueing it.
                    om_deadline = time.monotonic() + float(
                        os.environ.get('SIX_OWNER_MAP_WAIT', '150'))
                    while time.monotonic() < om_deadline:
                        con = console()
                        if owner_map_result(con)[0]:
                            break
                        # Allow the paced UART to finish before retrying.
                        if 'SIX_OWNER_MAP_BEGIN' not in con and retry_lost_cmd(con, window=45):
                            print('SIX CMD RETRY reason=no_echo '
                                  'cmd=owner-map-staging', flush=True)
                        time.sleep(1.0)
                    con = console()
                    owner_ready = owner_map_result(con)[1]
                    owner_refused = 'NAC_OWNER_MAP_REFUSED' in con
                    st['owner_map_ready'] = owner_ready
                    st['owner_map_refused'] = owner_refused
                    reason = ''
                    m = re.search(r'NAC_OWNER_MAP_REFUSED reason=(\S+)', con)
                    if m:
                        reason = m.group(1)
                    m = re.search(r'NAC_OWNER_MAP_READY .*?manifest_sha256=(\S+)',
                                  con)
                    if m:
                        st['owner_map_manifest_sha256'] = m.group(1)
                    print('SIX nav owner-map ready=' + str(owner_ready)
                          + ' refused=' + str(owner_refused)
                          + (' reason=' + reason if reason else ''),
                          flush=True)
                    if not owner_ready:
                        # FAIL CLOSED (2026-12-06 integration): with the
                        # owner-map opt-in on, a missing READY means the real
                        # dataset is not at /media/nav/map (refused mount,
                        # failed manifest, or timeout). Clicking nav now would
                        # produce an ENOENT that says nothing about the
                        # dataset; stop with a labelled no-claim instead.
                        rec['errors'].append(
                            'owner map staging refused: '
                            + (reason or 'no NAC_OWNER_MAP_READY'))
                        print('SIX nav owner-map FAIL_CLOSED reason='
                              + (reason or 'no-ready-marker')
                              + ' no click, no-claim', flush=True)
                        return finish('owner-map-refused', False)
                x, y = whd_center(tile)
                can = getattr(server, 'can_queue', None)
                if can is not None:
                    # Wait for the routed stream to be queueable again: the
                    # host drops idle guest sockets and the guest needs a few
                    # seconds (TCG) to reconnect + re-send its cached frame.
                    wait_until = now + float(os.environ.get('SIX_QUEUE_WAIT', '45'))
                    while not can(x, y) and now < wait_until:
                        time.sleep(1.0)
                        now = time.monotonic()
                before_click = frames.get(tile)
                ok = click(server, x, y)
                if tour is not None:
                    tour.tile_click(before_click, ok)
                rec['clicked'] = ok
                print(f'SIX {tile} click=({x},{y}) queued={ok}', flush=True)
                if not ok:
                    rec['errors'].append('NACI click rejected')
                st['stage'] = 2
                st['t0'] = now

        elif st['stage'] == 2:
            tile = current()
            rec = st['tiles'][tile]
            # SIX_DIAG=0 must mean OFF: the mailbox is single-slot and a diag
            # command can overwrite a tile start the guest has not read yet
            # (apps-m2 stall, climate run4). Any value other than ''/'0'/'no'
            # is on.
            if (os.environ.get('SIX_DIAG', '0').strip().lower()
                    not in ('', '0', 'no', 'false') and not st.get('diag_sent')
                    and now - st['t0'] > float(os.environ.get('SIX_DIAG_AT', '25'))):
                st['diag_sent'] = True
                # Second, later snapshot for nav (T-NAV-4).  One sample 25 s
                # into the run can land after NavigationApp already exited, or
                # before it reached the NDS init path; the acceptance question is
                # "did it get past the profile dependency to the shipped NDS
                # diagnostics", so sample once more after the app settles.
                if tile == 'nav':
                    try:
                        st['nav_diag2_at'] = now + float(
                            os.environ.get('SIX_NAV_DIAG2_AFTER', '70'))
                    except ValueError:
                        st['nav_diag2_at'] = now + 70.0
                send_cmd('echo SIX_DIAG; for p in $(/bin/busybox pidof SettingsApp '
                         'NavigationApp PhoneApplication InternetApplication DriveApplication 2>/dev/null); '
                         'do echo PID=$p; cat /proc/$p/wchan 2>/dev/null; echo; '
                         'for t in /proc/$p/task/*; do printf "task %s " "${t##*/}"; '
                         'cat "$t/wchan" 2>/dev/null; echo; done; '
                         'cat /proc/$p/stack 2>/dev/null; ls -l /proc/$p/fd 2>/dev/null | tail -12; done; '
                         'echo SIX_DIAG_APPLOG; tail -40 /tmp/nac-tile-apps/' + tile + '.log 2>/dev/null; '
                         'echo SIX_DIAG_SHM; NAC_SHMSHOW_ACTION=dump LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so /bin/busybox true 2>/dev/null | head -12; '
                         'DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket '
                         '/usr/bin/dbus-send --system --print-reply --reply-timeout=1500 '
                         '--dest=org.freedesktop.DBus /org/freedesktop/DBus '
                         'org.freedesktop.DBus.ListNames 2>/dev/null | /bin/busybox grep -aE '
                         '"ovip|tomtom|genivi|Settings|Audio|Profile" | head -30; echo SIX_DIAG_END')
            # Second nav snapshot (see SIX_NAV_DIAG2_AFTER above): process set,
            # the whole NavigationApp log (the NDS diagnostics and the
            # terminate-abort line live there), and the provider's own log.
            if (tile == 'nav' and st.get('nav_diag2_at')
                    and now >= st['nav_diag2_at']
                    and not st.get('nav_diag2_sent')):
                st['nav_diag2_sent'] = True
                st['nav_diag2_now'] = now
                # The provider is a genuine PF_UNIX listener, so `ss -lx` shows
                # whether it exists and how many peers are queued: that
                # separates "helper never ran" from "engine never connected".
                send_cmd('echo SIX_NAV_DIAG2 '
                         'apps=$(/bin/busybox pidof NavigationApp NavKitApp GenKit '
                         '2>/dev/null | tr "\\n" ","); '
                         'echo SIX_NAV_DIAG2_APPS "$apps"; '
                         'echo SIX_NAV_DIAG2_SOCK; '
                         '/bin/busybox ss -lx 2>/dev/null | /bin/busybox grep -a '
                         'navkit || echo NO_NAVKIT_SOCKET; '
                         'ls -l /tmp/navkit 2>/dev/null; '
                         'echo SIX_NAV_DIAG2_APP; '
                         'cat /tmp/nac-tile-apps/nav.log 2>/dev/null | tail -400; '
                         'echo SIX_NAV_DIAG2_NAVKIT; '
                         'cat /tmp/nac-tile-apps/navkit.log 2>/dev/null | tail -120; '
                         'echo SIX_NAV_DIAG2_PROVIDER; '
                         'cat /tmp/nac-profile-provider.log 2>/dev/null | tail -60; '
                         'echo SIX_NAV_DIAG2_END')
            # The app can die well before any fixed timer, so the socket scope
            # also rides on the app-died dump below (one extra.cmd per poll).
            frame = frames.get(tile)
            px = nonblack(frame)
            rec['pixels'] = max(rec['pixels'], px)
            rec['queued'] = rec['queued'] or any(
                line.strip().startswith(f'NAC_TILE_ROUTER_QUEUED tile={tile}')
                for line in con.splitlines())
            rec['launched'] = rec['launched'] or (
                f'NAC_TILE_APP_LAUNCH tile={tile}' in con)
            if frame is not None:
                # A real delivered frame is stronger evidence than the
                # connect marker, but keep both facts separate so a PASS can
                # say which one proved the stream.
                rec['connected_frame'] = True
                rec['connected'] = True
            if (not rec['launched']
                    and now - st['t0'] > 20
                    and now - rec.get('last_reissue', 0.0) > 30
                    and f'NAC_TILE_APP_LAUNCH tile={tile}' not in con):
                # extra.cmd is a lossy serial channel (the console is flooded
                # by kernel stall dumps); re-issue the idempotent launch every
                # 30 s until the marker shows up. Exception: nav's launcher is
                # still waiting for GenKit's MapMatchedPosition name inside the
                # same `start` call (NAC_TILE_NAV_STACK), so a second start can
                # only be refused as BUSY; give the first one its wait.
                stack_pending = (tile == 'nav'
                                 and 'NAC_TILE_NAV_STACK launch=' in con
                                 and 'NAC_TILE_NAV_STACK ready=' not in con
                                 and 'NAC_TILE_NAV_STACK timeout=' not in con)
                # With NAC_RT_NAV_STACK_ALL=1 the launcher waits for the two
                # GenKit-owned map names AFTER MapMatchedPosition is ready, so
                # a re-issue during that window would start a second stack.
                # Treat the named wait as pending until both EXTRA results are
                # on the console (ready or timeout are both answers).
                if (tile == 'nav'
                        and os.environ.get('NAC_RT_NAV_STACK_ALL') == '1'
                        and 'NAC_TILE_NAV_STACK ready=' in con
                        and len(re.findall(
                            r'NAC_TILE_NAV_EXTRA (?:ready|timeout)=', con)) < 2):
                    stack_pending = True
                if not stack_pending:
                    rec['last_reissue'] = now
                    send_cmd(f'sh /tmp/nac/nac-tile-apps.sh start {tile} '
                             f'2>&1 | /bin/busybox tee -a /tmp/nac-tile-apps.log')
                    print(f'SIX {tile} re-issued launch after missing marker', flush=True)
                else:
                    rec['last_reissue'] = now
                    print(f'SIX {tile} stack wait in progress; not re-issuing', flush=True)
            if (os.environ.get('SIX_HMI_RECLICK') and rec['launched']
                    and not st.get('reclicked') and now - st['t0'] > 25
                    and f'NAC_TILE_APP_SHOW_SENT tile={tile}' in con):
                # Nav/Internet have no domain show method. Re-deliver the stock
                # carousel click to the HMI stream after the app registered, so
                # the real master can issue its LUC requestShow.
                x, y = whd_center(tile)
                ok = getattr(server, 'queue_click_burst_stream', lambda *a, **k: False)(
                    'hmi', x, y)
                st['reclicked'] = True
                print(f'SIX {tile} HMI re-click queued={ok}', flush=True)
            if (f'NAC_TILE_APP_DIED tile={tile}' in con
                    and rec['launched'] and now - st['t0'] > 8):
                nav_logs = ('; head -60 /tmp/nac-tile-apps/genkit.log 2>/dev/null; '
                            'echo ---; tail -40 /tmp/nac-tile-apps/genkit.log 2>/dev/null; '
                            'echo ---; tail -40 /tmp/nac-tile-apps/navkit.log 2>/dev/null; '
                            'echo ---; /bin/busybox grep -a "NAC_DBUS_" '
                            '/tmp/nac-dbus-watch.log 2>/dev/null | tail -40; '
                            'echo SIX_NAVCORE; /bin/busybox grep -a "NAC_NAVCORE" '
                            '/tmp/nac-navcore-mock.log 2>/dev/null | tail -120; '
                            'echo SIX_NAVCORE_END; '
                            'echo SIX_NAVLOG_END') if tile == 'nav' else ''
                # The provider's listener state belongs in the same dump: does
                # the socket exist and is a peer connected?  ONE send per poll —
                # the extra.cmd mailbox is single-slot.
                # Short command, guest-side script: the console mailbox
                # truncates long one-liners and the early SIX_DIAG can still own
                # the slot, so the dump must be tiny and self-contained.
                if tile == 'nav':
                    send_cmd('sh /tmp/nac/nac-evidence.sh nav nav')
                else:
                    send_cmd(f'echo SIX_LOG_{tile}; tail -100 /tmp/nac-tile-apps/{tile}.log 2>/dev/null; '
                             f'echo SIX_LOG_END_{tile}{nav_logs}')
                info = save(server, f'{st["idx"] + 1:02d}-{tile}-died')
                print(f'SIX {tile} APP DIED pixels={px} {info}', flush=True)
                rec['errors'].append('app died before bus ownership')
                st['stage'] = 6
                st['t0'] = now
            if f'NAC_TILE_APP_LAUNCH_SKIPPED tile={tile}' in con:
                print(f'SIX {tile} pre-launch save gate refused; no click/show',
                      flush=True)
                rec['errors'].append('preland_save_unconfirmed')
                return finish('preland-save-unconfirmed', False)
            if frame is not None and px >= rec['threshold'] and now - st['t0'] > 8:
                server.set_focus(tile)
                time.sleep(1.5)
                # ONE extra.cmd per guest poll: the mailbox is single-slot, so
                # two sends in a row lose the first (apps-smp1-d: zero
                # SIX_LOG_apps markers). Grep the full app log for the bridge
                # markers, then the bounded tail, then the D-Bus watch.
                send_cmd(app_log_marker_dump_command(tile) + '; '
                         'echo SIX_WATCH; /bin/busybox grep -aE '
                         '"sgnShowMainScreen|NAC_DBUS_" '
                         '/tmp/nac-dbus-watch.log 2>/dev/null | tail -60; '
                         'echo SIX_WATCH_HEAD; /bin/busybox head -8 '
                         '/tmp/nac-dbus-watch.log 2>/dev/null; '
                         'echo SIX_WATCH_END')
                info = save(server, f'{st["idx"] + 1:02d}-{tile}-open')
                rec['frame'] = info
                print(f'SIX {tile} open pixels={px} {info} focus={server.focus}', flush=True)
                if tile == 'drive' and os.environ.get('SIX_TAB_CLICKS'):
                    tab_probe(server, tile, st, rec)
                if tile == 'media' and media_probe_enabled():
                    # The open-trigger discriminator
                    # (notes/media-open-trigger-run-2026-12-07.md): record
                    # moment 1 (launch) here, then drive SOURCES and the
                    # per-device select before the tile is closed for HOME.
                    st['stage'] = 10
                else:
                    st['stage'] = 3
                st['t0'] = now
            elif now - st['t0'] > APP_WAIT:
                # A tile can stall *after* its first render calls with no
                # further output. The app log alone then cannot say whether
                # the process is blocked in userspace, stuck in a D-Bus
                # round-trip, or simply never shown. Dump process state, the
                # kernel wait channel, open fds and the D-Bus watch tail.
                send_cmd('sh /tmp/nac/nac-evidence.sh timeout ' + tile)
                info = save(server, f'{st["idx"] + 1:02d}-{tile}-timeout')
                print(f'SIX {tile} APP TIMEOUT pixels={px} {info}', flush=True)
                rec['errors'].append(f'app timeout pixels={px}')
                st['stage'] = 6
                st['t0'] = now

        elif st['stage'] in (10, 11, 12, 13, 14, 15):
            if not media_open_moment_step(st, now, server, current(), send_cmd,
                                          save, console):
                return finish('media-open-error', False)
            if st['stage'] == 3:
                st['t0'] = now

        elif st['stage'] == 3:
            # Wait for the stage-2 app-log dump BEFORE the tour starts polling:
            # extra.cmd is single-slot, and the tour's first TOUR_LOG used to
            # overwrite the dump (2026-12-09 L5: no SIX_LOG block in the console
            # at all, so bridge_loaded/gl_swap could never be read). Bounded;
            # one re-send if the guest never echoed it.
            tile = current()
            if f'SIX_MARK_{tile}' not in con and now - st['t0'] < 14:
                resent = st.setdefault('app_log_resent', set())
                if now - st['t0'] >= 7 and tile not in resent:
                    resent.add(tile)
                    send_cmd(app_log_marker_dump_command(tile))
                return None
            # Give the console command from stage 2 time to echo the app log,
            # then click the left sidebar: HOME while an app is focused.
            if tour is not None and not tour.step(server, now, con):
                if elapsed > DEADLINE:
                    return finish('timeout-tour', False)
                return None
            if now - st['t0'] < 4:
                return None
            if f'SIX_LOG_{tile}' not in console() and now - st['t0'] < 14:
                return None
            rec = st['tiles'][tile]
            can = getattr(server, 'can_queue', None)
            if can is not None:
                wait_until = now + float(os.environ.get('SIX_QUEUE_WAIT', '45'))
                while not can(120, 360) and now < wait_until:
                    time.sleep(1.0)
                    now = time.monotonic()
            # The HMI's own stderr goes to /tmp/nac-combined-hmi.log, not the
            # serial console. Count the carousel requestShow lines in that file
            # BEFORE the click and again after it: a strictly larger count is
            # the guest-observed HOME proof. Counting (not a line-offset tail)
            # is immune to UART-interleaved command echoes, and a garbled or
            # missing baseline fails closed instead of counting startup shows
            # (apps-i's HOME block was fetched with `tail -n +3` after a
            # corrupted baseline; this rule cannot reproduce that).
            #
            # 2026-12-07 home_witness lane: the count is taken through a
            # TOKEN-PAIRED GUEST RECORD (home_witness.baseline_command), not by
            # sampling a marker string anywhere in the console. apps-run2 lost
            # a real HOME this way ("sent=1 reply=ok" present, witness read
            # no-output); a record either exists for this run's token or the
            # proof fails closed.
            if not home_witness_off():
                if 'hw_token' not in st:
                    st['hw_token'] = HW.new_token()
                    st['hw_retried'] = set()
                if not hw_ready(st, now, send_cmd, tile):
                    return None
                if 'hw_base_sent' not in st:
                    send_cmd(HW.baseline_command(st['hw_token']))
                    st['hw_base_sent'] = now
                    return None
                base = HW.blocks(HW.parse_records(console(), st['hw_token']),
                                 HW.BASELINE)
                # A BEGIN alone is not enough. The next serial command can
                # tear the still-arriving PAYLOAD or END line.
                baseline = hw_count(base) if base and HW.block_complete(base[-1]) else None
                if baseline is None and now - st['hw_base_sent'] < HOME_HW_BASELINE_WAIT:
                    return None
                st['home_show_baseline'] = baseline
                st['hmi_base'] = st['home_show_baseline']
                st['hmi_base_ok'] = st['home_show_baseline'] is not None
                st['hmi_base_sent'] = now
            elif not legacy_hmi_base(st, console(), now, send_cmd):
                return None
            # HOME is the vehicle's own input command, not a screen click: the
            # shipped ClientBroker sltForceInputNotification(0x20) reaches
            # CCarouselHandler::sltInputCommandReceived -> requestShow(HMI_2115).
            # The 320 px sidebars have no HOME icon on this firmware (they hold
            # notification/settings), so the old (120,150) click was not HOME.
            if not home_witness_off():
                # ONE dispatch per tile, by construction: hw_ready() stages the
                # injector, HW.assert_single_dispatch() refuses a second call,
                # and the injector itself counts its invocations.
                if 'hw_disp_sent' not in st:
                    dispatch_home_once(st, tile, send_cmd)
                    st['hw_disp_sent'] = now
                    st['home_cmd_sent'] = now
                    st['home_clicked_at'] = now
                    st['home_cmd_attempts'] = 1
                    return None
                disp = HW.blocks(HW.parse_records(console(), st['hw_token']),
                                 HW.DISPATCH)
                if not disp and now - st['hw_disp_sent'] < HW.HOME_BLOCK_WAIT:
                    return None
                vals = HW.values(disp[0]) if disp else {}
                ack = HW._injector_ack(vals) if disp else {}
                st['home_cmd_last'] = ('sent=%s command=%s reply=%s' % (
                    ack.get('sent'), ack.get('command'), ack.get('reply'))
                    if disp else 'no-output')
                cmd_ok = bool(ack.get('sent') == '1'
                              and (ack.get('reply') == 'ok'
                                   or (ack.get('vuc_frame') == '0f01240501'
                                       and ack.get('vuc_write_rc') == '0')))
                st['home_cmd_ok'] = cmd_ok
                if cmd_ok:
                    # The master switches the LUC app; return the viewer to the
                    # HMI frame (host routing only - the verdict still needs a
                    # NEW guest requestShow counted below).
                    server.set_focus('hmi')
                rec['home_queued'] = cmd_ok
                rec['hw_blocks'] = {'dispatch': len(disp)}
                print(f'SIX {tile} HOME command ok={cmd_ok} '
                      f'reply={st.get("home_cmd_last", "?")} '
                      f'focus={server.focus}', flush=True)
                st['stage'] = 4
                st['t0'] = now
                return None
            if 'home_cmd_sent' not in st:
                st['home_cmd_prev'] = len(
                    re.findall(r'NAC_TILE_HOME_CMD sent=', console()))
                # 36 (0x24) is the press code of the HMI's registered carousel
                # line SInputLine(0xf,0,0x24,5,0) -> SOutputLine(0x20,...)
                # (captured twice: m22 reg_input, m23 reg_input), so it is the
                # primary candidate; 32 (0x20) is the HMI command
                # CCarouselHandler maps to requestShow(HMI_2115) and is the
                # bounded re-press (NAC_HOME_CMD_RETRIES). UNCONDITIONAL since
                # m23: the env knobs were being silently dropped by the
                # host->guest whitelist. The verdict still needs a strictly
                # larger counted requestShow, so a wrong candidate cannot pass.
                st['home_cmd_cands'] = HOME_CMD_CANDIDATES
                st['home_cmd_i'] = 0
                cand = st['home_cmd_cands'][0]
                send_cmd('echo SIX_HOME_CMD_BEGIN; '
                         'if [ -f /tmp/nac/nac-home-cmd.sh ]; then '
                         'sh /tmp/nac/nac-home-cmd.sh ' + cand + '; else '
                         'echo NAC_TILE_HOME_CMD_MISSING '
                         'path=/tmp/nac/nac-home-cmd.sh; fi; '
                         'echo SIX_HOME_CMD_END')
                st['home_cmd_sent'] = now
                return None
            # Parse the injector's own marker, never a BEGIN/END block: the
            # echoed command text contains both sentinels, so a block can be
            # the command line itself (apps-m attempt 1 read sent=0 that way
            # while the console showed reply=ok).
            hits = re.findall(r'NAC_TILE_HOME_CMD sent=(\d+) command=(\d+)'
                              r'[^\n]*reply=(\w+)', console())
            fresh_cmd = len(hits) > st.get('home_cmd_prev', -1)
            if not fresh_cmd and now - st['home_cmd_sent'] < 15:
                return None
            # 2026-12-07 (home-139 lane): the serial console interleaves and an
            # earlier automatic delivery can make the sent= line non-fresh, so
            # freshness alone dropped a guest-acknowledged command
            # (apps-run1: sent=1 command=36 reply=ok at console-final.log:2201
            # while the witness read no-output). Accept any guest-observed
            # sent=1 marker whose line carries reply=ok: the master's own
            # acknowledgement. This stays fail-closed because the final home
            # verdict still requires the strictly larger counted carousel
            # requestShow vs the pre-command baseline (guest_home below).
            cmd_ok = bool(hits and hits[-1][0] == '1' and hits[-1][2] == 'ok')
            st['home_cmd_last'] = ('sent=%s command=%s reply=%s' % hits[-1]
                                   if hits else 'no-output')
            was_focused = server.focus == tile
            st['home_cmd_ok'] = bool(cmd_ok)
            st['home_cmd_attempts'] = 1
            if cmd_ok:
                # The master switches the LUC app; return the viewer to the HMI
                # frame (host routing only - the verdict still needs a NEW
                # guest requestShow counted below).
                server.set_focus('hmi')
            rec['home_queued'] = bool(cmd_ok)
            print(f'SIX {tile} HOME command ok={cmd_ok} '
                  f'reply={st.get("home_cmd_last", "?")} '
                  f'focus={server.focus}', flush=True)
            st['stage'] = 4
            st['t0'] = now
            st['home_clicked_at'] = now

        elif st['stage'] == 6 and now - st['t0'] > 10:
            # Timeout/died: retry the tile once (TCG startup flakes: apps can
            # abort before their first swap, and the HMI stream can be
            # mid-heal), otherwise collect logs, HOME + next tile.
            tile = current()
            rec = st['tiles'][tile] if tile else None
            if (rec is not None
                    and rec.get('retries', 0) < int(os.environ.get('SIX_TILE_RETRIES', '1'))):
                rec['retries'] = rec.get('retries', 0) + 1
                print(f'SIX {tile} retry #{rec["retries"]}', flush=True)
                # Keep the failed attempt visible in the summary instead of
                # silently discarding it.
                rec['attempt_errors'].append({
                    'attempt': rec['retries'],
                    'errors': list(rec['errors']),
                    'pixels': rec['pixels'],
                })
                rec['errors'] = []
                rec['launched'] = False
                rec['connected'] = False
                rec['connected_frame'] = False
                rec['resent'] = False
                rec['queued'] = False
                rec['home'] = False
                rec['home_queued'] = False
                rec['home_guest'] = False
                rec['home_proof'] = 'none'
                rec['frame'] = None
                rec['bridge_loaded'] = False
                rec['gl_swap'] = False
                rec['capture_skip'] = False
                rec['app_log_markers'] = 'unread'
                rec['marker_facts'] = None
                st['home_retry'] = False
                for key in ('hmi_base_sent', 'hmi_base', 'hmi_base_ok',
                            'hmi_home_sent', 'home_cmd_sent', 'home_cmd_ok',
                            'home_cmd_attempts', 'home_cmd_cands', 'home_cmd_i',
                            'home_show_baseline',
                            # a retried tile starts a fresh home_witness window;
                            # hw_dispatches is deliberately NOT reset (a tile
                            # that was dispatched once and retried would
                            # otherwise look like a first dispatch again)
                            'hw_base_sent', 'hw_disp_sent', 'hw_ver_sent',
                            'hw_stage_at', 'hw_retried'):
                    st.pop(key, None)
                st['t0'] = 0.0
                st['stage'] = 1
            else:
                st['stage'] = 4
                st['t0'] = now

        elif st['stage'] == 4:
            tile = current()
            rec = st['tiles'][tile]
            if now - st['t0'] < 5:
                return None
            check_tile(tile)
            if not home_witness_off():
                # A tile that timed out with no frame never staged a dispatch:
                # close it with the explicit no-claim verdict instead of
                # reading a token that was never issued (B14).
                if no_frame_home_guard(st, rec, tile, server, now) is not None:
                    return None
                # ---- home_witness lane: counted, token-paired, fail-closed ---
                if 'hw_ver_sent' not in st:
                    send_cmd(HW.verify_command(st['hw_token']))
                    st['hw_ver_sent'] = now
                    return None
                text_now = console()
                ver = HW.blocks(HW.parse_records(text_now, st['hw_token']),
                                HW.VERIFY)
                shows = hw_count(ver)
                frame = hmi_frame_stats(server)
                disp_t = st.get('hw_disp_sent')
                fresh = bool(frame.get('frame_t') is not None
                             and disp_t is not None
                             and frame['frame_t'] >= disp_t)
                frame['fresh'] = fresh
                shown = (shows is not None
                         and st.get('home_show_baseline') is not None
                         and shows - st['home_show_baseline'] >= 1)
                # Wait for the VERIFY block to be COMPLETE (its own SPEAK, END
                # and every counted field) and the carousel to be both counted
                # and rendered; or, if that never happens, for the bounded
                # settle to run out (the final text then fails closed on
                # whatever is missing).
                verify_done = HW.verify_complete(text_now, st['hw_token'])
                if (now - st['hw_ver_sent'] < HW.HOME_SETTLE + HOME_WAIT
                        and not (verify_done and shown and fresh
                                 and frame['nonblack'] >= home_threshold(tile))):
                    return None
                # The verdict reads the console as it is NOW, after the wait:
                # never the torn snapshot the wait condition saw (the
                # 2026-12-09 drive boot read show_count before END VERIFY).
                final = console()
                crash_since = hw_crash_since(disp_t, final)
                v = HW.prove_home(
                    text=final, token=st['hw_token'], tile=tile,
                    dispatch_index=st['hw_dispatches'].get(tile, 0),
                    frame_t=frame.get('frame_t'),
                    dispatch_t=st.get('hw_disp_sent'),
                    nonblack=frame.get('nonblack') or 0,
                    home_threshold=home_threshold(tile),
                    carousel_nonblack=frame.get('carousel'),
                    crash_since_dispatch=crash_since,
                    open_ok=None)
                rec['open'] = open_verdict(
                    pixels=rec['pixels'], threshold=rec['threshold'],
                    bridge_loaded=rec['bridge_loaded'],
                    gl_swap=rec['gl_swap'],
                    capture_skip=rec['capture_skip'],
                    frame=rec.get('frame') or {}, tile=tile)
                v['open'] = rec['open']
                info = save(server, f'{st["idx"] + 1:02d}-{tile}-home')
                v['frame']['png'] = info.get('png')
                rec['home'] = bool(v['home'])
                rec['home_queued'] = bool(rec.get('home_queued'))
                rec['home_guest'] = bool(v['home'])
                rec['home_proof'] = v['home_proof']
                rec['home_focus'] = focus_now
                rec['home_verdict'] = v
                rec['home_blocks'] = {
                    'baseline': len(HW.blocks(
                        HW.parse_records(console(), st['hw_token']), HW.BASELINE)),
                    'dispatch': len(HW.blocks(
                        HW.parse_records(console(), st['hw_token']), HW.DISPATCH)),
                    'verify': len(ver),
                    'frame': frame,
                    'threshold': home_threshold(tile),
                }
                hw_write(tile, v)
                if not rec['home']:
                    rec['errors'].append('HOME fail-closed: '
                                         + '; '.join(v['fail_closed'])[:400])
                print(f'SIX {tile} home={rec["home"]} '
                      f'home_proof={rec["home_proof"]} open={rec["open"]} '
                      f'delta={v["show_delta"]} frame_nonblack='
                      f'{frame.get("nonblack")} carousel={frame.get("carousel")} '
                      f'reasons={v["fail_closed"]} {info}', flush=True)
                send_cmd(f'sh /tmp/nac/nac-tile-apps.sh kill {tile} '
                         f'2>/dev/null; echo SIX_KILLED_{tile}')
                st['idx'] += 1
                st['stage'] = 5
                st['t0'] = now
                return None
            # B2 observable + guest HOME proof in ONE extra.cmd: the mailbox is
            # single-slot, so two sends in a row lose the first (the old code
            # lost SIX_WATCH_HOME). The D-Bus watch is dumped AFTER the HOME
            # clicks; the carousel-show count is taken from the HMI's own log
            # and compared with the strict pre-click count.
            if 'hmi_home_sent' not in st:
                st['hmi_home_prev'] = len(
                    re.findall(r'SIX_HMI_HOME_COUNT=(\d+)', console()))
                send_cmd('sh /tmp/nac/nac-evidence.sh home ' + tile)
                st['hmi_home_sent'] = now
                return None
            home_hits = re.findall(r'SIX_HMI_HOME_COUNT=(\d+)', console())
            home_fresh = len(home_hits) > st.get('hmi_home_prev', -1)
            if not home_fresh and now - st['hmi_home_sent'] < HOME_WAIT:
                return None
            con_now = console()
            # 2026-12-07 (home-139 lane): the count line can already have been
            # produced by the same boot's single HOME delivery (apps-run1:
            # SIX_HMI_HOME_COUNT=2 at console-final.log:2282 with the command
            # at :2201), which made home_fresh False forever. The G2 rule is a
            # strictly larger COUNTED carousel requestShow vs the pre-command
            # baseline, so use the last count value, fresh line or not. Still
            # fail-closed: no baseline (hmi_base_ok False) can never pass, and
            # home_queued now needs the guest-observed sent=1 reply=ok marker.
            shows_now = int(home_hits[-1]) if home_hits else None
            guest_marker = HOME_GUEST_MARKER in con_now
            guest_hmi = (bool(st.get('hmi_base_ok'))
                         and shows_now is not None
                         and shows_now > int(st.get('hmi_base') or 0))
            # Fail closed: only a guest-observed marker or a strictly larger
            # counted carousel-show total counts. A missing/garbled baseline
            # (hmi_base_ok False) can never be turned into a HOME PASS.
            guest_home = guest_hmi or guest_marker
            # Bounded re-press of the same stock command (a real user pressing
            # HOME again) while no new carousel show has appeared. The proof
            # stays anchored to the FIRST pre-command count.
            if (rec['home_queued'] and not guest_home
                    and st.get('home_cmd_attempts', 1) < int(
                        os.environ.get('NAC_HOME_CMD_RETRIES', '2'))
                    and now - st['home_clicked_at'] >= 10):
                st['home_cmd_attempts'] = st.get('home_cmd_attempts', 1) + 1
                st['home_clicked_at'] = now
                st.pop('hmi_home_sent', None)
                cands = st.get('home_cmd_cands') or ['32']
                st['home_cmd_i'] = st.get('home_cmd_i', 0) + 1
                cand = cands[st['home_cmd_i'] % len(cands)]
                send_cmd('echo SIX_HOME_CMD_BEGIN; '
                         'sh /tmp/nac/nac-home-cmd.sh ' + cand +
                         '; echo SIX_HOME_CMD_END')
                print(f'SIX {tile} HOME command retry '
                      f'#{st["home_cmd_attempts"] - 1} candidate={cand}', flush=True)
                st['t0'] = now
                return None
            if rec['home_queued'] and not guest_home and now - st['t0'] < HOME_WAIT:
                return None   # give the real HMI time to request the carousel
            info = save(server, f'{st["idx"] + 1:02d}-{tile}-home')
            # Record the facts the HOME verdict depends on so the evidence is
            # self-describing: a rejected click (queued=False) never reached the
            # guest, and focus=None is the pre-focus default, which must not be
            # read as a HOME return (STATUS-2026-11-27 B2 caveat).
            rec['home_focus'] = focus_now
            rec['home_seen'] = tile in st.get('focus_seen', ())
            rec['home_guest'] = bool(guest_home)
            rec['home_proof'] = home_proof(
                home_queued=rec['home_queued'], focus_now=focus_now,
                guest_marker=guest_marker,
                # Only a valid counted delta may label the proof; a stale or
                # missing count must not print guest-hmi-carousel-show while
                # home_guest is False (apps-m2 did).
                guest_shows=shows_now if guest_hmi else 0,
                baseline=st.get('home_show_baseline', 0))
            # Fail-closed HOME verdict: accepted click AND host focus AND a
            # guest-observed carousel show. Host focus alone (the old rule) is
            # set by nac_tile_router.on_event -> set_focus('hmi') and proves
            # nothing about the guest.
            rec['home'] = home_verdict(
                home_queued=rec['home_queued'], focus_now=focus_now,
                guest_home=rec['home_guest'])
            rec['open'] = open_verdict(
                pixels=rec['pixels'], threshold=rec['threshold'],
                bridge_loaded=rec['bridge_loaded'], gl_swap=rec['gl_swap'],
                capture_skip=rec['capture_skip'],
                frame=rec.get('frame') or {}, tile=tile)
            if rec['home_queued'] and not rec['home_guest']:
                rec['errors'].append('HOME not observed by guest (host focus only)')
            print(f'SIX {tile} home={rec["home"]} home_proof={rec["home_proof"]} '
                  f'open={rec["open"]} errors={rec["errors"]} {info}', flush=True)
            if app_tour_plan is not None and st.get('app_tour_plan') is not None:
                # Screens are opened from the app's own root panel, so the
                # tour runs BEFORE the app is killed and BEFORE the stock HOME
                # command. HOME has already been proven for this tile above.
                st['stage'] = 20
                st['t0'] = now
                return None
            send_cmd(f'sh /tmp/nac/nac-tile-apps.sh kill {tile} 2>/dev/null; echo SIX_KILLED_{tile}')
            st['idx'] += 1
            st['stage'] = 5
            st['t0'] = now

        elif st['stage'] == 20:
            # ---- per-app screen tour (SIX_TOUR_APP) -----------------------
            # The app root is still on screen and focused; every step is a
            # real NACI click at a QML-calibrated coordinate. The walker is
            # tools/screen_tour_run.AppTour; this stage only supplies I/O.
            tile = current()
            state = st.setdefault('app_tour_state', {})
            if 'walker' not in st:
                # The app's own root frame is the "previous" frame: the first
                # step must produce a NEW frame, not re-capture the root.
                # `app, tile_now` bind the values now (not the loop variable).
                app, tile_now = tour_app(), tile
                root_frame = server.stream_frames.get(tile_now)
                st['ask'] = AppTourAsk(send_cmd, console)
                st['walker'] = TOUR_RUN.AppTour(
                    app=app, tile=tile_now, steps=st['app_tour_plan']['steps'],
                    evidence=EV, ask=st['ask'],
                    click=lambda x, y: click(server, x, y),
                    frame=lambda: server.stream_frames.get(tile_now),
                    capture=lambda step, frame: app_tour_capture(
                        EV, step, frame, len(st['walker'].results) + 1),
                    threshold=THRESHOLD[tile_now], previous=root_frame)
                state['total'] = len(st['walker'].steps)
                print(f'SIX TOUR_APP START app={app} steps={state["total"]}',
                      flush=True)
            walker = st['walker']
            try:
                more = walker.tick(now)
            except Exception as exc:  # noqa: BLE001 - never pass on a crash
                walker._verdict(walker.steps[min(walker.index, len(walker.steps) - 1)],
                                'guest_capture_or_process_failure',
                                {'detail': f'walker exception: {exc!r}'})
                more = False
            done = len(walker.results)
            if done != state.get('reported'):
                state['reported'] = done
                last = walker.results[-1]
                print(f'SIX TOUR_APP step={done}/{state["total"]} '
                      f'screen={Path(last["screen"]).name} verdict={last["verdict"]}',
                      flush=True)
            if more and elapsed < DEADLINE:
                return None
            # Build the app's summary from the verdicts, the plan's skips and
            # the plan's own exception classes, then publish it.
            skipped = [dict(entry, ticket='T-TOUR-SCREENID')
                       for entry in st.get('app_tour_skipped', ())]
            summary = TOUR_RUN.summarise(tour_app(), walker.results, skipped,
                                         st['app_tour_plan'])
            summary['plan'] = state.get('meta')
            summary['skipped'] = skipped
            TOUR_RUN.write_summary(EV / f'screen-tour-{tour_app()}.json', summary)
            st['app_tour_result'] = summary
            print(f'SIX TOUR_APP DONE app={tour_app()} open={summary["open"]}/'
                  f'{len(walker.results)} pass={summary["pass"]} '
                  f'counts={json.dumps(summary["counts"], sort_keys=True)}',
                  flush=True)
            send_cmd(f'sh /tmp/nac/nac-tile-apps.sh kill {tile} 2>/dev/null; echo SIX_KILLED_{tile}')
            st['idx'] += 1
            st['stage'] = 5
            st['t0'] = now

        elif st['stage'] == 5:
            # Let the killed app disconnect, then settle before the next tile.
            if now - st['t0'] < 6:
                return None
            for key in ('hmi_base_sent', 'hmi_base', 'hmi_base_ok',
                        'hmi_home_sent', 'home_cmd_sent', 'home_show_baseline',
                        'home_retry', 'home_cmd_cands', 'home_cmd_i',
                        'home_cmd_ok', 'home_cmd_attempts', 'home_clicked_at',
                        # Isolate guest records while retaining duplicate guards.
                        'hw_token',
                        'hw_base_sent', 'hw_disp_sent', 'hw_ver_sent',
                        'hw_stage_at', 'hw_retried'):
                st.pop(key, None)
            st['t0'] = 0.0
            st['stage'] = 1

        if elapsed > DEADLINE:
            print(f'SIX TIMEOUT stage={st["stage"]} tile={current()}', flush=True)
            return finish('timeout', False)
        return None

    def observe():
        try:
            v = step(time.monotonic(), console())
        except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
            print(f'SIX witness exception: {exc!r}', flush=True)
            return finish('exception', False)
        return v if v is not None else poll_child()

    rc = HEADLESS_LOOP(
        server, None, scale=1, snapshot_path=None, poll_child=observe)
    if not st.get('finished'):
        # The guest/viewer stopped before any verdict (early exit, crash,
        # killed QEMU). Still write summary.json and dump the console so the
        # boot's master-log/DLT evidence survives a failed boot.
        print(f'SIX guest exited before a verdict (rc={rc}); writing evidence',
              flush=True)
        return finish('guest-exit', False)
    return 0 if rc == 0 else (rc or 1)


def spy(cmd, *a, **k):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except (ValueError, TypeError):
        pass
    return REAL_POPEN(cmd, *a, **k)


# Shipped NDS-engine diagnostics (libNavKit.NDS.so string literals, see
# notes/re/glm-re-2026-11-28.md §B).  Any of these proves the engine
# reached its map-open path and is now reporting a *data* problem instead of
# dying on the user-profile dependency.
NDS_DIAGS = (
    'PRODUCT.NDS', 'ROOT.NDS', 'Failed to load products from',
    'Nds Database', 'productDbTable', 'compatibilityMatrixTable',
    'Failed to open database', 'dataModelVersion',
)
# The shipped stub's refusal path (evidence/nav-rct-5 console:765-766).
# The matched text must be the *runtime* message, never the libstdc++ symbol
# _ZSt25__throw_bad_function_callv: the shipped binary merely imports that
# symbol, so its name appears in every run and matching it would flag a healthy
# boot as a crash.
PROFILE_CRASH = (
    'terminate called after throwing',
    'std::bad_function_call',
    'QIODevice4read',
)

def media_open_moment_kind(text: str) -> dict:
    """Count the CAS open observations currently on the console.

    Thin wrapper over `tools/media_open_trigger.py` so the witness and the
    offline tests classify the same text with the same code.
    """
    import media_open_trigger as MOT  # noqa: PLC0415 - tools/ is on sys.path
    ev = MOT.parse_open_events(text or '')
    return {'cas_seed': sum(1 for e in ev if e.get('source') == 'cas_seed'),
            'stat_spy': sum(1 for e in ev if e.get('source') == 'stat_spy'),
            'events': ev}


def media_moments_enabled() -> bool:
    """The open-trigger moment driver is opt-in and Media-only."""
    return os.environ.get('SIX_MEDIA_MOMENTS', '0').strip().lower() not in (
        '', '0', 'no', 'false')


def parse_media_clicks(raw: str) -> list:
    """Parse SIX_MEDIA_CLICKS into [(x, y, label), ...].

    Format: semicolon-separated "x,y,label" entries in the media stream's
    own app-local frame (the same coordinate space as MEDIA_SOURCES_XY).
    Malformed entries are skipped, never guessed; an empty/invalid string
    yields an empty plan, which leaves the run on the plain moment path.
    """
    plan = []
    for entry in (raw or '').split(';'):
        entry = entry.strip()
        if not entry:
            continue
        parts = [p.strip() for p in entry.split(',')]
        if len(parts) < 2:
            print(f'SIX media click plan: skipping malformed entry {entry!r}',
                  flush=True)
            continue
        try:
            x, y = int(parts[0]), int(parts[1])
        except ValueError:
            print(f'SIX media click plan: skipping non-numeric entry {entry!r}',
                  flush=True)
            continue
        label = parts[2] if len(parts) > 2 and parts[2] else f'click{len(plan)}'
        # Filename-safe label: the capture name embeds it.
        label = re.sub(r'[^A-Za-z0-9_-]+', '_', label)[:40] or f'click{len(plan)}'
        plan.append((x, y, label))
    return plan


def media_playback_enabled() -> bool:
    """The live playback probe stage is opt-in and Media-only."""
    return os.environ.get('SIX_MEDIA_PLAYBACK', '0').strip().lower() not in (
        '', '0', 'no', 'false')


def media_probe_enabled() -> bool:
    """Any of the media probe stages (moments, browse clicks, playback)."""
    return (media_moments_enabled() or media_playback_enabled()
            or bool(parse_media_clicks(os.environ.get('SIX_MEDIA_CLICKS', ''))))


MEDIA_PLAYBACK_WAIT = float(os.environ.get('SIX_MEDIA_PLAYBACK_WAIT', '90'))


# The direct stream route takes app-local coordinates. In the composed frame
# SOURCES is at x=1490, including the 320 px left-sidebar offset.
MEDIA_SOURCES_XY = (int(os.environ.get('SIX_MEDIA_SOURCES_X', '1170')),
                    int(os.environ.get('SIX_MEDIA_SOURCES_Y', '672')))
# The per-device row: the first source entry under SOURCES. Its exact pixel is
# not pinned by any evidence yet, so the default is the left column, first row
# of the source list; both coordinates are env-overridable for the run.
MEDIA_SELECT_XY = (int(os.environ.get('SIX_MEDIA_SELECT_X', '640')),
                   int(os.environ.get('SIX_MEDIA_SELECT_Y', '260')))
MEDIA_MOMENT_WAIT = float(os.environ.get('SIX_MEDIA_MOMENT_WAIT', '25'))


def media_open_moment_step(st, now, server, tile, send, save, console) -> bool:
    """Drive one stage of the Media open-trigger discriminator.

    Stages:
      10  arm: send the `media` evidence snapshot (counts the CAS observations
          the app has made since launch) and wait for the answered block.
          That answered count IS moment 1 (launch).
      11  send the SOURCES activation through the media stream, wait
          MEDIA_MOMENT_WAIT, then request the same snapshot -> moment 2.
      12  send the per-device select, wait, request the snapshot -> moment 3.
      13  classify the three samples, write media-open-trigger.json and
          continue to the normal HOME stage.
      14  (opt-in, SIX_MEDIA_CLICKS) drive the configured browse click plan,
          one NACI burst + bounded wait + frame capture per entry, and write
          media-clicks.json with the per-click frame provenance.
      15  (opt-in, SIX_MEDIA_PLAYBACK) run the bounded guest playback probe
          (sh /tmp/nac/nac-media-playback.sh) and record its
          NAC_MEDIA_PLAYBACK_* console markers in media-playback.json.

    Returns False only on an internal error (the caller stops with a labelled
    no-claim rather than claiming a verdict it did not measure).
    """
    import json  # noqa: PLC0415
    import media_open_trigger as MOT  # noqa: PLC0415

    if tile != 'media':
        st['stage'] = 3
        return True
    mom = st.setdefault('media_moments', {s: {'text': None} for s in MOT.MOMENTS})
    rec = st['tiles']['media']
    con = console()
    if st['stage'] == 10:
        # Moment 1: what the app has already done at launch. The guest side
        # needs one round-trip for the snapshot to appear on the console, so
        # the READ is deferred one poll; the sample is the console text at
        # that point, which is cumulative and therefore includes launch.
        n = st.get('mm10_sent')
        blocks = re.findall(r'SIX_MEDIA_OPEN_CAS_SEED=(\d+)', con)
        if n is None:
            st['mm10_base'] = len(blocks)
            send('sh /tmp/nac/nac-evidence.sh media media')
            st['mm10_sent'] = now
            print('SIX media moment1 launch sampling', flush=True)
            return True
        if blocks and len(blocks) > st.get('mm10_base', 0):
            mom['launch']['text'] = con
            mom['launch']['cas'] = int(blocks[-1])
            print(MOT.moment_summary({'moment': 'launch',
                                      'cas_seed': mom['launch']['cas'],
                                      'stat_spy': 0}), flush=True)
            # A configured click plan owns the whole browse sequence: skip
            # the hardcoded SOURCES/select moment clicks so no button is
            # activated twice.
            if parse_media_clicks(os.environ.get('SIX_MEDIA_CLICKS', '')):
                st['stage'] = 13
            else:
                st['stage'] = 11
                st['mm11_at'] = now
            return True
        if now - n > MEDIA_MOMENT_WAIT:
            # No answer: keep the sample anyway (absent text == zero opens),
            # but say out loud that the guest snapshot was not confirmed.
            mom['launch']['text'] = con
            mom['launch']['unconfirmed'] = True
            print('SIX media moment1 guest snapshot NOT confirmed; sample is '
                  'the console text only', flush=True)
            if parse_media_clicks(os.environ.get('SIX_MEDIA_CLICKS', '')):
                st['stage'] = 13
            else:
                st['stage'] = 11
                st['mm11_at'] = now
        return True
    if st['stage'] == 11:
        if not st.get('mm11_clicked'):
            st['mm11_clicked'] = send_media_click(server, *MEDIA_SOURCES_XY, 'sources')
            save(server, '01-media-moment1-launch')
            print('SIX media moment2 SOURCES click queued=' +
                  str(st['mm11_clicked']), flush=True)
            st['mm11_at'] = now
            return True
        if now - st['mm11_at'] < MEDIA_MOMENT_WAIT:
            return True
        mom['sources']['text'] = con
        save(server, '01-media-moment2-sources')
        print('SIX media moment2 sampled after SOURCES', flush=True)
        st['stage'] = 12
        st['mm12_at'] = now
        return True
    if st['stage'] == 12:
        if not st.get('mm12_clicked'):
            st['mm12_clicked'] = send_media_click(server, *MEDIA_SELECT_XY, 'select')
            print('SIX media moment3 select click queued=' +
                  str(st['mm12_clicked']), flush=True)
            st['mm12_at'] = now
            return True
        if now - st['mm12_at'] < MEDIA_MOMENT_WAIT:
            return True
        mom['select']['text'] = con
        save(server, '01-media-moment3-select')
        print('SIX media moment3 sampled after select', flush=True)
        st['stage'] = 13
        return True
    if st['stage'] == 13:
        samples = {m: (mom[m].get('text') or '') for m in MOT.MOMENTS}
        result = MOT.classify_moments(samples)
        result['next'] = MOT.next_step(
            result['verdict'],
            redirect_ambiguous=bool(result.get('redirect_ambiguous')),
            redirected=bool(result.get('redirected_opens')),
            malformed=bool(result.get('malformed_opens')))
        result['evidence'] = str(EV)
        result['sources_click_queued'] = bool(st.get('mm11_clicked'))
        result['select_click_queued'] = bool(st.get('mm12_clicked'))
        result['launch_snapshot_unconfirmed'] = bool(
            mom['launch'].get('unconfirmed'))
        result['vehicle_tested'] = False
        result['installable'] = False
        (EV / 'media-open-trigger.json').write_text(
            json.dumps(result, indent=2) + '\n')
        st['media_open_trigger'] = result
        rec['media_open_trigger'] = result['verdict']
        print('SIX MEDIA_OPEN_TRIGGER ' + json.dumps(result, sort_keys=True),
              flush=True)
        plan = parse_media_clicks(os.environ.get('SIX_MEDIA_CLICKS', ''))
        if plan:
            st['media_click_plan'] = plan
            st['mc_index'] = 0
            st['stage'] = 14
            return True
        if media_playback_enabled():
            st['stage'] = 15
            return True
        st['stage'] = 3
        return True
    if st['stage'] == 14:
        # Data-driven browse clicks (Wave 3F): SIX_MEDIA_CLICKS is a
        # semicolon list of "x,y,label" in the media stream's own app-local
        # frame. Each click goes through the same NACI burst as the moment
        # clicks; with NAC_RT_MEDIA_TOUR=1 the guest bridge completes the
        # release through the stock UiKit focus/activate channel and logs
        # NAC_MEDIA_ACTIVATE. Every click is followed by a bounded wait and
        # a frame capture, so the run records exactly which click moved the
        # real UI and which did not (queued alone is never a claim).
        plan = st.get('media_click_plan') or []
        i = st.get('mc_index', 0)
        if i >= len(plan):
            clicks = st.get('media_clicks') or []
            shas = [c.get('frame', {}).get('sha256') for c in clicks]
            result = {
                'clicks': clicks,
                'distinct_frames': len({s for s in shas if s}),
                'all_identical': len({s for s in shas if s}) <= 1 and bool(shas),
                'plan': [{'x': x, 'y': y, 'label': l} for x, y, l in plan],
                'moment_wait_secs': MEDIA_MOMENT_WAIT,
                'vehicle_tested': False,
                'installable': False,
            }
            (EV / 'media-clicks.json').write_text(
                json.dumps(result, indent=2) + '\n')
            print('SIX MEDIA_CLICKS_DONE ' + json.dumps(
                {'n': len(clicks), 'distinct_frames': result['distinct_frames'],
                 'all_identical': result['all_identical']}, sort_keys=True),
                flush=True)
            st['media_clicks_result'] = result
            if media_playback_enabled():
                st['stage'] = 15
                return True
            st['stage'] = 3
            return True
        x, y, label = plan[i]
        if not st.get('mc_sent'):
            ok = send_media_click(server, x, y, label)
            st.setdefault('media_clicks', []).append(
                {'index': i, 'label': label, 'x': x, 'y': y, 'queued': ok})
            st['mc_sent'] = True
            st['mc_at'] = now
            print(f'SIX media browse click {i} label={label} x={x} y={y} '
                  f'queued={ok}', flush=True)
            return True
        if now - st['mc_at'] < MEDIA_MOMENT_WAIT:
            return True
        info = save(server, f'01-media-click{i}-{label}')
        st['media_clicks'][-1]['frame'] = info
        print(f'SIX media browse click {i} label={label} captured '
              f'nonblack={info.get("nonblack")} '
              f'sha={(info.get("sha256") or "")[:12]} '
              f'seq={info.get("sequence")}', flush=True)
        st['mc_index'] = i + 1
        st['mc_sent'] = False
        st['mc_at'] = now
        return True
    if st['stage'] == 15:
        # Opt-in live playback probe (Wave 3F objective 2): one bounded guest
        # command runs the real D-Bus playback surface against the shipped
        # mms and the stock PulseAudio null sink, logging NAC_MEDIA_PLAYBACK_*
        # markers to the console. The witness only records what the guest
        # printed; a marker that never appears is reported as absent.
        if not st.get('mp_sent'):
            send('sh /tmp/nac/nac-media-playback.sh')
            st['mp_sent'] = True
            st['mp_at'] = now
            print('SIX media playback probe command sent', flush=True)
            return True
        if now - st['mp_at'] < MEDIA_PLAYBACK_WAIT:
            return True
        con2 = console()
        lines = [l.strip() for l in con2.splitlines()
                 if 'NAC_MEDIA_PLAYBACK' in l]
        result = {
            'markers': lines[-120:],
            'marker_count': len(lines),
            'waited_secs': MEDIA_PLAYBACK_WAIT,
            'command': 'sh /tmp/nac/nac-media-playback.sh',
            'vehicle_tested': False,
            'installable': False,
        }
        (EV / 'media-playback.json').write_text(
            json.dumps(result, indent=2) + '\n')
        print('SIX MEDIA_PLAYBACK_DONE ' + json.dumps(
            {'marker_count': len(lines)}, sort_keys=True), flush=True)
        st['media_playback_result'] = result
        st['stage'] = 3
        return True
    st['stage'] = 3
    return True


def send_media_click(server, x: int, y: int, label: str) -> bool:
    """One stock NACI click straight to the media stream, in its own frame.

    Raw `handleMouseEvent` is consumed by the shipped BaseScreen (run1), so
    the honest vehicle-input analogue for a button is the focus/activate
    channel. The bridge completes a delivered click on the carousel only; for
    an app surface this sends the NACI burst and records it, and the verdict
    never depends on the click having activated -- it depends on whether a CAS
    open appears afterwards.
    """
    burst = getattr(server, 'queue_click_burst_stream', None)
    ok = bool(burst and burst('media', x, y))
    print(f'SIX media click {label} x={x} y={y} queued={ok}', flush=True)
    return ok


def nav_holder_observation(con: str) -> dict:
    """Read the TH-NH-1/U1a holder + gate markers without turning them into
    a pass.

    The preload is a labelled, contract-faithful stand-in (a manager object
    SHAPE, never a service, never a store).  `manager_real` is the goal
    marker `NAC_NAV_HOLDER MANAGER state=real`; the crash counts come from
    the evidence script's whole-log counts, not from a truncated tail.
    `verdict` is the explicit wording the nav-holder plan note (2026-12-07)
    asks for, and it never says more than the markers do.
    """
    lines = [l.strip() for l in con.splitlines()
             if l.lstrip().startswith('NAC_NAV_HOLDER ')]
    gate = [l.strip() for l in con.splitlines()
            if l.lstrip().startswith('NAC_NAV_PERS_GATE ') or
            l.lstrip().startswith('NAC_NAV_PERS_STORE ') or
            l.lstrip().startswith('NAC_NAV_PERS_KEY ')]
    base = holder = bound = None
    managers = []
    for line in lines:
        for tok in line.split():
            if tok.startswith('bias='):
                base = tok.split('=', 1)[1]
            elif tok.startswith('holder='):
                holder = tok.split('=', 1)[1]
            elif tok.startswith('manager=') or tok.startswith('before='):
                managers.append(tok.split('=', 1)[1])
        if ' BIND ' in line:
            bound = ' ok=1' in line
    counts = {}
    for line in con.splitlines():
        s = line.strip()
        for name in ('38F8B2CC', '3823A168'):
            key = 'SIX_NAV_CRASH_' + name + '='
            if s.startswith(key):
                try:
                    counts['0x' + name.lower()] = int(s.split('=', 1)[1])
                except ValueError:
                    counts['0x' + name.lower()] = None
    manager_real = any('MANAGER state=real' in l for l in lines)
    this_bad = any('this_bad=1' in l for l in gate)
    gate_rc = None
    for l in gate:
        if 'site=0x3823a178' in l:
            for tok in l.split():
                if tok.startswith('rc='):
                    try:
                        gate_rc = int(tok.split('=', 1)[1])
                    except ValueError:
                        gate_rc = None
    fd04_rc = None
    for l in gate:
        if l.startswith('NAC_NAV_PERS_KEY '):
            for tok in l.split():
                if tok.startswith('fd04_rc='):
                    try:
                        fd04_rc = int(tok.split('=', 1)[1])
                    except ValueError:
                        fd04_rc = None
    crash_168 = counts.get('0x3823a168')
    if manager_real and crash_168 == 0:
        verdict = ('gate_passed: MANAGER state=real and the 0x3823a168 fault '
                   'is gone')
    elif manager_real:
        verdict = ('gate_passed_manager_real_but_0x3823a168_still_counted: '
                   'the crash PC did NOT move')
    elif this_bad:
        verdict = ('U1a_open: this_bad=1 (the object in the gate `this` role '
                   'is not a shipped object) with 0x3823a168=%s' % crash_168)
    elif crash_168:
        verdict = ('U1a_open: still 0x3823a168 (mutex-object identity still '
                   'wrong)')
    else:
        verdict = ('no_claim: no gate markers and no 0x3823a168 count in this '
                   'console')
    return {
        'markers': lines[-16:],
        'gate_markers': gate[-16:],
        'bias': base,
        'holder': holder,
        'bound': bound,
        'managers': managers[-6:],
        'manager_real': manager_real,
        'this_bad': this_bad,
        'gate_rc_first': gate_rc,
        'fd04_rc': fd04_rc,
        'crash_counts': counts,
        'verdict': verdict,
        # kept for older readouts that keyed on the single 0x38f8b2cc count
        'crash_0x38f8b2cc_count': counts.get('0x38f8b2cc'),
    }


def nav_acceptance_verdict(con: str):
    """T-NAV-4 acceptance, computed only from markers in the console.

    Proved when, in this one boot:
      * the provider announced itself (NAC_PROFILE_PROVIDER_READY) and
        answered at least one request (NAC_PROFILE_PROVIDER_REQUEST), and
      * the nav app log shows a shipped NDS diagnostic, and
      * no profile-stub crash text appears after the provider was ready.
    A boot where the app dies before the provider starts, or where the NDS
    diagnostics never appear, is reported as no_claim with the reason — it
    is never rounded up to a pass.
    """
    ready = [l for l in con.splitlines() if 'NAC_PROFILE_PROVIDER_READY' in l]
    hook = [l for l in con.splitlines()
            if 'NAC_MOCK_PROFILE_PROVIDER_HOOK' in l]
    req = [l for l in con.splitlines() if 'NAC_PROFILE_PROVIDER_REQUEST' in l]
    diag = [d for d in NDS_DIAGS if d in con]
    crash = [c for c in PROFILE_CRASH if c in con]
    launched = 'NAC_TILE_APP_LAUNCH tile=nav' in con
    verdict = {
        'provider_ready': bool(ready),
        'hook_started': bool(hook),
        'provider_requests': len(req),
        'nds_diagnostics': diag,
        'profile_crash_text': crash,
        'nav_launched': launched,
    }
    if ready and req and diag and not crash:
        verdict['result'] = 'proved'
        verdict['reason'] = ('provider served requests and the engine '
                             'reached its own NDS diagnostics')
    elif not ready:
        verdict['result'] = 'no_claim'
        verdict['reason'] = 'provider never started in this boot'
    elif not req:
        verdict['result'] = 'no_claim'
        verdict['reason'] = ('provider started but was never asked: the '
                             'engine is still not talking to this endpoint')
    elif crash and not diag:
        verdict['result'] = 'no_claim'
        verdict['reason'] = ('profile-stub crash text still present and no '
                             'NDS diagnostic: provider did not take effect')
    elif diag and crash:
        verdict['result'] = 'no_claim'
        verdict['reason'] = ('NDS diagnostics seen, but profile-stub crash text '
                             'is also present: cannot attribute the diagnostics '
                             'to the provider without separating the two')
    else:
        verdict['result'] = 'no_claim'
        verdict['reason'] = ('provider answered but no NDS diagnostic reached '
                             'the console: the engine stopped somewhere else '
                             '(inspect SIX_NAV_DIAG2_* in the console)')
    return verdict


def main() -> int:
    # setdefault so a cloud caller can tone down the serial-flooding debug
    # flags (e.g. NAC_RT_DBUS_TRACE=0) on slow TCG boots; unset env keeps the
    # previous defaults exactly.
    for key, value in {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_DBUS_TRACE': '1', 'NAC_RT_AEC_DEBUG': '1',
        # The passive watcher is read-only and gives the HOME/evidence dump the
        # master's own signals; without it a HOME claim has no bus evidence.
        'NAC_RT_DBUS_WATCH': '1',
        # Match run-real.sh: deterministic profile delivery avoids the
        # observed pre-carousel Master stall. An explicit 0 keeps stock mode.
        'NAC_PROFILE_DET': '1',
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal',
        'NAC_RT_HMI_TAIL': '0',
        'NAC_RT_DLT': '0',
        'NAC_TILE_MAX_APPS': '2',
    }.items():
        os.environ.setdefault(key, value)

    # ---- lane fixtures required for the on-demand Apps/Internet tile ------
    # The shipped Apps tile is only shown through the stock LUC path, and that
    # path needs three things a cold emulator rootfs does not ship. They are
    # data/control fixtures only: every pixel still comes from the shipped
    # binary (no fake renders), and each can be overridden by the caller.
    #   NAC_RT_SEED_RCT=1          per-application persistence RCTs. A real car
    #       has these on its factory partition; without one the app's persistence
    #       client aborts with SIGABRT (rc=134). This is the abort root-caused in
    #       evidence/apps-rct-fix-1.
    #   NAC_W1_ONCE=1              run only the foreground internal-app broker
    #       sequence, so the HMIInternalApplication broker descriptor keeps the
    #       type set by setHMIInternalAppId and the tile router's stock
    #       sltMainScreenActive call is accepted (lucshow-6 fix #1).
    #   NAC_RT_TILE_LUC_SET_APP=1  supply the last-user-context app id itself;
    #       without it the master never starts the LUC app and the tile opens no
    #       stream at all.
    for key, value in {
        'NAC_RT_SEED_RCT': '1',
        'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1',
    }.items():
        os.environ.setdefault(key, value)
    # The working reference lane (w6-app-lucshow-6) also ran the app-service
    # hooks and the foreground W1 broker registration; without them the apps
    # and nav LUC context calls (CKey::save(QString: <unit>)) return FALSE and
    # the master never updates mRequestedAppId / never emits sgnShowMainScreen.
    if 'apps' in SELECTED or 'nav' in SELECTED:
        os.environ.setdefault('NAC_RT_APP_SERVICES', '1')
        os.environ.setdefault('NAC_W1_BROKER_HOOK', '1')
    # G6: the shipped Internet app logs its HMI core only through DLT
    # ("InternetHMIMain::InternetHMIMain(...) Connecting to LUC"), so with
    # the NAC_RT_DLT=0 default that aggregator marker is unobservable
    # (evidence/internet-app-dbus-2026-12-10-slot4 vs the w6-app-lucshow-*
    # runs, which had NAC_RT_DLT=1 and showed the line). Default it on for
    # the apps WiFi-mock lane only (G6 is an apps-tile verdict); the caller
    # can still tone it down. Scoped to 'apps' so the nav lane keeps dev's
    # original no-DLT-default behaviour.
    if 'apps' in SELECTED and os.environ.get('NAC_WIFI_MOCK') == '1':
        os.environ.setdefault('NAC_RT_DLT', '1')
    # Opt-in HOME-path trace in the real master (ClientBroker ->
    # HMIMaster::forceInputNotification -> CommandManager). The shim is inert
    # unless NAC_HOME_TRACE=1; the guest forwards it verbatim.
    if os.environ.get('SIX_HOME_TRACE', '0') not in ('', '0'):
        os.environ['NAC_HOME_TRACE'] = '1'
    # Skip the Swift/AppKit build; the witness below replaces the viewer loop.
    run_visible_emu.build_native_viewer = lambda *a, **k: 'witness-headless'
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    # Ports come from the ONE source of truth (tools/qemu_slots.py), in the
    # fleet precedence order: an explicit SIX_PORTS (the supported override a
    # lane uses instead of patching this argv) wins, then the slot the gate
    # assigned or the lane pinned, then the historic 5555-5561 base.
    import qemu_slots
    slot = qemu_slots.resolve_slot()
    sys.argv = (['six-tile-witness', '--mode', 'combined', '--skip-build',
                 '--console-commands', '--tile-router']
                + qemu_slots.lane_args(
                    slot,
                    explicit_ports=os.environ.get('SIX_PORTS'),
                    explicit_names=os.environ.get('SIX_PORT_NAMES'))
                + ['--scale', '1'])
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    global RUN_T0, EV
    RUN_T0 = time.monotonic()
    rc = run_visible_emu.main()
    # ---- boot retry (opt-out: SIX_BOOT_RETRIES=0) -------------------------
    # The master-init stall is a ~50 % event on this host: the process starts
    # but never takes org.ovip.uifwk, so the witness stops at preflight and
    # NO HOME/app code runs (home-fleet m22b 191 s, m24 206 s vs m23 82 s
    # owned in 33 s). Root cause is still open (m24 stderr stops after
    # sensorserver setSignals, i.e. before the master's own RequestName).
    # A second boot is honest only if it is labelled: the first attempt keeps
    # its own evidence directory and its no-claim, and this marker names the
    # reason. The retry never re-runs a run that had a real verdict.
    # Measured 2026-12-01: the B8 master stall still hits roughly every second
    # boot on the owner Mac, and a stalled boot produces no result at all. Three
    # retries turn that into a ~90 % chance of one usable boot without changing
    # what is claimed (each attempt is labelled and the last one decides).
    retries = int(os.environ.get('SIX_BOOT_RETRIES', '3'))
    if retries > 0:
        summary = EV / 'summary.json'
        why = None
        try:
            s = json.loads(summary.read_text())
            if s.get('no_claim') and s.get('tag') == 'no-master':
                why = 'no_master'
        except (OSError, ValueError):
            why = None
        if why:
            attempt = int(os.environ.get('SIX_BOOT_ATTEMPT', '1')) + 1
            first = EV
            EV = first.parent / (first.name + '-attempt%d' % attempt)
            EV.mkdir(parents=True, exist_ok=True)
            os.environ['SIX_EVIDENCE'] = str(EV)
            os.environ['SIX_BOOT_ATTEMPT'] = str(attempt)
            print('SIX_BOOT_RETRY reason=%s attempt=%d first=%s'
                  % (why, attempt, first), flush=True)
            RUN_T0 = time.monotonic()
            rc = run_visible_emu.main()
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
