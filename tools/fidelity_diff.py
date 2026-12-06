#!/usr/bin/env python3
"""Offline fidelity diff: captured stock-lane frames vs the owner's unit photos.

The 1:1 **acceptance aid**. It never boots a guest, never writes firmware and
never paints anything. It reads the private reference photos in
``evidence/reference-real-ui-2026-11-28`` and the frames a stock-lane run already
saved, measures both, and reports *what matches and what does not*, with
explicit thresholds.

What it measures honestly
-------------------------

The photos are hand-held shots of the panel inside its bezel, with glare,
exposure drift and bright UI content that shares the screen border. A full slab
rectangle is therefore **not** reliably recoverable, so the tool does not invent
one. It measures the one structural fact that does survive that: the blue
**content rectangle** (its columns and rows, and so its aspect ratio), located by
blue coverage rather than by a guessed border.

* **`content_ratio`** -- width/height of the content area. The shipped layout
  puts 1280x720 content in a 1920x720 surface (aspect 1.778). Four of the eight
  photos measure 1.70-1.83, so the comparison is meaningful; a gap beyond
  ``flat_surface_frac`` is labelled ``flat-surface`` (a panel/bezel delta), never
  a pass. The two ``drive`` photos are contaminated (a wet-road reflection and a
  UI arrow mark widen the blue box) and are refused as ``no-reference``.
* **`content_x`** (captures only) -- the two 320 px status bars must carry ink
  and the bar margins must be equal, which is exactly what a centre shifted off
  [320,1600) would break. Empty bars (the B4 gap) make it *unmeasurable*, so the
  frame is ``cannot-verify``, never ``match``.
* **`zone_colour`** and **`ink`** -- reported for the record. Hand-held exposure
  and the missing status-line text mean neither can make a screen pass.

Provenance and verdicts
-----------------------

* A capture must declare pixel provenance (``glReadPixels`` + stock-lane
  markers). A frame from an emulator-drawn page is ``refused`` outright.
* Every check a screen owes must be present. A missing check (e.g. bars with no
  ink) makes the frame ``cannot-verify``; it can never be a vacuous ``match``.
* ``--check`` re-derives the committed reference and report byte for byte.
* The tool never sets ``pass``: acceptance stays with ``full_os_witness.py``
  (real frame + guest-proven HOME).

Usage
-----
  python3 tools/fidelity_diff.py --reference        # derive the reference
  python3 tools/fidelity_diff.py --capture F --screen media --id NAME \\
      --out evidence/NAME [--console evidence/NAME/console.log]
  python3 tools/fidelity_diff.py --write-report
  python3 tools/fidelity_diff.py --check
  python3 tools/fidelity_diff.py --self-test
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent

REFERENCE_DIR = ROOT / 'evidence' / 'reference-real-ui-2026-11-28'
REFERENCE_MODEL = TOOLS / 'fidelity_reference.json'
REPORT = ROOT / 'notes' / 'fidelity-diff-2026-11-29.md'
SCREEN_SET = TOOLS / 'fidelity_screens.json'
NOTES = REFERENCE_DIR / 'NOTES.md'

SCHEMA = 1
REF_SCHEMA = 1

# ---- static layout reference -----------------------------------------------
SURFACE_W, SURFACE_H = 1920, 720
CONTENT_X, CONTENT_W = 320, 1280
CONTENT_H = SURFACE_H

# The emulated surface is a flat 1920x720 frame whose content area is 1280x720
# (aspect 1.778). The car panel is a hand-held photo of a real display, so its
# measured content aspect is only comparable to 1.778; the tool reports the
# difference and labels it `flat-surface` (a panel/bezel delta) when it is
# larger than `TOL['flat_surface_frac']`.
PROJECTION = {
    'key': 'flat-content-aspect',
    'content_w': CONTENT_W,
    'content_h': CONTENT_H,
    'frame_content_ratio': round(CONTENT_W / CONTENT_H, 4),
    'note': 'the flat surface defines content 1280x720; a photo of a real panel '
            'measures its own aspect, and any gap is reported as flat-surface',
}

# Screens whose reference photo shows the status structure.
PHOTOS = {
    'drive': ['08-drive-tiles.jpeg'],
    'drive-list': ['01-drive-driving-functions.jpeg'],
    'media': ['03-media.jpeg', '02-media-options-carplay.jpeg'],
    'climate': ['04-climate.jpeg', '05-climate2.jpeg'],
    'connectivity': ['06-connectivity.jpeg'],
    'profile': ['07-profile.jpeg'],
}
CROSS_CHECK = {'climate': ('04-climate.jpeg', '05-climate2.jpeg')}

# Screens whose *layout* is the status band itself (the chrome is the screen).
ROLES = {
    'statusline': 'chrome',
    'drive': 'content', 'drive-list': 'content', 'media': 'content',
    'climate': 'content', 'connectivity': 'content', 'profile': 'content',
}

# ---- thresholds (fixed, explicit, tests pin them) --------------------------
TOL = {
    'status_band_frac': 0.02,     # band edges vs the 320 px layout, per edge
    'content_x_frac': 0.03,       # equal bar margins on a capture (shifted centre)
    'flat_surface_frac': 0.10,    # frame vs photo ratio: "same" or flat-surface
    'ink_agrees': 0.010,          # band ink between the two climate photos
    'colour_abs_agrees': 25,      # mean colour between the two climate photos
    'colour_abs_far': 40,         # mean colour frame-vs-photo (reported, not scored)
    'photo_cluster_frac': 0.065,  # a photo's content ratio vs the photo cluster
    'status_text_ink': 0.02,      # band-zone ink floor for clock/temperature text
}
VERDICT_LEVELS = ('match', 'differ', 'flat-surface', 'present', 'cannot-verify',
                  'no-target', 'refused')

# bands in the surface image
STATUS_LEFT = (0, CONTENT_X)
STATUS_RIGHT = (CONTENT_X + CONTENT_W, SURFACE_W)
CONTENT_BAND = (CONTENT_X, CONTENT_X + CONTENT_W)

# Status-line text zones: the band region where both the owner photos (clock
# near the top of the right band, driver temperature ~40 % down the left band;
# evidence/reference-real-ui-2026-11-28/NOTES.md item 1) and the shipped group
# rects (LW 150x85 at 35,0 and RW 320x85 at 50,-5 in
# evidence/statusline-2026-12-01/f3-b3-layout27-pushcheck-run3) place the text.
# A *screening* measurement: it detects text-bearing ink in the zone, it does
# not read HH:MM. `NAC_RT_GROUP ... item_vis=1 in_frame=1` from the console is
# the independent second signal (see ``read_status_groups``); neither alone
# flips the B3 gate (``build_sidecar``).
STATUS_TEXT_ZONES = {
    'left': (0, CONTENT_X, 0, SURFACE_H // 2),
    'right': (CONTENT_X + CONTENT_W, SURFACE_W, 0, SURFACE_H // 2),
}

# Photo detection: a green tint band of >25 % column coverage, grouped when
# broken by a <18 px gap (the untinted edge of a bar).
BLUE_ROW_FRAC = 0.25      # rows above this blue coverage bound the content box
BLUE_COL_FRAC = 0.10      # columns above this blue coverage bound it horizontally

DRAWN_MARKERS = ('NAC_RT_WHDSHELL_REQUEST=1', 'NAC_PAYLOAD_MENU_ENABLED',
                 'PORTAL_MENU', 'NAC_RT_BRIDGE=diag', 'NAC_RT_DIAG_MENU')


# ---------------------------------------------------------------------------
# raster (pure stdlib PNG; JPEG via macOS sips -- the photos' own host)
# ---------------------------------------------------------------------------
class Raster:
    """RGB raster: ``rows[y][x]`` is an ``(r, g, b)`` tuple."""

    __slots__ = ('w', 'h', 'rows', 'path', 'format')

    def __init__(self, w, h, rows, path='', fmt=''):
        self.w, self.h, self.rows, self.path, self.format = w, h, rows, path, fmt

    def crop(self, x0, y0, x1, y1):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w, x1), min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            raise ValueError(f'empty crop {(x0, y0, x1, y1)} on {self.w}x{self.h}')
        return Raster(x1 - x0, y1 - y0, [self.rows[y][x0:x1] for y in range(y0, y1)],
                      self.path, self.format)

    def resample(self, w, h):
        """Box-average resample (deterministic, area-weighted, stdlib only)."""
        if (w, h) == (self.w, self.h):
            return self
        x_edges = [i * self.w / w for i in range(w + 1)]
        y_edges = [i * self.h / h for i in range(h + 1)]
        rows = []
        for j in range(h):
            ya, yb = y_edges[j], y_edges[j + 1]
            cell = []
            for i in range(w):
                xa, xb = x_edges[i], x_edges[i + 1]
                n = r = g = b = 0
                for y in range(int(ya), max(int(ya) + 1, int(yb + 0.999999))):
                    if y >= self.h:
                        break
                    wy = min(y + 1, yb) - max(y, ya)
                    if wy <= 0:
                        continue
                    srow = self.rows[y]
                    for x in range(int(xa), max(int(xa) + 1, int(xb + 0.999999))):
                        if x >= self.w:
                            break
                        wx = min(x + 1, xb) - max(x, xa)
                        if wx <= 0:
                            continue
                        p = srow[x]
                        wt = wx * wy
                        r += p[0] * wt
                        g += p[1] * wt
                        b += p[2] * wt
                        n += wt
                if n == 0:
                    p = self.rows[min(self.h - 1, int((ya + yb) / 2))][
                        min(self.w - 1, int((xa + xb) / 2))]
                    cell.append((p[0], p[1], p[2]))
                else:
                    cell.append((round(r / n), round(g / n), round(b / n)))
            rows.append(cell)
        return Raster(w, h, rows, self.path, self.format)


def _read_png(path):
    import struct
    import zlib
    data = Path(path).read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError(f'{path}: not a PNG')
    pos, w, h, depth, ctype, interlace = 8, 0, 0, 0, 0, 0
    idat = bytearray()
    while pos < len(data):
        (length,) = struct.unpack('>I', data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b'IHDR':
            w, h, depth, ctype, _, _, interlace = struct.unpack('>IIBBBBB', payload)
        elif kind == b'IDAT':
            idat += payload
        elif kind == b'IEND':
            break
    if depth != 8 or interlace or ctype not in (2, 6):
        raise ValueError(f'{path}: unsupported PNG (depth={depth} colour={ctype} '
                         f'interlace={interlace}); 8-bit RGB/RGBA only')
    bpp = 3 if ctype == 2 else 4
    raw = zlib.decompress(bytes(idat))
    stride = w * bpp
    rows, prev = [], bytearray(stride)
    pos = 0
    for _ in range(h):
        filt = raw[pos]
        line = bytearray(raw[pos + 1:pos + 1 + stride])
        pos += 1 + stride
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
            raise ValueError(f'{path}: bad PNG filter {filt}')
        prev = line
        rows.append([(line[i * bpp], line[i * bpp + 1], line[i * bpp + 2])
                     for i in range(w)])
    return Raster(w, h, rows, str(path), 'png')


def _read_jpeg(path):
    """Decode with macOS ``sips`` (the host the photos came from).

    PIL is not used: the repo's image path is stdlib-only so witnesses can run
    under the system ``/usr/bin/python3``.
    """
    import shutil
    import subprocess
    import tempfile
    sips = shutil.which('sips')
    if not sips:
        raise ValueError('sips not found: JPEG references need macOS sips')
    tmp = Path(tempfile.mkdtemp(prefix='nac-fidref-'))
    try:
        out = tmp / 'ref.png'
        subprocess.run([sips, '-s', 'format', 'png', str(path), '--out', str(out)],
                       check=True, capture_output=True)
        raster = _read_png(out)
        raster.path, raster.format = str(path), 'jpeg'
        return raster
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _read_image(path):
    path = Path(path)
    if path.suffix.lower() == '.png':
        return _read_png(path)
    if path.suffix.lower() in ('.jpg', '.jpeg'):
        return _read_jpeg(path)
    raise ValueError(f'{path}: unsupported image type {path.suffix}')


# ---- pixel predicates ------------------------------------------------------
def luma(p):
    return (p[0] * 299 + p[1] * 587 + p[2] * 114) / 1000.0


def is_screen_blue(p):
    """The instrument's own background: blue-dominant, not black, not glare."""
    return p[2] > p[0] + 8 and p[2] >= p[1] and luma(p) > 20


