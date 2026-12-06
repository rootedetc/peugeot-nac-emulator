#!/usr/bin/env python3
"""Independent, machine-checkable six-tile acceptance aggregation.

Scope
-----
This is the offline acceptance gate for the six-tile journey in G2/D2/D3:
every tile (media, phone, settings, drive, nav, apps) must

* show a real shipped-app frame from its own stream (``open``), and
* return to the stock carousel through the counted stock HOME command 0x20
  (``ClientBroker::sltForceInputNotification`` -> ``requestShow(HMI_2115)``).

It deliberately does **not** trust the witness' ``pass``/``open``/``home``
booleans.  It re-derives the verdict from the committed raw artifacts and
uses ``summary.json`` only as an index/metadata source; any contradiction
fails closed:

* ``console-final-end.log`` (or ``console-final.log``): router/launch markers,
  the in-process bridge markers in the tile's own app-log block, the raw
  ``SIX_HMI_BASE_COUNT`` / ``SIX_HMI_HOME_COUNT`` values and the acknowledged
  ``NAC_TILE_HOME_CMD sent=1 command=32`` line.
* the PNG/PPM frame files: 1920x720, raw-RGB SHA-256 from the byte stream,
  the center band between the stock 320 px sidebars, and the shell bands.
* ``summary.json``: the claimed hashes/counts/booleans must equal what the raw
  artifacts say.

Layout
------
``--root DIR`` expects one fresh run per tile (the layout produced by
``tools/full_os_witness.py --tiles ...``)::

    DIR/media/summary.json
    DIR/media/console-final-end.log
    DIR/media/01-media-open.png
    DIR/media/01-media-home.png
    DIR/phone/...
    ...

``--run tile=DIR`` (repeatable) or ``--manifest FILE`` (JSON object mapping
tile -> directory) can point at the six runs explicitly.  Each run must cover
exactly one tile; the six run directories and the frame files must be distinct.
Missing evidence is a FAIL, never a skip.

Usage
-----
  python3 tools/full_acceptance.py --root evidence/full-acceptance-2026-12-06/run1
  python3 tools/full_acceptance.py --run media=... --run phone=... ... \\
      --json full_acceptance_report.json
  python3 tools/full_acceptance.py --self-test

Exit codes: 0 only when all six rows PASS; 1 for any missing/failed row;
2 for a command-line error.  No QEMU is started; this tool is read-only.

Honesty: ``vehicle_tested=false``, ``installable=false``.  A green result is
an offline evidence verdict for the six-tile journeys, not a vehicle or flash
claim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import full_os_witness as fow  # noqa: E402  (stdlib PPM/PNG byte decoder only)

# The canonical six-tile order used by full_os_witness/six_tile_witness.
TILES = ('media', 'phone', 'settings', 'drive', 'nav', 'apps')

# Independent thresholds, copied from six_tile_witness so a summary cannot
# lower its own bar.  `detail.threshold` must match this table exactly.
THRESHOLDS = {
    'media': 8000,
    'phone': 2000,
    'settings': 3000,
    'drive': 3000,
    'nav': 3000,
    'apps': 2000,
}

FRAME_W, FRAME_H = 1920, 720
# The stock WHD shell sidebars are 320 px wide; the app/carousel content lives
# between them.  The witness records the same bands in every saved frame.
LEFT_BAND = (0, 320)
RIGHT_BAND = (1600, 1920)
CENTER_BAND = (320, 1600)

HOME_COMMAND = 32
HOME_PROOFS = ('guest-hmi-carousel-show', 'guest-marker')
PIXEL_SOURCES = ('glReadPixels',)

HEX64 = re.compile(r'^[0-9a-f]{64}$')
_FRAME_CACHE: dict[str, tuple] = {}


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _read_text(path: Path) -> str:
    try:
        return path.read_text(errors='replace')
    except OSError:
        return ''


def _console_text(run_dir: Path) -> tuple[str, Path | None]:
    """Prefer the post-finish console dump over the pre-finish one."""
    for name in ('console-final-end.log', 'console-final.log', 'console.log'):
        path = run_dir / name
        if path.is_file():
            return _read_text(path), path
    return '', None


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (OSError, ValueError):
        return False


def _load_frame(path: Path) -> tuple:
    """Cache the decoded raw RGB: PPM/PNG decoding is the expensive step."""
    key = str(path)
    if key not in _FRAME_CACHE:
        _FRAME_CACHE[key] = fow.read_frame(path)
    return _FRAME_CACHE[key]


def count_nonblack(rgb: bytes, width: int, height: int, x0: int = 0,
                   x1: int | None = None, y0: int = 0, y1: int | None = None,
                   stop_at: int | None = None) -> int:
    """Count non-black RGB pixels in a rectangle, with an early threshold stop.

    ``stop_at`` keeps an above-threshold check cheap (the common acceptance
    case).  A below-threshold region is scanned fully so the failure can state
    the real count.
    """
    if x1 is None:
        x1 = width
    if y1 is None:
        y1 = height
    x0 = max(0, min(width, int(x0)))
    x1 = max(x0, min(width, int(x1)))
    y0 = max(0, min(height, int(y0)))
    y1 = max(y0, min(height, int(y1)))
    n = 0
    for y in range(y0, y1):
        row = y * width * 3
        for x in range(x0, x1):
            i = row + x * 3
            if rgb[i] or rgb[i + 1] or rgb[i + 2]:
                n += 1
                if stop_at is not None and n >= stop_at:
                    return n
    return n


def _resolve_artifact(meta: dict, run_dir: Path, tile: str, kind: str) -> Path | None:
    """Find a frame artifact *inside* the run directory.

    The witness records absolute paths, so a run copied to another worktree
    keeps a dead path.  We accept the recorded basename under the run dir, then
    the witness' conventional ``NN-<tile>-<kind>`` name, then a plain
    ``<tile>[-<kind>].png/ppm``.  A path outside the run dir is never accepted:
    acceptance evidence must be self-contained.
    """
    names: list[str] = []
    if isinstance(meta, dict):
        for key in ('ppm', 'png'):
            value = meta.get(key)
            if value:
                names.append(Path(str(value)).name)
    names.extend((f'{tile}-{kind}.ppm', f'{tile}-{kind}.png'))
    for name in dict.fromkeys(names):
        path = run_dir / name
        if path.is_file() and _inside(path, run_dir):
            return path.resolve()
    patterns = [f'*-{tile}-{kind}.ppm', f'*-{tile}-{kind}.png']
    if kind == 'open':
        patterns += [f'{tile}.ppm', f'{tile}.png']
    else:
        patterns += [f'{tile}-home.ppm', f'{tile}-home.png']
    for pattern in patterns:
        for path in sorted(run_dir.glob(pattern)):
            if path.is_file() and _inside(path, run_dir):
                return path.resolve()
    return None


def _app_log_block(console: str, tile: str) -> str:
    """The actual ``SIX_LOG_<tile>`` output block, not the echoed command.

    The serial console echoes the command that contains the marker strings
    (``echo SIX_LOG_media; grep ...``), so a naive substring search can "find"
    bridge markers in the command itself.  The real output block starts at a
    line containing the marker but not the shell words ``echo``/``grep``.
    """
    lines = console.splitlines()
    marker = f'SIX_LOG_{tile}'
    end = f'SIX_LOG_END_{tile}'
    starts = [i for i, line in enumerate(lines)
              if marker in line and 'echo ' not in line and 'grep ' not in line]
    if not starts:
        return ''
    start = starts[-1]
    for i in range(start + 1, len(lines)):
        if end in lines[i] and 'echo ' not in lines[i] and 'grep ' not in lines[i]:
            return '\n'.join(lines[start + 1:i])
    return '\n'.join(lines[start + 1:])


def _count_events(console: str) -> tuple[list[tuple[int, int]], list[tuple[int, int]],
                                        list[tuple[int, int, str]]]:
    """Line-indexed ``(baseline, final, command=...)`` HOME-count events."""
    bases: list[tuple[int, int]] = []
    homes: list[tuple[int, int]] = []
    commands: list[tuple[int, int, str]] = []
    for i, line in enumerate(console.splitlines()):
        match = re.search(r'SIX_HMI_BASE_COUNT=(\d+)', line)
        if match:
            bases.append((i, int(match.group(1))))
        match = re.search(r'SIX_HMI_HOME_COUNT=(\d+)', line)
        if match:
            homes.append((i, int(match.group(1))))
        match = re.search(
            r'NAC_TILE_HOME_CMD sent=1 command=(\d+) client=(\S+)', line)
        if match:
            commands.append((i, int(match.group(1)), match.group(2)))
    return bases, homes, commands


def _validate_home_counts(tile: str, detail: dict, console: str) -> tuple[list[str], dict]:
    """Cross-check the summary counts with the raw console command sequence."""
    fails: list[str] = []
    facts: dict = {}
    bases, homes, commands = _count_events(console)
    if not homes:
        return [f'{tile}: raw console has no SIX_HMI_HOME_COUNT'], facts
    home_idx, home_count = homes[-1]
    earlier_bases = [event for event in bases if event[0] < home_idx]
    if not earlier_bases:
        return [f'{tile}: raw console has no SIX_HMI_BASE_COUNT before the HOME count'], facts
    base_idx, base_count = earlier_bases[-1]
    acked = [(cmd, client) for idx, cmd, client in commands
             if base_idx < idx < home_idx]
    facts.update({'raw_home_baseline': base_count, 'raw_home_count': home_count,
                  'raw_home_commands': [cmd for cmd, _ in acked],
                  'raw_home_command_clients': [client for _, client in acked]})
    if not any(cmd == HOME_COMMAND and client == 'HMIInternalApplication'
               for cmd, client in acked):
        fails.append(
            f'{tile}: raw console has no acknowledged stock HOME 0x20 '
            f'(command={HOME_COMMAND}, client=HMIInternalApplication) '
            'between baseline and final count')
    if home_count <= base_count:
        fails.append(f'{tile}: raw HOME requestShow count {home_count} is not '
                     f'> baseline {base_count}')
    summary_base = detail.get('home_show_baseline')
    summary_count = detail.get('home_show_count')
    if not isinstance(summary_base, int) or not isinstance(summary_count, int):
        fails.append(f'{tile}: summary HOME counts are not recorded '
                     f'(baseline={summary_base!r} count={summary_count!r})')
    elif (summary_base, summary_count) != (base_count, home_count):
        fails.append(f'{tile}: summary HOME counts ({summary_base}, '
                     f'{summary_count}) do not match raw console '
                     f'({base_count}, {home_count})')
    return fails, facts


def _validate_frame(tile: str, label: str, meta: dict, run_dir: Path, *,
                    stream: str, threshold: int, home: bool = False
                    ) -> tuple[list[str], dict]:
    """Validate one frame's metadata and raw bytes inside ``run_dir``."""
    fails: list[str] = []
    facts: dict = {}
    if not isinstance(meta, dict):
        return [f'{label}: missing frame metadata'], facts
    if (meta.get('w'), meta.get('h')) != (FRAME_W, FRAME_H):
        fails.append(f'{label}: frame is {meta.get("w")}x{meta.get("h")}, '
                     f'not {FRAME_W}x{FRAME_H}')
    if meta.get('stream') != stream:
        fails.append(f'{label}: stream {meta.get("stream")!r} != {stream!r}')
    source = meta.get('source')
    if source is not None and source not in PIXEL_SOURCES:
        fails.append(f'{label}: pixel source {source!r} is not glReadPixels')
    expect = str(meta.get('sha256') or '')
    if not HEX64.match(expect):
        fails.append(f'{label}: missing/invalid raw-RGB sha256')
    sequence = meta.get('sequence')
    if not isinstance(sequence, int):
        fails.append(f'{label}: missing integer frame sequence')
    else:
        facts['sequence'] = sequence
    path = _resolve_artifact(meta, run_dir, tile, 'home' if home else 'open')
    if path is None:
        fails.append(f'{label}: no frame artifact inside {run_dir}')
        return fails, facts
    facts['path'] = str(path)
    width, height, rgb, kind = _load_frame(path)
    if width is None:
        fails.append(f'{label}: no readable PPM/PNG at {path}')
        return fails, facts
    if (width, height) != (FRAME_W, FRAME_H):
        fails.append(f'{label}: artifact is {width}x{height}, not '
                     f'{FRAME_W}x{FRAME_H}')
        return fails, facts
    actual = hashlib.sha256(rgb).hexdigest()
    facts.update({'w': width, 'h': height, 'sha256': actual, 'kind': kind})
    if actual != expect:
        fails.append(f'{label}: artifact sha256 does not match the summary')
    whole = count_nonblack(rgb, width, height, stop_at=threshold)
    facts['nonblack_at_least'] = whole
    if whole < threshold:
        fails.append(f'{label}: whole-frame non-black={whole} < {threshold}')
    # Both app and HOME frames are the composed 1920x720 surfaces.  The app
    # content is the center band between the two stock sidebars; the shell
    # bands must be present in both.  This is the independent check that a
    # black app cannot ride on live sidebar pixels.
    left = count_nonblack(rgb, width, height, *LEFT_BAND, stop_at=1)
    center = count_nonblack(rgb, width, height, *CENTER_BAND,
                            stop_at=(threshold if not home else 1))
    right = count_nonblack(rgb, width, height, *RIGHT_BAND, stop_at=1)
    facts.update({'left_at_least': left, 'center_at_least': center,
                  'right_at_least': right})
    if left <= 0:
        fails.append(f'{label}: left shell band is all black')
    if right <= 0:
        fails.append(f'{label}: right shell band is all black')
    if home:
        if center <= 0:
            fails.append(f'{label}: carousel center band is all black')
    elif center < threshold:
        fails.append(f'{label}: app center-band non-black={center} < '
                     f'threshold {threshold}')
    return fails, facts


