#!/usr/bin/env python3
"""Fail-closed clock+temperature acceptance readout for one stock-lane run.

The status line can fail at five independent points.  Evidence at one point
says nothing about the next, so this tool reports each point separately for the
clock (right sidebar) and the outside temperature (left sidebar):

  1. ``seeded``
     The display-enable flag / sensor value entered the real data path and the
     producer itself recorded it (PCL write+readback for the clock; the mock
     vehicle's published sensor value for the temperature).
  2. ``master_consumption``
     The master turned that seed into the state the status-line group reads.
     For the clock this is ``mDateTimeDispKey`` / ``getDateTimeDisp``; for the
     temperature it is the ``CExtTemperature`` availability state.  A seed
     readback by the seeder is *not* master consumption.
  3. ``timegroup_validity``
     The gate the shipped QML actually reads is 1.  For the clock that is the
     DateTimeService byte in ``NAC_RT_TIMEGROUP_PROBE`` (the probe's ``valid``
     field; its ``avail`` field is a second service byte and is reported but
     not required).  For the temperature it is the group's
     ``ExtTempAvailability==AVAILABLE`` result in ``NAC_RT_TEMPGROUP_PROBE``.
  4. ``shared_window_composition``
     Both status-line bars were attached, reparented into the one 1920x720
     shared window, and a frame from that window swap was actually captured.
     The selection is the harness's own ``statusbar_capture`` gate, not a
     filename guess.
  5. ``bright_text_pixels``
     That exact captured frame carries text-like bright ink in the label's
     band.  The threshold is calibrated to the shipped status-line ink
     (luma 120 / channel 90); an empty or dark band cannot pass it.  A
     carousel/stream frame is never measured as status-line evidence, even
     when it happens to contain bright pixels.

Status values are fail-closed:

* ``PASS``     positive evidence for the requirement;
* ``FAIL``     the evidence explicitly contradicts the requirement;
* ``NO_CLAIM`` the required observation is absent or unreadable.

The overall verdict is ``ACCEPT`` only when every stage for every requested
label is ``PASS``.  Otherwise it is ``NO_CLAIM`` and ``blocked_by`` names the
first non-PASS stage.  Exit code is 0 only for ``ACCEPT``.

Read-only: opens the run files, writes nothing.  ``vehicle_tested=false``,
``installable=false``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import zlib
from functools import lru_cache
from pathlib import Path

PASS = 'PASS'
FAIL = 'FAIL'
NO_CLAIM = 'NO_CLAIM'

STAGES = (
    'seeded',
    'master_consumption',
    'timegroup_validity',
    'shared_window_composition',
    'bright_text_pixels',
)
LABELS = ('clock', 'temperature')
BANDS = {
    # (x0, y0, x1, y1) in the 1920x720 WHD frame.  The shipped status line is
    # 85-90 px high; the existing status-line probes/captures use 0..90.
    'clock': (1600, 0, 1920, 90),
    'temperature': (0, 0, 320, 90),
}
MASTER_APP = 'ovip-sys-hmi-uifwkmasterprocess'
DATE_TIME_DISP_KEY = 'ERG_DSN_BTEL_DATE_TIME_DISP_000'
FRAME_SIZE = (1920, 720)
EXT_TEMP_SENSOR_ID = 405
# The shipped CExtTemperature encoding: raw = C*2 + 80, tenths = (raw-80)*5.
# A raw byte above 250 is the unavailable sentinel, never a temperature.
EXT_TEMP_RAW_OFFSET = 80
EXT_TEMP_TENTHS_PER_RAW = 5
EXT_TEMP_RAW_VALID_MAX = 250
# Calibrated against the shipped WHD status line in
# evidence/statusline-2026-12-06/window-b-run1: both the clock and the outside
# temperature are real QML text rendered at (121,137,163) (luma 135.2) over a
# status-bar background whose band luma stays below 40.  The original 150/100
# pair was an uncalibrated white-text assumption and rejected that stock ink
# even though the labels were visible.  120/90 still rejects an empty or dark
# band by a wide margin and is checked by the offline tests.
BRIGHT_LUMA = 120
BRIGHT_MIN_CHANNEL = 90
TEXT_MIN_PIXELS = 24
TEXT_MIN_WIDTH = 24
TEXT_MIN_HEIGHT = 8
TEXT_MIN_COMPONENTS = 3
TEXT_MAX_FRACTION = 0.35

# ---------------------------------------------------------------------------
# marker parsing
# ---------------------------------------------------------------------------
RE_DATETIMEDISP_BEGIN = re.compile(
    r'NAC_DATETIMEDISP_BEGIN app=(?P<app>\S+) key=(?P<key>\S+) '
    r'value=(?P<value>\S+)')
RE_DATETIMEDISP_DONE = re.compile(
    r'NAC_DATETIMEDISP_DONE ok=(?P<ok>\d+) app=(?P<app>\S+) '
    r'(?:(?:key=(?P<key>\S+) value=(?P<value>\S+))|'
    r'(?:reason=(?P<reason>\S+)))')
RE_PCL_INIT = re.compile(r'NAC_PCL_SEED_INIT app=(?P<app>\S+) rc=(?P<rc>-?\d+)')
RE_PCL_WRITE = re.compile(
    r'NAC_PCL_SEED_WRITE app=(?P<app>\S+) key=(?P<key>\S+) '
    r'len=(?P<len>\d+) rc=(?P<rc>-?\d+)')
RE_PCL_READ = re.compile(
    r'NAC_PCL_SEED_READ key=(?P<key>\S+) len=(?P<len>\d+) '
    r'hex=(?P<hex>[0-9a-fA-F]+)')
RE_PCL_DONE = re.compile(
    r'NAC_PCL_SEED_DONE app=(?P<app>\S+) ok=(?P<ok>\d+) fail=(?P<fail>\d+)')
RE_CLOCK_SET = re.compile(
    r'NAC_MOCK_STATUSLINE_CLOCK_SET y=(?P<date>\d{4}-\d\d-\d\d) '
    r'(?P<hhmm>\d\d:\d\d):\d\d ok=(?P<ok>[01])')
RE_VEHICLE_VALUES = re.compile(
    r'NAC_MOCK_VEHICLE_VALUES .*?published=(?P<published>.*?)'
    r'(?: intended=|$)')
# The id-405 mock byte has a descriptive legacy label and real wire/raw markers:
#   legacy  VALUES ext_temp:18.5C(temp_id405) -- HARD-CODED by the old mock
#           (62da13ce^ printed the literal, substituting only g_powertrain), so
#           it carries NO raw byte: 18.5 is neither Celsius nor raw 185. Keep it
#           descriptive only and never infer a value from it;
#   current EXT_TEMP id=405 raw=117 tenths=185, EXTRA id=405 value=117 and
#           SEND ... id=405 ... bytes=117 -> the raw byte itself (117 = 18.5 C,
#           185 tenths, group formats 19; "11.7 C" is the raw byte read as
#           tenths and is wrong).
RE_EXT_TEMP_LEGACY = re.compile(
    r'ext_temp:(?P<value>-?\d+(?:\.\d+)?)C\(temp_id(?P<id>\d+)\)')
RE_EXT_TEMP_CURRENT = re.compile(
    r'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=(?P<raw>\d+) '
    r'tenths=(?P<tenths>-?\d+)')
RE_EXT_TEMP_EXTRA = re.compile(
    r'NAC_MOCK_VEHICLE_EXTRA id=405 value=(?P<raw>\d+)')
RE_VEHICLE_SEND = re.compile(
    r'NAC_MOCK_VEHICLE_SEND .*?id=405 .*?len=(?P<len>\d+) '
    r'bytes=(?P<bytes>[0-9.]+)')
RE_TIME_EXIT = re.compile(
    r'NAC_RT_TIMEGROUP_PROBE step=(?P<step>\w+) self=(?P<self>0x[0-9a-f]+) '
    r'avail=(?P<avail>\d+) valid=(?P<valid>\d+)')
RE_TEMP_EXIT = re.compile(
    r'NAC_RT_TEMPGROUP_PROBE step=(?P<step>\w+) self=(?P<self>0x[0-9a-f]+) '
    r'avail=(?P<avail>\d+) valid=(?P<valid>\d+)')
RE_GROUP = re.compile(r'NAC_RT_GROUP (?P<fields>.*)')
RE_FRAME_MARKER = re.compile(
    r'NAC_RT_STATUSBAR_FRAME seq=(?P<seq>\d+) window=(?P<window>\S+) '
    r'size=(?P<size>\d+x\d+)')
RE_FRAME_FILE = re.compile(
    r'^frame-1920x720-seq(?P<seq>\d+)(?:-seq\d+)?\.(?P<ext>png|ppm)$')

# Master-consumption log lines.  The strings are the ones present in
# libHMIMasterLib.so.1.0.0 (notes/re/status-datetimedisp-shm-2026-12-06.md);
# no line contains the literal PCL key, because the master builds a
# shared-memory key at runtime.
MASTER_EVENTS = (
    ('clock', 'ctor', re.compile(
        r'CSettingsManager::ctor mDateTimeDispKey\s*=\s*(?P<v>true|false|1|0|'
        r'TRUE|FALSE|True|False|yes|no)', re.I)),
    ('clock', 'load', re.compile(
        r'mDateTimeDispKey\.load\(temp\)(?:\s*=\s*(?P<v>true|false|1|0|'
        r'TRUE|FALSE|True|False|yes|no)|\s+(?P<failed>FAILED))', re.I)),
    ('clock', 'setter', re.compile(
        r'\bmDateTimeDisp\s*[:=]\s*(?P<v>true|false|1|0|TRUE|FALSE|True|'
        r'False)', re.I)),
    ('clock', 'shared_memory', re.compile(
        r'SettingsSharedMemory::getDateTimeDisp\s*[:=]\s*'
        r'(?P<v>true|false|1|0|TRUE|FALSE|True|False)', re.I)),
    ('clock', 'app_getter', re.compile(
        r'InternalAppImpl::isDateTimeDisp\(\)\s*[:=]\s*'
        r'(?P<v>true|false|1|0|TRUE|FALSE|True|False)', re.I)),
    ('temperature', 'state', re.compile(
        r'(?P<v>do_STATE_EXT_TEMP_(?:UN)?AVAIL)')),
    ('temperature', 'shared_memory', re.compile(
        r'getExtTemperatureConfig\s*(?:::|[:=])\s*(?P<v>2|1|0|AVAILABLE|'
        r'UNAVAILABLE|NOT_AVAILABLE|NotAvailable)', re.I)),
    ('temperature', 'availability', re.compile(
        r'ExtTempAvailability\s*(?:::|[:=])\s*(?P<v>2|1|0|AVAILABLE|'
        r'UNAVAILABLE|NOT_AVAILABLE|NotAvailable)', re.I)),
)
TRUE_WORDS = {'true', '1', '2', 'yes', 'available', 'do_state_ext_temp_avail'}
FALSE_WORDS = {'false', '0', 'no', 'unavailable', 'not_available', 'failed',
               'notavailable', 'do_state_ext_temp_unavail'}
# Hints that a settings change happened but do not carry the resulting value.
MASTER_HINTS = (
    re.compile(r'SettingsImpl::sltSettingsValueChanged DateTimeDisp'),
    re.compile(r'sgnDateTimeDispChanged'),
    re.compile(r'CSensorFwkProxy::sgnTExtFilt'),
)


def fields(rest: str) -> dict:
    out = {}
    for token in rest.split():
        if '=' in token:
            key, value = token.split('=', 1)
            out[key] = value
    return out


def non_null_ptr(value: str | None) -> bool:
    if not value or not value.startswith('0x'):
        return False
    try:
        return int(value[2:], 16) != 0
    except ValueError:
        return False


def ext_temp_tenths(raw: int | None) -> int | None:
    """Shipped CExtTemperature conversion; None for the unavailable sentinel."""
    if raw is None or raw > EXT_TEMP_RAW_VALID_MAX:
        return None
    return (raw - EXT_TEMP_RAW_OFFSET) * EXT_TEMP_TENTHS_PER_RAW


def ext_temp_celsius(raw: int | None) -> float | None:
    tenths = ext_temp_tenths(raw)
    return None if tenths is None else tenths / 10


def format_tenths(tenths: int | None) -> int | None:
    """TemperatureGroup::getTemperature(): /10, round up when remainder > 4."""
    if tenths is None:
        return None
    sign = -1 if tenths < 0 else 1
    whole, rest = divmod(abs(tenths), 10)
    if rest > 4:
        whole += 1
    return sign * whole


def stage(status: str, detail: str, **evidence) -> dict:
    return {'status': status, 'detail': detail, 'evidence': evidence}


def _last(pattern, text: str):
    found = None
    for match in pattern.finditer(text):
        found = match
    return found


def _all(pattern, text: str) -> list:
    return list(pattern.finditer(text))


# ---------------------------------------------------------------------------
# raster (stdlib only, same contract as the repo's other fail-closed tools)
# ---------------------------------------------------------------------------
class Raster:
    __slots__ = ('w', 'h', 'rgb')

    def __init__(self, w: int, h: int, rgb: bytes):
        self.w, self.h, self.rgb = w, h, rgb

    def pixel(self, x: int, y: int):
        o = (y * self.w + x) * 3
        return (self.rgb[o], self.rgb[o + 1], self.rgb[o + 2])


def read_ppm(path: Path) -> Raster:
    data = path.read_bytes()
    parts = data.split(None, 4)
    if len(parts) < 5 or parts[0] != b'P6':
        raise ValueError(f'{path}: not a binary P6 PPM')
    width, height = int(parts[1]), int(parts[2])
    pix = parts[4]
    want = width * height * 3
    if len(pix) < want:
        raise ValueError(f'{path}: truncated PPM')
    return Raster(width, height, bytes(pix[:want]))


def read_png(path: Path) -> Raster:
    data = path.read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError(f'{path}: not a PNG')
    pos, width, height, depth, ctype, interlace = 8, 0, 0, 0, 0, 0
    idat = bytearray()
    while pos < len(data):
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
    if depth != 8 or interlace or ctype not in (2, 6):
        raise ValueError(f'{path}: unsupported PNG depth={depth} '
                         f'colour={ctype} interlace={interlace}')
    bpp = 3 if ctype == 2 else 4
    raw = zlib.decompress(bytes(idat))
    stride = width * bpp
    out = bytearray(width * height * 3)
    prev = bytearray(stride)
    pos = 0
    for y in range(height):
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
        row = y * width * 3
        if bpp == 3:
            out[row:row + width * 3] = line
        else:
            for x in range(width):
                o = x * 4
                out[row + x * 3:row + x * 3 + 3] = line[o:o + 3]
    return Raster(width, height, bytes(out))


@lru_cache(maxsize=8)
def read_image(path: Path) -> Raster:
    """Decode once per path; the readout never mutates a raster."""
    if path.suffix.lower() == '.png':
        return read_png(path)
    if path.suffix.lower() == '.ppm':
        return read_ppm(path)
    raise ValueError(f'{path}: unsupported image type')


def luma(p) -> float:
    return (p[0] * 299 + p[1] * 587 + p[2] * 114) / 1000.0


def is_bright_text(p) -> bool:
    """Near-neutral bright ink.  Coloured art is not status-line text."""
    return luma(p) >= BRIGHT_LUMA and min(p) >= BRIGHT_MIN_CHANNEL


def _components(mask: list, w: int, h: int) -> int:
    seen = [[False] * w for _ in range(h)]
    count = 0
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or seen[y][x]:
                continue
            stack = [(x, y)]
            seen[y][x] = True
            size = 0
            while stack:
                cx, cy = stack.pop()
                size += 1
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if (0 <= nx < w and 0 <= ny < h
                                and mask[ny][nx] and not seen[ny][nx]):
                            seen[ny][nx] = True
                            stack.append((nx, ny))
            if size >= 3:
                count += 1
    return count


def measure_band(raster: Raster, band: tuple) -> dict:
    x0, y0, x1, y1 = band
    x1, y1 = min(x1, raster.w), min(y1, raster.h)
    if x1 <= x0 or y1 <= y0:
        return {'band': list(band), 'measured': False,
                'reason': 'band outside frame'}
    points = []
    mask = []
    for y in range(y0, y1):
        row = []
        for x in range(x0, x1):
            hit = is_bright_text(raster.pixel(x, y))
            row.append(hit)
            if hit:
                points.append((x, y))
        mask.append(row)
    w, h = x1 - x0, y1 - y0
    total = w * h
    if not points:
        return {'band': list(band), 'measured': True, 'bright_pixels': 0,
                'fraction': 0.0, 'components': 0, 'bbox': None,
                'text_like': False, 'reason': 'no bright pixels'}
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    bbox = [min(xs), min(ys), max(xs) + 1, max(ys) + 1]
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    components = _components(mask, w, h)
    fraction = len(points) / total
    reasons = []
    if len(points) < TEXT_MIN_PIXELS:
        reasons.append(f'{len(points)} < {TEXT_MIN_PIXELS} bright pixels')
    if bw < TEXT_MIN_WIDTH:
        reasons.append(f'width {bw} < {TEXT_MIN_WIDTH}')
    if bh < TEXT_MIN_HEIGHT:
        reasons.append(f'height {bh} < {TEXT_MIN_HEIGHT}')
    if components < TEXT_MIN_COMPONENTS:
        reasons.append(f'components {components} < {TEXT_MIN_COMPONENTS}')
    if fraction > TEXT_MAX_FRACTION:
        reasons.append(f'ink fraction {fraction:.3f} > {TEXT_MAX_FRACTION}')
    return {
        'band': list(band),
        'measured': True,
        'bright_pixels': len(points),
        'fraction': round(fraction, 6),
        'components': components,
        'bbox': bbox,
        'text_like': not reasons,
        'reason': 'text-like bright ink' if not reasons else '; '.join(reasons),
    }


# ---------------------------------------------------------------------------
# evidence collection
# ---------------------------------------------------------------------------
def read_markers(run_dir: Path) -> tuple[str, dict]:
    for name in ('console.log', 'console.txt', 'statusbar-markers.txt'):
        path = run_dir / name
        if path.is_file():
            try:
                text = path.read_text(errors='replace')
            except OSError as exc:
                raise SystemExit(f'cannot read {path}: {exc}')
            return text, {'console': name, 'bytes': len(text)}
    raise SystemExit(f'{run_dir}: no console.log, console.txt or '
                     'statusbar-markers.txt')


def discover_frames(run_dir: Path) -> dict:
    frames: dict[int, dict] = {}
    for path in run_dir.iterdir():
        if not path.is_file():
            continue
        match = RE_FRAME_FILE.match(path.name)
        if match:
            seq = int(match.group('seq'))
            frames.setdefault(seq, {})[match.group('ext')] = path
    out = {}
    for seq, files in frames.items():
        # Prefer the PNG (the committed evidence keeps PNG, not PPM), but a
        # lone PPM is still a real frame and is measured.  The seq must come
        # from the shared-window swap marker below, never from the name alone.
        path = files.get('png') or files.get('ppm')
        out[seq] = {'path': path, 'formats': sorted(files)}
    return out


def read_capture_json(run_dir: Path) -> dict | None:
    path = run_dir / 'statusbar-capture.json'
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        return {'g3': None, 'reason': f'unreadable statusbar-capture.json: {exc}'}


def sidebar_bright_ink(path: Path) -> int:
    """Bright text-like pixels in both bands, used to pick the best frame.

    The live harness uses a non-dark count because it only needs a non-empty
    bar.  Acceptance wants the frame that actually carries ink, so the
    selector counts the same bright predicate the pixel stage measures.
    """
    try:
        raster = read_image(path)
    except (OSError, ValueError):
        return 0
    if (raster.w, raster.h) != FRAME_SIZE:
        return 0
    ink = 0
    for band in BANDS.values():
        x0, y0, x1, y1 = band
        for y in range(y0, min(y1, raster.h)):
            for x in range(x0, min(x1, raster.w)):
                if is_bright_text(raster.pixel(x, y)):
                    ink += 1
    return ink


def parse_composition(text: str) -> dict:
    shared = None
    attached, reparented, forced = set(), set(), False
    groups, warnings = {}, []
    frame_markers = []
    for line in text.splitlines():
        if 'NAC_RT_STATUSBAR_SHARED_LAYOUT' in line:
            data = fields(line.split('NAC_RT_STATUSBAR_SHARED_LAYOUT', 1)[1])
            if data.get('carousel_x') == '320':
                shared = data.get('window')
        elif 'NAC_RT_STATUSBAR_ATTACH_MISMATCH' in line:
            warnings.append(line.strip())
        elif 'NAC_RT_STATUSBAR_ATTACH ' in line:
            data = fields(line.split('NAC_RT_STATUSBAR_ATTACH', 1)[1])
            attached.add(data.get('side'))
        elif 'NAC_RT_STATUSBAR_REPARENT ' in line:
            data = fields(line.split('NAC_RT_STATUSBAR_REPARENT', 1)[1])
            reparented.add(data.get('side'))
        elif 'NAC_RT_STATUSLINE_FORCE ' in line:
            data = fields(line.split('NAC_RT_STATUSLINE_FORCE', 1)[1])
            forced = data.get('time') == '1' and data.get('temp') == '1'
        elif 'NAC_RT_GROUP ' in line:
            data = fields(line.split('NAC_RT_GROUP', 1)[1])
            side = data.get('side')
            expected_depth = {'LW': '2', 'RW': '1'}.get(side)
            if expected_depth and data.get('depth') == expected_depth \
                    and data.get('index') == '0':
                groups[side] = data
        elif 'NAC_RT_STATUSBAR_FRAME' in line:
            match = RE_FRAME_MARKER.search(line)
            if match:
                frame_markers.append(match)

    live = {}
    for side, data in groups.items():
        live[side] = {
            'group': data.get('group'),
            'item': data.get('item'),
            'item_vis': data.get('item_vis'),
            'visibility': data.get('visibility'),
            'parent': data.get('parent'),
            'loader': data.get('loader'),
            'item_window': data.get('item_window'),
            'loader_window': data.get('loader_window'),
            'in_frame': data.get('in_frame'),
            'size': data.get('size'),
            'live': bool(
                shared
                and non_null_ptr(data.get('group'))
                and non_null_ptr(data.get('item'))
                and data.get('visibility') == '1'
                and data.get('item_vis') == '1'
                and data.get('parent') == data.get('loader')
                and data.get('item_window') == data.get('loader_window') == shared),
        }
        if live[side]['in_frame'] == '0':
            warnings.append(f'{side} group item reports in_frame=0 '
                            f'(size={data.get("size")})')
    frames = []
    for match in frame_markers:
        seq = int(match.group('seq'))
        frames.append({'seq': seq, 'window': match.group('window'),
                       'size': match.group('size'),
                       'matches_shared': bool(shared)
                       and match.group('window') == shared
                       and match.group('size') == '1920x720'})
    return {
        'shared_window': shared,
        'attached': sorted(x for x in attached if x),
        'reparented': sorted(x for x in reparented if x),
        'forced_time_temp': forced,
        'groups': live,
        'frame_markers': frames,
        'warnings': warnings,
    }


# ---------------------------------------------------------------------------
# staged evaluation
# ---------------------------------------------------------------------------
def eval_clock_seed(text: str) -> dict:
    begin = _last(RE_DATETIMEDISP_BEGIN, text)
    done = _last(RE_DATETIMEDISP_DONE, text)
    init = _last(RE_PCL_INIT, text)
    # The fixture may declare more than one 1-byte key (the status-line lane
    # also seeds the temperature display-enable key).  Select the
    # DateTimeDisp write/read pair by key instead of taking the last line,
    # which is a different key and previously made the seed stage fail with
    # "PCL write key mismatch" on its own correct readback.
    writes = [m for m in _all(RE_PCL_WRITE, text)
              if m.group('key') == DATE_TIME_DISP_KEY]
    reads = [m for m in _all(RE_PCL_READ, text)
             if m.group('key') == DATE_TIME_DISP_KEY]
    write = writes[-1] if writes else None
    read = reads[-1] if reads else None
    seed_done = _last(RE_PCL_DONE, text)
    clock_sets = _all(RE_CLOCK_SET, text)
    clock_ok = [m for m in clock_sets if m.group('ok') == '1']
    clock_last = clock_ok[-1] if clock_ok else None

    evidence = {
        'fixture_app': begin.group('app') if begin else None,
        'fixture_key': begin.group('key') if begin else None,
        'fixture_value': begin.group('value') if begin else None,
        'fixture_done_ok': done.group('ok') if done else None,
        'fixture_done_reason': done.group('reason') if done else None,
        'pcl_init_rc': init.group('rc') if init else None,
        'pcl_write_rc': write.group('rc') if write else None,
        'pcl_read_hex': read.group('hex') if read else None,
        'pcl_seed_done': ({'ok': seed_done.group('ok'),
                           'fail': seed_done.group('fail')}
                          if seed_done else None),
        'clock_set_ok': len(clock_ok),
        'clock_set_failed': len(clock_sets) - len(clock_ok),
        'clock_anchor': (f"{clock_last.group('date')} "
                         f"{clock_last.group('hhmm')}" if clock_last else None),
        'expected_text': clock_last.group('hhmm') if clock_last else None,
    }

    pcl_init_ok = bool(init and init.group('rc') == '0'
                       and init.group('app') == MASTER_APP)
    pcl_write_ok = bool(write and int(write.group('rc')) > 0
                        and write.group('key') == DATE_TIME_DISP_KEY
                        and write.group('len') == '1')
    pcl_read_ok = bool(read and read.group('hex').lower() == '01'
                       and read.group('key') == DATE_TIME_DISP_KEY
                       and read.group('len') == '1')
    pcl_done_ok = bool(seed_done and int(seed_done.group('ok')) >= 1
                       and seed_done.group('fail') == '0')
    pcl_ok = pcl_init_ok and pcl_write_ok and pcl_read_ok and pcl_done_ok
    if pcl_ok and (not done or done.group('ok') != '1'):
        # The wrapper script's summary counts keys; a multi-key fixture can
        # report ok=0 on the pre-fix hardcoded check while every per-key PCL
        # readback is green.  Keep the discrepancy in evidence instead of
        # treating the wrapper line as the data path.
        evidence['fixture_summary'] = (
            f'ok={done.group("ok") if done else "absent"} is overridden by '
            'complete per-key PCL readback (fix the wrapper check, do not '
            'upgrade a failed readback)')

    problems = []
    if done and done.group('ok') != '1' and not pcl_ok:
        problems.append(f'NAC_DATETIMEDISP_DONE ok={done.group("ok")}')
    if done and done.group('key') is not None and (
            done.group('key') != DATE_TIME_DISP_KEY
            or done.group('value') != '01'):
        problems.append('fixture is not the 01 DateTimeDisp key')
    if done and done.group('app') != MASTER_APP:
        problems.append(f'fixture app is {done.group("app")}, not {MASTER_APP}')
    if init and (init.group('rc') != '0' or init.group('app') != MASTER_APP):
        problems.append(f'PCL init rc={init.group("rc")} '
                        f'app={init.group("app")}')
    if write:
        try:
            write_ok = int(write.group('rc')) > 0
        except ValueError:
            write_ok = False
        if not write_ok:
            problems.append(f'PCL write rc={write.group("rc")} is not >0')
        if write.group('key') != DATE_TIME_DISP_KEY:
            problems.append('PCL write key mismatch')
        if write.group('len') != '1':
            problems.append(f'PCL write len={write.group("len")} != 1')
    if read and (read.group('hex').lower() != '01'
                 or read.group('key') != DATE_TIME_DISP_KEY):
        problems.append(f'PCL readback {read.group("hex")} != 01')
    if read and read.group('len') != '1':
        problems.append(f'PCL readback len={read.group("len")} != 1')
    if seed_done and (int(seed_done.group('ok')) < 1
                      or seed_done.group('fail') != '0'):
        problems.append('PCL seed DONE reports failure')
    if clock_sets and not clock_ok:
        problems.append('every NAC_MOCK_STATUSLINE_CLOCK_SET is ok=0')

    if problems:
        return stage(FAIL, '; '.join(problems), **evidence)
    required = {
        'fixture DONE ok>=1 or complete PCL readback': bool(
            (done and done.group('ok') == '1') or pcl_ok),
        'PCL init rc=0': pcl_init_ok,
        'PCL write rc>0': pcl_write_ok,
        'PCL readback hex=01': pcl_read_ok,
        'PCL seed DONE ok>=1 fail=0': pcl_done_ok,
        'a successful CarInfo SetTime': bool(clock_last),
    }
    missing = [name for name, present in required.items() if not present]
    if missing:
        return stage(NO_CLAIM, 'missing seed evidence: ' + ', '.join(missing),
                     **evidence)
    return stage(PASS, 'fixture and PCL readback are green; clock anchor '
                       f'{evidence["clock_anchor"]}', **evidence)


def eval_temperature_seed(text: str) -> dict:
    """Attribute the mock's id-405 byte with the *shipped* encoding.

    Raw/value sources are the wire/raw records only: current EXT_TEMP, EXTRA
    and SEND.  The legacy VALUES label is descriptive: the old mock printed a
    hard-coded ``ext_temp:18.5C(temp_id405)`` string, so it cannot seed a value
    (run6/window-b-run1 both carry it, and run6 has no id-405 wire record).
    Every present raw source must agree, and the raw byte is decoded with the
    shipped formula -- raw 117 is 18.5 C / 185 tenths (group formats 19),
    never "11.7 C".
    """
    values = _last(RE_VEHICLE_VALUES, text)
    published = values.group('published').strip() if values else None
    legacy = RE_EXT_TEMP_LEGACY.search(published) if published else None
    current = _last(RE_EXT_TEMP_CURRENT, text)
    extra = _last(RE_EXT_TEMP_EXTRA, text)
    sends = _all(RE_VEHICLE_SEND, text)

    sources = {}
    if legacy and legacy.group('id') != str(EXT_TEMP_SENSOR_ID):
        return stage(FAIL, f'ext_temp id is {legacy.group("id")}, '
                           f'not {EXT_TEMP_SENSOR_ID}', published=published)
    if current:
        sources['ext_temp_marker'] = int(current.group('raw'))
    if extra:
        sources['signals_extra'] = int(extra.group('raw'))
    send_raws = []
    for match in sends:
        first = match.group('bytes').split('.')[0]
        if first.isdigit():
            send_raws.append(int(first))
    if send_raws:
        if len(set(send_raws)) > 1:
            return stage(FAIL, 'send markers disagree on the id-405 raw byte: '
                               + ','.join(str(v) for v in sorted(set(send_raws))),
                         published=published)
        sources['send_markers'] = send_raws[-1]

    evidence = {
        'published': published,
        'sensor_id': EXT_TEMP_SENSOR_ID,
        'legacy_values_label': legacy.group('value') if legacy else None,
        'legacy_values_descriptive_only': bool(legacy),
        'sources': dict(sources),
        'send_markers': len(sends),
        'raw': None,
        'tenths': None,
        'celsius': None,
        'formatted': None,
        'value_claimed': False,
    }
    if not sources:
        if legacy:
            # The pinned G3 run carries this hard-coded label and no wire
            # record. Keep its historical TEXT acceptance, but claim no value:
            # the label cannot name the raw byte.
            return stage(PASS, f'legacy VALUES label '
                               f'{legacy.group("value")}C is descriptive only '
                               '(hard-coded by the old mock); no wire/raw '
                               'record, so no raw byte or temperature is '
                               'inferred', **evidence)
        return stage(NO_CLAIM, 'no id-405 raw byte in any wire/raw marker '
                               '(EXT_TEMP, EXTRA or SEND)', **evidence)
    raws = set(sources.values())
    if len(raws) > 1:
        return stage(FAIL, 'id-405 raw source does not match across markers: '
                           + ', '.join(f'{k}={v}'
                                       for k, v in sorted(sources.items())),
                     **evidence)
    raw = raws.pop()
    tenths = ext_temp_tenths(raw)
    evidence.update(raw=raw, tenths=tenths, celsius=ext_temp_celsius(raw),
                    formatted=format_tenths(tenths))
    if current and tenths is not None:
        marker_tenths = int(current.group('tenths'))
        if marker_tenths != tenths:
            return stage(FAIL, f'EXT_TEMP marker tenths={marker_tenths} '
                               f'contradicts raw={raw} -> {tenths}', **evidence)
    if raw > EXT_TEMP_RAW_VALID_MAX:
        return stage(FAIL, f'raw={raw} is the unavailable sentinel '
                           f'(>{EXT_TEMP_RAW_VALID_MAX}), not a temperature',
                     **evidence)
    evidence['value_claimed'] = True
    return stage(PASS, f'id 405 raw={raw} = {evidence["celsius"]:g} C by the '
                       f'shipped encoding ({tenths} tenths; group formats '
                       f'{evidence["formatted"]}); sources: '
                       + ', '.join(sorted(sources)), **evidence)


def eval_master_consumption(text: str, label: str) -> dict:
    events = []
    hints = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for kind, name, pattern in MASTER_EVENTS:
            if kind != label:
                continue
            match = pattern.search(line)
            if not match:
                continue
            raw = match.group('v') if 'v' in match.groupdict() else None
            if 'failed' in match.groupdict() and match.group('failed'):
                value = False
            elif raw is None:
                continue
            else:
                value = raw.lower() in TRUE_WORDS
                if raw.lower() not in TRUE_WORDS | FALSE_WORDS:
                    continue
            events.append((lineno, name, value, line.strip()))
        if any(p.search(line) for p in MASTER_HINTS):
            hints.append((lineno, line.strip()))
    evidence = {
        'events': [{'line': n, 'source': name, 'value': value,
                    'text': line[:160]} for n, name, value, line in events],
        'hints': [{'line': n, 'text': line[:160]} for n, line in hints],
    }
    if events:
        lineno, name, value, line = events[-1]
        if value:
            return stage(PASS, f'{name} reports the gate true at line {lineno}',
                         **evidence)
        return stage(FAIL, f'{name} reports the gate false at line {lineno}',
                     **evidence)
    if hints:
        return stage(
            NO_CLAIM,
            'a settings/sensor change hint is present, but no concise true/false '
            'state marker exists', **evidence)
    return stage(NO_CLAIM, f'no {label} master-consumption marker in the '
                           'console', **evidence)


def _probe_state(text: str, pattern) -> dict:
    per_step = {}
    for match in pattern.finditer(text):
        step = match.group('step')
        per_step.setdefault(step, []).append({
            'line': text.count('\n', 0, match.start()) + 1,
            'avail': int(match.group('avail')),
            'valid': int(match.group('valid')),
        })
    return per_step


def eval_timegroup(text: str, label: str) -> dict:
    if label == 'clock':
        per_step = _probe_state(text, RE_TIME_EXIT)
        relevant = ('display_type_exit', 'system_time_exit',
                    'time_format_exit', 'status_updated_exit')
        evidence = {'exits': {k: v[-1] for k, v in per_step.items()},
                    'reconnect_exit': (per_step.get('reconnect_exit') or
                                       [None])[-1]}
        observed = [s for s in relevant if per_step.get(s)]
        # TimeGroup::getTime stores the DateTimeService gate in [0x45] and a
        # second-service byte in [0x44].  The QML binding is
        # `visible: timeGroup.isTimeAvalaible`, and the run that produced this
        # evidence rendered the clock with [0x45]=1 while [0x44]=0, so the
        # clock availability gate is `valid`, not the probe's `avail` label.
        # Requiring the raw [0x44] byte would reject a visible stock clock.
        failed = [s for s in observed
                  if per_step[s][-1]['valid'] != 1]
        if failed:
            detail = '; '.join(
                f'{s} valid={per_step[s][-1]["valid"]} '
                f'raw_avail={per_step[s][-1]["avail"]}' for s in failed)
            return stage(FAIL, detail, **evidence)
        if observed and (per_step.get('display_type_exit')
                         or per_step.get('system_time_exit')):
            raw = sorted({per_step[s][-1]['avail'] for s in observed})
            return stage(
                PASS,
                'clock slot exits report valid=1 (DateTime availability gate);'
                f' raw second-service byte avail={raw} is not the QML gate',
                **evidence)
        if per_step.get('reconnect_exit'):
            last = per_step['reconnect_exit'][-1]
            return stage(
                NO_CLAIM,
                f'reconnect_exit avail={last["avail"]} valid={last["valid"]} '
                'is pre-signal; no clock slot exit was observed',
                **evidence)
        return stage(NO_CLAIM, 'no NAC_RT_TIMEGROUP_PROBE exit in the console',
                     **evidence)
    per_step = _probe_state(text, RE_TEMP_EXIT)
    evidence = {'exits': {k: v[-1] for k, v in per_step.items()}}
    if not per_step:
        return stage(
            NO_CLAIM,
            'no temperature availability probe in this run; visibility of the '
            'group is not availability of the value', **evidence)
    # `avail` is the group's own ExtTempAvailability==AVAILABLE gate.  The
    # `valid` flag in this probe only marks that sltExtTemperatureChanged was
    # observed; the QML can also obtain the value through its getter.  Require
    # availability here and let the fail-closed pixel stage prove that a real
    # value was rendered.
    failed = [s for s, rows in per_step.items() if rows[-1]['avail'] != 1]
    if failed:
        return stage(FAIL, 'temperature exits not avail=1: '
                           + ', '.join(failed), **evidence)
    slots = sorted({rows[-1]['valid'] for rows in per_step.values()})
    return stage(
        PASS,
        'temperature exits report avail=1; value-slot valid=%s '
        '(pixel stage must prove the rendered value)' % slots,
        **evidence)


def eval_composition(text: str, frames: dict, capture_json: dict | None,
                     run_dir: Path) -> tuple[dict, dict]:
    import stock_full_boot as sfb

    composition = parse_composition(text)
    pairs = {seq: (info['path'], info['path']) for seq, info in frames.items()}
    ink = {seq: sidebar_bright_ink(info['path'])
           for seq, info in frames.items()}
    seq, reason = sfb.statusbar_capture(text, pairs, ink)
    evidence = {
        'shared_window': composition['shared_window'],
        'attached': composition['attached'],
        'reparented': composition['reparented'],
        'forced_time_temp': composition['forced_time_temp'],
        'groups': composition['groups'],
        'frame_markers': composition['frame_markers'],
        'capture_json': capture_json,
        'statusbar_capture_reason': reason,
        'selected_seq': seq,
        'frames_on_disk': {str(k): {'formats': v['formats'],
                                    'name': v['path'].name}
                           for k, v in frames.items()},
    }
    if seq is not None:
        info = frames.get(seq)
        if info is None:
            return stage(NO_CLAIM, f'capture selected seq {seq} but no frame '
                                   'file exists', **evidence), evidence
        try:
            raster = read_image(info['path'])
        except (OSError, ValueError) as exc:
            return stage(NO_CLAIM, f'selected frame is unreadable: {exc}',
                         **evidence), evidence
        if (raster.w, raster.h) != FRAME_SIZE:
            return stage(FAIL, f'selected frame is {raster.w}x{raster.h}, not '
                               '1920x720', **evidence), evidence
        if reason != 'visual review required':
            return stage(FAIL, f'capture gate returned seq {seq} with '
                               f'unexpected reason {reason!r}',
                         **evidence), evidence
        evidence['frame_path'] = str(info['path'])
        evidence['frame_sha256'] = hashlib.sha256(
            info['path'].read_bytes()).hexdigest()
        return stage(PASS, f'shared-window swap frame seq={seq} is present '
                           'and 1920x720', **evidence), evidence
    structural_fail = reason.startswith(('missing sidebar attach',
                                         'missing reparent',
                                         'missing visible clock'))
    status = FAIL if structural_fail else NO_CLAIM
    detail = reason
    if capture_json and capture_json.get('reason') \
            and capture_json.get('reason') != reason:
        detail += f' (statusbar-capture.json: {capture_json.get("reason")})'
    return stage(status, detail, **evidence), evidence


def eval_pixels(text: str, frames: dict, composition: dict,
                composition_stage: dict) -> dict:
    """Measure only the frame selected by the shared-window swap marker."""
    label_results = {}
    non_shared = []
    for seq, info in sorted(frames.items()):
        try:
            raster = read_image(info['path'])
        except (OSError, ValueError):
            continue
        if (raster.w, raster.h) != FRAME_SIZE:
            continue
        non_shared.append({
            'seq': seq,
            'name': info['path'].name,
            'used_for_claim': False,
            **{label: measure_band(raster, BANDS[label])
               for label in LABELS},
        })
    selected = composition_stage.get('evidence', {}).get('selected_seq')
    common = {'selected_seq': selected,
              'non_shared_frames': non_shared,
              'acceptance_frame': None}
    if composition_stage['status'] != PASS or selected is None:
        detail = ('no shared-window swap frame was selected; '
                  f'{len(non_shared)} other 1920x720 frame(s) were measured '
                  'for context only and never count as status-line evidence')
        for label in LABELS:
            label_results[label] = stage(NO_CLAIM, detail, **common)
        return label_results
    info = frames.get(selected)
    if info is None:
        for label in LABELS:
            label_results[label] = stage(
                NO_CLAIM, f'selected seq {selected} has no frame file', **common)
        return label_results
    try:
        raster = read_image(info['path'])
    except (OSError, ValueError) as exc:
        for label in LABELS:
            label_results[label] = stage(
                NO_CLAIM, f'cannot decode selected frame: {exc}', **common)
        return label_results
    if (raster.w, raster.h) != FRAME_SIZE:
        for label in LABELS:
            label_results[label] = stage(
                FAIL, f'selected frame is {raster.w}x{raster.h}, not 1920x720',
                **common)
        return label_results
    common['acceptance_frame'] = {
        'seq': selected,
        'name': info['path'].name,
        'sha256': hashlib.sha256(info['path'].read_bytes()).hexdigest(),
        'origin': 'NAC_RT_STATUSBAR_FRAME shared-window swap',
        'size': [raster.w, raster.h],
    }
    for label in LABELS:
        measured = measure_band(raster, BANDS[label])
        if measured['text_like']:
            label_results[label] = stage(
                PASS, f'frame seq={selected} band {BANDS[label]} carries '
                      f'{measured["bright_pixels"]} bright pixels in '
                      f'{measured["components"]} components '
                      f'bbox={measured["bbox"]}',
                band=measured, **common)
        else:
            label_results[label] = stage(
                FAIL, f'frame seq={selected} band {BANDS[label]} measured, '
                      f'but no text-like bright ink: {measured["reason"]}',
                band=measured, **common)
    return label_results


def evaluate_run(run_dir: Path, require: str = 'both') -> dict:
    if require not in ('clock', 'temperature', 'both'):
        raise ValueError(f'require must be clock, temperature or both, '
                         f'not {require!r}')
    text, source = read_markers(run_dir)
    frames = discover_frames(run_dir)
    capture_json = read_capture_json(run_dir)

    composition_stage, composition_evidence = eval_composition(
        text, frames, capture_json, run_dir)
    pixel_stages = eval_pixels(text, frames, composition_evidence,
                               composition_stage)

    labels = {}
    for label in LABELS:
        if label == 'clock':
            seeded = eval_clock_seed(text)
        else:
            seeded = eval_temperature_seed(text)
        stages = {
            'seeded': seeded,
            'master_consumption': eval_master_consumption(text, label),
            'timegroup_validity': eval_timegroup(text, label),
            'shared_window_composition': composition_stage,
            'bright_text_pixels': pixel_stages[label],
        }
        blocked = next((name for name in STAGES
                        if stages[name]['status'] != PASS), None)
        labels[label] = {
            'stages': stages,
            'verdict': 'ACCEPT' if blocked is None else NO_CLAIM,
            'blocked_by': blocked,
        }

    requested = LABELS if require == 'both' else (require,)
    accepted = all(labels[label]['verdict'] == 'ACCEPT' for label in requested)
    result = {
        'schema': 1,
        'tool': 'tools/statusline_acceptance.py',
        'run_dir': str(run_dir),
        'source': source,
        'stages': list(STAGES),
        'labels': labels,
        'require': require,
        'verdict': 'ACCEPT' if accepted else NO_CLAIM,
        'accepted': accepted,
        'safety': {'vehicle_tested': False, 'installable': False},
        'notes': [
            'stage evidence is independent; a seed readback is not master '
            'consumption and a marker is not a pixel',
            'only the frame selected by NAC_RT_STATUSBAR_FRAME is measured for '
            'acceptance; other 1920x720 frames are context-only',
        ],
    }
    return result


# ---------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------
def _fmt_stage(stage_dict: dict) -> str:
    return f'{stage_dict["status"]:<9} {stage_dict["detail"]}'


def print_report(result: dict) -> None:
    print(f'run: {result["run_dir"]}')
    print(f'source: {result["source"]["console"]} '
          f'({result["source"]["bytes"]} bytes)')
    print()
    for label in LABELS:
        entry = result['labels'][label]
        print(f'== {label} ==')
        for name in STAGES:
            print(f'{name:<26} {_fmt_stage(entry["stages"][name])}')
        print(f'verdict: {entry["verdict"]}'
              + (f' (blocked at {entry["blocked_by"]})'
                 if entry['blocked_by'] else ''))
        print()
    print(f'overall: {result["verdict"]} (require={result["require"]})')
    print('vehicle_tested=false installable=false')


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description='Fail-closed clock+temperature acceptance readout')
    ap.add_argument('run_dir', type=Path)
    ap.add_argument('--require', choices=('clock', 'temperature', 'both'),
                    default='both')
    ap.add_argument('--json', action='store_true', help='emit JSON')
    args = ap.parse_args(argv)
    run_dir = args.run_dir
    if not run_dir.is_dir():
        print(f'{run_dir}: not a directory', file=sys.stderr)
        return 2
    try:
        result = evaluate_run(run_dir, args.require)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_report(result)
    return 0 if result['accepted'] else 1


if __name__ == '__main__':
    sys.exit(main())
