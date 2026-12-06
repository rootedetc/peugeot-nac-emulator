#!/usr/bin/env python3
"""Fail-closed pixel readout for the B3 status line (G3/D1).

Reads one stock-lane evidence directory produced by `tools/stock_full_boot.py`
and answers the only pixel question that matters: does the captured *real*
1920x720 frame contain bright text in the shipped clock band (right sidebar,
x=1600..1920) and the temperature band (left sidebar, x=0..320)?

The frame must come from `statusbar-capture.json` (the harness only selects a
frame that passed the attach/reparent/visibility/frame markers). Nothing is
drawn here: this tool only counts and crops evidence pixels, and writes the
crops so a human can look at the same bytes.

Usage:
    python3 tools/statusline_pixel_check.py evidence/<run-dir> [--write]

Exit 0 only when both bands contain text-like ink. A NO_CLAIM run directory
(no capture) exits 2 with the reason from the JSON.
"""
import argparse
import json
import sys
from pathlib import Path

# Bright text on the dark status-bar art. The stock art's lightest blue is far
# below this; the clock/temperature glyphs are near-white.
INK_LUMA = 150
MIN_INK_PIXELS = 200
MIN_INK_HEIGHT = 8

BANDS = {
    'clock': (1600, 0, 1920, 90),       # RW = SETTINGS_0001 time group (320x85)
    'temperature': (0, 0, 320, 90),     # LW = SETTINGS_0002 outside temp group
}


def luma(r: int, g: int, b: int) -> int:
    return (299 * r + 587 * g + 114 * b) // 1000


def analyse(img, box):
    from PIL import Image  # noqa: F401  (documented host dependency)
    x0, y0, x1, y1 = box
    crop = img.crop(box)
    px = crop.convert('RGB').load()
    w, h = crop.size
    xs, ys, n = [], [], 0
    for y in range(h):
        for x in range(w):
            if luma(*px[x, y]) >= INK_LUMA:
                n += 1
                xs.append(x)
                ys.append(y)
    bbox = None
    if n:
        bbox = [min(xs), min(ys), max(xs) + 1, max(ys) + 1]
    return crop, n, bbox, (w, h)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('run_dir', type=Path)
    ap.add_argument('--write', action='store_true',
                    help='write upscaled crops next to the frame')
    args = ap.parse_args()
    cap_path = args.run_dir / 'statusbar-capture.json'
    if not cap_path.is_file():
        print(f'NO_CAPTURE {cap_path} missing', file=sys.stderr)
        return 2
    cap = json.loads(cap_path.read_text())
    if cap.get('seq') is None or not cap.get('png'):
        print(f"NO_CLAIM statusbar-capture seq={cap.get('seq')} "
              f"reason={cap.get('reason')!r}")
        return 2
    png = args.run_dir / cap['png']
    if not png.is_file():
        print(f'NO_CAPTURE frame {png} missing', file=sys.stderr)
        return 2
    try:
        from PIL import Image
    except ImportError:
        print('SKIP Pillow is not installed (pip install Pillow)', file=sys.stderr)
        return 2
    img = Image.open(png)
    print(f'frame {png.name} {img.size[0]}x{img.size[1]} seq={cap["seq"]}')

    ok = True
    summary = {'frame': png.name, 'seq': cap['seq'], 'capture_reason': cap.get('reason'),
               'bands': {}}
    for name, box in BANDS.items():
        crop, n, bbox, size = analyse(img, box)
        height = (bbox[3] - bbox[1]) if bbox else 0
        good = n >= MIN_INK_PIXELS and height >= MIN_INK_HEIGHT
        ok &= good
        summary['bands'][name] = {'box': list(box), 'ink_px': n, 'bbox': bbox,
                                  'ink_height': height, 'verdict': 'text' if good else 'empty'}
        print(f'  {name:<12} box={list(box)} ink_px={n:<5} '
              f'bbox={bbox} height={height} -> {"TEXT" if good else "EMPTY"}')
        if args.write and n:
            out = args.run_dir / f'crop-{name}.png'
            crop.resize((crop.size[0] * 3, crop.size[1] * 3)).save(out)
            print(f'    crop -> {out}')
    (args.run_dir / 'statusline-pixels.json').write_text(
        json.dumps(summary, indent=2) + '\n')
    print('VERDICT', 'TEXT_PRESENT' if ok else 'NO_CLAIM')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
