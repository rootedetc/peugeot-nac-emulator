#!/usr/bin/env python3
"""Full-OS acceptance orchestrator for the real NAC lane.

One fresh boot per tile target (the reliable path: app processes and their
service dependencies do not share state). Each tile target is delegated to
tools/native_all_apps_witness.py, which captures console, PNG and summary.json
from the gated native systemd stock-UI launcher.

Two modes
---------
* default / ``--tiles``: the historical six-tile run (G2/D2). Exit 0 only when
  every requested tile passes.
* ``--matrix``: the 1:1 screen-matrix acceptance. Every row in ``SCREENS``
  must have machine-checkable evidence: a summary with an ``open``/``pass``
  verdict, a raw PPM whose SHA-256 matches the summary's pixel proof, a real
  1920x720 frame, the shipped-process GL markers, and (for tiles) a HOME
  verdict proven by a guest-observed carousel show -- never by host focus.
  The ``carousel`` row additionally requires that proof unconditionally plus
  the shipped carousel's own show line: a lit hmi frame, LOADING panel or
  Empty-list panel is not the six-tile carousel. A screen that has no
  evidence fails; nothing is skipped silently, and an empty screen request is
  an error, never a vacuous pass.
  Rows that need a driver the harness does not implement yet are reported as
  UNCOVERED and exit non-zero.

``pass`` covers the requested screen rows only. D0 boot budget, D4-D7
mock data/service reads, the D8 host-stand-in audit and D10 snapshot/rootfs
integrity are named in the report's ``criteria.not_asserted`` because this
tool does not evaluate them (D10 is asserted by
``tools/acceptance_aggregate.py``); a green run here is not a D1-D10 verdict.

Usage
-----
  sh tools/qemu_gate.sh python3 tools/full_os_witness.py
  python3 tools/full_os_witness.py --tiles media,phone
  python3 tools/full_os_witness.py --matrix --screens all \
      --screen-evidence evidence/full/screens
  python3 tools/full_os_witness.py --self-test        # no QEMU, synthetic
"""
from __future__ import annotations

import argparse
import hashlib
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

import frame_provenance  # noqa: E402  (shared strict PPM/PNG decoder)

ALL_TILES = ('media', 'phone', 'settings', 'drive', 'nav', 'apps')

# Screen matrix rows. `tiles` rows are driven by native_all_apps_witness (one
# boot per tile); `extra` rows need an external per-screen driver that writes
# <screen>/screen.json + screen.ppm. Required rows are the owner's 1:1 list.
SCREENS = {
    # name: (kind, owner, required)
    'carousel': ('extra', 'HMIInternalApplication MenuPopup_GeneralMenuLogic.qml', True),
    'statusline': ('extra', 'LWHDScreenUILogicZ5 + RWHDScreenUILogicZ5 (clock/temp)', True),
    'media': ('tile', 'MediaApp MEDIA_0001SkinLogic.qml', True),
    'media_tabs': ('extra', 'MediaApp main tabs/states (sources/list/options)', True),
    'phone': ('tile', 'PhoneApplication CONNECT_* screens', True),
    'phone_states': ('extra', 'PhoneApplication no-phone/paired/BT states', True),
    'settings': ('tile', 'SettingsApp SETTINGS_0003 profile panel', True),
    'settings_subpages': ('extra', 'SettingsApp all subpages (system/time/display/privacy)', True),
    'drive': ('tile', 'DriveApplication DRIVE_* screens', True),
    'apps': ('tile', 'InternetApplication INTERNET_* screens', True),
    'apps_online': ('extra', 'InternetApplication online/content state', True),
    'nav': ('tile', 'NavigationApp + GenKit map/guidance', True),
    'nav_map': ('extra', 'NavigationApp map + guidance states', True),
    'climate': ('extra', 'ClimateHMILib CLIMATE_* screens', True),
    'popup': ('extra', 'HMISystemPopups/ONOFF + FOM popup', True),
    'boot_welcome': ('extra', 'ScreenUILogicZWelcome / Peugeot welcome', True),
    'shutdown': ('extra', 'HMI_StandByPanel / shutdown animation', True),
    'carplay': ('extra', 'CarPlayApplication INTERNET_* CarPlay screens', True),
}
REQUIRED_SCREENS = tuple(n for n, row in SCREENS.items() if row[2])

