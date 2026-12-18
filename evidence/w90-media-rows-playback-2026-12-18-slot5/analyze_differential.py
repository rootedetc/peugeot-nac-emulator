#!/usr/bin/env python3
"""W90 Wave 3F 3-vs-7 browsing-row differential analysis (offline, read-only).

Compares the media-stream captures of run A (3 indexed tracks) and run B
(7 indexed tracks) pixel by pixel:

  * full-frame sha256 equality per capture pair,
  * the list band (the app content area x=320..1599, y=140..620 — the region
    where track rows would render) diff pixel count,
  * the bottom bar (y=620..720) diff pixel count (navigation changes live
    there, rows do not),

and writes evidence/w90-media-rows-playback-2026-12-18-slot5/differential.json.
No OCR, no claims: the numbers are the measurement; the report interprets them.
"""
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

EV = Path(__file__).resolve().parent
A = EV / 'run-a-3tracks'
B = EV / 'run-b-7tracks'

BAND = (320, 140, 1600, 620)      # app content list band (composed coords)
BOTTOM = (320, 620, 1600, 720)    # bottom bar (OPTIONS / List / SOURCES)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def diff_count(a: Path, b: Path, box) -> int:
    ia = Image.open(a).convert('RGB').crop(box)
    ib = Image.open(b).convert('RGB').crop(box)
    diff = ImageChops.difference(ia, ib)
    return sum(1 for px in diff.getdata() if px != (0, 0, 0))


def main() -> int:
    pairs = []
    a_pngs = sorted(p.name for p in A.glob('01-media-*.png'))
    b_pngs = sorted(p.name for p in B.glob('01-media-*.png'))
    # pair by capture role: open, then clickN-<label> by index
    def role(name: str) -> str:
        if 'open' in name:
            return 'open'
        if 'click' in name:
            return name.split('-')[1]  # clickN
        return name
    b_by_role = {role(n): n for n in b_pngs}
    for name in a_pngs:
        r = role(name)
        if r not in b_by_role:
            continue
        pa, pb = A / name, B / b_by_role[r]
        pairs.append({
            'role': r,
            'a': name, 'b': b_by_role[r],
            'a_sha256': sha(pa), 'b_sha256': sha(pb),
            'identical': sha(pa) == sha(pb),
            'band_diff_pixels': diff_count(pa, pb, BAND),
            'bottom_diff_pixels': diff_count(pa, pb, BOTTOM),
            'full_diff_pixels': diff_count(pa, pb, (0, 0, 1920, 720)),
        })
    out = {
        'run_a': 'run-a-3tracks (tree_sha256 a6389e2f…, 3 files)',
        'run_b': 'run-b-7tracks (alt tree, 7 files)',
        'band_box': BAND, 'bottom_box': BOTTOM,
        'pairs': pairs,
        'any_band_differential': any(p['band_diff_pixels'] > 0 for p in pairs),
        'vehicle_tested': False,
        'installable': False,
    }
    (EV / 'differential.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
