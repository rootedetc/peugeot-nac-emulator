#!/usr/bin/env python3
"""Fail-closed HOME/app-switch acceptance: exactly one fresh boot per tile.

The six-tile sequential witness shares one boot between all tiles. That is the
right lane for breadth, but it cannot give every tile a fair HOME attempt once
the shipped HMI has died: a crash on tile N removes the guest surface every
later tile needs. This runner instead gives each tile its own boot:

    carousel -> tile click -> real app frame -> stock HOME -> counted carousel

Each tile is delegated to ``tools/six_tile_witness.py`` with
``SIX_TILES=<tile>``, a fresh ``SIX_EVIDENCE`` directory and
``SIX_BOOT_RETRIES=0``, so one tile never reuses another tile's HMI process and
a no-master/stalled boot cannot silently turn into a second boot.

Acceptance rules (all additive to the existing witness; none are relaxed)
-------------------------------------------------------------------------
* OPEN / app switch-in: the tile click was queued in the guest, the shipped
  app launched, its stream delivered a real 1920x720 frame from
  ``glReadPixels``/eglSwapBuffers, and the saved frame re-hashes to the
  summary's raw-RGB SHA-256 at or above the tile's threshold.
* HOME / app switch-back: the guest acknowledged the stock
  ``ClientBroker::sltForceInputNotification(0x20)`` command, and
  ``NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml`` was
  counted STRICTLY higher after the command than before it, with a real
  1920x720 ``hmi`` frame whose hash also re-hashes. ``guest-marker`` is NOT
  accepted here: this runner requires the counted show.
* ONE BOOT: an evidence directory or witness log that records a boot retry is
  rejected, and the delegated witness is forced to ``SIX_BOOT_RETRIES=0``.
* A summary must contain exactly the requested tile and end with ``tag=final``;
  ``no-master``, ``stalled``, ``timeout``, ``guest-exit``, host-focus-only
  HOME and drawn diagnostic pages all fail.

Scope note: this is per-tile isolation, not a cross-tile A->B switch claim.
Within one tile's boot it proves the carousel->app and app->carousel
transitions. A separate sequential run is still needed to prove switching
between two live apps in one HMI process.

Usage
-----
    # live (QEMU; must be inside the gate). One dispatch per HOME attempt:
    # no NAC_HOME_PROBE, no candidate re-press; crash instrumentation on.
    NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_QEMU_KEEPALIVE_GRACE=300 \
    NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_CRASH_PRELOAD=1 \
    NAC_RT_STATUSLINE_FORCE=0 SIX_HOME_TRACE=1 NAC_HOME_HKS=1 \
    NAC_HOME_SSW=1,0x24,5 NAC_HOME_CMD_RETRIES=1 \
    SIX_APP_WAIT=180 SIX_DEADLINE=2400 \
    sh tools/qemu_gate.sh python3 -u tools/home_switch_witness.py \
        --evidence "$PWD/evidence/home-accept-2026-12-06/run1"

    # audit an existing run (no QEMU)
    python3 tools/home_switch_witness.py --no-run \
        --evidence "$PWD/evidence/home-accept-2026-12-06/run1"

    # offline contract self-test (no QEMU)
    python3 tools/home_switch_witness.py --self-test

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import full_os_witness as fow  # noqa: E402

WITNESS = ROOT / 'tools' / 'six_tile_witness.py'
TILES = fow.ALL_TILES
COUNTER_PROOF = 'guest-hmi-carousel-show'
REPORT_NAME = 'home_accept_report.json'
ATTEMPT_DIR = re.compile(r'-attempt\d+$')
BOOT_RETRY_MARKER = 'SIX_BOOT_RETRY'


def witness_env(tile: str, evidence: Path, app_wait: float,
                base: dict | None = None) -> dict:
    """Environment for exactly one tile boot.

    The retry knobs are removed from the inherited environment first: leaving
    ``SIX_BOOT_ATTEMPT`` behind would make the witness believe it is already a
    retry, and leaving ``SIX_BOOT_RETRIES`` at its default would let one tile
    boot up to three times without a separately labelled evidence directory.
    """
    env = dict(os.environ if base is None else base)
    for key in ('SIX_SCREEN_TOUR', 'SIX_TILES', 'SIX_EVIDENCE',
                'SIX_BOOT_ATTEMPT', 'SIX_BOOT_RETRIES'):
        env.pop(key, None)
    env.update({
        'SIX_TILES': tile,
        'SIX_EVIDENCE': str(evidence),
        'SIX_APP_WAIT': str(app_wait),
        'SIX_BOOT_RETRIES': '0',
        'SIX_BOOT_ATTEMPT': '1',
    })
    # Fleet rule: every lane except instant-boot parks the stream probe off.
    env.setdefault('NAC_RT_STREAM_PARK', '0')
    env.setdefault('NAC_RT_SMP', '1')
    return env


def boot_count_fails(tile: str, evidence: Path, summary: dict) -> list[str]:
    """Reject any evidence that shows more than the one intended boot."""
    fails: list[str] = []
    if ATTEMPT_DIR.search(evidence.name):
        fails.append(f'{tile}: evidence dir {evidence.name!r} is a boot retry')
    recorded = str(summary.get('evidence') or '')
    if recorded:
        recorded_dir = Path(recorded)
        if ATTEMPT_DIR.search(recorded_dir.name):
            fails.append(f'{tile}: witness wrote a retry attempt dir '
                         f'{recorded_dir.name!r}')
    try:
        attempt = int(summary.get('boot_attempt') or 1)
    except (TypeError, ValueError):
        attempt = 99
    if attempt != 1:
        fails.append(f'{tile}: summary boot_attempt={attempt}, not 1')
    log = evidence / 'witness.log'
    try:
        text = log.read_text(errors='replace')
    except OSError:
        text = ''
    if BOOT_RETRY_MARKER in text:
        fails.append(f'{tile}: witness.log records {BOOT_RETRY_MARKER}')
    return fails


def validate_journey(tile: str, summary: dict, evidence: Path) -> list[str]:
    """Strict per-tile verdict. Returns every failure; empty means PASS.

    ``fow.validate_tile_evidence`` already enforces the real app frame, the
    saved-frame hash, the app-stream attribution, the bridge/GL markers, the
    real HMI HOME frame and ``home_show_count > home_show_baseline``. This
    wrapper adds the one-boot rule, the counted-only proof rule and the
    click/launch/stream facts that the matrix validator leaves to the summary.
    """
    fails: list[str] = []
    if not isinstance(summary, dict):
        return [f'{tile}: summary is not an object']
    if summary.get('error'):
        return [f'{tile}: {summary["error"]}']
    if list(summary.get('tiles') or []) != [tile]:
        fails.append(f'{tile}: summary tiles={summary.get("tiles")!r}, '
                     'expected exactly this one tile')
    if summary.get('tag') != 'final':
        fails.append(f'{tile}: summary tag={summary.get("tag")!r}, not final')
    if summary.get('no_claim'):
        fails.append(f'{tile}: summary is labelled no_claim')
    detail = (summary.get('detail') or {}).get(tile)
    if not isinstance(detail, dict):
        return fails + [f'{tile}: no detail block']

    # Counted-only HOME. The older guest-marker alternative is deliberately not
    # accepted here: the assignment asks for counted requestShow evidence.
    if detail.get('home_proof') != COUNTER_PROOF:
        fails.append(f'{tile}: home_proof={detail.get("home_proof")!r}, '
                     f'not {COUNTER_PROOF!r}')
    base = detail.get('home_show_baseline')
    count = detail.get('home_show_count')
    if type(base) is not int or type(count) is not int:
        fails.append(f'{tile}: HOME count not recorded '
                     f'(baseline={base!r} count={count!r})')
    elif count <= base:
        fails.append(f'{tile}: HOME requestShow count={count} is not > '
                     f'baseline={base}')

    # The carousel -> app switch must be a real guest click/launch/frame, not
    # just an app process that happened to be alive.
    for key in ('queued', 'launched', 'connected', 'home_queued'):
        if detail.get(key) is not True:
            fails.append(f'{tile}: {key}={detail.get(key)!r}, not true')
    pixels = detail.get('pixels')
    threshold = detail.get('threshold')
    if type(pixels) is not int or type(threshold) is not int:
        fails.append(f'{tile}: pixel count/threshold not recorded')
    elif pixels < threshold:
        fails.append(f'{tile}: raw app pixels={pixels} below threshold={threshold}')

    fails += fow.validate_tile_evidence(tile, summary, evidence)
    if detail.get('home_proof') == COUNTER_PROOF:
        fails += fow._validate_home(tile, detail, evidence, COUNTER_PROOF)
    fails += boot_count_fails(tile, evidence, summary)
    return list(dict.fromkeys(fails))


def load_summary(evidence: Path) -> dict:
    try:
        return json.loads((evidence / 'summary.json').read_text())
    except (OSError, ValueError):
        return {'pass': False, 'error': 'missing/invalid summary.json'}


def run_tile(tile: str, root: Path, app_wait: float) -> dict:
    """Run exactly one fresh boot for one tile; never reuse an old run dir."""
    target = root / tile
    if target.exists() and any(target.iterdir()):
        return {'tile': tile, 'pass': False, 'seconds': 0.0,
                'evidence': str(target),
                'fails': [f'{tile}: refusing to overwrite non-empty run dir']}
    target.mkdir(parents=True, exist_ok=True)
    env = witness_env(tile, target, app_wait)
    (target / 'run_env.json').write_text(json.dumps({
        'tile': tile,
        'witness': str(WITNESS),
        'started': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'env': {k: v for k, v in sorted(env.items())
                if k.startswith(('SIX_', 'NAC_'))},
        'vehicle_tested': False,
        'installable': False,
    }, indent=2) + '\n')
    started = time.time()
    proc = subprocess.run(
        [sys.executable, '-u', str(WITNESS)],
        cwd=ROOT, env=env, text=True, capture_output=True)
    (target / 'witness.log').write_text(proc.stdout + proc.stderr)
    summary = load_summary(target)
    fails = validate_journey(tile, summary, target)
    return {
        'tile': tile,
        'pass': not fails,
        'rc': proc.returncode,
        'seconds': round(time.time() - started, 1),
        'evidence': str(target),
        'fails': fails,
        'summary': summary,
    }


def run_no_run(tile: str, root: Path) -> dict:
    target = root / tile
    summary = load_summary(target)
    fails = validate_journey(tile, summary, target)
    return {
        'tile': tile,
        'pass': not fails,
        'rc': 0 if not fails else 1,
        'seconds': 0.0,
        'evidence': str(target),
        'fails': fails,
        'summary': summary,
    }


def _good_tile_evidence(base: Path, tile: str) -> tuple[dict, Path]:
    """Real-looking synthetic summary for the offline self-test (no QEMU)."""
    tile_dir = base / tile
    tile_dir.mkdir(parents=True)
    app_ppm = tile_dir / f'{tile}.ppm'
    home_ppm = tile_dir / f'{tile}-home.ppm'
    app_sha = fow._write_ppm(app_ppm, colour=b'\x10\x20\x30')
    home_sha = fow._write_ppm(home_ppm, colour=b'\x40\x50\x60')
    detail = {
        'open': True, 'home': True, 'home_queued': True,
        'home_proof': COUNTER_PROOF,
        'home_show_baseline': 2, 'home_show_count': 3,
        'queued': True, 'launched': True, 'connected': True,
        'bridge_loaded': True, 'gl_swap': True, 'capture_skip': False,
        'pixels': 5000, 'threshold': 1000,
        'frame': {'w': 1920, 'h': 720, 'stream': tile, 'sha256': app_sha,
                  'source': 'glReadPixels', 'ppm': str(app_ppm)},
        'home_frame': {'w': 1920, 'h': 720, 'stream': 'hmi',
                       'sha256': home_sha, 'ppm': str(home_ppm)},
    }
    return ({
        'tiles': [tile], 'pass': True, 'drawn_page': False,
        'no_claim': False, 'tag': 'final',
        'detail': {tile: detail},
        'vehicle_tested': False, 'installable': False,
    }, tile_dir)


def run_self_test(verbose: bool = True) -> int:
    checks = []

    def check(cond, msg):
        if not cond:
            raise AssertionError('HOME-ACCEPT SELF-TEST FAIL: ' + msg)
        checks.append(msg)
        if verbose:
            print('PASS ' + msg, flush=True)

    with tempfile.TemporaryDirectory(prefix='home-accept-self-test-') as td:
        root = Path(td)
        good, tile_dir = _good_tile_evidence(root, 'media')
        check(not validate_journey('media', good, tile_dir),
              'counted-show + real app/HMI frames pass')

        def changed(key, value):
            import copy
            data = copy.deepcopy(good)
            data['detail']['media'][key] = value
            return data

        check(validate_journey('media', changed('home_proof', 'guest-marker'),
                               tile_dir),
              'uncounted guest-marker HOME is rejected')
        check(validate_journey('media', changed('home_show_count', 2), tile_dir),
              'home_show_count == baseline is rejected')
        check(validate_journey('media', changed('home_show_count', None),
                               tile_dir),
              'missing HOME count is rejected')
        check(validate_journey('media', changed('home', False), tile_dir),
              'home=false is rejected')
        check(validate_journey('media', changed('queued', False), tile_dir),
              'unclicked tile is rejected')
        check(validate_journey('media', changed('pixels', 999), tile_dir),
              'raw pixels below threshold are rejected')
        home_bad = dict(good['detail']['media']['home_frame'], stream='media')
        check(validate_journey('media', changed('home_frame', home_bad),
                               tile_dir),
              'HOME frame from the app stream is rejected')

        multi = dict(good, tiles=['media', 'apps'])
        check(validate_journey('media', multi, tile_dir),
              'a multi-tile summary is rejected')
        check(validate_journey('media', dict(good, tag='no-master'), tile_dir),
              'no-master summary is rejected')
        check(validate_journey('media', dict(good, no_claim=True), tile_dir),
              'no_claim summary is rejected')

        retry_dir = root / 'media-attempt2'
        retry_dir.mkdir()
        check(boot_count_fails('media', retry_dir, good),
              'a retry evidence directory is rejected')
        log_dir = root / 'media-log'
        log_dir.mkdir()
        (log_dir / 'witness.log').write_text('SIX_BOOT_RETRY reason=no_master\n')
        check(boot_count_fails('media', log_dir, good),
              'a witness log with a boot retry is rejected')

        forged = changed('home_frame',
                         dict(good['detail']['media']['home_frame'],
                              sha256='0' * 64))
        check(validate_journey('media', forged, tile_dir),
              'forged HOME frame hash is rejected')

        env = witness_env('media', Path('/tmp/x'), 120, base={
            'SIX_BOOT_RETRIES': '3', 'SIX_BOOT_ATTEMPT': '2',
            'SIX_SCREEN_TOUR': '/tmp/tour.json', 'NAC_RT_STREAM_PARK': '0',
        })
        check(env['SIX_BOOT_RETRIES'] == '0' and env['SIX_BOOT_ATTEMPT'] == '1',
              'retry knobs are forced to one boot')
        check(env['SIX_TILES'] == 'media'
              and env['SIX_EVIDENCE'] == '/tmp/x'
              and 'SIX_SCREEN_TOUR' not in env,
              'per-tile environment is built without a screen tour')

    if verbose:
        print(f'\nHOME-ACCEPT SELF-TEST PASS: {len(checks)} checks, 0 QEMU, '
              'synthetic summary/PPM evidence only', flush=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tiles', default=None,
                    help='comma-separated tiles (default: all six)')
    ap.add_argument('--evidence', type=Path, default=None,
                    help='evidence root; defaults to a fresh timestamped dir')
    ap.add_argument('--app-wait', type=float, default=180.0,
                    help='per-tile app frame wait in seconds')
    ap.add_argument('--no-run', action='store_true',
                    help='validate existing evidence only (no QEMU)')
    ap.add_argument('--self-test', action='store_true',
                    help='synthetic evidence self-test (no QEMU)')
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()

    tiles = tuple(t for t in (args.tiles or ','.join(TILES)).split(',') if t)
    unknown = [t for t in tiles if t not in TILES]
    if unknown:
        ap.error(f'unknown tile(s): {unknown}; choose from {TILES}')
    if args.evidence is None:
        args.evidence = ROOT / 'evidence' / (
            'home-accept-' + time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
    root = args.evidence
    if args.no_run:
        root.mkdir(parents=True, exist_ok=True)   # report only; no tile writes
    else:
        if os.environ.get('NAC_QEMU_GATE_HELD') != '1':
            print('home-accept: refusing to boot outside tools/qemu_gate.sh '
                  '(NAC_QEMU_GATE_HELD is not 1)', file=sys.stderr)
            return 2
        root.mkdir(parents=True, exist_ok=True)
        existing = [t for t in tiles
                    if (root / t).exists() and any((root / t).iterdir())]
        if existing:
            print(f'home-accept: refusing to overwrite non-empty evidence for '
                  f'{existing} under {root}', file=sys.stderr)
            return 2

    results = []
    for tile in tiles:
        print(f'HOME ACCEPT tile={tile} start', flush=True)
        result = (run_no_run(tile, root) if args.no_run
                  else run_tile(tile, root, args.app_wait))
        results.append(result)
        print(f'HOME ACCEPT tile={tile} status='
              f'{"PASS" if result["pass"] else "FAIL"} '
              f'fails={result["fails"]}', flush=True)

    ok = bool(results) and all(r['pass'] for r in results)
    report = {
        'pass': ok,
        'mode': 'no-run' if args.no_run else 'one-boot-per-tile',
        'tiles': list(tiles), 'results': results,
        'rules': {
            'open': 'real tile-stream frame + guest click/launch + hashes',
            'home': 'counted carousel requestShow strictly above baseline '
                    '+ real hmi frame',
            'boots_per_tile': 1,
            'guest_marker_accepted': False,
            'vehicle_tested': False, 'installable': False,
        },
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    (root / REPORT_NAME).write_text(json.dumps(report, indent=2) + '\n')
    print(f'HOME ACCEPT DONE pass={ok} evidence={root}', flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