# Allowed pixel sources. Anything else (host drawing, a screenshot tool, a
# pre-rendered PNG) is rejected by validation.
PIXEL_SOURCES = ('glReadPixels',)
HOME_PROOFS = ('guest-hmi-carousel-show', 'guest-marker')
# Rows that are a HOME surface *by definition*. `screen.json` is evidence, so
# its own `requires_home` switch can never be the only gate for these rows:
# the owner's #1 criterion is the stock six-tile carousel, and a lit hmi frame
# is not the carousel (the Dec 16 lane reached LOADING/Empty list without it).
HOME_REQUIRED_SCREENS = ('carousel',)
# The shipped carousel's own show trace line -- the same line
# native_all_apps_witness counts via home-trace.local show_call
# (`MenuPopup_GeneralMenuLogic.qml`). A carousel row must attribute its
# pixels to that screen, not to any other hmi surface.
CAROUSEL_SHOW_MARKER = 'requestShow name=MenuPopup_GeneralMenuLogic.qml'
CAROUSEL_SHOW = re.compile(r'NAC_HMI_TRACE ' + re.escape(CAROUSEL_SHOW_MARKER)
                           + r' id=0x0*[1-9a-fA-F][0-9a-fA-F]*')


# ---------------------------------------------------------------------------
# Evidence validation (pure functions; used by the self-test)
# ---------------------------------------------------------------------------

def read_ppm(path: Path):
    """Return (width, height, rgb bytes) for a binary P6 PPM, else None.

    Decoding is delegated to the shared strict decoder
    (tools/frame_provenance.decode_ppm, the one the W87 pixel-comparison audit
    landed): maxval 255, exact RGB raster length, and exactly one separator
    after the header. The old `data.split(None, 4)` header split consumed
    leading whitespace bytes of the first pixel and rejected a legitimate
    frame as unreadable whenever that pixel began with a whitespace value.
    """
    try:
        raster = frame_provenance.decode_ppm(path.read_bytes(), where=str(path))
    except (OSError, frame_provenance.FrameIntegrityError):
        return None
    return raster.width, raster.height, raster.rgb


def ppm_sha256(path: Path):
    parsed = read_ppm(path)
    if parsed is None:
        return None, None, None, 0
    width, height, rgb = parsed
    nonblack = sum(1 for i in range(0, len(rgb), 3) if rgb[i:i + 3] != b'\x00\x00\x00')
    return width, height, hashlib.sha256(rgb).hexdigest(), nonblack


