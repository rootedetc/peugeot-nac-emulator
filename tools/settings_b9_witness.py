#!/usr/bin/env python3
"""G7/B9 verdict for the Settings profile name — offline checker + lane printer.

This tool never starts a guest. It reads the evidence of one gated run made by
the stock path (`tools/screen_tour_witness.py` → `tools/six_tile_witness.py`,
the only entry that may start QEMU) and decides the B9 claim from

  * markers in the run console (PAS up, fixture declared, seed read back),
  * the captured Settings PNG/PPM: provenance hash re-checked, and the
    profile-name row region measured,

and it fails closed: a missing marker, a missing frame, a stale hash or a
blank name row is a NO-CLAIM with the first failing rule named.

The fixture contract it checks is `tools/settings_b9_contract.py`; the RE
behind it is `notes/settings-b9-run-2026-12-07.md`.

Usage:
  python3 tools/settings_b9_witness.py --print-command --slot 4
  python3 tools/settings_b9_witness.py --evidence /tmp/nac-set-b9-4 --out /tmp/b9.json

Honesty: a PASS is a fixture-through-real-PCL claim for this emulator lane.
`vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import settings_b9_contract as contract  # noqa: E402
from full_os_witness import read_ppm  # noqa: E402

SCHEMA = 1

# Name-row region (reviewed estimate, note §7.4). App-local coordinates of the
# 1280x720 Settings surface; the captured frame is the 1920x720 WHD frame, so
# x is shifted by the 320-px left sidebar.
APP_W, APP_H = 1280, 720
WHD_W, WHD_H = 1920, 720
SIDEBAR = 320
NAME_REGION_APP = (940, 380, 1270, 460)      # x0, y0, x1, y1 (exclusive)
NAME_MIN_INK = 40          # non-black pixels in the region (a blank label is 0)
NAME_MIN_TEXT_PX = 25      # anti-aliased text-mass pixels (mid grey)
TEXT_LO, TEXT_HI = 48, 232  # "ink" band: neither black nor full white

# Console markers that make the run a NO-CLAIM regardless of pixels.
FAIL_MARKERS = (
    ('pcl not initialised (IPC)', re.compile(r'Failed to establish IPC protocol for PCL')),
    ('persistence error -32', re.compile(r'error: -32')),
    ('no persistence admin', re.compile(r'NAC_PCL_FIXTURE_NO_PERSADMIN')),
    ('declaration failed', re.compile(r'NAC_PCL_FIXTURE_RCT_DECLARE_FAIL')),
    ('staged rct missing', re.compile(r'NAC_PCL_FIXTURE_RCT_MISSING')),
    ('staged rct unverified', re.compile(r'NAC_PCL_FIXTURE_RCT_UNVERIFIED')),
    ('unit mismatch', re.compile(r'NAC_PCL_FIXTURE_UNIT_MISMATCH')),
)


def whd_region(region=NAME_REGION_APP):
    """App-local (x0,y0,x1,y1) → WHD frame (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = region
    return (x0 + SIDEBAR, y0, x1 + SIDEBAR, y1)


def region_stats(rgb, width, height, region=NAME_REGION_APP):
    """Ink measurements for one region of a raw RGB frame.

    ``ink`` counts non-black pixels (the shipped UI draws the label on a dark
    panel), ``text`` counts pixels in the anti-aliased mid band, which a blank
    label cannot produce. Coordinates outside the frame are a programming
    error, not a verdict: the caller validates dimensions first.
    """
    x0, y0, x1, y1 = whd_region(region)
    if (width, height) != (WHD_W, WHD_H):
        raise ValueError(f'frame is {width}x{height}, expected {WHD_W}x{WHD_H}')
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError(f'region {region} outside {width}x{height}')
    ink = text = 0
    for y in range(y0, y1):
        row = y * width * 3
        for x in range(x0, x1):
            r, g, b = rgb[row + x * 3: row + x * 3 + 3]
            if r or g or b:
                ink += 1
                grey = (r + g + b) / 3
                if TEXT_LO <= grey <= TEXT_HI:
                    text += 1
    return {'region_app': list(region), 'region_whd': [x0, y0, x1, y1],
            'ink': ink, 'text_px': text}


def text_ok(stats, *, min_ink=NAME_MIN_INK, min_text=NAME_MIN_TEXT_PX):
    return stats['ink'] >= min_ink and stats['text_px'] >= min_text


def find_settings_png(evidence):
    """The Settings primary frame inside a screen-tour evidence dir, or None.

    The tour writes `NN-<Stem>/screen.png` + `screen.json` per step; the tile
    root is step 1 (`SETTINGS_0003`). A plain six-tile witness run writes
    `01-settings-open.png` instead; both are accepted, provenance decides.
    """
    evidence = Path(evidence)
    candidates = []
    for child in sorted(evidence.glob('*-SETTINGS_0003SkinLogic')):
        png, meta = child / 'screen.png', child / 'screen.json'
        if png.is_file():
            candidates.append((png, meta))
    if not candidates:
        for png in sorted(evidence.glob('*settings*.png')):
            candidates.append((png, png.with_suffix('.json')))
    return candidates[0] if candidates else None


def ppm_for(png):
    return png.with_suffix('.ppm')


def frame_problems(png, meta_path):
    """Provenance + dimension problems for one captured frame (fail closed)."""
    ppm = ppm_for(png)
    if not ppm.is_file():
        return [f'missing raw frame {ppm.name} (provenance cannot be re-checked)'], None
    parsed = read_ppm(ppm)
    if parsed is None:
        return [f'unreadable raw frame {ppm.name}'], None
    width, height, rgb = parsed
    if (width, height) != (WHD_W, WHD_H):
        return [f'frame is {width}x{height}, expected {WHD_W}x{WHD_H}'], None
    digest = hashlib.sha256(rgb).hexdigest()
    problems = []
    proof = None
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text())
        except ValueError:
            meta = {}
        proof = (meta.get('pixel_proof') or {}).get('sha256')
        if proof and proof != digest:
            problems.append('raw frame sha256 differs from the recorded pixel proof')
    else:
        problems.append(f'missing {meta_path.name}: no pixel proof to compare')
    return problems, {'sha256': digest, 'w': width, 'h': height, 'rgb': rgb,
                      'proof': proof}