# ---------------------------------------------------------------------------
# Per-tile validation
# ---------------------------------------------------------------------------

def validate_tile(tile: str, run_dir: Path) -> dict:
    """Return one row: {'status', 'fails', 'facts', 'dir', 'summary_path'}."""
    fails: list[str] = []
    facts: dict = {}
    summary_path = run_dir / 'summary.json'
    if not run_dir.is_dir():
        return {'tile': tile, 'dir': str(run_dir), 'status': 'FAIL',
                'fails': [f'{tile}: run directory missing ({run_dir})'],
                'facts': facts, 'summary_path': str(summary_path)}
    try:
        summary = json.loads(summary_path.read_text())
    except (OSError, ValueError) as exc:
        return {'tile': tile, 'dir': str(run_dir), 'status': 'FAIL',
                'fails': [f'{tile}: missing/invalid {summary_path} ({exc})'],
                'facts': facts, 'summary_path': str(summary_path)}

    if not isinstance(summary, dict):
        return {'tile': tile, 'dir': str(run_dir), 'status': 'FAIL',
                'fails': [f'{tile}: summary.json is not an object'],
                'facts': facts, 'summary_path': str(summary_path)}
    covers = summary.get('tiles')
    if covers != [tile]:
        fails.append(f'{tile}: summary covers {covers!r}, expected exactly '
                     f'[{tile!r}] (one fresh run per tile)')
    detail = (summary.get('detail') or {}).get(tile)
    if not isinstance(detail, dict):
        fails.append(f'{tile}: summary has no detail block for this tile')
        detail = {}
    if summary.get('pass') is not True:
        fails.append(f'{tile}: summary pass is not true')
    if summary.get('no_claim'):
        fails.append(f'{tile}: summary is labelled no_claim')
    if summary.get('rcu_stall'):
        fails.append(f'{tile}: summary reports an RCU stall')
    if summary.get('drawn_page'):
        fails.append(f'{tile}: emulator-drawn page marker present (G8)')
    if summary.get('vehicle_tested') is not False:
        fails.append(f'{tile}: vehicle_tested is not false')
    if summary.get('installable') is not False:
        fails.append(f'{tile}: installable is not false')
    threshold = THRESHOLDS[tile]
    if detail.get('threshold') != threshold:
        fails.append(f'{tile}: summary threshold {detail.get("threshold")!r} '
                     f'!= independent threshold {threshold}')
    pixels = detail.get('pixels')
    if not isinstance(pixels, int) or pixels < threshold:
        fails.append(f'{tile}: summary app pixels {pixels!r} < {threshold}')
    for key in ('queued', 'launched', 'connected', 'bridge_loaded', 'gl_swap'):
        if detail.get(key) is not True:
            fails.append(f'{tile}: summary {key} is not true')
    if detail.get('capture_skip') is not False:
        fails.append(f'{tile}: summary capture_skip is not false')
    if detail.get('open') is not True:
        fails.append(f'{tile}: summary open is not true')
    if detail.get('home') is not True:
        fails.append(f'{tile}: summary home is not true')
    if detail.get('home_queued') is not True:
        fails.append(f'{tile}: summary home_queued is not true')
    if detail.get('home_focus') != 'hmi':
        fails.append(f'{tile}: summary home_focus {detail.get("home_focus")!r} '
                     'is not hmi')
    if detail.get('home_guest') is not True:
        fails.append(f'{tile}: summary home_guest is not true')
    if detail.get('home_proof') not in HOME_PROOFS:
        fails.append(f'{tile}: summary home_proof '
                     f'{detail.get("home_proof")!r} is not guest evidence')

    frame = detail.get('frame')
    frame_fails, frame_facts = _validate_frame(
        tile, f'{tile} open frame', frame, run_dir, stream=tile,
        threshold=threshold)
    fails.extend(frame_fails)
    facts['frame'] = frame_facts

    home_frame = detail.get('home_frame')
    home_fails, home_facts = _validate_frame(
        tile, f'{tile} HOME frame', home_frame, run_dir, stream='hmi',
        threshold=1, home=True)
    fails.extend(home_fails)
    facts['home_frame'] = home_facts
    if frame_facts.get('sha256') and home_facts.get('sha256'):
        if frame_facts['sha256'] == home_facts['sha256']:
            fails.append(f'{tile}: HOME frame is identical to the open frame')
    if frame_facts.get('path') and home_facts.get('path'):
        if frame_facts['path'] == home_facts['path']:
            fails.append(f'{tile}: open and HOME evidence are the same file')
    if isinstance(frame_facts.get('sequence'), int) and isinstance(
            home_facts.get('sequence'), int):
        if home_facts['sequence'] <= frame_facts['sequence']:
            fails.append(f'{tile}: HOME frame sequence '
                         f'{home_facts["sequence"]} is not after the open '
                         f'frame sequence {frame_facts["sequence"]}')

    console, console_path = _console_text(run_dir)
    facts['console'] = str(console_path) if console_path else None
    if not console:
        fails.append(f'{tile}: no console-final-end.log/console-final.log')
    else:
        if not re.search(rf'(?m)^\s*NAC_TILE_ROUTER_QUEUED tile={re.escape(tile)}\b',
                         console):
            fails.append(f'{tile}: raw console has no NAC_TILE_ROUTER_QUEUED '
                         'for this tile')
        if not re.search(rf'(?m)^\s*NAC_TILE_APP_LAUNCH tile={re.escape(tile)}\b',
                         console):
            fails.append(f'{tile}: raw console has no NAC_TILE_APP_LAUNCH '
                         'for this tile')
        if re.search(rf'(?m)^\s*NAC_TILE_APP_DIED tile={re.escape(tile)}\b',
                     console):
            fails.append(f'{tile}: raw console reports NAC_TILE_APP_DIED')
        block = _app_log_block(console, tile)
        facts['app_log_chars'] = len(block)
        if not block:
            fails.append(f'{tile}: raw console has no SIX_LOG_{tile} app-log '
                         'block')
        else:
            if not re.search(r'(?m)^\s*NAC_RT_BRIDGE_LOADED\b', block):
                fails.append(f'{tile}: app log has no NAC_RT_BRIDGE_LOADED')
            if not re.search(r'(?m)^\s*NAC_RT_GLDIAG swap#\d+', block):
                fails.append(f'{tile}: app log has no NAC_RT_GLDIAG swap marker')
            if not re.search(r'(?m)^\s*NAC_RT_STREAM_CONNECTED=', block):
                fails.append(f'{tile}: app log has no NAC_RT_STREAM_CONNECTED')
            if re.search(r'\bNAC_RT_CAPTURE_SKIP\b', block):
                fails.append(f'{tile}: app log shows NAC_RT_CAPTURE_SKIP')
            for bad in ('Aborted', 'Segmentation fault',
                        'NAC_TILE_APP_START_FAIL', 'NAC_TILE_APP_TIMEOUT',
                        'NAC_TILE_APP_NO_BUS'):
                if re.search(rf'\b{re.escape(bad)}\b', block):
                    fails.append(f'{tile}: app log contains {bad}')
        if re.search(r'(?m)^\s*NAC_RT_COMBINED_EXIT=(?:139|134)\b', console):
            fails.append(f'{tile}: raw console reports an HMI crash '
                         '(NAC_RT_COMBINED_EXIT=139/134)')
        count_fails, count_facts = _validate_home_counts(tile, detail, console)
        fails.extend(count_fails)
        facts.update(count_facts)

    # Optional second host artifact: the wrapper's witness.log.  It cannot
    # rescue a failure, but if present it must not contradict the threshold.
    witness_log = _read_text(run_dir / 'witness.log')
    if witness_log:
        hits = re.findall(rf'SIX {re.escape(tile)} open pixels=(\d+)', witness_log)
        facts['witness_log_open_pixels'] = [int(h) for h in hits]
        if not hits:
            fails.append(f'{tile}: witness.log exists but has no '
                         f'"SIX {tile} open pixels=" line')
        elif int(hits[-1]) < threshold:
            fails.append(f'{tile}: witness.log open pixels '
                         f'{hits[-1]} < {threshold}')

    return {'tile': tile, 'dir': str(run_dir),
            'status': 'PASS' if not fails else 'FAIL',
            'fails': fails, 'facts': facts,
            'summary_path': str(summary_path)}


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------