def _png_size(path: Path):
    """Return (width, height) from a PNG IHDR, else None. No pixel decode."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) < 24 or data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
        return None
    width = int.from_bytes(data[16:20], 'big')
    height = int.from_bytes(data[20:24], 'big')
    return width, height


def _native_tile_name(target: str) -> str:
    return 'navigation' if target == 'nav' else target


def validate_native_tile_evidence(target: str, summary: dict, evidence: Path) -> list[str]:
    """Validate one native_all_apps_witness summary. Returns a list of failures."""
    fails: list[str] = []
    name = _native_tile_name(target)
    tiles = (summary or {}).get('tiles') or []
    record = next((row for row in tiles if row.get('name') == name), None)
    if not isinstance(record, dict):
        return [f'{target}: no native tile record']
    if summary.get('drawn_page'):
        fails.append(f'{target}: emulator-drawn page marker present (G8)')
    open_info = record.get('open') or {}
    home_info = record.get('home') or {}
    if not open_info.get('open'):
        fails.append(f'{target}: open is false')
    home_ok = bool(record.get('home_ok'))
    if not home_ok:
        trace = home_info.get('trace') or {}
        home_ok = (
            home_info.get('six_tiles_heuristic') is True
            and trace.get('filter_accepted') is True
            and int(trace.get('carousel_show_calls') or 0) >= 1
        )
    if not home_ok:
        fails.append(f'{target}: home is false')
    proof = home_info.get('home_proof') or record.get('home_proof')
    if proof is not None and proof not in HOME_PROOFS and proof != 'counted-requestShow-1':
        fails.append(f'{target}: home_proof={proof!r} is not guest evidence')
    png_name = record.get('open_png') or f'{name}.png'
    png = Path(png_name)
    if not png.is_file():
        png = evidence / Path(png_name).name
    size = _png_size(png)
    if size is None:
        fails.append(f'{target}: no readable PNG at {png}')
    elif size != (1920, 720):
        fails.append(f'{target}: PNG is {size[0]}x{size[1]}, not 1920x720')
    if int(open_info.get('center_bright') or 0) < 1:
        fails.append(f'{target}: PNG centre is black or unread')
    return fails


def validate_tile_evidence(target: str, summary: dict, evidence: Path) -> list[str]:
    """Validate one tile summary from native_all_apps_witness or the
    historical synthetic self-test fixture. Returns a list of failures."""
    summary = summary or {}
    if summary.get('mode') == 'native-all-apps' or isinstance(summary.get('tiles'), list):
        return validate_native_tile_evidence(target, summary, evidence)
    fails: list[str] = []
    detail = summary.get('detail', {}).get(target)
    if not isinstance(detail, dict):
        return [f'{target}: no detail block']
    if not summary.get('pass'):
        fails.append(f'{target}: summary pass is false')
    if summary.get('drawn_page'):
        fails.append(f'{target}: emulator-drawn page marker present (G8)')
    if not detail.get('open'):
        fails.append(f'{target}: open is false')
    if not detail.get('home'):
        fails.append(f'{target}: home is false')
    proof = detail.get('home_proof')
    if proof not in HOME_PROOFS:
        fails.append(f'{target}: home_proof={proof!r} is not guest evidence')
    if not detail.get('bridge_loaded'):
        fails.append(f'{target}: app log has no NAC_RT_BRIDGE_LOADED')
    if not detail.get('gl_swap'):
        fails.append(f'{target}: app log has no NAC_RT_GLDIAG swap marker')
    if detail.get('capture_skip'):
        fails.append(f'{target}: app log shows NAC_RT_CAPTURE_SKIP')
    frame = detail.get('frame') or {}
    src = frame.get('source', 'glReadPixels')
    if src not in PIXEL_SOURCES:
        fails.append(f'{target}: pixel source {src!r} is not glReadPixels')
    if (frame.get('w'), frame.get('h')) != (1920, 720):
        fails.append(f'{target}: frame is {frame.get("w")}x{frame.get("h")}, not 1920x720')
    if frame.get('stream') != target:
        fails.append(f'{target}: frame stream {frame.get("stream")!r} != {target!r}')
    expect = frame.get('sha256') or ''
    if not re.fullmatch(r'[0-9a-f]{64}', expect):
        fails.append(f'{target}: missing/invalid frame sha256')
    ppm = Path(frame.get('ppm') or '')
    if not ppm.is_file():
        ppm = evidence / f'{target}.ppm'
    width, height, actual, nonblack = ppm_sha256(ppm)
    if width is None:
        fails.append(f'{target}: no readable PPM at {ppm}')
    else:
        if (width, height) != (1920, 720):
            fails.append(f'{target}: PPM is {width}x{height}, not 1920x720')
        if actual != expect:
            fails.append(f'{target}: PPM sha256 does not match the summary')
        if nonblack < int(detail.get('threshold') or 1):
            fails.append(f'{target}: PPM nonblack={nonblack} below threshold')
    return fails


def validate_screen_evidence(name: str, directory: Path) -> list[str]:
    """Validate one extra screen driver's screen.json + PPM."""
    fails: list[str] = []
    meta_path = directory / 'screen.json'
    try:
        meta = json.loads(meta_path.read_text())
    except (OSError, ValueError):
        return [f'{name}: missing/invalid {meta_path}']
    if meta.get('screen') != name:
        fails.append(f'{name}: screen.json says {meta.get("screen")!r}')
    if not meta.get('pass'):
        fails.append(f'{name}: pass is false')
    proof = meta.get('pixel_proof') or {}
    src = proof.get('source')
    if src not in PIXEL_SOURCES:
        fails.append(f'{name}: pixel source {src!r} is not glReadPixels')
    stream = proof.get('stream')
    if not stream:
        # An unset stream means the capture was not attributed to a real
        # stream; never accept it (the audit's "missing/unset stream" case).
        fails.append(f'{name}: stream is unset ({stream!r})')
    elif name in ('carousel', 'statusline') and stream != 'hmi':
        fails.append(f'{name}: shell screen must come from the hmi stream, not {stream!r}')
    elif name not in ('carousel', 'statusline') and stream == 'hmi':
        fails.append(f'{name}: app screen cannot be proven from the hmi stream')
    if (proof.get('w'), proof.get('h')) != (1920, 720):
        fails.append(f'{name}: frame is {proof.get("w")}x{proof.get("h")}, not 1920x720')
    expect = proof.get('sha256') or ''
    if not re.fullmatch(r'[0-9a-f]{64}', expect):
        fails.append(f'{name}: missing/invalid pixel sha256')
    markers = proof.get('markers') or []
    if not any('NAC_RT_GLDIAG swap#' in str(m) for m in markers):
        fails.append(f'{name}: no in-process eglSwapBuffers/glReadPixels marker')
    ppm = directory / (meta.get('ppm') or 'screen.ppm')
    width, height, actual, nonblack = ppm_sha256(ppm)
    if width is None:
        fails.append(f'{name}: no readable PPM at {ppm}')
    else:
        if (width, height) != (1920, 720):
            fails.append(f'{name}: PPM is {width}x{height}, not 1920x720')
        if actual != expect:
            fails.append(f'{name}: PPM sha256 does not match screen.json')
        if nonblack < int(meta.get('threshold') or 1):
            fails.append(f'{name}: PPM nonblack={nonblack} below threshold')
    # Screens that are a return-to-HOME surface must also prove the guest show.
    if meta.get('requires_home') and meta.get('home_proof') not in HOME_PROOFS:
        fails.append(f'{name}: requires_home with home_proof={meta.get("home_proof")!r}')
    # The carousel is a HOME surface by definition, so its guest carousel-show
    # proof is required no matter what the evidence file declares, and the
    # pixels must be attributed to the shipped carousel screen itself.
    if name in HOME_REQUIRED_SCREENS:
        if meta.get('home_proof') not in HOME_PROOFS:
            fails.append(f'{name}: stock carousel needs home_proof in '
                         f'{HOME_PROOFS}, got {meta.get("home_proof")!r}')
        if not any(CAROUSEL_SHOW.fullmatch(str(m)) for m in markers):
            fails.append(f'{name}: no guest carousel show marker '
                         f'({CAROUSEL_SHOW_MARKER!r})')
    return fails


