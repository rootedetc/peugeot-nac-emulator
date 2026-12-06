#!/usr/bin/env python3
"""Full-OS acceptance orchestrator for the real NAC lane.

One fresh boot per tile target (the reliable path: app processes and their
service dependencies do not share state). Each tile target is delegated to
tools/six_tile_witness.py, which captures console, PNG/PPM and summary.json.

Two modes
---------
* default / ``--tiles``: the historical six-tile run (G2/D2). Exit 0 only when
  every requested tile passes.
* ``--matrix``: the 1:1 screen-matrix acceptance. Every row in ``SCREENS``
  must have machine-checkable evidence: a summary with an ``open``/``pass``
  verdict, a raw PPM whose SHA-256 matches the summary's pixel proof, a real
  1920x720 frame, the shipped-process GL markers, and (for tiles) a HOME
  verdict proven by a guest-observed carousel show -- never by host focus.
  A screen that has no evidence fails; nothing is skipped silently.
  Rows that need a driver the harness does not implement yet are reported as
  UNCOVERED and exit non-zero.

Usage
-----
  sh tools/qemu_gate.sh python3 tools/full_os_witness.py
  python3 tools/full_os_witness.py --tiles media,phone
  python3 tools/full_os_witness.py --matrix --screens all \
      --screen-evidence evidence/full/screens
  python3 tools/full_os_witness.py --self-test        # no QEMU, synthetic

For the final six-tile journey verdict, run ``tools/full_acceptance.py
--root <this run's evidence root>`` after this harness.  That gate re-derives
open/HOME from the raw console and frame artifacts instead of trusting the
summaries, and requires all six tiles.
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

ALL_TILES = ('media', 'phone', 'settings', 'drive', 'nav', 'apps')

# Screen matrix rows. `tiles` rows are driven by six_tile_witness (one boot per
# tile); `extra` rows need an external per-screen driver that writes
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
# Rows owned by the shipped HMI shell itself: their frame legitimately comes
# from the `hmi` stream. Every other row is an app stream and must name it.
SHELL_SCREENS = ('carousel', 'statusline', 'popup', 'boot_welcome', 'shutdown')


# ---------------------------------------------------------------------------
# Evidence validation (pure functions; used by the self-test)
# ---------------------------------------------------------------------------

def read_ppm(path: Path):
    """Return (width, height, rgb bytes) for a binary P6 PPM, else None.

    Parse the header token-by-token instead of ``split(None, 4)``: the binary
    raster may begin with a whitespace byte (0x20 is a perfectly valid first
    channel value), and PPM comments are legal between header tokens.
    """
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if not data.startswith(b'P6'):
        return None
    pos = 0

    def token():
        nonlocal pos
        while pos < len(data):
            if data[pos:pos + 1] == b'#':
                while pos < len(data) and data[pos:pos + 1] not in (b'\r', b'\n'):
                    pos += 1
                continue
            if data[pos:pos + 1] not in b' \t\r\n':
                break
            pos += 1
        start = pos
        while pos < len(data) and data[pos:pos + 1] not in b' \t\r\n':
            pos += 1
        return data[start:pos]

    if token() != b'P6':
        return None
    try:
        width, height, maxval = int(token()), int(token()), int(token())
    except ValueError:
        return None
    if width <= 0 or height <= 0 or maxval != 255:
        return None
    # The spec allows exactly one whitespace character after maxval; tolerate
    # a CRLF pair emitted by text-mode writers.
    if data[pos:pos + 2] == b'\r\n':
        pos += 2
    elif data[pos:pos + 1] in b' \t\r\n':
        pos += 1
    rgb = data[pos:]
    if len(rgb) != width * height * 3:
        return None
    return width, height, rgb


def read_png(path: Path):
    """Return (width, height, rgb bytes) for an 8-bit RGB/RGBA PNG, else None.

    Raw ``evidence/**/*.ppm`` dumps are gitignored (board §5), so committed
    evidence has only the PNG. Acceptance still needs the *raw RGB* bytes the
    summary hashes; this decoder re-derives them with stdlib zlib only (no
    Pillow), which keeps ``--no-run`` usable against a git checkout.
    """
    import struct
    import zlib
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        return None
    pos, width, height, depth, ctype, interlace = 8, 0, 0, 0, 0, 0
    idat = bytearray()
    while pos + 8 <= len(data):
        (length,) = struct.unpack('>I', data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b'IHDR':
            width, height, depth, ctype, _, _, interlace = struct.unpack(
                '>IIBBBBB', payload)
        elif kind == b'IDAT':
            idat += payload
        elif kind == b'IEND':
            break
    if (depth != 8 or interlace or ctype not in (2, 6)
            or width <= 0 or height <= 0):
        return None
    bpp = 3 if ctype == 2 else 4
    stride = width * bpp
    try:
        raw = zlib.decompress(bytes(idat))
    except zlib.error:
        return None
    if len(raw) != height * (stride + 1):
        return None
    out = bytearray(width * height * 3)
    prev = bytearray(stride)
    src = 0
    for y in range(height):
        filt = raw[src]
        line = bytearray(raw[src + 1:src + 1 + stride])
        src += 1 + stride
        if filt == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                c = prev[i - bpp] if i >= bpp else 0
                b = prev[i]
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        elif filt != 0:
            return None
        prev = line
        off = y * width * 3
        if bpp == 3:
            out[off:off + width * 3] = line
        else:
            for x in range(width):
                out[off + x * 3:off + x * 3 + 3] = line[x * 4:x * 4 + 3]
    return width, height, bytes(out)


def read_frame(path: Path):
    """Return (width, height, rgb, kind) for a PPM or PNG frame, else (None,)*4."""
    parsed = read_ppm(path)
    if parsed is not None:
        return parsed[0], parsed[1], parsed[2], 'ppm'
    parsed = read_png(path)
    if parsed is not None:
        return parsed[0], parsed[1], parsed[2], 'png'
    return None, None, None, None


def ppm_sha256(path: Path):
    """Hash the raw RGB of a PPM *or* PNG frame (PNG fallback: board §5)."""
    width, height, rgb, _ = read_frame(path)
    if width is None:
        return None, None, None, 0
    nonblack = sum(1 for i in range(0, len(rgb), 3) if rgb[i:i + 3] != b'\x00\x00\x00')
    return width, height, hashlib.sha256(rgb).hexdigest(), nonblack


def resolve_frame_artifact(frame: dict, evidence: Path, target: str) -> tuple[Path, str]:
    """Find the saved frame for a tile row.

    The witness records absolute paths, so a run moved to another worktree
    keeps a dead path. Prefer the recorded path, then the same basename under
    the evidence dir, then the witness' ``NN-<tile>-open`` name, then
    ``<tile>.ppm/.png``. Returns (path, predicted kind).
    """
    recorded = [frame.get(k) for k in ('ppm', 'png') if frame.get(k)]
    for value in recorded:
        path = Path(value)
        if path.is_file():
            return path, path.suffix.lower().lstrip('.')
    for value in recorded:
        path = evidence / Path(value).name
        if path.is_file():
            return path, path.suffix.lower().lstrip('.')
    for pattern in (f'*-{target}-open.ppm', f'*-{target}-open.png',
                    f'{target}.ppm', f'{target}.png'):
        hits = sorted(evidence.glob(pattern))
        if hits:
            return hits[-1], hits[-1].suffix.lower().lstrip('.')
    fallback = Path(recorded[0]) if recorded else evidence / f'{target}.ppm'
    return fallback, fallback.suffix.lower().lstrip('.')


def region_counts(rgb: bytes, width: int, height: int, box: dict):
    """(nonblack, bright) pixel counts inside an inclusive-exclusive box."""
    x0 = max(0, int(box.get('x0', 0)))
    x1 = min(width, int(box.get('x1', width)))
    y0 = max(0, int(box.get('y0', 0)))
    y1 = min(height, int(box.get('y1', height)))
    luma_min = box.get('luma_min')
    bright = 0
    nonblack = 0
    for y in range(y0, y1):
        row = y * width * 3
        for x in range(x0, x1):
            i = row + x * 3
            r, g, b = rgb[i], rgb[i + 1], rgb[i + 2]
            if r or g or b:
                nonblack += 1
            if luma_min is not None and max(r, g, b) >= int(luma_min):
                bright += 1
    return nonblack, bright


def _validate_home(target: str, detail: dict, evidence: Path, proof: str) -> list[str]:
    """Fail-closed HOME: real HMI carousel frame + a counted requestShow delta."""
    fails: list[str] = []
    frame = detail.get('home_frame')
    if not isinstance(frame, dict):
        return [f'{target}: home=true without a home_frame (real HMI frame)']
    if frame.get('stream') != 'hmi':
        fails.append(f'{target}: home_frame stream {frame.get("stream")!r} != hmi')
    if (frame.get('w'), frame.get('h')) != (1920, 720):
        fails.append(f'{target}: home_frame is {frame.get("w")}x{frame.get("h")}, '
                     'not 1920x720')
    expect = frame.get('sha256') or ''
    if not re.fullmatch(r'[0-9a-f]{64}', expect):
        fails.append(f'{target}: missing/invalid home_frame sha256')
    if proof == 'guest-hmi-carousel-show':
        base = detail.get('home_show_baseline')
        count = detail.get('home_show_count')
        if not isinstance(base, int) or not isinstance(count, int):
            fails.append(f'{target}: HOME count is not recorded '
                         f'(baseline={base!r} count={count!r})')
        elif count <= base:
            fails.append(f'{target}: HOME requestShow count={count} is not > '
                         f'baseline={base}')
    path, _ = resolve_frame_artifact(frame, evidence, target)
    width, height, actual, nonblack = ppm_sha256(path)
    if width is None:
        fails.append(f'{target}: no readable home_frame PPM/PNG at {path}')
    else:
        if (width, height) != (1920, 720):
            fails.append(f'{target}: home_frame is {width}x{height}, not 1920x720')
        if actual != expect:
            fails.append(f'{target}: home_frame hash does not match the summary')
        if nonblack <= 0:
            fails.append(f'{target}: home_frame is all black')
    return fails


def validate_tile_evidence(target: str, summary: dict, evidence: Path) -> list[str]:
    """Validate one six_tile_witness summary. Returns a list of failures."""
    fails: list[str] = []
    detail = (summary or {}).get('detail', {}).get(target)
    if not isinstance(detail, dict):
        return [f'{target}: no detail block']
    if not summary.get('pass'):
        fails.append(f'{target}: summary pass is false')
    if summary.get('drawn_page'):
        fails.append(f'{target}: emulator-drawn page marker present (G8)')
    if not detail.get('open'):
        fails.append(f'{target}: open is false')
    threshold = int(detail.get('threshold') or 1)
    # `pixels` is the non-black count of the RAW app stream (not the composed
    # HMI frame, whose sidebars alone are ~336k px). Check it here so a forged
    # `open: true` cannot ride on a live sidebar.
    if int(detail.get('pixels') or 0) < threshold:
        fails.append(f'{target}: app-stream pixels={detail.get("pixels")} '
                     f'below threshold={threshold}')
    if not detail.get('home'):
        fails.append(f'{target}: home is false')
    proof = detail.get('home_proof')
    if proof not in HOME_PROOFS:
        fails.append(f'{target}: home_proof={proof!r} is not guest evidence')
    else:
        fails.extend(_validate_home(target, detail, evidence, proof))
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
    path, _ = resolve_frame_artifact(frame, evidence, target)
    width, height, actual, nonblack = ppm_sha256(path)
    if width is None:
        fails.append(f'{target}: no readable frame PPM/PNG at {path}')
    else:
        if (width, height) != (1920, 720):
            fails.append(f'{target}: frame is {width}x{height}, not 1920x720')
        if actual != expect:
            fails.append(f'{target}: frame hash does not match the summary')
        if nonblack < threshold:
            fails.append(f'{target}: composed-frame nonblack={nonblack} '
                         f'below threshold={threshold}')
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
    if meta.get('drawn_page'):
        fails.append(f'{name}: emulator-drawn page marker present (G8)')
    proof = meta.get('pixel_proof') or {}
    src = proof.get('source')
    if src not in PIXEL_SOURCES:
        fails.append(f'{name}: pixel source {src!r} is not glReadPixels')
    stream = proof.get('stream')
    if not stream:
        # An unset stream means the capture was not attributed to a real
        # stream; never accept it (the audit's "missing/unset stream" case).
        fails.append(f'{name}: stream is unset ({stream!r})')
    elif name in SHELL_SCREENS and stream != 'hmi':
        fails.append(f'{name}: shell screen must come from the hmi stream, not {stream!r}')
    elif name not in SHELL_SCREENS and stream == 'hmi':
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
    if not ppm.is_file():
        png = directory / (meta.get('png') or
                           (proof.get('png') and Path(proof['png']).name) or
                           'screen.png')
        if png.is_file():
            ppm = png
    width, height, rgb, _kind = read_frame(ppm)
    actual = hashlib.sha256(rgb).hexdigest() if width is not None else None
    nonblack = (sum(1 for i in range(0, len(rgb), 3)
                    if rgb[i:i + 3] != b'\x00\x00\x00')
                if width is not None else 0)
    if width is None:
        fails.append(f'{name}: no readable PPM/PNG at {ppm}')
    else:
        if (width, height) != (1920, 720):
            fails.append(f'{name}: PPM/PNG is {width}x{height}, not 1920x720')
        if actual != expect:
            fails.append(f'{name}: pixel hash does not match screen.json')
        if nonblack < int(meta.get('threshold') or 1):
            fails.append(f'{name}: nonblack={nonblack} below threshold')
        # Optional per-region proof: a grouped row (carousel/statusline) can
        # otherwise pass on sidebar art alone. Example: a status-line driver
        # asserts bright pixels inside the clock/temperature bands.
        for index, region in enumerate(meta.get('regions') or []):
            if not isinstance(region, dict):
                fails.append(f'{name}: region[{index}] is not an object')
                continue
            r_nonblack, r_bright = region_counts(rgb, width, height, region)
            if 'min_nonblack' in region and r_nonblack < int(region['min_nonblack']):
                fails.append(f'{name}: region[{index}] '
                             f'({region.get("x0")}..{region.get("x1")},'
                             f'{region.get("y0")}..{region.get("y1")}) '
                             f'nonblack={r_nonblack} < {region["min_nonblack"]}')
            if 'min_bright' in region and r_bright < int(region['min_bright']):
                fails.append(f'{name}: region[{index}] '
                             f'bright(luma>={region.get("luma_min", 150)})'
                             f'={r_bright} < {region["min_bright"]}')
    # Screens that are a return-to-HOME surface must also prove the guest show.
    if meta.get('requires_home') and meta.get('home_proof') not in HOME_PROOFS:
        fails.append(f'{name}: requires_home with home_proof={meta.get("home_proof")!r}')
    return fails


def validate_matrix(evidence: Path, screen_dirs: dict[str, Path], tiles: dict[str, dict],
                    requested: tuple[str, ...],
                    tile_dirs: dict[str, Path] | None = None) -> dict:
    """Return {'pass': bool, 'rows': {name: {'status': str, 'fails': [...]}}}."""
    rows = {}
    ok = True
    for name in requested:
        kind = SCREENS.get(name, ('extra', '', True))[0]
        if kind == 'tile':
            summary = tiles.get(name)
            if summary is None or summary.get('error'):
                rows[name] = {'status': 'UNCOVERED',
                              'fails': [(summary or {}).get('error', 'tile witness not run')]}
                ok = False
                continue
            fails = validate_tile_evidence(
                name, summary, (tile_dirs or {}).get(name, evidence / name))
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
    env.update({
        'SIX_TILES': target,
        'SIX_EVIDENCE': str(target_ev),
        'SIX_APP_WAIT': str(app_wait),
        'SIX_HMI_RECLICK': '1',
        'NAC_RT_DLT': '0',
        'NAC_RT_HMI_TAIL': '0',
    })
    started = time.time()
    proc = subprocess.run(
        [sys.executable, '-u', str(ROOT / 'tools' / 'six_tile_witness.py')],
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

    args.evidence.mkdir(parents=True, exist_ok=True)
    results = []
    run_targets = tuple(dict.fromkeys(
        [t for t in targets] + [s for s in (requested if args.matrix else ()) if SCREENS[s][0] == 'tile']))
    for target in run_targets:
        print(f'FULL target={target} start', flush=True)
        if args.no_run:
            candidates = [args.evidence / target / 'summary.json',
                          args.evidence / 'summary.json']
            summary, source = {'pass': False, 'error': 'missing summary'}, None
            for candidate in candidates:
                try:
                    loaded = json.loads(candidate.read_text())
                except (OSError, ValueError):
                    continue
                # A flat `<evidence>/summary.json` is a single six_tile_witness
                # run (W1 HOME, W2 status, ...). Accept it only for a target it
                # actually contains; never borrow another tile's summary.
                if (candidate.parent != args.evidence
                        or target in (loaded.get('tiles') or [])
                        or target in (loaded.get('detail') or {})):
                    summary, source = loaded, candidate
                    break
            rc = 0 if summary.get('pass') else 1
            evidence_dir = (source.parent if source else args.evidence / target)
            result = {'target': target, 'rc': rc, 'seconds': 0.0,
                      'summary': summary, 'evidence': str(evidence_dir),
                      'summary_path': str(source or (args.evidence / target / 'summary.json'))}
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
        tile_dirs = {r['target']: Path(r['evidence']) for r in results}
        matrix = validate_matrix(args.evidence, dirs, tiles, requested, tile_dirs)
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
        'matrix': matrix, 'results': results,
        'vehicle_tested': False, 'installable': False,
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    # NEVER clobber the input evidence: `--no-run` is an audit of an existing
    # run, and that run's own summary.json is the thing being audited.
    report_name = 'full_os_report.json' if args.no_run else 'summary.json'
    (args.evidence / report_name).write_text(json.dumps(report, indent=2) + '\n')
    print(f'FULL DONE pass={ok} evidence={args.evidence} report={report_name}',
          flush=True)
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# Self-test (no QEMU): proves the validator accepts real-looking evidence and
# rejects every false-PASS shape the audit found.
# ---------------------------------------------------------------------------

def _write_ppm(path: Path, width=1920, height=720, colour=b'\x10\x20\x30', black=False):
    px = (b'\x00\x00\x00' if black else colour) * (width * height)
    path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + px)
    return hashlib.sha256(px).hexdigest()


def _write_png(path: Path, width=1920, height=720, colour=b'\x10\x20\x30', black=False):
    """Write an 8-bit RGB PNG with the same pure-zlib encoder the viewer uses."""
    import struct
    import zlib
    px = (b'\x00\x00\x00' if black else colour) * (width * height)
    stride = width * 3
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        rows += px[y * stride:(y + 1) * stride]

    def chunk(kind, payload):
        body = kind + payload
        return (struct.pack('>I', len(payload)) + body
                + struct.pack('>I', zlib.crc32(body) & 0xFFFFFFFF))

    path.write_bytes(
        b'\x89PNG\r\n\x1a\n'
        + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
        + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
        + chunk(b'IEND', b''))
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
        home_sha = _write_ppm(tile_dir / 'media-home.ppm', colour=b'\x30\x40\x50')
        good = {
            'pass': True,
            'detail': {'media': {
                'open': True, 'home': True, 'home_proof': 'guest-hmi-carousel-show',
                'pixels': 5000, 'home_show_baseline': 10, 'home_show_count': 11,
                'bridge_loaded': True, 'gl_swap': True, 'capture_skip': False,
                'threshold': 1000,
                'frame': {'w': 1920, 'h': 720, 'stream': 'media', 'sha256': sha,
                          'source': 'glReadPixels', 'ppm': str(tile_dir / 'media.ppm')},
                'home_frame': {'w': 1920, 'h': 720, 'stream': 'hmi',
                               'sha256': home_sha,
                               'ppm': str(tile_dir / 'media-home.ppm')},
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
        check(validate_tile_evidence('media', mutated('pixels', 10), tile_dir),
              'app-stream pixels below threshold are rejected')
        check(validate_tile_evidence('media', mutated('home_show_count', 10), tile_dir),
              'HOME count not greater than the baseline is rejected')
        check(validate_tile_evidence('media', mutated('home_frame', None), tile_dir),
              'home=true without a real HMI home_frame is rejected')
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

        # Committed evidence has no PPM (gitignored): the PNG carries the same
        # raw RGB bytes, so the same hash must validate from the PNG alone.
        png_dir = ev / 'pngmedia'
        png_dir.mkdir()
        png_sha = _write_png(png_dir / '01-media-open.png')
        png_home_sha = _write_png(png_dir / '01-media-home.png',
                                  colour=b'\x30\x40\x50')
        d = mutated('frame', {'w': 1920, 'h': 720, 'stream': 'media',
                              'sha256': png_sha, 'source': 'glReadPixels',
                              'ppm': str(png_dir / 'missing.ppm'),
                              'png': str(png_dir / '01-media-open.png')})
        d['detail']['media']['home_frame'] = {
            'w': 1920, 'h': 720, 'stream': 'hmi', 'sha256': png_home_sha,
            'png': str(png_dir / '01-media-home.png')}
        check(not validate_tile_evidence('media', d, png_dir),
              'PNG-only tile evidence (no committed PPM) passes')
        d_bad = mutated('frame', dict(d['detail']['media']['frame'],
                                      sha256='0' * 64))
        d_bad['detail']['media']['home_frame'] = d['detail']['media']['home_frame']
        check(validate_tile_evidence('media', d_bad, png_dir),
              'forged PNG pixel hash is rejected')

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
            'regions': [{'x0': 0, 'x1': 320, 'y0': 0, 'y1': 90,
                         'min_nonblack': 1000, 'min_bright': 1000,
                         'luma_min': 150}],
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
        meta_dark = dict(meta, regions=[{'x0': 0, 'x1': 320, 'y0': 0, 'y1': 90,
                                         'min_bright': 10000, 'luma_min': 250}])
        (screen_dir / 'screen.json').write_text(json.dumps(meta_dark))
        check(validate_screen_evidence('statusline', screen_dir),
              'a status-bar region without bright pixels is rejected')
        meta_drawn = dict(meta, drawn_page=True)
        (screen_dir / 'screen.json').write_text(json.dumps(meta_drawn))
        check(validate_screen_evidence('statusline', screen_dir),
              'a drawn diagnostic page is rejected for an extra row')
        (screen_dir / 'screen.json').write_text(json.dumps(meta))
        png_screen = ev / 'screens' / 'pngline'
        png_screen.mkdir(parents=True)
        png_ssha = _write_png(png_screen / 'screen.png', colour=b'\xaa\xbb\xcc')
        (png_screen / 'screen.json').write_text(json.dumps(dict(
            meta, screen='statusline', ppm='missing.ppm', png='screen.png',
            pixel_proof=dict(meta['pixel_proof'], sha256=png_ssha))))
        check(not validate_screen_evidence('statusline', png_screen),
              'PNG-only extra-screen evidence passes')

        # HMI-shell rows (popup/welcome/shutdown) legitimately use `hmi`; an
        # app row does not. This distinction used to hard-code only two names.
        popup_dir = ev / 'screens' / 'popup'
        popup_dir.mkdir(parents=True)
        psha = _write_ppm(popup_dir / 'screen.ppm', colour=b'\xaa\xbb\xcc')
        (popup_dir / 'screen.json').write_text(json.dumps({
            'screen': 'popup', 'pass': True, 'threshold': 1000,
            'ppm': 'screen.ppm',
            'pixel_proof': {'source': 'glReadPixels', 'stream': 'hmi',
                            'w': 1920, 'h': 720, 'sha256': psha,
                            'markers': ['NAC_RT_GLDIAG swap#0']}}))
        check(not validate_screen_evidence('popup', popup_dir),
              'HMI popup row accepts the hmi stream')

        # Matrix: a missing required row is UNCOVERED and fails the run.
        matrix = validate_matrix(ev, {'statusline': screen_dir}, {'media': good},
                                 ('media', 'statusline', 'climate'))
        check(not matrix['pass'] and matrix['rows']['climate']['status'] == 'UNCOVERED',
              'matrix fails closed on a missing screen')
        check(matrix['rows']['media']['status'] == 'PASS',
              'matrix passes the validated tile row')

    if verbose:
        print(f'\nFULL-OS SELF-TEST PASS: {len(checks)} checks, 0 QEMU, '
              'synthetic PPM/summary evidence only', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