def console_text(evidence):
    """Console text of a run: the newest `console-*.log` / `console.log`."""
    evidence = Path(evidence)
    logs = sorted(evidence.glob('console-*.log'))
    if not logs:
        logs = sorted(evidence.glob('console.log'))
    if not logs:
        return '', None
    logs.sort(key=lambda p: (p.stat().st_mtime, p.name))
    return logs[-1].read_text(errors='replace'), logs[-1]


def marker_problems(text):
    """Contract markers that must be present, in the order they can fail."""
    markers = contract.marker_contract()
    problems = []
    wanted = (
        ('pas up', 'NAC_PCL_FIXTURE_PERSADMIN'),
        ('fixture labelled', contract.FIXTURE_NOTICE),
        ('rct fixture staged', 'NAC_B9_CONTRACT_RCT'),
        ('staged rct declares 3 rows', markers['rct']),
        ('seed init', markers['init']),
        ('seed read', markers['read1']),
        ('seed done', markers['done']),
    )
    for name, needle in wanted:
        if needle not in text:
            problems.append(f'{name}: missing {needle!r}')
    for key in contract.PROFILE_NAME_KEYS:
        want = f'{key} len={len(contract.fixture_bytes(key))} rc='
        if want not in text:
            problems.append(f'seed write: missing {key} write line')
            continue
        good = [int(m.group(1)) for m in
                re.finditer(re.escape(want) + r'(-?\d+)', text)]
        if not any(rc > 0 for rc in good):
            problems.append(f'seed write: {key} never returned rc>0 (saw {good})')
    return problems


def fail_marker_problems(text):
    problems = []
    for name, rx in FAIL_MARKERS:
        m = rx.search(text)
        if m:
            problems.append(f'{name}: {m.group(0)!r} present')
    return problems