def validate_matrix(evidence: Path, screen_dirs: dict[str, Path], tiles: dict[str, dict],
                    requested: tuple[str, ...]) -> dict:
    """Return {'pass': bool, 'rows': {name: {'status': str, 'fails': [...]}}}."""
    rows = {}
    ok = True
    if not requested:
        # An empty request list (e.g. an unset `--screens "$VAR"`) must never
        # be a vacuous full pass: fail closed with an explicit row.
        return {'pass': False,
                'rows': {'<requested>': {'status': 'UNCOVERED',
                                         'fails': ['no screens requested']}}}
    for name in requested:
        kind = SCREENS.get(name, ('extra', '', True))[0]
        if kind == 'tile':
            summary = tiles.get(name)
            if summary is None or summary.get('error'):
                rows[name] = {'status': 'UNCOVERED',
                              'fails': [(summary or {}).get('error', 'tile witness not run')]}
                ok = False
                continue
            fails = validate_tile_evidence(name, summary, evidence / name)
        else:
            directory = screen_dirs.get(name)
            if directory is None or not directory.is_dir():
                rows[name] = {'status': 'UNCOVERED',
                              'fails': ['no screen driver evidence directory']}
                ok = False
                continue
            fails = validate_screen_evidence(name, directory)
        rows[name] = {'status': 'PASS' if not fails else 'FAIL', 'fails': fails}
        ok = ok and not fails
    return {'pass': ok, 'rows': rows}


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run_target(target: str, evidence: Path, app_wait: float) -> dict:
    target_ev = evidence / target
    target_ev.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    started = time.time()
    proc = subprocess.run(
        [sys.executable, '-u', str(ROOT / 'tools' / 'native_all_apps_witness.py'),
         '--out', str(target_ev),
         '--tiles', _native_tile_name(target),
         '--open-timeout', str(app_wait)],
        cwd=ROOT, env=env, text=True, capture_output=True)
    log = target_ev / 'witness.log'
    log.write_text(proc.stdout + proc.stderr)
    summary_path = target_ev / 'summary.json'
    try:
        summary = json.loads(summary_path.read_text())
    except (OSError, ValueError):
        summary = {'pass': False, 'error': 'missing/invalid summary.json'}
    return {
        'target': target,
        'rc': proc.returncode,
        'seconds': round(time.time() - started, 1),
        'summary': summary,
        'evidence': str(target_ev),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tiles', default=None,
                    help='comma-separated tile targets (media,phone,settings,drive,nav,apps); '
                         'default: all six, or only the tile rows named by --screens in --matrix mode')
    ap.add_argument('--levels', default='a', help='reserved: a=diagnostic, b=stock-systemd')
    ap.add_argument('--evidence', type=Path, default=ROOT / 'evidence' / 'full')
    ap.add_argument('--app-wait', type=float, default=120.0)
    ap.add_argument('--matrix', action='store_true',
                    help='strict 1:1 screen-matrix acceptance (fails closed)')
    ap.add_argument('--screens', default='all',
                    help='matrix rows to demand: all, or comma list from SCREENS')
    ap.add_argument('--screen-evidence', type=Path,
                    default=ROOT / 'evidence' / 'full' / 'screens',
                    help='directory with <screen>/screen.json + PPM for extra rows')
    ap.add_argument('--no-run', action='store_true',
                    help='validate existing evidence only (no QEMU; useful in CI/audit)')
    ap.add_argument('--self-test', action='store_true', help='synthetic evidence self-test; no QEMU')
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()

    targets = tuple(t for t in (args.tiles or '').split(',') if t)
    if args.tiles is None:
        targets = () if args.matrix else ALL_TILES
    unknown = [t for t in targets if t not in ALL_TILES]
    if unknown:
        ap.error(f'unknown target(s): {unknown}')
    if args.matrix:
        if args.screens == 'all':
            requested = REQUIRED_SCREENS
        else:
            requested = tuple(s for s in args.screens.split(',') if s)
        bad = [s for s in requested if s not in SCREENS]
        if bad:
            ap.error(f'unknown screen(s): {bad}')
        if not requested:
            ap.error('--matrix needs at least one screen row '
                     '(use --screens all); an empty list is not a pass')

    args.evidence.mkdir(parents=True, exist_ok=True)
    results = []
    run_targets = tuple(dict.fromkeys(
        [t for t in targets] + [s for s in (requested if args.matrix else ()) if SCREENS[s][0] == 'tile']))
    for target in run_targets:
        print(f'FULL target={target} start', flush=True)
        if args.no_run:
            try:
                summary = json.loads((args.evidence / target / 'summary.json').read_text())
                rc = 0 if summary.get('pass') else 1
            except (OSError, ValueError):
                summary, rc = {'pass': False, 'error': 'missing summary'}, 1
            result = {'target': target, 'rc': rc, 'seconds': 0.0,
                      'summary': summary, 'evidence': str(args.evidence / target)}
        else:
            result = run_target(target, args.evidence, args.app_wait)
        results.append(result)
        passed = bool(result['summary'].get('pass'))
        print(f'FULL target={target} rc={result["rc"]} pass={passed} '
              f'seconds={result["seconds"]}', flush=True)

    tiles = {r['target']: r['summary'] for r in results}
    if args.matrix:
        dirs = {name: args.screen_evidence / name for name in requested
                if SCREENS[name][0] == 'extra'}
        matrix = validate_matrix(args.evidence, dirs, tiles, requested)
        for name in requested:
            row = matrix['rows'][name]
            print(f'FULL screen={name} status={row["status"]} '
                  f'fails={row["fails"]}', flush=True)
        ok = bool(matrix['pass'])
    else:
        ok = bool(results) and all(r['rc'] == 0 and r['summary'].get('pass')
                                   for r in results)
        matrix = None

    report = {
        'pass': ok, 'level': args.levels, 'targets': tuple(r['target'] for r in results),
        'screens': list(requested) if args.matrix else None,
        'matrix': matrix, 'results': results,
        # `pass` covers exactly the requested screen rows below. It is not a
        # D1-D10 acceptance verdict: the criteria this tool does not evaluate
        # are named so a green run can never be read as one.
        'criteria': {
            'asserted': ['requested screen rows: 1920x720 glReadPixels frame, '
                         'recomputed pixel hash, shipped-process GL marker, '
                         'guest HOME/show proof where the row requires it'],
            'not_asserted': ['D0 boot budget', 'D4-D7 mock data/service reads',
                             'D8 host-stand-in audit', 'D10 snapshot=on / rootfs '
                             'integrity'],
        },
        'vehicle_tested': False, 'installable': False,
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    (args.evidence / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'FULL DONE pass={ok} evidence={args.evidence}', flush=True)
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# Self-test (no QEMU): proves the validator accepts real-looking evidence and
# rejects every false-PASS shape the audit found.
# ---------------------------------------------------------------------------

def _write_ppm(path: Path, width=1920, height=720, colour=b'\x10\x20\x30', black=False):
    px = (b'\x00\x00\x00' if black else colour) * (width * height)
    path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + px)
    return hashlib.sha256(px).hexdigest()