def validate_runs(mapping: dict[str, Path]) -> dict:
    """Validate exactly the six canonical tiles. Missing rows fail closed."""
    rows = {tile: validate_tile(tile, mapping[tile])
            if tile in mapping else
            {'tile': tile, 'dir': None, 'status': 'FAIL',
             'fails': [f'{tile}: no evidence directory supplied'],
             'facts': {}, 'summary_path': None}
            for tile in TILES}
    global_fails: list[str] = []
    unknown = sorted(set(mapping) - set(TILES))
    if unknown:
        global_fails.append(f'unknown tile(s): {unknown}')
    seen_dirs: dict[Path, str] = {}
    seen_files: dict[Path, str] = {}
    for tile in TILES:
        run_dir = rows[tile].get('dir')
        if not run_dir:
            continue
        resolved = Path(run_dir).resolve()
        if resolved in seen_dirs:
            global_fails.append(f'{tile}: run directory is the same as '
                                f'{seen_dirs[resolved]} ({resolved})')
        seen_dirs[resolved] = tile
        for label in ('frame', 'home_frame'):
            facts = (rows[tile].get('facts') or {}).get(label, {})
            path = facts.get('path')
            if path:
                resolved_file = Path(path).resolve()
                if resolved_file in seen_files:
                    global_fails.append(
                        f'{tile}: {label} file is shared with '
                        f'{seen_files[resolved_file]} ({resolved_file})')
                seen_files[resolved_file] = tile
    passed = (not global_fails
              and all(rows[tile]['status'] == 'PASS' for tile in TILES))
    return {'pass': passed, 'rows': rows, 'global_fails': global_fails,
            'tiles': list(TILES)}