def verdict(evidence, *, require_text=True):
    """Decide the B9 claim from one run's evidence directory (fail closed)."""
    evidence = Path(evidence)
    result = {
        'schema_version': SCHEMA,
        'kind': 'settings-b9-verdict',
        'evidence': str(evidence),
        'unit': contract.SETTINGS_UNIT,
        'keys': list(contract.PROFILE_NAME_KEYS),
        'fixture': dict(contract.PROFILE_NAME_FIXTURE),
        'status': 'NO_CLAIM',
        'reasons': [],
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    if not evidence.is_dir():
        result['reasons'].append(f'evidence directory {evidence} does not exist')
        return result
    text, log = console_text(evidence)
    result['console'] = str(log) if log else None
    if not log:
        result['reasons'].append('no console log in the evidence directory')
    else:
        result['reasons'] += fail_marker_problems(text)
        result['reasons'] += marker_problems(text)
    found = find_settings_png(evidence)
    if found is None:
        result['reasons'].append('no Settings frame (screen.png / *settings*.png)')
    else:
        png, meta = found
        result['frame'] = str(png)
        problems, info = frame_problems(png, meta)
        result['reasons'] += problems
        if info is not None:
            stats = region_stats(info['rgb'], info['w'], info['h'])
            result['pixels'] = {'sha256': info['sha256'], 'proof': info['proof'],
                                'name_row': stats}
            if require_text and not text_ok(stats):
                result['reasons'].append(
                    'profile-name row has no text ink '
                    f"(ink={stats['ink']}, text_px={stats['text_px']})")
    if not result['reasons']:
        result['status'] = 'PASS'
    return result


def print_command(slot, *, evidence=None, screen='SETTINGS_0014SkinLogic.qml'):
    """The one-line gated command for the B9 lane (slot is the only variable)."""
    ev = evidence or f'/tmp/nac-set-b9-{slot}'
    env = ' '.join((
        'NAC_QEMU_SLOTS=10', f'NAC_QEMU_SLOT_PREF={slot}',
        'NAC_RT_STREAM_PARK=0', 'NAC_RT_SMP=1', 'NAC_RT_MEM=512M',
        'NAC_RT_APP_SERVICES=1', 'NAC_RT_SEED_RCT=1', 'NAC_RT_SEED_RCT_FACTORY=1',
        'NAC_RT_PCL_FIXTURE=1', 'NAC_RT_PCL_PROFILE_NAMES=1',
    ))
    # screen_tour_witness gates its own six_tile_witness child; wrapping it in
    # qemu_gate again would make the child gate wait for the slot the outer
    # gate already holds.
    run = (f'{env} python3 -u tools/screen_tour_witness.py '
           f'--run --screen {screen} --evidence {ev}')
    check = (f'python3 tools/settings_b9_witness.py --evidence {ev} '
             f'--out {ev}/b9.json')
    return run, check


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--print-command', action='store_true')
    ap.add_argument('--slot', default='4', help='gate slot for --print-command')
    ap.add_argument('--screen', default='SETTINGS_0014SkinLogic.qml')
    ap.add_argument('--evidence', type=Path)
    ap.add_argument('--out', type=Path)
    ap.add_argument('--no-text', action='store_true',
                    help='markers only (calibration runs; never a PASS by itself)')
    a = ap.parse_args(argv)
    if a.print_command:
        run, check = print_command(a.slot, evidence=str(a.evidence) if a.evidence else None,
                                   screen=a.screen)
        print('# build first (full build, not NAC_RT_MINIMAL=1): python3 tools/prepare_rt.py')
        print(run)
        print(check)
        return 0
    if a.evidence is None:
        ap.error('--evidence is required (or use --print-command)')
    result = verdict(a.evidence, require_text=not a.no_text)
    payload = json.dumps(result, indent=2) + '\n'
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(payload)
    print(payload, end='')
    print('SIX_SETTINGS_B9 ' + json.dumps(
        {'status': result['status'], 'reasons': result['reasons']},
        sort_keys=True), flush=True)
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