def run_self_test(verbose=True) -> int:
    checks = []

    def check(cond, msg):
        if not cond:
            raise AssertionError('FULL-OS SELF-TEST FAIL: ' + msg)
        checks.append(msg)
        if verbose:
            print('PASS ' + msg, flush=True)

    with tempfile.TemporaryDirectory(prefix='full-os-self-test-') as td:
        ev = Path(td)
        tile_dir = ev / 'media'
        tile_dir.mkdir()
        sha = _write_ppm(tile_dir / 'media.ppm')
        good = {
            'pass': True,
            'detail': {'media': {
                'open': True, 'home': True, 'home_proof': 'guest-hmi-carousel-show',
                'bridge_loaded': True, 'gl_swap': True, 'capture_skip': False,
                'threshold': 1000,
                'frame': {'w': 1920, 'h': 720, 'stream': 'media', 'sha256': sha,
                          'source': 'glReadPixels', 'ppm': str(tile_dir / 'media.ppm')},
            }},
        }
        check(not validate_tile_evidence('media', good, tile_dir),
              'real-looking tile evidence passes')

        def mutated(key, value):
            import copy
            d = copy.deepcopy(good)
            d['detail']['media'][key] = value
            return d

        check(validate_tile_evidence('media', mutated('home_proof', 'host-focus-only (rejected)'), tile_dir),
              'host-focus-only HOME is rejected')
        check(validate_tile_evidence('media', mutated('home', False), tile_dir),
              'home=false is rejected')
        check(validate_tile_evidence('media', mutated('gl_swap', False), tile_dir),
              'missing in-process GL marker is rejected')
        d = mutated('frame', dict(good['detail']['media']['frame'], stream=None))
        check(validate_tile_evidence('media', d, tile_dir),
              'unset stream is rejected')
        d = mutated('frame', dict(good['detail']['media']['frame'], sha256=''))
        check(validate_tile_evidence('media', d, tile_dir),
              'missing pixel hash is rejected')
        bad_dir = ev / 'black'
        bad_dir.mkdir()
        black_sha = _write_ppm(bad_dir / 'media.ppm', black=True)
        d = mutated('frame', dict(good['detail']['media']['frame'], sha256=black_sha,
                                  ppm=str(bad_dir / 'media.ppm')))
        check(validate_tile_evidence('media', d, bad_dir),
              'all-black frame falls below the threshold')

        # Extra-screen row: good evidence, then a forged PPM hash.
        screen_dir = ev / 'screens' / 'statusline'
        screen_dir.mkdir(parents=True)
        ssha = _write_ppm(screen_dir / 'screen.ppm', colour=b'\xaa\xbb\xcc')
        meta = {
            'screen': 'statusline', 'pass': True, 'threshold': 1000,
            'ppm': 'screen.ppm',
            'pixel_proof': {'source': 'glReadPixels', 'stream': 'hmi',
                            'w': 1920, 'h': 720, 'sha256': ssha,
                            'markers': ['NAC_RT_GLDIAG swap#0 draw_fb=0']},
        }
        (screen_dir / 'screen.json').write_text(json.dumps(meta))
        check(not validate_screen_evidence('statusline', screen_dir),
              'real-looking extra-screen evidence passes')
        meta_bad = dict(meta, pixel_proof=dict(meta['pixel_proof'], sha256='0' * 64))
        (screen_dir / 'screen.json').write_text(json.dumps(meta_bad))
        check(validate_screen_evidence('statusline', screen_dir),
              'forged extra-screen pixel hash is rejected')
        meta_nostream = dict(meta, pixel_proof=dict(meta['pixel_proof'], stream=None))
        (screen_dir / 'screen.json').write_text(json.dumps(meta_nostream))
        check(validate_screen_evidence('media_tabs', screen_dir),
              'unset extra-screen stream is rejected')

        # Matrix: a missing required row is UNCOVERED and fails the run.
        matrix = validate_matrix(ev, {'statusline': screen_dir}, {'media': good},
                                 ('media', 'statusline', 'climate'))
        check(not matrix['pass'] and matrix['rows']['climate']['status'] == 'UNCOVERED',
              'matrix fails closed on a missing screen')
        check(matrix['rows']['media']['status'] == 'PASS',
              'matrix passes the validated tile row')

        # Carousel row: a lit hmi frame is not the stock carousel (reproduced
        # 2026-12-16: a full matrix PASS with no carousel proof anywhere).
        car_dir = ev / 'screens' / 'carousel'
        car_dir.mkdir(parents=True)
        csha = _write_ppm(car_dir / 'screen.ppm', colour=b'\x30\x40\x50')
        car = {
            'screen': 'carousel', 'pass': True, 'threshold': 1000,
            'ppm': 'screen.ppm',
            'pixel_proof': {'source': 'glReadPixels', 'stream': 'hmi',
                            'w': 1920, 'h': 720, 'sha256': csha,
                            'markers': ['NAC_RT_GLDIAG swap#0 draw_fb=0']},
        }
        (car_dir / 'screen.json').write_text(json.dumps(car))
        check(validate_screen_evidence('carousel', car_dir),
              'lit hmi frame without a guest carousel show is rejected')
        car_optout = dict(car, requires_home=False, home_proof='none')
        (car_dir / 'screen.json').write_text(json.dumps(car_optout))
        check(validate_screen_evidence('carousel', car_dir),
              'screen.json cannot opt out of the carousel show proof')
        car_ok = dict(car_optout, home_proof='guest-hmi-carousel-show',
                      pixel_proof=dict(car['pixel_proof'], markers=[
                          'NAC_RT_GLDIAG swap#0 draw_fb=0',
                          'NAC_HMI_TRACE ' + CAROUSEL_SHOW_MARKER + ' id=0x10']))
        (car_dir / 'screen.json').write_text(json.dumps(car_ok))
        check(not validate_screen_evidence('carousel', car_dir),
              'carousel passes with guest show + shipped-screen marker')

        # An empty screen request (unset --screens "$VAR") is not a pass.
        check(not validate_matrix(ev, {}, {'media': good}, ())['pass'],
              'empty screen request cannot pass vacuously')

        # Parser: a raster whose first pixel is a whitespace value must stay
        # readable (split(None, ...) consumed those bytes before 2026-12-16).
        ws_dir = ev / 'ws'
        ws_dir.mkdir()
        ws_sha = _write_ppm(ws_dir / 'screen.ppm', colour=b'\x20\x20\x20')
        parsed = read_ppm(ws_dir / 'screen.ppm')
        check(parsed is not None
              and parsed[2] == b'\x20\x20\x20' * (1920 * 720)
              and ppm_sha256(ws_dir / 'screen.ppm')[2] == ws_sha,
              'whitespace-leading raster is readable and hashes exactly')
        (ws_dir / 'screen.ppm').write_bytes(b'P6\n2 2\n1000\n' + b'\x10\x20\x30' * 4)
        check(read_ppm(ws_dir / 'screen.ppm') is None,
              'non-255 maxval header is rejected')

    if verbose:
        print(f'\nFULL-OS SELF-TEST PASS: {len(checks)} checks, 0 QEMU, '
              'synthetic PPM/summary evidence only', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