def _parse_run_arg(value: str) -> tuple[str, Path]:
    if '=' not in value:
        raise argparse.ArgumentTypeError(
            f'--run expects tile=DIR, got {value!r}')
    tile, directory = value.split('=', 1)
    tile = tile.strip()
    if tile not in TILES:
        raise argparse.ArgumentTypeError(
            f'unknown tile {tile!r}; choose from {TILES}')
    if not directory:
        raise argparse.ArgumentTypeError('--run DIR is empty')
    return tile, Path(directory)


def build_mapping(args) -> tuple[dict[str, Path], list[str]]:
    mapping: dict[str, Path] = {}
    fails: list[str] = []
    if args.manifest:
        try:
            manifest = json.loads(Path(args.manifest).read_text())
        except (OSError, ValueError) as exc:
            return {}, [f'manifest {args.manifest}: {exc}']
        if not isinstance(manifest, dict):
            return {}, [f'manifest {args.manifest}: expected a JSON object']
        for tile, directory in manifest.items():
            if tile not in TILES:
                fails.append(f'manifest: unknown tile {tile!r}')
                continue
            mapping[tile] = Path(str(directory))
    for tile, directory in (args.run or []):
        if tile in mapping:
            fails.append(f'--run {tile}: supplied more than once')
            continue
        mapping[tile] = directory
    if args.root is not None:
        root = Path(args.root)
        for tile in TILES:
            mapping.setdefault(tile, root / tile)
    if not mapping:
        fails.append('no evidence: pass --root, --run or --manifest')
    return mapping, fails


