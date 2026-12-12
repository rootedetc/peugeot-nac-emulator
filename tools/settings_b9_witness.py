#!/usr/bin/env python3
"""G7/B9 verdict for the Settings profile name — offline checker + lane printer.

This tool never starts a guest. It reads the evidence of one gated run made by
the stock path (`tools/screen_tour_witness.py` → `tools/six_tile_witness.py`,
the only entry that may start QEMU) and decides the B9 claim from

  * markers in the run console (PAS up, fixture declared, seed read back);
    the missing-sqlite3 RCT probe is accepted only with an exact 3-key PCL
    write/read-back under the shipped Settings identity,
  * the captured Settings PNG/PPM: provenance hash re-checked (per-PNG
    sidecar, or the six-tile summary's Settings open frame when there is
    none), and the profile-name row region measured,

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

# Name-row region (reviewed from the shipped layout + the 2026-12-09 capture).
# App-local coordinates of the 1280x720 Settings surface; the captured frame is
# the 1920x720 WHD frame, so x is shifted by the 320-px left sidebar.
APP_W, APP_H = 1280, 720
WHD_W, WHD_H = 1920, 720
SIDEBAR = 320
# SETTINGS_0003 rightArea is dpiPx(480) wide at the right edge of the 1280-wide
# surface; the lane renders dpiPx at factor 1.6 (480 -> 768 px), so the area
# starts at app x=512. The 118-dpi profile picture is 189 px, the labels start
# 20 dpi (32 px) right of it and end 15 dpi (24 px) before the right edge:
#   name label x in [512+189+32, 1280-24] = [733, 1256]
# The status label is vertically centred (observed text bbox y 293..327 in the
# 2026-12-09 capture) and the name label hangs below it (top = status.bottom +
# 5 dpi px). Both regions are reviewed estimates: the status row is the
# positive control that this is the primary panel at all.
NAME_REGION_APP = (730, 330, 1260, 440)      # x0, y0, x1, y1 (exclusive)
STATUS_REGION_APP = (730, 280, 1260, 335)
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

# The one probe that may be replaced by a positive PCL read-back: the shipped
# guest has no sqlite3 CLI, so 17-pcl-fixture.sh cannot read the staged RCT
# itself. Any other RCT_UNVERIFIED reason stays fatal.
RCT_UNVERIFIED_NO_CLI = re.compile(
    r'NAC_PCL_FIXTURE_RCT_UNVERIFIED[^\n]*reason=no-sqlite3\b')


def whd_region(region=NAME_REGION_APP):
    """App-local (x0,y0,x1,y1) → WHD frame (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = region
    return (x0 + SIDEBAR, y0, x1 + SIDEBAR, y1)


def region_stats(rgb, width, height, region=NAME_REGION_APP, *, raw_app=False):
    """Ink measurements for one region of a raw RGB frame.

    ``ink`` counts non-black pixels (the shipped UI draws the label on a dark
    panel), ``text`` counts pixels in the anti-aliased mid band, which a blank
    label cannot produce. Coordinates outside the frame are a programming
    error, not a verdict: the caller validates dimensions first.
    """
    # The uncomposited Settings GL buffer has content at x=0. Only use
    # this layout for explicitly labelled captures, never by maximizing ink.
    x0, y0, x1, y1 = region if raw_app else whd_region(region)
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


def name_row_label(stats, status):
    """Classify the name row: ``text`` / ``empty`` / ``missing`` / ``unreadable``.

    ``status`` is the same measurement over ``STATUS_REGION_APP``, the positive
    control that the frame really is the Settings primary panel with its text
    renderer working. A blank name row next to a live status row is an *empty*
    label (no name value: active profile Common, or the PCL name was not read);
    a blank status row means this is not the primary panel (or nothing
    rendered), which is a *missing* label, not an empty one. Ink that is not
    anti-aliased text means the region estimate needs recalibration.
    """
    if text_ok(stats):
        return 'text'
    if status is None or status['ink'] == 0:
        return 'missing'
    if stats['ink'] == 0:
        return 'empty'
    return 'unreadable'


def find_settings_png(evidence):
    """The Settings primary frame inside a screen-tour evidence dir, or None.

    The tour writes `NN-<Stem>/screen.png` + `screen.json` per step; the tile
    root is step 1 (`SETTINGS_0003`). A plain six-tile witness run writes
    `01-settings-open.png` instead; both are accepted, provenance decides.
    Among the plain captures the *open* frame is preferred: the name row is
    only claimed for the Settings primary panel, not for a HOME/died capture.
    """
    evidence = Path(evidence)
    candidates = []
    for child in sorted(evidence.glob('*-SETTINGS_0003SkinLogic')):
        png, meta = child / 'screen.png', child / 'screen.json'
        if png.is_file():
            candidates.append((png, meta))
    if not candidates:
        def rank(png):
            name = png.name.lower()
            return (0 if 'settings-open' in name else 1, name)
        for png in sorted(evidence.glob('*settings*.png'), key=rank):
            candidates.append((png, png.with_suffix('.json')))
    return candidates[0] if candidates else None


def ppm_for(png):
    return png.with_suffix('.ppm')


def _same_file(recorded, actual, evidence):
    """True when a summary-recorded path names the same file as ``actual``.

    ``six_tile_witness`` stores ``str(EV / name)``: absolute when the run was
    started with an absolute evidence path, otherwise relative to the run's
    working directory. Both forms are resolved; a path that does not name the
    artifact is never treated as a proof for it.
    """
    if not recorded or not str(recorded).strip():
        return False
    path = Path(str(recorded))
    candidates = [path] if path.is_absolute() else [Path(evidence) / path, path]
    try:
        target = Path(actual).resolve()
        return any(candidate.resolve() == target for candidate in candidates)
    except OSError:
        return False


def _same_evidence(recorded, evidence):
    """True when a summary's ``evidence`` field names this evidence dir."""
    if not recorded:
        return True
    path = Path(str(recorded))
    evidence = Path(evidence)
    candidates = ([path] if path.is_absolute()
                  else [Path.cwd() / path, evidence / path, evidence.parent / path])
    try:
        target = evidence.resolve()
        return any(candidate.resolve() == target for candidate in candidates)
    except OSError:
        return False


def summary_frame_proof(evidence, png, ppm):
    """Trusted frame proof from ``summary.json detail.settings.frame``.

    A plain six-tile witness run writes no per-PNG sidecar; its provenance is
    the Settings *open* capture recorded in the run summary. It is reused only
    for the artifacts it actually names, and only while it is the same run:
    stream ``settings``, tile open, 1920x720, recorded PNG/PPM equal to these
    files, valid sha256, summary not stale and not naming another evidence
    dir. Returns ``(proof, problems, claimed)``: ``claimed`` is False when the
    summary says nothing about these artifacts (then it is no proof either
    way), while a summary that does name them and contradicts them yields
    problems, never a silent pass.
    """
    evidence = Path(evidence)
    summary_path = evidence / 'summary.json'
    if not summary_path.is_file():
        return None, [], False
    try:
        summary = json.loads(summary_path.read_text())
    except (OSError, ValueError):
        return None, [f'unreadable {summary_path.name}: no frame proof'], False
    if not isinstance(summary, dict):
        return None, [f'{summary_path.name} is not a JSON object'], False
    details = summary.get('detail') or {}
    detail = (details.get(contract.SETTINGS_TAG) or {}
              if isinstance(details, dict) else {})
    frame = detail.get('frame') if isinstance(detail, dict) else None
    if not isinstance(frame, dict):
        return None, [], False
    if not (_same_file(frame.get('png'), png, evidence)
            and _same_file(frame.get('ppm'), ppm, evidence)):
        return None, [], False
    problems = []
    if frame.get('stream') != contract.SETTINGS_TAG:
        problems.append(f"summary frame stream={frame.get('stream')!r}, expected "
                        f"{contract.SETTINGS_TAG!r}")
    if not detail.get('open'):
        problems.append('summary says the Settings tile did not open')
    if (frame.get('w'), frame.get('h')) != (WHD_W, WHD_H):
        problems.append(f"summary frame is {frame.get('w')}x{frame.get('h')}, "
                        f'expected {WHD_W}x{WHD_H}')
    proof = str(frame.get('sha256') or '')
    if not re.fullmatch(r'[0-9a-f]{64}', proof):
        problems.append('summary frame has no valid sha256')
        proof = None
    if not _same_evidence(summary.get('evidence'), evidence):
        problems.append(f"summary belongs to {summary.get('evidence')!r}, "
                        f'not {str(evidence)!r}')
    try:
        stale = (summary_path.stat().st_mtime
                 < max(Path(png).stat().st_mtime, Path(ppm).stat().st_mtime))
    except OSError:
        stale = True
    if stale:
        problems.append('summary.json is older than the frame artifacts '
                        '(stale proof)')
    return proof, problems, True


def frame_problems(png, meta_path, evidence=None):
    """Provenance + dimension problems for one captured frame (fail closed).

    The raw PPM is the frame. Every available proof must agree with its
    re-computed sha256: the per-PNG sidecar (``pixel_proof.sha256`` or the
    app-tour's top-level ``sha256``) and, when present, the six-tile run
    summary for the same artifacts. Agreement of two proofs is required, not
    assumed; a contradiction is a NO-CLAIM.
    """
    png, meta_path = Path(png), Path(meta_path)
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
    proofs = []
    raw_app = False
    sidecar_without_proof = meta_path.is_file()
    if sidecar_without_proof:
        try:
            meta = json.loads(meta_path.read_text())
        except ValueError:
            meta = {}
        proof = None
        if isinstance(meta, dict):
            pixel_proof = meta.get('pixel_proof')
            raw_app = (isinstance(pixel_proof, dict)
                       and pixel_proof.get('stream') == 'settings'
                       and pixel_proof.get('layout') == 'settings-raw-left')
            proof = ((pixel_proof.get('sha256')
                      if isinstance(pixel_proof, dict) else None)
                     or meta.get('sha256'))
        if proof:
            sidecar_without_proof = False
            proofs.append((f'sidecar {meta_path.name}', proof))
    summary_proof, summary_problems, summary_claimed = summary_frame_proof(
        Path(evidence) if evidence is not None else png.parent, png, ppm)
    problems += summary_problems
    if summary_claimed and summary_proof:
        proofs.append(('summary.json detail.settings.frame', summary_proof))
    if sidecar_without_proof and not proofs:
        problems.append(f'{meta_path.name} carries no pixel proof')
    for source, proof in proofs:
        if proof != digest:
            problems.append(f'{source} sha256 {proof} differs from the raw '
                            f'frame {digest}')
    distinct = sorted({proof for _source, proof in proofs})
    if len(distinct) > 1:
        problems.append(f'conflicting pixel proofs: {distinct}')
    if not proofs:
        problems.append(f'no trusted pixel proof for {png.name} '
                        f'({meta_path.name} has none, summary.json does not '
                        'prove it)')
    return problems, {'sha256': digest, 'w': width, 'h': height, 'rgb': rgb, 'raw_app': raw_app,
                      'proof': proofs[0][1] if proofs else None,
                      'proof_source': proofs[0][0] if proofs else None}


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


PERSO_KEY = 'ERG_OVIP_EIO_BTEL_PERSO_CFG_000'
TOUR_FIXTURE = 'NAC_PCL_FIXTURE_SETTINGS_TOUR perso=01'


def _write_rcs(text, key):
    prefix = (f'NAC_PCL_SEED_WRITE app={contract.SETTINGS_UNIT} '
              f'key={key} len={1 if key == PERSO_KEY else len(contract.fixture_bytes(key))} rc=')
    return [int(m.group(1)) for m in
            re.finditer(re.escape(prefix) + r'(-?\d+)', text)]


def profile_readback_problems(text):
    """Exact profile and optional Combine Perso write/read-back proof through the shipped PCL client.

    This is the only substitute accepted for the missing sqlite3 probe: the
    shipped Settings identity must initialise and finish cleanly, every
    expected key must have a positive write, and every read-back observed for
    it must carry the exact expected length and payload. It proves the
    *effective* rows (a key the RCT does not declare reads back size 0), never
    the staged file itself, and it says nothing about what the screen shows:
    ink is not glyph text and is not part of this proof.
    """
    unit = contract.SETTINGS_UNIT
    problems = []
    identity = f'pclInitLibrary => Application: {unit}'
    if not re.search(re.escape(identity) + r'(?![\w.-])', text):
        problems.append(f'shipped PCL identity line missing ({identity!r})')
    inits = [int(rc) for rc in re.findall(
        r'NAC_PCL_SEED_INIT app=' + re.escape(unit) + r' rc=(-?\d+)', text)]
    if not inits or any(rc != 0 for rc in inits):
        problems.append(f'seed init is not clean for {unit} (saw rc={inits})')
    dones = [(int(ok), int(bad)) for ok, bad in re.findall(
        r'NAC_PCL_SEED_DONE app=' + re.escape(unit) + r' ok=(\d+) fail=(\d+)',
        text)]
    expected = {key: contract.fixture_bytes(key) for key in contract.PROFILE_NAME_KEYS}
    if TOUR_FIXTURE in text:
        expected[PERSO_KEY] = bytes([1])
    if not dones or any(ok != len(expected) or bad != 0 for ok, bad in dones):
        problems.append(f'seed done is not ok={len(expected)} fail=0 for {unit} (saw {dones})')
    for key, payload in expected.items():
        rcs = _write_rcs(text, key)
        if not any(rc > 0 for rc in rcs):
            problems.append(f'{key}: no positive write (saw rc={rcs})')
        reads = re.findall(
            r'NAC_PCL_SEED_READ key=' + re.escape(key)
            + r' len=(\d+) hex=([0-9a-fA-F]*)', text)
        if not reads:
            problems.append(f'{key}: no read-back line')
        for length, hexv in reads:
            if int(length) != len(payload) or hexv.lower() != payload.hex():
                problems.append(
                    f'{key}: read-back len={length} hex={hexv}, expected '
                    f'len={len(payload)} hex={payload.hex()}')
    return problems


def marker_problems(text):
    """Contract markers that must be present, in the order they can fail."""
    markers = contract.marker_contract()
    problems = []
    if TOUR_FIXTURE in text:
        markers['done'] = f'NAC_PCL_SEED_DONE app={contract.SETTINGS_UNIT} ok=4 fail=0'
        problems.extend(profile_readback_problems(text))
    # The no-sqlite3 probe cannot be replaced by nothing: only a complete
    # exact read-back stands in for the staged-RCT read the guest cannot do.
    rct_declared = (markers['rct'] in text
                    or (RCT_UNVERIFIED_NO_CLI.search(text) is not None
                        and not profile_readback_problems(text)))
    wanted = (
        ('pas up', 'NAC_PCL_FIXTURE_PERSADMIN'),
        ('fixture labelled', contract.FIXTURE_NOTICE),
        ('rct fixture staged', 'NAC_B9_CONTRACT_RCT'),
        ('staged rct declares 3 rows', markers['rct']),
        ('seed init', markers['init']),
        ('seed read', markers['read1']),
        ('seed done', markers['done']),
        # The seeder is our own LD_PRELOAD, so its lines alone do not prove the
        # shipped Settings process uses this unit. The app's own DLT identity
        # line is the only marker that does; the lane command enables DLT for
        # exactly this reason (six_tile_witness defaults it off).
        ('shipped Settings identity', markers['app_id']),
    )
    for name, needle in wanted:
        if name == 'staged rct declares 3 rows':
            if not rct_declared:
                problems.append(f'{name}: missing {needle!r}')
            continue
        if needle not in text:
            problems.append(f'{name}: missing {needle!r}')
    for key in contract.PROFILE_NAME_KEYS:
        good = _write_rcs(text, key)
        if not good:
            problems.append(f'seed write: missing {key} write line')
            continue
        if not any(rc > 0 for rc in good):
            problems.append(f'seed write: {key} never returned rc>0 (saw {good})')
    return problems


def fail_marker_problems(text):
    problems = []
    readback = profile_readback_problems(text)
    tolerated = ([] if readback else
                 [m.span() for m in RCT_UNVERIFIED_NO_CLI.finditer(text)])
    for name, rx in FAIL_MARKERS:
        hit = None
        for m in rx.finditer(text):
            if any(a <= m.start() and m.end() <= b for a, b in tolerated):
                continue
            hit = m
            break
        if hit is None:
            continue
        problems.append(f'{name}: {hit.group(0)!r} present')
        if name == 'staged rct unverified' and RCT_UNVERIFIED_NO_CLI.search(text):
            problems.extend('no-sqlite3 fallback refused: ' + p for p in readback)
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
        problems, info = frame_problems(png, meta, evidence)
        result['reasons'] += problems
        if info is not None:
            stats = region_stats(info['rgb'], info['w'], info['h'], raw_app=info['raw_app'])
            status = region_stats(info['rgb'], info['w'], info['h'],
                                  STATUS_REGION_APP, raw_app=info['raw_app'])
            label = name_row_label(stats, status)
            result['pixels'] = {'sha256': info['sha256'], 'proof': info['proof'],
                                'proof_source': info['proof_source'],
                                'name_row': dict(stats, label=label),
                                'status_row': dict(
                                    status,
                                    label=('text' if text_ok(status) else 'no-text'))}
            if require_text and label != 'text':
                if label == 'empty':
                    reason = ('profile-name row label empty (ink=0, text_px=0): '
                              'the primary panel is up but no name is rendered '
                              '(active profile Common, or the PCL name was not read)')
                elif label == 'missing':
                    reason = ('profile-name row label missing: the status row is '
                              'blank too, so this is not the Settings primary panel '
                              '(or nothing rendered)')
                else:
                    reason = ('profile-name row has ink but no text '
                              f"(ink={stats['ink']}, text_px={stats['text_px']}): "
                              'recalibrate the region from the PNG')
                result['reasons'].append(reason)
    if not result['reasons']:
        result['status'] = 'PASS'
    return result


def print_command(slot, *, evidence=None, screen='SETTINGS_0014SkinLogic.qml'):
    """The one-line gated command for the B9 lane (slot is the only variable)."""
    ev = evidence or f'/tmp/nac-set-b9-{slot}'
    # NAC_RT_DLT=1: the shipped PCL identity line
    # (pclInitLibrary => Application: ovip-sys-hmi-settings) is a DLT log, and
    # six_tile_witness defaults DLT off for UART stability, so without the
    # daemon the line can never be observed. The B9 card lists it as an accept
    # marker; a run that keeps DLT off stays a no-claim on that marker.
    env = ' '.join((
        'NAC_QEMU_SLOTS=10', f'NAC_QEMU_SLOT_PREF={slot}',
        'NAC_RT_STREAM_PARK=0', 'NAC_RT_SMP=1', 'NAC_RT_MEM=512M',
        'NAC_RT_APP_SERVICES=1', 'NAC_RT_SEED_RCT=1', 'NAC_RT_SEED_RCT_FACTORY=1',
        'NAC_RT_PCL_FIXTURE=1', 'NAC_RT_PCL_PROFILE_NAMES=1', 'NAC_RT_DLT=1',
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
