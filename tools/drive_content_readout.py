#!/usr/bin/env python3
"""Classify a gated Drive (D4) content run: did the shipped OBC page render values?

Companion to `notes/re/drive-content-2026-12-07.md` (the static RE that names the
gate) and `notes/drive-content-run-2026-12-07.md` (the one-line gated run).

The question this tool answers, per run, is deliberately narrow:

    In the captured `DRIVE_3515` frame, does the CONTENT REGION carry rendered
    pixels, and does the OBC data chain show the markers that must precede
    them?

Everything it reads is evidence the run produced. It never invents a marker,
never treats a missing marker as success, and treats "the app registered its
sensor ids" as NOT evidence of rendering (that was the 2026-12-06 run2 error:
53 ids registered, content region 0 nonblack).

Witness moments (all three must be sampled, in order):
  M1 launch          `NAC_TILE_APP_LAUNCH tile=drive pid=...` seen
  M2 provider        the drive app's own `registerFor` reached the sensor peer,
                     i.e. `NAC_MOCK_VEHICLE_REGISTER ... total=>0` AFTER the
                     launch line
  M3 content         a captured drive frame exists and the content region has
                     nonblack pixels above the threshold

The content region defaults to the one the 2026-12-06 run2 verdict used
(x=360..1560, y=120..600) so a re-run is directly comparable to the no-claim
it replaces.

Verdicts (first match wins, fail-closed):
  content          region >= threshold AND the OBC chain markers present
  region-only      region >= threshold but the OBC chain did not run
                   (pixels came from somewhere other than the mock values)
  no-content       region < threshold (the 2026-12-06 shape)
  no-frame         no captured drive frame in the summary
  no-launch        the drive app never launched
  no-register      the app launched but never registered with the sensor peer
  no-claim         required evidence files are absent (names what is missing)

Usage:
  python3 tools/drive_content_readout.py --evidence <evidence-dir>
  python3 tools/drive_content_readout.py --console <log> --summary <summary.json>
  python3 tools/drive_content_readout.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Content region used by the 2026-12-06 run2 verdict (evidence/drive-accept-2026-12-06/run2).
CONTENT_X0, CONTENT_X1 = 360, 1560
CONTENT_Y0, CONTENT_Y1 = 120, 600
# The 2026-12-06 run measured exactly 0 nonblack sampled px here, so any real
# value row clears it by a wide margin. Keep it far below a single glyph.
DEFAULT_THRESHOLD = 200

LAUNCH = re.compile(r'NAC_TILE_APP_LAUNCH tile=drive pid=(\d+)')
# `NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=<n> total=<t> ids=<...>`
REGISTER = re.compile(r'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=(\d+) total=(\d+) ids=(\S*)')

# ---- the OBC chain markers (see notes/re/drive-content-2026-12-07.md §4) ----
# None of these are invented here: each is a shipped log string. They are
# matched case-sensitively against the console because the shipped binary
# prints them verbatim. A run that never reaches CObcLogic prints none.
CHAIN_MARKERS = (
    ('obc_notify', re.compile(r'CObcLogic::notify\(\) - Received Notification for ID_INFOS_')),
    ('obc_gate', re.compile(r'CObcLogic::notify\(\) - Obc not is in STATE_OBC_PRESENT state')),
    ('conso_odb', re.compile(r'CObcLogic::processDatLiConsoValid\(\) - Received signal SIG_ID_CONSO_ODB')),
    ('conso_inst', re.compile(r'CObcLogic::processDatLiConsoInst\(\) - Received signal SIG_ID_CONSO_INSTANTANEE')),
    ('conso_traj', re.compile(r'CObcLogic::processDatLiConsoTrajet\(\) - Received signal SIG_ID_CONSO_TRAJET')),
    ('auton_odb', re.compile(r'CObcLogic::processDatLiAutonomie - Received signal SIG_ID_AUTON_ODB')),
    ('autonomie', re.compile(r'CObcLogic::processDatLiAutonomie - Received signal SIG_ID_AUTONOMIE')),
    ('vit_moy', re.compile(r'CObcLogic::processDatLiVitMoy - Received signal SIG_ID_VITESSE_MOYENNE_T')),
    ('dist_trajet', re.compile(r'CObcLogic::processDatLiDistTrajet - Received signal SIG_ID_DISTANCE_TRAJET')),
)
# A run whose OBC page rendered values must show at least one value-consuming
# marker. `obc_gate` firing is the positive evidence that the state machine
# refused the values — that is diagnostically valuable but NOT a pass.
# Every shipped value decoder on the DRIVE_3515 tabs is listed: Instant binds
# instantRange/instantConsumption, Trip 1/2 bind speed/consumption/distance.
VALUE_MARKERS = ('conso_odb', 'conso_inst', 'conso_traj', 'auton_odb',
                 'autonomie', 'vit_moy', 'dist_trajet')


def _lines(text: str) -> list[str]:
    return text.replace('\r\n', '\n').replace('\r', '\n').split('\n')


def _parse_console(text: str) -> dict:
    """Extract the ordered facts the verdict needs from the console log."""
    lines = _lines(text)
    launch_at = None
    registers = []          # (line_index, n, total, ids)
    chain = {name: 0 for name, _ in CHAIN_MARKERS}
    chain_at = {name: None for name, _ in CHAIN_MARKERS}
    for i, line in enumerate(lines):
        m = LAUNCH.search(line)
        if m and launch_at is None:
            launch_at = i
        m = REGISTER.search(line)
        if m:
            registers.append((i, int(m.group(1)), int(m.group(2)),
                              [x for x in m.group(3).replace('...', '').split(',') if x]))
        for name, rx in CHAIN_MARKERS:
            if rx.search(line):
                chain[name] += 1
                if chain_at[name] is None:
                    chain_at[name] = i
    post_launch = [r for r in registers if launch_at is not None and r[0] > launch_at]
    return {
        'launch_line': launch_at,
        'register_lines': len(registers),
        'post_launch_registers': len(post_launch),
        'post_launch_max_total': max((r[2] for r in post_launch), default=0),
        'chain_counts': chain,
        'chain_first_line': chain_at,
        'lines': len(lines),
    }


def _region_from_summary(summary: dict) -> dict | None:
    """Pull the drive frame record out of a six_tile_witness summary.json."""
    drive = (summary.get('detail') or {}).get('drive')
    if not isinstance(drive, dict):
        return None
    frame = drive.get('frame')
    return frame if isinstance(frame, dict) else None


def _measure_region(png: Path, x0: int, x1: int, y0: int, y1: int) -> int | None:
    """Count nonblack pixels in the region, using only stdlib (PNG via zlib)."""
    try:
        import zlib
        import struct
    except ImportError:  # pragma: no cover - stdlib always present
        return None
    try:
        raw = png.read_bytes()
    except OSError:
        return None
    if raw[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    pos = 8
    width = height = bitdepth = colour = None
    idat = bytearray()
    while pos + 8 <= len(raw):
        (length,) = struct.unpack('>I', raw[pos:pos + 4])
        ctype = raw[pos + 4:pos + 8]
        body = raw[pos + 8:pos + 8 + length]
        if ctype == b'IHDR':
            width, height, bitdepth, colour = struct.unpack('>IIBB', body[:10])
        elif ctype == b'IDAT':
            idat += body
        elif ctype == b'IEND':
            break
        pos += 12 + length
    if not width or bitdepth != 8 or colour not in (2, 6):
        return None
    chans = 3 if colour == 2 else 4
    try:
        data = zlib.decompress(bytes(idat))
    except zlib.error:
        return None
    stride = width * chans
    prev = bytearray(stride)
    n = 0
    y = 0
    pos = 0
    while pos < len(data) and y < height:
        ft = data[pos]
        pos += 1
        line = bytearray(data[pos:pos + stride])
        pos += stride
        if ft == 1:
            for i in range(chans, stride):
                line[i] = (line[i] + line[i - chans]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                left = line[i - chans] if i >= chans else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = line[i - chans] if i >= chans else 0
                b = prev[i]
                c = prev[i - chans] if i >= chans else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        elif ft != 0:
            return None
        if y0 <= y < y1:
            for x in range(x0, min(x1, width)):
                i = x * chans
                if line[i] or line[i + 1] or line[i + 2]:
                    n += 1
        prev = line
        y += 1
    return n


def classify(console_text: str | None, summary: dict | None,
             png: Path | None, threshold: int = DEFAULT_THRESHOLD,
             region=None, measure=_measure_region) -> dict:
    """Return the fail-closed verdict record. Never raises on missing input."""
    x0, x1, y0, y1 = region or (CONTENT_X0, CONTENT_X1, CONTENT_Y0, CONTENT_Y1)
    out = {
        'region': {'x0': x0, 'x1': x1, 'y0': y0, 'y1': y1},
        'threshold': threshold,
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
    }
    missing = []
    if console_text is None:
        missing.append('console log')
    if summary is None:
        missing.append('summary.json')
    if missing:
        out.update(verdict='no-claim', reason='missing evidence: ' + ', '.join(missing))
        return out

    facts = _parse_console(console_text)
    out['console'] = facts
    frame = _region_from_summary(summary)
    if frame is None:
        out['frame'] = None
    else:
        out['frame'] = {k: frame.get(k) for k in ('nonblack', 'w', 'h', 'stream', 'sequence', 'sha256')}

    if facts['launch_line'] is None:
        out.update(verdict='no-launch',
                   reason='no NAC_TILE_APP_LAUNCH tile=drive in the console')
        return out
    if facts['post_launch_registers'] == 0:
        out.update(verdict='no-register',
                   reason='drive launched but no post-launch sensor REGISTER line')
        return out
    if frame is None:
        out.update(verdict='no-frame', reason='summary.json has no detail.drive.frame')
        return out

    # Measure the region ourselves when a PNG is available; otherwise fall back
    # to the frame's own recorded nonblack count (never invented).
    px = None
    if png is not None:
        px = measure(png, x0, x1, y0, y1)
    out['region_nonblack'] = px
    out['region_source'] = 'png' if px is not None else 'unmeasured'
    if px is None:
        out.update(verdict='no-claim',
                   reason='content region not measurable (no readable PNG); '
                          'the frame-wide nonblack count is NOT a region result')
        return out

    chain = facts['chain_counts']
    values_seen = [k for k in VALUE_MARKERS if chain.get(k, 0) > 0]
    out['obc_values_seen'] = values_seen
    out['accept_line'] = (f"ACCEPT region_nonblack={px} threshold={threshold} "
                          f"obc={','.join(values_seen) if values_seen else 'none'}")

    if px < threshold:
        out.update(verdict='no-content',
                   reason=f'content region {px} < threshold {threshold} '
                          f'(the 2026-12-06 shape; sensor ids alone are not rendering)')
        return out
    if not values_seen:
        out.update(verdict='region-only',
                   reason='content region has pixels but no OBC value marker ran; '
                          'the pixels did not come from the mock OBC values')
        return out
    out.update(verdict='content',
               reason=f'content region {px} >= {threshold} and the OBC value chain ran '
                      f'({", ".join(values_seen)})')
    return out


def _self_test() -> int:
    """Deterministic table test: the classifier must not pass on the 12-06 shape."""
    import struct
    import zlib
    import tempfile

    def png_bytes(width, height, fill, box=None):
        """A deterministic RGB PNG: `box` (or the whole image when no box) gets
        `fill`; everything else is black. `fill` is non-black by construction."""
        rows = bytearray()
        for y in range(height):
            rows.append(0)
            for x in range(width):
                on = box is not None and box[0] <= x < box[2] and box[1] <= y < box[3]
                rows += bytes(fill) if (on or box is None) else b'\x00\x00\x00'
        def chunk(t, b):
            return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xFFFFFFFF)
        return (b'\x89PNG\r\n\x1a\n'
                + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
                + chunk(b'IEND', b''))

    ok = 0
    fail = 0

    def check(cond, msg):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print(f'FAIL {msg}')

    launch = 'NAC_TILE_APP_LAUNCH tile=drive pid=3163 port=6361 bin=/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication\n'
    register = 'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=53 total=53 ids=346,368,755\n'
    conso = 'CObcLogic::processDatLiConsoValid() - Received signal SIG_ID_CONSO_ODB with value = 62\n'
    frame = {'nonblack': 19599, 'w': 1920, 'h': 720, 'stream': 'drive', 'sequence': 11, 'sha256': 'ab' * 32}
    summary = {'detail': {'drive': {'open': True, 'frame': frame}}}

    tmp = Path(tempfile.mkdtemp(prefix='drive-content-selftest-'))
    black = tmp / 'black.png'
    black.write_bytes(png_bytes(1920, 720, (0, 0, 0), box=(0, 0, 0)))
    white_box = tmp / 'box.png'
    white_box.write_bytes(png_bytes(1920, 720, (0x20, 0x60, 0xa0), box=(400, 200, 900, 400)))

    # 1. the 2026-12-06 shape: launched, registered, zero content pixels
    r = classify(launch + register, summary, black)
    check(r['verdict'] == 'no-content', f'12-06 shape -> no-content, got {r["verdict"]}')
    check(r.get('region_nonblack') == 0, 'black region measures 0')

    # 2. pixels without the OBC chain -> region-only, never content
    r = classify(launch + register, summary, white_box)
    check(r['verdict'] == 'region-only', f'pixels+no chain -> region-only, got {r["verdict"]}')

    # 3. pixels + OBC value marker -> content
    r = classify(launch + register + conso, summary, white_box)
    check(r['verdict'] == 'content', f'pixels+conso -> content, got {r["verdict"]}')
    check(r['accept_line'].startswith('ACCEPT region_nonblack='), 'accept line present')

    # 4. no launch line
    r = classify(register, summary, white_box)
    check(r['verdict'] == 'no-launch', f'missing launch -> no-launch, got {r["verdict"]}')

    # 5. register only BEFORE launch does not count
    r = classify(register + launch, summary, white_box)
    check(r['verdict'] == 'no-register', f'pre-launch register only -> no-register, got {r["verdict"]}')

    # 6. no frame in summary
    r = classify(launch + register + conso, {'detail': {'drive': {}}}, white_box)
    check(r['verdict'] == 'no-frame', f'no frame -> no-frame, got {r["verdict"]}')

    # 7. missing console is no-claim, not a pass
    r = classify(None, summary, white_box)
    check(r['verdict'] == 'no-claim', f'missing console -> no-claim, got {r["verdict"]}')

    # 8. unreadable PNG is no-claim even with chain markers
    r = classify(launch + register + conso, summary, tmp / 'absent.png')
    check(r['verdict'] == 'no-claim', f'unmeasurable region -> no-claim, got {r["verdict"]}')

    # 9. the OBC presence gate firing is diagnostic, not a pass
    gate = 'CObcLogic::notify() - Obc not is in STATE_OBC_PRESENT state = 0\n'
    r = classify(launch + register + gate, summary, white_box)
    check(r['verdict'] == 'region-only', f'gate-only -> region-only, got {r["verdict"]}')

    # 10. honesty invariants are always present and false
    r = classify(launch + register + conso, summary, white_box)
    check(r['vehicle_tested'] is False and r['installable'] is False
          and r['installability_verified'] is False, 'honesty invariants false')

    # 11. threshold is inclusive-above: exactly threshold passes
    r = classify(launch + register + conso, summary, white_box, threshold=10**9)
    check(r['verdict'] == 'no-content', 'a huge threshold rejects a real region')

    print(f'drive_content_readout self-test: {ok} ok, {fail} failed')
    return 0 if fail == 0 else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--evidence', help='run evidence dir (console*.log + summary.json)')
    ap.add_argument('--console', help='console log path')
    ap.add_argument('--summary', help='summary.json path')
    ap.add_argument('--png', help='captured drive PNG (default: from summary)')
    ap.add_argument('--threshold', type=int, default=DEFAULT_THRESHOLD)
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--json', action='store_true', help='print the record as JSON')
    args = ap.parse_args(argv)

    if args.self_test:
        return _self_test()

    console_text = None
    summary = None
    png = Path(args.png) if args.png else None
    if args.evidence:
        ev = Path(args.evidence)
        for cand in ('console-final-end.log', 'console-final.log', 'console.log'):
            if (ev / cand).exists():
                console_text = (ev / cand).read_text(errors='replace')
                break
        dlt_log = ev / 'app-logs' / 'nac-dlt-apps-drive.log'
        if console_text is not None and dlt_log.exists():
            console_text = console_text + '\n' + dlt_log.read_text(errors='replace')
        if (ev / 'summary.json').exists():
            summary = json.loads((ev / 'summary.json').read_text())
        if png is None:
            for hp in sorted(ev.glob('*-drive-home.png')):
                png = hp
                break
    if args.console:
        p = Path(args.console)
        console_text = p.read_text(errors='replace') if p.exists() else None
    if args.summary:
        p = Path(args.summary)
        summary = json.loads(p.read_text()) if p.exists() else None
    if png is None and summary is not None:
        frame = _region_from_summary(summary) or {}
        if frame.get('png') and Path(frame['png']).exists():
            png = Path(frame['png'])

    rec = classify(console_text, summary, png, threshold=args.threshold)
    if args.json:
        print(json.dumps(rec, indent=2, sort_keys=True))
    else:
        print(f"DRIVE CONTENT verdict={rec['verdict']} reason={rec['reason']}")
        if rec.get('accept_line'):
            print(rec['accept_line'])
        c = rec.get('console') or {}
        if c:
            print(f"console: launch_line={c.get('launch_line')} "
                  f"post_launch_registers={c.get('post_launch_registers')} "
                  f"chain={c.get('chain_counts')}")
    return 0 if rec['verdict'] == 'content' else 1


if __name__ == '__main__':
    sys.exit(main())