def _report(mapping: dict[str, Path], result: dict) -> dict:
    return {
        'mode': 'offline-evidence',
        'runtime_claim': False,
        'vehicle_tested': False,
        'installable': False,
        'tiles_required': list(TILES),
        'tiles_supplied': sorted(mapping),
        'pass': bool(result['pass']),
        'global_fails': result['global_fails'],
        'rows': result['rows'],
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'tool': 'tools/full_acceptance.py',
    }


def _print_result(result: dict) -> None:
    for tile in TILES:
        row = result['rows'][tile]
        print(f'ACCEPT tile={tile} status={row["status"]} '
              f'dir={row.get("dir")} fails={row["fails"]}', flush=True)
    for failure in result['global_fails']:
        print(f'ACCEPT global=fail {failure}', flush=True)
    print(f'ACCEPT DONE pass={result["pass"]}', flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='Independent machine-checkable six-tile acceptance gate '
                    '(offline; no QEMU).',
        epilog='Exit 0 only when all six tile rows PASS. Missing evidence is a '
               'FAIL, never a skip.')
    parser.add_argument('--root', type=Path,
                        help='directory with <tile>/summary.json for all six '
                             'tiles (the full_os_witness --tiles layout)')
    parser.add_argument('--run', action='append', type=_parse_run_arg,
                        metavar='TILE=DIR',
                        help='explicit run directory for one tile (repeatable)')
    parser.add_argument('--manifest', type=Path,
                        help='JSON object mapping tile -> run directory')
    parser.add_argument('--json', type=Path,
                        help='write the acceptance report here (default: '
                             '<root>/full_acceptance_report.json)')
    parser.add_argument('--self-test', action='store_true',
                        help='run the synthetic offline self-test; no QEMU')
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()

    mapping, mapping_fails = build_mapping(args)
    if mapping_fails:
        for failure in mapping_fails:
            print(f'ACCEPT {failure}', file=sys.stderr, flush=True)
        return 2
    result = validate_runs(mapping)
    report = _report(mapping, result)

    report_path = args.json
    if report_path is None and args.root is not None:
        root = Path(args.root)
        if root.is_dir():
            report_path = root / 'full_acceptance_report.json'
    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2) + '\n')
        print(f'ACCEPT report={report_path}', flush=True)

    _print_result(result)
    return 0 if result['pass'] else 1