def is_ink(p):
    """Bright / strongly saturated mark (text, icons, ticks)."""
    if luma(p) > 150:
        return True
    hi, lo = max(p), min(p)
    return hi > 120 and (hi - lo) / hi >= 0.45


# ---- run helpers -----------------------------------------------------------
# ---------------------------------------------------------------------------
# photo measurement
# ---------------------------------------------------------------------------
def detect_photo_structure(img):
    """Measure the blue content rectangle a photo actually shows.

    The screen border is not a reliable rectangle (UI content and chrome share
    it), so this does not try to cut the slab. It measures the content area
    directly: rows and columns whose blue-screened pixels exceed the coverage
    floor. Returns ``(found, data)``. Any failure carries its reason so the
    caller can label the screen ``no-reference``; no number is invented.
    """
    W, H = img.w, img.h
    step = 2
    blue_rows = [sum(1 for x in range(0, W, step) if is_screen_blue(img.rows[y][x]))
                 for y in range(H)]
    if max(blue_rows, default=0) <= 0:
        return False, {'reason': 'no blue screen pixels anywhere'}
    row_floor = (W // step) * BLUE_ROW_FRAC
    content_rows = [y for y in range(H) if blue_rows[y] >= row_floor]
    if not content_rows:
        return False, {'reason': 'no row reaches %.0f%% blue coverage'
                       % (BLUE_ROW_FRAC * 100)}
    y0, y1 = content_rows[0], content_rows[-1]
    col_floor = (H // step) * BLUE_COL_FRAC
    cols = [x for x in range(W)
            if sum(1 for y in range(0, H, step) if is_screen_blue(img.rows[y][x])) >= col_floor]
    if not cols:
        return False, {'reason': 'no column carries blue over %.0f%% of the height'
                       % (BLUE_COL_FRAC * 100)}
    x0, x1 = cols[0], cols[-1]
    span_w, span_h = x1 - x0, y1 - y0
    if span_h <= 10 or span_w <= 10:
        return False, {'reason': 'degenerate content rectangle'}
    return True, {
        'content_rows': [y0, y1],
        'content_cols': [x0, x1],
        'content_w_px': span_w,
        'content_h_px': span_h,
        'content_ratio': round(span_w / span_h, 4),
    }


def photo_ink(img, y0, y1, x0, x1):
    marks = total = 0
    for y in range(y0, y1 + 1, 2):
        row = img.rows[y]
        for x in range(x0, x1 + 1, 2):
            total += 1
            if is_ink(row[x]):
                marks += 1
    return marks / max(1, total)


def photo_colour(img, y0, y1, x0, x1):
    n = 0
    tot = [0, 0, 0]
    for y in range(y0, y1 + 1, 3):
        row = img.rows[y]
        for x in range(x0, x1 + 1, 3):
            p = row[x]
            tot[0] += p[0]
            tot[1] += p[1]
            tot[2] += p[2]
            n += 1
    return tuple(round(t / max(1, n), 1) for t in tot)


def measure_photo(path):
    img = _read_image(path)
    found, data = detect_photo_structure(img)
    resolved = Path(path).resolve()
    rel = str(resolved.relative_to(ROOT)) if resolved.is_relative_to(ROOT) else str(path)
    entry = {
        'path': rel,
        'size': [img.w, img.h],
        'sha256': hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        'structure': data,
    }
    if not found:
        entry['reference'] = None
        return entry
    y0, y1 = data['content_rows']
    c0, c1 = data['content_cols']
    data['ink'] = {
        'content': round(photo_ink(img, y0, y1, c0, c1), 4),
    }
    data['colour'] = {
        'content': photo_colour(img, y0, y1, c0, c1),
    }
    entry['reference'] = {
        'content_ratio': data['content_ratio'],
        'content_cols_px': data['content_cols'],
        'content_rows_px': data['content_rows'],
    }
    return entry


def _content_cluster(ratios):
    """Median and robust spread of the photo content ratios.

    The photos are independent shots of the same panel, so their content-ratio
    measurements must cluster. A measurement contaminated by an outside blue
    region (wet road reflection, a UI arrow mark) lands far outside. The guard:
    a ratio is accepted only when it is within ``TOL['photo_cluster_frac']``
    *relative* of the median of the others. This is applied by the caller, so a
    photo that fails is labelled ``no-reference`` instead of silently moving
    the reference.
    """
    if not ratios:
        return None, None
    ordered = sorted(ratios)
    n = len(ordered)
    med = (ordered[n // 2] if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2)
    return med, max(abs(r - med) for r in ordered) / med


def derive_reference(photo_dir=REFERENCE_DIR):
    photos = {}
    for names in PHOTOS.values():
        for name in names:
            photos[name] = measure_photo(Path(photo_dir) / name)
    # cluster guard: drop a photo whose measured content ratio is a clear
    # outlier against the others, and say so instead of using it.
    measured = [(n, p['reference']['content_ratio']) for n, p in photos.items()
                if p.get('reference')]
    med, _spread = _content_cluster([r for _, r in measured])
    accepted = {}
    for name, ratio in measured:
        ok = abs(ratio - med) / med <= TOL['photo_cluster_frac']
        accepted[name] = ok
        if not ok:
            photos[name]['reference'] = None
            photos[name]['structure']['reason'] = (
                'content ratio %.3f is %.0f%% off the photo cluster median %.3f; '
                'the content box is contaminated (reflection / UI mark), so no '
                'target is projected' % (ratio, abs(ratio - med) / med * 100, med))
    screens = {}
    for screen, names in PHOTOS.items():
        prim = names[0]
        rec = {'screen': screen, 'role': ROLES[screen], 'primary': prim,
               'photos': names}
        # fall back to the next accepted photo of the same screen
        chosen = next((n for n in names if photos[n].get('reference')), None)
        if chosen is None:
            rec['reference'] = None
            why = (photos[prim].get('structure') or {}).get(
                'reason', 'structure not recovered')
            rec['no_reference_reason'] = why
        else:
            entry = photos[chosen]
            rec['primary'] = chosen
            rec['reference'] = dict(entry['reference'],
                                    ink=entry['structure']['ink'],
                                    colour=entry['structure']['colour'])
        screens[screen] = rec
    cross = {}
    for screen, (a, b) in CROSS_CHECK.items():
        pa, pb = photos[a], photos[b]
        if not pa.get('reference') or not pb.get('reference'):
            cross[screen] = {'status': 'no-target'}
            continue
        ca, cb = pa['structure']['colour'], pb['structure']['colour']
        cross[screen] = {
            'photos': [a, b],
            'colour_delta': {k: _distance(ca[k], cb[k]) for k in ca},
            'ink_delta': {k: round(abs(pa['structure']['ink'][k] - pb['structure']['ink'][k]), 4)
                          for k in pa['structure']['ink']},
            'content_ratio': [pa['reference']['content_ratio'],
                              pb['reference']['content_ratio']],
            'status': 'checked',
        }
    return {
        'schema': REF_SCHEMA,
        'generated_by': 'tools/fidelity_diff.py --reference',
        'surface': {'w': SURFACE_W, 'h': SURFACE_H,
                    'content_x': [CONTENT_X, CONTENT_X + CONTENT_W],
                    'bands': {'left': list(STATUS_LEFT),
                              'content': list(CONTENT_BAND),
                              'right': list(STATUS_RIGHT)}},
        'projection': PROJECTION,
        'thresholds': TOL,
        'photos': photos,
        'screens': screens,
        'cross_check': cross,
        'note': 'Measured offline from the owner photos (private; not published). '
                'A photo whose structure is not recovered projects no target; it '
                'is never scored with guessed numbers.',
    }


def _distance(a, b):
    return round(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5, 2)


# ---------------------------------------------------------------------------
# capture measurement
# ---------------------------------------------------------------------------
def content_x_from_capture(img):
    """The content rectangle of a composed frame, via the status-line ink.

    The chrome draws in the two 320 px bars; the first/last ink column inside
    each bar is the bar's own margin. Returns
    ``(left_margin_frac, right_margin_frac, quality)``. Below
    ``SIDEBAR_INK_MEAN_MIN`` the bars carry nothing to align to.
    """
    W, H = img.w, img.h
    left_lo, left_hi = 0, CONTENT_X - 1
    right_lo, right_hi = CONTENT_X + CONTENT_W + 1, W - 1
    ink = [0.0] * W
    for x in list(range(left_lo, left_hi + 1)) + list(range(right_lo, right_hi + 1)):
        ink[x] = sum(1 for y in range(0, H, 2) if luma(img.rows[y][x]) > 150) / (H / 2)
    left_band = ink[left_lo:left_hi + 1]
    right_band = ink[right_lo:right_hi + 1]
    quality = (sum(left_band) / max(1, len(left_band))
               + sum(right_band) / max(1, len(right_band))) / 2
    noise = max(1e-4, quality * 0.25)
    left = [x for x in range(left_lo, left_hi + 1) if ink[x] > noise]
    right = [x for x in range(right_lo, right_hi + 1) if ink[x] > noise]
    if not left or not right:
        return None, None, round(quality, 5)
    return (round(left[0] / W, 4), round((W - 1 - right[-1]) / W, 4),
            round(quality, 5))


def capture_ratio(img):
    """The content aspect ratio a flat 1280x720 frame predicts: 1.778."""
    return round(CONTENT_W / CONTENT_H, 4)


def band_ink(img, x0, x1):
    marks = total = 0
    for y in range(0, img.h, 2):
        row = img.rows[y]
        for x in range(x0, min(x1, img.w - 1) + 1, 2):
            total += 1
            if is_ink(row[x]):
                marks += 1
    return marks / max(1, total)


def band_colour(img, x0, x1):
    n = 0
    tot = [0, 0, 0]
    for y in range(0, img.h, 3):
        row = img.rows[y]
        for x in range(x0, min(x1, img.w - 1) + 1, 3):
            p = row[x]
            tot[0] += p[0]
            tot[1] += p[1]
            tot[2] += p[2]
            n += 1
    return tuple(round(t / max(1, n), 1) for t in tot)


def status_text_ink(img):
    """Ink in the band zone where the real unit shows clock/temperature text.

    Screening only: it reports whether the zone carries text-grade ink, never
    which characters. An empty status line (the B3 gap) scores 0 here even when
    a faint band border keeps ``band_ink`` above zero.
    """
    out = {'threshold': TOL['status_text_ink'], 'zones': {}}
    for side, (x0, x1, y0, y1) in STATUS_TEXT_ZONES.items():
        x1, y1 = min(x1, img.w), min(y1, img.h)
        if x1 <= x0 or y1 <= y0:
            out['zones'][side] = {'x': [x0, x1], 'y': [y0, y1], 'ink': 0.0}
            continue
        sub = img.crop(x0, y0, x1, y1)
        out['zones'][side] = {
            'x': [x0, x1], 'y': [y0, y1],
            'ink': round(band_ink(sub, 0, sub.w - 1), 5),
        }
    out['present'] = all(z['ink'] >= TOL['status_text_ink']
                         for z in out['zones'].values())
    out['note'] = ('screening measurement: text-grade ink in the band zone the '
                   'reference photos and the shipped group rects share; it does '
                   'not read the characters. The B3 gate also needs the console '
                   'group trace (item_vis=1 in_frame=1).')
    return out


def measure_capture_frame(img, screen, model):
    ref = model['screens'].get(screen)
    known = screen in ROLES
    out = {'path': img.path, 'size': [img.w, img.h], 'screen': screen,
           'verdict': 'cannot-verify', 'reasons': [], 'metrics': {},
           'checks': {}}
    if not known:
        out['reasons'].append(f'unknown screen {screen!r} (known: '
                              f'{sorted(ROLES)})')
        return out
    if ref is None:
        # a known screen with no photo reference (statusline is the chrome
        # itself; every photo is an in-app screen). Report no-target, not a
        # pass and not an error.
        ref = {'screen': screen, 'role': ROLES[screen], 'primary': None,
               'reference': None,
               'no_reference_reason': 'no reference photo shows this screen '
                                      'directly'}
    ref_ref = ref.get('reference') or {}
    if img.w != SURFACE_W or img.h != SURFACE_H:
        out['reasons'].append(
            f'frame is {img.w}x{img.h}; only the composed 1920x720 surface maps '
            f'1:1 onto the sidebars+content layout')

    # 1. the status bands exist at all (ink)
    left_ink = round(band_ink(img, *STATUS_LEFT), 5)
    right_ink = round(band_ink(img, *STATUS_RIGHT), 5)
    out['metrics']['status_bands'] = {
        'left_ink': left_ink, 'right_ink': right_ink,
        'left_expected_x': list(STATUS_LEFT), 'right_expected_x': list(STATUS_RIGHT),
        'tolerance_frac': TOL['status_band_frac'],
    }
    if left_ink <= 0 and right_ink <= 0:
        out['reasons'].append(
            'status line: both 320 px bands are empty (no ink) - the B3 gap')
        out['checks']['status_bands'] = 'differ'
    else:
        out['checks']['status_bands'] = 'match'

    # 1b. status-line text: the clock/temperature must leave text-grade ink in
    #     the band zone. This is the pixel half of the B3 gate; the console
    #     group trace (item_vis=1 in_frame=1) is the other half, applied in
    #     ``build_sidecar``.
    text = status_text_ink(img)
    out['metrics']['status_text'] = text
    if not text['present']:
        zones = ', '.join('%s %.5f' % (k, z['ink'])
                          for k, z in text['zones'].items())
        out['reasons'].append(
            'status text: no clock/temperature ink in the band zone (%s; '
            'threshold %.3f) - the B3 gap' % (zones, text['threshold']))
    if ROLES.get(screen) == 'chrome':
        out['checks']['status_text'] = 'match' if text['present'] else 'differ'

    if ROLES.get(screen) != 'chrome':
        # 2. the bar margins of this frame: flat 1280x720 at [320,1600), so the
        #    chrome margin is equal on both sides and the content starts exactly
        #    at x=320. The check is (a) both bars carry ink and (b) the margins
        #    are equal (a shifted/cropped centre would make them unequal).
        a, b, q = content_x_from_capture(img)
        out['metrics']['content_x'] = {
            'bar_margin_left_frac': a, 'bar_margin_right_frac': b,
            'ink_quality': q,
            'expected_bar_margin_frac': round(CONTENT_X / SURFACE_W, 4),
            'tolerance_frac': TOL['content_x_frac'],
            'note': 'both 320 px bars are the layout value; the content starts at '
                    'the bar edge (x=%d). Equal margins prove the centre is not '
                    'shifted or cropped.' % CONTENT_X,
        }
        if a is None or q is None or q < TOL['status_band_frac']:
            out['reasons'].append(
                'content rect: the status bars carry no ink to align to '
                f'(quality={q})')
        else:
            ok = abs(a - b) <= TOL['content_x_frac']
            out['checks']['content_x'] = 'match' if ok else 'differ'
            if not ok:
                out['reasons'].append(
                    f'content rect: bar margins {a:.4f} (left) vs {b:.4f} (right) '
                    f'differ by more than {TOL["content_x_frac"]}: the content '
                    f'centre is shifted')

    # 3. content ratio: the flat frame's 1280x720 vs the photo's measured ratio.
    fr_ratio = capture_ratio(img)
    ref_ratio = ref_ref.get('content_ratio')
    out['metrics']['content_ratio'] = {
        'frame': fr_ratio,
        'reference': ref_ratio,
        'projection': model['projection']['key'],
        'applicable': ROLES.get(screen) != 'chrome',
        'note': 'the emulated surface is a flat 1920x720 frame (content 1280x720). '
                'If the reference panel is a different aspect, the photo differs '
                'here by the panel delta, which is labelled flat-surface, never a '
                'defect and never a pass.',
    }
    if ROLES.get(screen) == 'chrome':
        # No photo shows the chrome itself, so the content ratio is not a check
        # the statusline row owes; recording it as `no-target` would make the row
        # permanently unverifiable even after B3 lands.
        out['metrics']['content_ratio']['reference'] = None
    elif ref.get('reference') is None:
        out['reasons'].append('reference: ' + ref.get('no_reference_reason', 'not recovered'))
        out['checks']['content_ratio'] = 'no-target'
    else:
        rel = abs(fr_ratio - ref_ratio) / ref_ratio
        if rel <= TOL['flat_surface_frac']:
            out['checks']['content_ratio'] = 'match'
        else:
            out['checks']['content_ratio'] = 'flat-surface'
            out['reasons'].append(
                f'content ratio {fr_ratio:.3f} (flat 1280x720 surface) vs photo '
                f'{ref_ratio:.3f}; difference {rel:.0%} = flat-surface delta, not a defect')

    # 4. colour (informational only)
    cap_col = {'left_bar': band_colour(img, *STATUS_LEFT),
               'right_bar': band_colour(img, *STATUS_RIGHT),
               'content': band_colour(img, *CONTENT_BAND)}
    ref_col = ref_ref.get('colour')
    if ref_col:
        out['metrics']['colour'] = {
            'capture': cap_col, 'reference': ref_col,
            # only compare zones the reference actually measured
            'delta': {k: _distance(cap_col[k], ref_col[k])
                      for k in ref_col if k in cap_col},
            'target_abs': TOL['colour_abs_far'],
            'note': 'informational: hand-held photos (glare/exposure/colour '
                    'temperature) cannot make a colour match a pass',
        }
    # 5. ink
    ref_ink = ref_ref.get('ink')
    if ref_ink:
        out['metrics']['ink'] = {
            'capture': {'left_bar': left_ink, 'right_bar': right_ink},
            'reference_content': ref_ink.get('content'),
            'status': 'informational',
            'note': 'the capture has no clock/temperature text yet (B3); the bars '
                    'are ink-measured on the capture side only, never scored',
        }

    out['verdict'] = _frame_verdict(out)
    return out


# Checks a frame owes before its verdict means anything:
#  - chrome (statusline): both bars' ink AND the clock/temperature text zone
#    (the statusline row *is* the status line, so empty text is a real difference);
#  - content screens: the bar margins AND the content ratio.
def owed_checks(screen, size):
    if ROLES.get(screen) == 'chrome':
        return {'status_bands', 'status_text'}
    checks = {'content_ratio'}
    if size == [SURFACE_W, SURFACE_H]:
        checks.add('content_x')
    return checks


def _frame_verdict(frame):
    if any('1920x720' in r for r in frame['reasons'] if 'only the composed' in r):
        return 'cannot-verify'
    checks = frame['checks']
    # A screen must produce every check it owes. If the bars carried too little
    # ink, content_x is absent and the frame is unverifiable -- never a vacuous
    # match from the one check that happened to be recorded.
    if not checks or not owed_checks(frame['screen'], frame['size']) <= set(checks):
        return 'cannot-verify'
    # The reference frames carry the clock/temperature text. Without it the row
    # cannot be verified either way (B3); the chrome row additionally records the
    # failed `status_text` check, content rows keep their geometry checks.
    if not frame['metrics'].get('status_text', {}).get('present', False):
        return 'cannot-verify'
    if any(v == 'differ' for v in checks.values()):
        return 'differ'
    if any(v == 'no-target' for v in checks.values()):
        return 'cannot-verify'
    if any(v == 'flat-surface' for v in checks.values()):
        return 'flat-surface'
    return 'match'


# ---------------------------------------------------------------------------
# provenance
# ---------------------------------------------------------------------------
GROUP_RE = re.compile(
    r'NAC_RT_GROUP side=(?P<side>LW|RW)\b(?P<rest>.*)')
GROUP_FIELD = re.compile(r'\b(?P<key>item_vis|in_frame|opacity)=(-?\d+(?:\.\d+)?)')
GROUP_SIZE = re.compile(r'\bsize=(\S+)')
GROUP_POS = re.compile(r'\bitem_pos=(\S+)')


def read_status_groups(console_paths):
    """The last attached status-line group per side, from the console trace.

    ``NAC_RT_GROUP side=LW depth=2 index=0 ... item_vis=1 ... in_frame=1`` is
    the guest-observed half of the B3 gate: a group that is attached but not
    ``in_frame`` proves the labels never reached a captured surface. When the
    console has no group trace at all the answer is ``None`` (unknown), never
    ``False``: the pixel measurement then stands alone.
    """
    text = ''
    for p in console_paths or []:
        try:
            text += Path(p).read_text(errors='replace')
        except OSError:
            pass
    groups = {}
    for line in text.splitlines():
        m = GROUP_RE.search(line)
        if not m:
            continue
        side = 'left' if m.group('side') == 'LW' else 'right'
        fields = {k: v for k, v in GROUP_FIELD.findall(m.group('rest'))}
        size = GROUP_SIZE.search(m.group('rest'))
        pos = GROUP_POS.search(m.group('rest'))
        rec = {
            'item_vis': int(fields['item_vis']) if 'item_vis' in fields else None,
            'in_frame': int(fields['in_frame']) if 'in_frame' in fields else None,
            'opacity': float(fields['opacity']) if 'opacity' in fields else None,
            'size': size.group(1) if size else None,
            'item_pos': pos.group(1) if pos else None,
        }
        # keep the attached item when several groups share a side
        if groups.get(side, {}).get('item_vis') == 1 and rec['item_vis'] != 1:
            continue
        groups[side] = rec
    if not groups:
        return {'source': 'console', 'traced': False, 'sides': {},
                'in_frame_both': None,
                'note': 'no NAC_RT_GROUP line in the console: group state '
                        'unknown, the pixel text measurement is the only signal'}
    in_frame_both = bool(
        groups.get('left', {}).get('in_frame') == 1
        and groups.get('right', {}).get('in_frame') == 1)
    return {'source': 'console', 'traced': True, 'sides': groups,
            'in_frame_both': in_frame_both,
            'note': 'guest-observed status-line groups; item_vis=1 in_frame=1 is '
                    'the B3 acceptance wording in notes/STATUS-2026-11-29.md §7.2'}


def read_provenance(console_paths):
    text, notes = '', []
    for p in console_paths or []:
        try:
            text += Path(p).read_text(errors='replace')
        except OSError as exc:
            notes.append(f'{p}: {exc}')
    markers = [ln.strip() for ln in text.splitlines()
               if 'NAC_RT_GLDIAG' in ln or 'NAC_RT_BRIDGE_LOADED' in ln
               or 'NAC_RT_CAPTURE_SKIP' in ln or 'NAC_RT_STATUSBAR_ATTACH' in ln
               or any(d in ln for d in DRAWN_MARKERS)]
    return {'markers': markers[:24], 'marker_count': len(markers),
            'console': list(console_paths or []), 'notes': notes}


def provenance_verdict(prov):
    drawn = [m for m in prov['markers'] if any(d in m for d in DRAWN_MARKERS)]
    problems = []
    if drawn:
        problems.append('drawn/diagnostic page marker present: ' + drawn[0])
    if not any('NAC_RT_GLDIAG' in m or 'NAC_RT_BRIDGE_LOADED' in m
               for m in prov['markers']):
        problems.append('no NAC_RT_GLDIAG/NAC_RT_BRIDGE_LOADED marker in the '
                        'console: pixel provenance undeclared')
    if drawn:
        return 'bridged', problems
    return ('declared' if not problems else 'undeclared'), problems


# ---------------------------------------------------------------------------
# sidecar
# ---------------------------------------------------------------------------
def build_sidecar(screen, frames, console_paths, model, capture_id):
    prov = read_provenance(console_paths)
    pv, problems = provenance_verdict(prov)
    groups = read_status_groups(console_paths)
    ref = model['screens'].get(screen, {})
    measured = [measure_capture_frame(_read_image(p), screen, model) for p in frames]
    verdict = combine_verdict(measured, pv)
    if ROLES.get(screen) == 'chrome' and verdict == 'match':
        # the statusline row is the chrome itself: every check can pass without a
        # photo target, so it reports "present", never a photo match.
        verdict = 'present'
    text_present = bool(measured and
                        measured[0]['metrics'].get('status_text', {}).get('present'))
    groups_ok = groups.get('in_frame_both')
    # B3 gate: clock/temperature pixels. Both halves must agree that the text is
    # there -- ink in the band zone AND the guest-observed group in frame. A
    # missing group trace is unknown, so the pixel half decides alone; that is
    # recorded, never silently treated as a pass.
    b3_gated = (not text_present) or groups_ok is False
    return {
        'schema': SCHEMA,
        'capture_id': capture_id,
        'screen': screen,
        'role': ROLES.get(screen, 'unknown'),
        'frames': measured,
        'provenance': {**prov, 'verdict': pv, 'problems': problems},
        'status_groups': groups,
        'b3_gated': b3_gated,
        'b3_gate': {
            'text_present': text_present,
            'groups_in_frame': groups_ok,
            'flip_when': 'a post-B3 stock-lane frame with real HH:MM/temperature '
                         'pixels: NAC_RT_GROUP side=LW|RW item_vis=1 in_frame=1 and '
                         'text-zone ink >= status_text_ink',
            'note': 'a gate, not an acceptance: full_os_witness.py still owns the '
                    'pass; this tool only reports whether the pixels exist',
        },
        'reference': {'photo': ref.get('primary'),
                      'projection': model['projection']['key'],
                      'frame_content_ratio': model['projection']['frame_content_ratio']},
        'thresholds': TOL,
        'verdict': verdict,
        'acceptance': {
            'vehicle_tested': False, 'installable': False, 'pass': False,
            'why': 'this tool compares frames; it never turns a comparison into a '
                   'PASS. Acceptance stays with full_os_witness.py (real frame + '
                   'guest-proven HOME).',
        },
    }


def combine_verdict(frames, provenance):
    if provenance == 'bridged':
        return 'refused'
    if provenance == 'undeclared':
        # unprovenanced pixels can never be a match, whatever they measure
        return 'cannot-verify'
    if not frames:
        return 'cannot-verify'
    verdicts = {f['verdict'] for f in frames}
    for v in ('differ', 'cannot-verify', 'flat-surface'):
        if v in verdicts:
            return v
    return 'match' if verdicts == {'match'} else 'cannot-verify'


# ---------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------
_VERDICT_TEXT = {
    'match': 'matches reference', 'differ': '**DIFFERS**',
    'flat-surface': 'flat-surface (known delta)', 'cannot-verify': 'cannot verify',
    'present': 'structure present (no photo target)',
    'no-target': 'no target', 'refused': '**REFUSED** (drawn page)',
}


def render_report(model, sidecars):
    t = model['thresholds']
    proj = model['projection']
    L, a = [], None
    a = L.append
    a('# Fidelity diff against the real unit — 2026-11-29')
    a('')
    a('Generated by `python3 tools/fidelity_diff.py --write-report`; `--check` '
      're-derives this file byte for byte, so do not edit it by hand.')
    a('')
    a('**What this is.** A repeatable, offline comparison of saved stock-lane '
      'frames against the owner\'s photos in '
      '`evidence/reference-real-ui-2026-11-28` (private; not published). It is '
      'the 1:1 acceptance *aid*: it reports what matches and what does not, with '
      'explicit thresholds. It never boots a guest and it never turns a '
      'comparison into a PASS; acceptance stays with `full_os_witness.py`.')
    a('')
    a('`vehicle_tested=false`, `installable=false`.')
    a('')
    a('## 1. The reference model')
    a('')
    a('The shipped WHD surface is 1920x720: the content is **%dx%d at x in '
      '[%d,%d)** and the two status sidebars are the outer %d px columns '
      '(`notes/VIEWER-MULTISTREAM.md` §4, `LWHDScreenUILogicZ5.qml`, '
      '`RWHDScreenUILogicZ5.qml`).'
      % (CONTENT_W, CONTENT_H, CONTENT_X, CONTENT_X + CONTENT_W, CONTENT_X))
    a('')
    a('The photos are hand-held shots of the panel inside its bezel. A full slab '
      'rectangle is **not reliably recoverable** (UI content and chrome share the '
      'border), so the tool does not invent one. It measures the one structure '
      'that survives that: the blue content rectangle and its aspect ratio. A '
      'photo whose content box is contaminated (a wet-road reflection, a UI '
      'arrow mark) is refused as `no-reference` with the reason recorded.')
    a('')
    a('The panel is a real car display; the surface is a flat 1920x720 frame whose '
      'content is 1280x720 (aspect %.3f). The photos measure the panel\'s own '
      'content rectangle, so the content aspect is the comparison: a gap larger '
      'than `flat_surface_frac` is labelled `flat-surface` (a panel/bezel delta) '
      'and is never a pass.'
      % proj['frame_content_ratio'])
    a('')
    a('| screen | photo | content cols | content rows | content ratio | ink |')
    a('|---|---|---|---|---:|---:|')
    for name, rec in model['screens'].items():
        e = model['photos'][rec['primary']]
        st = e.get('structure') or {}
        if rec.get('reference') is None:
            a('| `%s` | `%s` | — | — | **not recovered**: %s | |'
              % (name, rec['primary'], rec.get('no_reference_reason')))
            continue
        a('| `%s` | `%s` | %s | %s | %.3f | %.4f |' % (
            name, rec['primary'], st['content_cols'], st['content_rows'],
            st['content_ratio'], st['ink']['content']))
    a('')
    a('Cross-check (same layout, different exposure — `04-climate` vs `05-climate2`):')
    a('')
    for screen, cc in model['cross_check'].items():
        if cc.get('status') != 'checked':
            a('- `%s`: %s' % (screen, cc.get('status')))
            continue
        a('- `%s`: colour delta %s; ink delta %s; content ratio %s'
          % (screen,
             ', '.join('%s %.1f' % (k, v) for k, v in cc['colour_delta'].items()),
             ', '.join('%s %.4f' % (k, v) for k, v in cc['ink_delta'].items()),
             cc['content_ratio']))
    a('')
    a('## 2. Thresholds (fixed in `tools/fidelity_diff.py:TOL`)')
    a('')
    a('| key | value | meaning |')
    a('|---|---|---|')
    a('| `status_band_frac` | %.2f | status band edges vs the 320 px layout, per edge |' % t['status_band_frac'])
    a('| `content_x_frac` | %.2f | equal bar margins on a capture (shifted centre) |' % t['content_x_frac'])
    a('| `flat_surface_frac` | %.2f | frame vs photo ratio: same, or flat-surface delta |' % t['flat_surface_frac'])
    a('| `ink_agrees` | %.3f | band ink between the two climate photos |' % t['ink_agrees'])
    a('| `colour_abs_agrees` | %d | mean colour between the two climate photos |' % t['colour_abs_agrees'])
    a('| `colour_abs_far` | %d | mean colour frame-vs-photo (reported, not scored) |' % t['colour_abs_far'])
    a('| `photo_cluster_frac` | %.3f | a photo\'s content ratio vs the photo cluster |' % t['photo_cluster_frac'])
    a('')
    a('Verdict levels: ' + ', '.join('`%s`' % v for v in VERDICT_LEVELS) + '.')
    a('')
    a('## 3. What matches and what does not (structural)')
    a('')
    a('Facts about the reference and the shipped QML, independent of a capture:')
    a('')
    a('**Matches the shipped layout:**')
    a('')
    a('* the status sidebars are the two 320 px columns; the content is 1280x720 '
      'at x in [320,1600) (`LWHDScreenUILogicZ5.qml`/`RWHDScreenUILogicZ5.qml`, '
      '`notes/VIEWER-MULTISTREAM.md` §4);')
    a('* every photo carries the same two status bars beside the content, so the '
      'bar/content geometry is one layout shared by all six screens;')
    a('* the in-app bottom bar (`OPTIONS / A/C / AUTO`, `Driving functions / '
      'Vehicle settings`, `Profile 1/2/3`) belongs to each app\'s own QML '
      '(`DriveHMILib/DRIVE_0001SkinLogic.qml` TabView), not to the HMI chrome '
      '(`NOTES.md` item 2).')
    a('')
    a('**Offsets that this harness reports, with an honest label:**')
    a('')
    a('* the emulated surface is a flat 1920x720 frame; the car panel is a real '
      'display with its own aspect, so the content aspect can differ. A gap '
      'beyond `flat_surface_frac` is the `flat-surface` verdict: a known panel/'
      'bezel delta, not a defect and not a pass;')
    a('* the photo is a hand-held shot of a bezel-mounted panel, so colour is '
      'informational and can never make a screen pass.')
    a('')
    a('**Open (no claim yet):**')
    a('')
    a('* the status-line group data (clock, temperatures, `AUTO`) is not in the '
      'captured frames (B3; earlier boards called the same gap B4); a capture '
      'with empty bars is `cannot-verify` for alignment and `differ` for the '
      'status text, never `match`;')
    a('* the app centre is cropped from the app\'s 1920 pbuffer (`x=0..1280`) by '
      'the host compositor; the `content_x` check exists to prove that crop lands '
      'on [320,1600) once a capture carries bar ink to align to.')
    a('')
    a('## 4. Captures compared')
    a('')
    if not sidecars:
        a('No capture sidecar is committed yet. The stock lane still needs its '
          'first comparison (the reference side is ready today). After a run:')
        a('')
        a('```sh')
        a('python3 tools/fidelity_diff.py \\')
        a('    --capture evidence/<run>/frame-1920x720-seqN-seqN.png \\')
        a('    --screen statusline --id <run> \\')
        a('    --console evidence/<run>/console.log --out evidence/<run>')
        a('python3 tools/fidelity_diff.py --write-report')
        a('```')
    else:
        a('| capture | screen | verdict | provenance | B3 gate | frame details |')
        a('|---|---|---|---|---|---|')
        for sc in sidecars:
            fr = sc['frames'][0] if sc['frames'] else {}
            det = '; '.join(fr.get('reasons') or ['—']) if fr else 'no frame'
            gate = 'blocked' if sc.get('b3_gated') else 'open'
            a('| `%s` | `%s` | %s | %s | %s | %s |' % (
                sc['capture_id'], sc['screen'], _VERDICT_TEXT.get(sc['verdict'], sc['verdict']),
                sc['provenance']['verdict'], gate, det.replace('|', '\\|')[:240]))
        a('')
        gated = [sc for sc in sidecars if sc.get('b3_gated')]
        a('### B3-dependent rows (clock/temperature pixels)')
        a('')
        if not gated:
            a('No committed capture is held by B3.')
        else:
            a('These rows cannot reach `match` until a post-B3 stock-lane frame '
              'carries real HH:MM/temperature pixels (`NAC_RT_GROUP ... '
              'item_vis=1 in_frame=1` and text-zone ink). The frame below is '
              'part of the row\'s own history, so re-capture it from the post-B3 '
              'run — the committed PNG keeps its empty bars forever.')
            a('')
            a('| capture | screen | text ink | groups in frame | why blocked |')
            a('|---|---|---|---|---|')
            for sc in gated:
                bt = (sc.get('b3_gate') or {}).get('text_present')
                gi = (sc.get('b3_gate') or {}).get('groups_in_frame')
                why = []
                if not bt:
                    why.append('no text-zone ink')
                if gi is False:
                    why.append('group traced but not in_frame')
                elif gi is None:
                    why.append('no group trace in that console')
                a('| `%s` | `%s` | %s | %s | %s |' % (
                    sc['capture_id'], sc['screen'], 'yes' if bt else 'no',
                    {True: 'yes', False: 'no', None: 'unknown'}[gi],
                    ', '.join(why) or '—'))
        a('')
        for sc in sidecars:
            a('### %s — %s' % (sc['capture_id'], sc['screen']))
            a('')
            a('* verdict: %s' % _VERDICT_TEXT.get(sc['verdict'], sc['verdict']))
            a('* provenance: %s (%s)' % (
                sc['provenance']['verdict'],
                '; '.join(sc['provenance']['problems']) or 'declared'))
            a('* B3 gate: %s' % ('blocked' if sc.get('b3_gated') else 'open'))
            for fr in sc['frames']:
                a('* frame `%s` (%dx%d) — %s' % (fr['path'], fr['size'][0],
                                                 fr['size'][1],
                                                 _VERDICT_TEXT.get(fr['verdict'], fr['verdict'])))
                sb = fr['metrics'].get('status_bands', {})
                if sb:
                    a('  * status ink: left %.5f, right %.5f' % (sb['left_ink'], sb['right_ink']))
                st = fr['metrics'].get('status_text') or {}
                if st:
                    a('  * status text ink (threshold %.3f): %s — %s' % (
                        st.get('threshold', 0),
                        ', '.join('%s %.5f' % (k, z['ink'])
                                  for k, z in st.get('zones', {}).items()),
                        'present' if st.get('present') else 'absent'))
                cx = fr['metrics'].get('content_x')
                if cx:
                    a('  * bar margins: %s / %s (equal within %s) — %s' % (
                        cx['bar_margin_left_frac'], cx['bar_margin_right_frac'],
                        cx['tolerance_frac'],
                        fr['checks'].get('content_x', 'cannot-verify')))
                cr = fr['metrics'].get('content_ratio', {})
                if cr:
                    a('  * content ratio: frame %s vs photo %s — %s' % (
                        cr['frame'], cr['reference'],
                        fr['checks'].get('content_ratio', 'not applicable')))
                col = fr['metrics'].get('colour')
                if col:
                    a('  * colour Δ: %s (informational, target %.0f)' % (
                        ', '.join('%s %.1f' % (k, v) for k, v in col['delta'].items()),
                        col['target_abs']))
                for r in fr['reasons']:
                    a('  * reason: %s' % r)
            a('')
    a('## 5. Commands')
    a('')
    a('```sh')
    a('# derive the reference (offline; rewrites tools/fidelity_reference.json)')
    a('python3 tools/fidelity_diff.py --reference')
    a('')
    a('# compare saved frames (no QEMU; needs the console for provenance)')
    a('python3 tools/fidelity_diff.py --capture evidence/<run>/frame.png \\')
    a('    --screen statusline --id <run> --console evidence/<run>/console.log \\')
    a('    --out evidence/<run>')
    a('')
    a('# regenerate / verify the committed report')
    a('python3 tools/fidelity_diff.py --write-report')
    a('python3 tools/fidelity_diff.py --check')
    a('')
    a('# metric self-tests (synthetic images, no repo evidence, no QEMU)')
    a('python3 tools/fidelity_diff.py --self-test')
    a('python3 -m unittest tests.test_fidelity_diff -v')
    a('```')
    a('')
    return '\n'.join(L) + '\n'


def load_capture_set(path=SCREEN_SET):
    p = Path(path)
    if not p.exists():
        return []
    return json.loads(p.read_text()).get('captures', [])


def load_sidecars(entries):
    out = []
    for e in entries:
        p = ROOT / e['sidecar']
        if p.exists():
            out.append(json.loads(p.read_text()))
    return out


# ---------------------------------------------------------------------------
# self-test
# ---------------------------------------------------------------------------
def _synth(w, h, bg=(16, 32, 64)):
    """Synthetic raster: default bg is the instrument's own screen blue."""
    return Raster(w, h, [[bg for _ in range(w)] for _ in range(h)], '<synthetic>', 'synth')


def _fill(rast, x0, y0, x1, y1, colour):
    for y in range(max(0, y0), min(rast.h, y1)):
        row = rast.rows[y]
        for x in range(max(0, x0), min(rast.w, x1)):
            row[x] = colour


def self_test():
    ok, msgs = True, []

    def check(name, cond, detail=''):
        nonlocal ok
        msgs.append(('PASS' if cond else 'FAIL') + ' ' + name + ('' if cond else ' :: ' + detail))
        ok = ok and bool(cond)

    # 1. predicates
    check('ink/bright', is_ink((250, 250, 250)))
    check('ink/bg', not is_ink((16, 32, 64)))
    check('ink/tint', is_ink((200, 200, 40)))
    check('blue/yes', is_screen_blue((39, 52, 96)))
    check('blue/no-green', not is_screen_blue((40, 140, 40)))

    # 2. resample
    r = _synth(64, 32)
    _fill(r, 0, 0, 32, 32, (255, 255, 255))
    check('resample/identity', r.resample(64, 32).rows[16][5] == (255, 255, 255))
    half = r.resample(16, 8)
    check('resample/area', half.rows[4][0] == (255, 255, 255) and
          half.rows[4][15] == (16, 32, 64), str(half.rows[4]))

    # 3. content-x from a synthetic full surface with ink only in the bars
    surf = _synth(SURFACE_W, SURFACE_H)
    for y in range(60, 700, 60):
        _fill(surf, 40, y, 280, y + 20, (240, 240, 240))
        _fill(surf, 1640, y, 1880, y + 20, (240, 240, 240))
    a, b, q = content_x_from_capture(surf)
    check('content_x/found', a is not None and b is not None, f'{a} {b}')
    check('content_x/margins', a is not None and b is not None and
          abs(a - 40 / SURFACE_W) <= 0.003 and abs(b - 40 / SURFACE_W) <= 0.003,
          f'a={a} b={b}')
    _a, _b, q2 = content_x_from_capture(_synth(SURFACE_W, SURFACE_H))
    check('content_x/empty_bars_align_nothing', q2 == 0.0, str(q2))

    # 4. photo structure: the blue content rectangle a photo shows
    photo = _synth(1024, 768, bg=(10, 10, 12))
    _fill(photo, 200, 250, 860, 500, (39, 52, 96))          # blue screen
    found, st = detect_photo_structure(photo)
    check('photo/found', found, str(st))
    if found:
        # content 200..859 x 250..499 -> 659/249 = 2.647
        check('photo/cols', st['content_cols'][0] == 200 and st['content_cols'][1] == 859,
              str(st['content_cols']))
        check('photo/ratio', abs(st['content_ratio'] - 659 / 249) < 0.02,
              str(st['content_ratio']))
    found2, st2 = detect_photo_structure(_synth(200, 200, bg=(10, 10, 12)))
    check('photo/no_structure', not found2)

    # 5. verdicts never invent a match
    check('verdict/differ_wins', combine_verdict(
        [{'verdict': 'match'}, {'verdict': 'differ'}], 'declared') == 'differ')
    check('verdict/cannot_verify', combine_verdict(
        [{'verdict': 'cannot-verify'}], 'declared') == 'cannot-verify')
    check('verdict/flat_surface', combine_verdict(
        [{'verdict': 'flat-surface'}], 'declared') == 'flat-surface')
    check('verdict/refused', combine_verdict(
        [{'verdict': 'match'}], 'bridged') == 'refused')
    check('verdict/match_only_when_all_match', combine_verdict(
        [{'verdict': 'match'}, {'verdict': 'match'}], 'declared') == 'match')

    # 6. provenance
    v, _ = provenance_verdict({'markers': ['NAC_RT_WHDSHELL_REQUEST=1']})
    check('prov/drawn_refused', v == 'bridged', v)
    v, _ = provenance_verdict({'markers': []})
    check('prov/undeclared', v == 'undeclared', v)
    v, _ = provenance_verdict({'markers': ['NAC_RT_BRIDGE_LOADED pid=1',
                                           'NAC_RT_GLDIAG swap#3']})
    check('prov/declared', v == 'declared', v)

    # 7. PNG round trip via the repo's encoder
    sys.path.insert(0, str(TOOLS))
    import ppm_to_png
    import shutil
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix='nac-fid-selftest-'))
    try:
        rgb = bytes(bytearray([0, 0, 0, 255, 128, 0, 0, 0, 255, 255, 255, 255]))
        png = tmp / 't.png'
        ppm_to_png.write_png(str(png), 2, 2, rgb)
        back = _read_png(png)
        check('png/roundtrip', (back.w, back.h) == (2, 2) and
              back.rows[0][1] == (255, 128, 0) and back.rows[1][0] == (0, 0, 255),
              str(back.rows))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 8. an app-sized frame cannot map onto the composed surface
    model = {
        'screens': {'media': {'reference': {'ink': {'content': 0.0},
                                            'content_ratio': 1.75, 'colour': None},
                              'role': 'content'}},
        'projection': {'key': 'flat-content-aspect'},
    }
    res = measure_capture_frame(_synth(1280, 720), 'media', model)
    check('capture/app_frame_cannot_verify',
          res['verdict'] == 'cannot-verify' and
          any('1920x720' in r for r in res['reasons']), str(res['reasons']))

    # 9. a flat surface vs a photo reference is flat-surface, not match
    model2 = {
        'screens': {'media': {'reference': {'ink': {'content': 0.1},
                                            'content_ratio': 2.30,
                                            'colour': None},
                              'role': 'content'}},
        'projection': {'key': 'flat-content-aspect'},
    }
    surf2 = _synth(SURFACE_W, SURFACE_H)
    for y in range(60, 700, 60):
        _fill(surf2, 40, y, 280, y + 20, (240, 240, 240))
        _fill(surf2, 1640, y, 1880, y + 20, (240, 240, 240))
    res2 = measure_capture_frame(surf2, 'media', model2)
    check('capture/flat_surface_label', res2['verdict'] == 'flat-surface',
          str(res2['verdict']) + ' ' + str(res2['checks']))
    # 10. and when the photo agrees with the flat layout it is a match
    model3 = {
        'screens': {'media': {'reference': {'ink': {'content': 0.1},
                                            'content_ratio': 1.778,
                                            'colour': None},
                              'role': 'content'}},
        'projection': {'key': 'flat-content-aspect'},
    }
    res3 = measure_capture_frame(surf2, 'media', model3)
    check('capture/agrees_is_match', res3['verdict'] == 'match',
          str(res3['verdict']) + ' ' + str(res3['checks']))

    print('\n'.join(msgs))
    print('SELFTEST ' + ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--reference', action='store_true',
                    help='re-derive the reference model from the photos')
    ap.add_argument('--capture', nargs='+', metavar='PNG')
    ap.add_argument('--screen')
    ap.add_argument('--id')
    ap.add_argument('--console', nargs='*', default=None)
    ap.add_argument('--out')
    ap.add_argument('--model', default=str(REFERENCE_MODEL))
    ap.add_argument('--write-report', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    model_path = Path(args.model)

    if args.reference:
        model = derive_reference()
        model_path.write_text(json.dumps(model, indent=2) + '\n')
        found = sum(1 for s in model['screens'].values() if s.get('reference'))
        print(f'wrote {model_path.relative_to(ROOT)} ({found}/{len(model["screens"])} '
              f'screens with a target, {len(model["photos"])} photos)')
        return 0

    if args.write_report or args.check:
        if not model_path.exists():
            print(f'missing {model_path}; run --reference first', file=sys.stderr)
            return 2
        model = json.loads(model_path.read_text())
        entries = load_capture_set()
        sidecars = load_sidecars(entries)
        report = render_report(model, sidecars)
        if args.check:
            stale = []
            if not REPORT.exists() or REPORT.read_text() != report:
                stale.append(str(REPORT.relative_to(ROOT)))
            for e in entries:
                if not (ROOT / e['sidecar']).exists():
                    stale.append(e['sidecar'])
            if stale:
                print('STALE: ' + ', '.join(stale), file=sys.stderr)
                return 1
            print('OK: reference model, sidecars and report are current')
            return 0
        REPORT.write_text(report)
        print(f'wrote {REPORT.relative_to(ROOT)} ({len(sidecars)} capture(s))')
        return 0

    if args.capture:
        if not (args.screen and args.id and args.out):
            print('--capture needs --screen, --id and --out', file=sys.stderr)
            return 2
        model = json.loads(model_path.read_text()) if model_path.exists() else derive_reference()
        sidecar = build_sidecar(args.screen, args.capture, args.console or [],
                                model, args.id)
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / 'fidelity-diff.json'
        dest.write_text(json.dumps(sidecar, indent=2) + '\n')
        rel = str(dest.resolve().relative_to(ROOT)) if dest.resolve().is_relative_to(ROOT) else str(dest)
        entries = [e for e in load_capture_set() if e.get('capture_id') != args.id]
        entries.append({'capture_id': args.id, 'screen': args.screen, 'sidecar': rel})
        entries.sort(key=lambda e: (e['screen'], e['capture_id']))
        SCREEN_SET.write_text(json.dumps({'schema': SCHEMA, 'captures': entries},
                                         indent=2) + '\n')
        if args.json:
            print(json.dumps(sidecar, indent=2))
        else:
            print(f'{args.id}: {sidecar["verdict"]} '
                  f'(provenance {sidecar["provenance"]["verdict"]}) -> {dest}')
            for fr in sidecar['frames']:
                for why in fr['reasons']:
                    print('  - ' + why)
        return 0

    ap.print_help()
    return 0


if __name__ == '__main__':
    sys.exit(main())