# ---------------------------------------------------------------------------
# Self-test: synthetic six-tile evidence, no QEMU, no guest
# ---------------------------------------------------------------------------

def _write_ppm_rgb(path: Path, width: int, height: int, rgb: bytes) -> str:
    assert len(rgb) == width * height * 3
    path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + rgb)
    return hashlib.sha256(rgb).hexdigest()


def _composed_rgb(shell=(0x20, 0x30, 0x40), app=(0xaa, 0xbb, 0xcc)) -> bytes:
    """A 1920x720 surface: non-black sidebars plus a non-black app center."""
    width, height = FRAME_W, FRAME_H
    row = bytearray()
    for x in range(width):
        colour = shell if (x < LEFT_BAND[1] or x >= RIGHT_BAND[0]) else app
        row += bytes(colour)
    return bytes(row) * height


def _write_run(base: Path, tile: str, *, shell=(0x20, 0x30, 0x40),
               app=(0xaa, 0xbb, 0xcc),
               home_shell=(0x20, 0x30, 0x40), home_center=(0x55, 0x66, 0x77),
               baseline: int = 3, count: int = 4,
               command: int = 32, client: str = 'HMIInternalApplication',
               summary_count: int | None = None,
               summary_baseline: int | None = None,
               omit_app_marker: str | None = None,
               capture_skip: bool = False,
               crash: bool = False,
               extra_console: str = '',
               app_sequence: int = 10, home_sequence: int = 11) -> dict:
    """Write one synthetic tile run and return its summary for mutation."""
    run = base / tile
    run.mkdir(parents=True, exist_ok=True)
    app_rgb = _composed_rgb(shell=shell, app=app)
    home_rgb = _composed_rgb(shell=home_shell, app=home_center)
    app_sha = _write_ppm_rgb(run / f'01-{tile}-open.ppm', FRAME_W, FRAME_H, app_rgb)
    home_sha = _write_ppm_rgb(run / f'01-{tile}-home.ppm', FRAME_W, FRAME_H, home_rgb)
    center = count_nonblack(app_rgb, FRAME_W, FRAME_H, *CENTER_BAND,
                            stop_at=THRESHOLDS[tile])
    log_lines = [
        'NAC_RT_BRIDGE_LOADED',
        'NAC_RT_GLDIAG swap#0 draw_fb=0 read_fb=0 exposed=1',
        'NAC_RT_STREAM_CONNECTED=10.0.2.2:5556',
    ]
    if capture_skip:
        log_lines.append('NAC_RT_CAPTURE_SKIP')
    if omit_app_marker:
        log_lines = [line for line in log_lines if omit_app_marker not in line]
    console = '\n'.join([
        '/ # boot',
        f'NAC_TILE_ROUTER_QUEUED tile={tile} seq=1',
        f'NAC_TILE_APP_LAUNCH tile={tile} pid=1 port=5556 '
        f'bin=/usr/bin/ovip/test/{tile}App',
        f'echo SIX_LOG_{tile}; /bin/busybox grep -aE '
        f'"NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#" /tmp/{tile}.log',
        f'SIX_LOG_{tile}',
        *log_lines,
        f'SIX_LOG_END_{tile}',
        f'SIX_HMI_BASE_COUNT={baseline}',
        f'NAC_TILE_HOME_CMD sent=1 command={command} '
        f'client={client} reply=ok',
        f'SIX_HMI_HOME_COUNT={count}',
        extra_console,
        '' if not crash else 'NAC_RT_COMBINED_EXIT=139',
        'SIX_DONE',
    ])
    (run / 'console-final-end.log').write_text(console)
    summary = {
        'tiles': [tile], 'pass': True, 'drawn_page': False, 'no_claim': False,
        'rcu_stall': False, 'vehicle_tested': False, 'installable': False,
        'detail': {tile: {
            'open': True, 'home': True, 'pixels': center,
            'threshold': THRESHOLDS[tile], 'queued': True, 'launched': True,
            'connected': True, 'connected_frame': True,
            'home_queued': True, 'home_focus': 'hmi', 'home_seen': True,
            'home_guest': True, 'home_proof': 'guest-hmi-carousel-show',
            'bridge_loaded': True, 'gl_swap': True, 'capture_skip': False,
            'frame': {'w': FRAME_W, 'h': FRAME_H, 'stream': tile,
                      'sequence': app_sequence, 'sha256': app_sha,
                      'source': 'glReadPixels',
                      'ppm': str(run / f'01-{tile}-open.ppm')},
            'home_frame': {'w': FRAME_W, 'h': FRAME_H, 'stream': 'hmi',
                           'sequence': home_sequence, 'sha256': home_sha,
                           'ppm': str(run / f'01-{tile}-home.ppm')},
            'home_show_baseline': (baseline if summary_baseline is None
                                   else summary_baseline),
            'home_show_count': (count if summary_count is None
                                else summary_count),
            'attempt_errors': [], 'errors': [],
        }},
    }
    (run / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    return summary


def _make_good_root(base: Path) -> None:
    for index, tile in enumerate(TILES):
        _write_run(
            base, tile,
            shell=(0x21 + index, 0x30, 0x40),
            app=(0xa0 + index, 0xbb, 0xcc),
            home_shell=(0x21 + index, 0x40, 0x50),
            home_center=(0x55, 0x60 + index, 0x77),
        )


def _quiet_main(args: list[str]) -> int:
    """Run main() without its console output (used by the self-test)."""
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        try:
            return main(args)
        except SystemExit as exc:  # argparse's usage error
            return int(exc.code)


def run_self_test(verbose: bool = True) -> int:
    checks: list[str] = []

    def check(cond, msg):
        if not cond:
            raise AssertionError('FULL-ACCEPTANCE SELF-TEST FAIL: ' + msg)
        checks.append(msg)
        if verbose:
            print('PASS ' + msg, flush=True)

    _FRAME_CACHE.clear()
    with tempfile.TemporaryDirectory(prefix='full-acceptance-self-test-') as tmp:
        root = Path(tmp) / 'good'
        _make_good_root(root)
        mapping = {tile: root / tile for tile in TILES}
        result = validate_runs(mapping)
        check(result['pass'], 'good synthetic six-tile evidence passes')
        check(all(result['rows'][tile]['status'] == 'PASS' for tile in TILES),
              'all six rows PASS with the raw-artifact checks backing the '
              'summary')

        def with_copy(name):
            target = Path(tmp) / name
            import shutil
            shutil.copytree(root, target)
            return target, {tile: target / tile for tile in TILES}

        # Missing evidence is a FAIL, never a skip.
        missing_root, missing_map = with_copy('missing-phone')
        import shutil
        shutil.rmtree(missing_root / 'phone')
        missing = validate_runs(missing_map)
        check(not missing['pass'] and missing['rows']['phone']['status'] == 'FAIL',
              'a missing tile run fails closed')

        bad_root, bad_map = with_copy('no-summary')
        (bad_root / 'nav' / 'summary.json').unlink()
        check(not validate_runs(bad_map)['pass'],
              'a missing summary.json fails closed')

        bad_root, bad_map = with_copy('no-console')
        (bad_root / 'apps' / 'console-final-end.log').unlink()
        check(not validate_runs(bad_map)['pass'],
              'a missing console log fails closed')

        # The summary says pass/open/home, but the raw command produced no new
        # carousel requestShow: the independent gate must fail.
        bad_root, bad_map = with_copy('no-home-delta')
        _write_run(bad_root, 'media', baseline=3, count=3)
        check(not validate_runs(bad_map)['pass'],
              'a counted HOME with no requestShow delta fails even when the '
              'summary says home=true')

        # A delta without the stock 0x20 acknowledgement is not accepted.
        bad_root, bad_map = with_copy('wrong-command')
        _write_run(bad_root, 'phone', command=36)
        check(not validate_runs(bad_map)['pass'],
              'a HOME delta from command 36 without the 0x20 ack fails')

        bad_root, bad_map = with_copy('summary-count-lie')
        _write_run(bad_root, 'settings', summary_count=99)
        check(not validate_runs(bad_map)['pass'],
              'summary HOME counts that contradict the raw console fail')

        # A black app center cannot ride on live sidebar pixels.
        bad_root, bad_map = with_copy('black-app-center')
        _write_run(bad_root, 'drive', app=(0, 0, 0))
        check(not validate_runs(bad_map)['pass'],
              'a black app center fails despite non-black shell sidebars')

        bad_root, bad_map = with_copy('bad-app-hash')
        summary = json.loads((bad_root / 'apps' / 'summary.json').read_text())
        summary['detail']['apps']['frame']['sha256'] = '0' * 64
        (bad_root / 'apps' / 'summary.json').write_text(json.dumps(summary))
        check(not validate_runs(bad_map)['pass'],
              'a forged app frame hash fails')

        bad_root, bad_map = with_copy('bad-home-hash')
        summary = json.loads((bad_root / 'nav' / 'summary.json').read_text())
        summary['detail']['nav']['home_frame']['sha256'] = '0' * 64
        (bad_root / 'nav' / 'summary.json').write_text(json.dumps(summary))
        check(not validate_runs(bad_map)['pass'],
              'a forged HOME frame hash fails')

        bad_root, bad_map = with_copy('home-not-hmi')
        summary = json.loads((bad_root / 'phone' / 'summary.json').read_text())
        summary['detail']['phone']['home_frame']['stream'] = 'phone'
        (bad_root / 'phone' / 'summary.json').write_text(json.dumps(summary))
        check(not validate_runs(bad_map)['pass'],
              'a HOME frame that is not the hmi stream fails')

        bad_root, bad_map = with_copy('same-frame')
        summary = json.loads((bad_root / 'settings' / 'summary.json').read_text())
        summary['detail']['settings']['home_frame'] = dict(
            summary['detail']['settings']['frame'])
        (bad_root / 'settings' / 'summary.json').write_text(json.dumps(summary))
        check(not validate_runs(bad_map)['pass'],
              'HOME evidence identical to the open frame fails')

        bad_root, bad_map = with_copy('home-before-open')
        _write_run(bad_root, 'drive', app_sequence=20, home_sequence=19)
        check(not validate_runs(bad_map)['pass'],
              'a HOME frame captured before the open frame fails')

        bad_root, bad_map = with_copy('no-bridge')
        _write_run(bad_root, 'media', omit_app_marker='BRIDGE_LOADED')
        check(not validate_runs(bad_map)['pass'],
              'a missing in-process bridge marker fails')

        bad_root, bad_map = with_copy('capture-skip')
        _write_run(bad_root, 'apps', capture_skip=True)
        check(not validate_runs(bad_map)['pass'],
              'NAC_RT_CAPTURE_SKIP fails')

        bad_root, bad_map = with_copy('hmi-crash')
        _write_run(bad_root, 'settings', crash=True)
        check(not validate_runs(bad_map)['pass'],
              'NAC_RT_COMBINED_EXIT=139 fails')

        bad_root, bad_map = with_copy('drawn-page')
        summary = json.loads((bad_root / 'settings' / 'summary.json').read_text())
        summary['drawn_page'] = True
        (bad_root / 'settings' / 'summary.json').write_text(json.dumps(summary))
        check(not validate_runs(bad_map)['pass'],
              'an emulator-drawn page fails (G8)')

        bad_root, bad_map = with_copy('lower-threshold')
        summary = json.loads((bad_root / 'media' / 'summary.json').read_text())
        summary['detail']['media']['threshold'] = 1
        (bad_root / 'media' / 'summary.json').write_text(json.dumps(summary))
        check(not validate_runs(bad_map)['pass'],
              'a summary that lowers its own threshold fails')

        bad_root, bad_map = with_copy('multi-tile-summary')
        summary = json.loads((bad_root / 'media' / 'summary.json').read_text())
        summary['tiles'] = ['media', 'phone']
        (bad_root / 'media' / 'summary.json').write_text(json.dumps(summary))
        check(not validate_runs(bad_map)['pass'],
              'a multi-tile summary cannot stand in for one tile')

        # Duplicate evidence is rejected globally.
        bad_root, bad_map = with_copy('duplicate-dir')
        bad_map['phone'] = bad_map['media']
        check(not validate_runs(bad_map)['pass'],
              'two tiles pointing at the same run directory fail')

        # CLI and report behaviour: exit codes, manifest, no summary clobber.
        good_map = {tile: root / tile for tile in TILES}
        report = Path(tmp) / 'report.json'
        check(_quiet_main(['--root', str(root), '--json', str(report)]) == 0,
              'CLI exits 0 for good evidence')
        check(report.is_file() and json.loads(report.read_text())['pass'] is True,
              'CLI writes a passing JSON report')
        before = (root / 'media' / 'summary.json').read_text()
        check(_quiet_main(['--root', str(root), '--json', str(report)]) == 0,
              'a second CLI run still passes')
        check((root / 'media' / 'summary.json').read_text() == before,
              'the acceptance gate never rewrites the run summary it audits')
        check(_quiet_main(['--run', f'media={root / "media"}',
                    '--run', f'phone={root / "phone"}',
                    '--run', f'settings={root / "settings"}',
                    '--run', f'drive={root / "drive"}',
                    '--run', f'nav={root / "nav"}',
                    '--run', f'apps={root / "apps"}',
                    '--json', str(report)]) == 0,
              'six explicit --run mappings pass')
        manifest = Path(tmp) / 'manifest.json'
        manifest.write_text(json.dumps({tile: str(root / tile) for tile in TILES}))
        check(_quiet_main(['--manifest', str(manifest), '--json', str(report)]) == 0,
              'a JSON manifest mapping passes')
        missing_map = dict(good_map)
        missing_map.pop('phone')
        manifest.write_text(json.dumps({tile: str(path)
                                        for tile, path in missing_map.items()}))
        check(_quiet_main(['--manifest', str(manifest), '--json', str(report)]) == 1,
              'a manifest missing one tile exits 1')
        try:
            rc = _quiet_main(['--root', str(root), '--run', 'bogus=/tmp/x'])
        except SystemExit as exc:  # argparse's usage error
            rc = exc.code
        check(rc == 2, 'an unknown --run tile is a command-line error')

    if verbose:
        print(f'\nFULL-ACCEPTANCE SELF-TEST PASS: {len(checks)} checks, 0 QEMU, '
              'synthetic PPM evidence only', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
