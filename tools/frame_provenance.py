#!/usr/bin/env python3
"""Strict offline provenance and run-linkage checks for captured NAC frames.

Why this exists
---------------
A captured PNG is only acceptance evidence if it can be tied back to one real
guest run and to the pixels the shipped process actually produced.  The older
witness summaries record a raw-RGB SHA-256, but they do not say which run the
image belongs to, whether the PNG is structurally intact, whether the PPM and
PNG still agree, or whether a later run copied an old file.  This module makes
those questions machine-checkable without QEMU, a guest, Pillow or firmware.

Contract
--------
A run is sealed by ``run.json`` (schema ``nac.run.v1``) and one
``<capture>.frame.json`` sidecar per captured PNG (schema ``nac.frame.v1``).
The capture side is ``RunRecorder``; the audit side is ``verify_evidence``.

``run.json`` records the run id, start/finish wall and monotonic clocks, the
evidence directory, witness name/tiles, the git pin and (at finish) hashes of
the console copy and summary plus the final capture-chain hash.

Each frame sidecar records the run id, a unique capture id, the capture index
and previous-sidecar hash (a hash chain), the stream/sequence, the capture
wall/monotonic time, the raw-RGB SHA-256, the PNG/PPM file hashes, and a
console-prefix snapshot (size + SHA-256) with the exact provenance marker
lines and their byte offsets.  A sidecar cannot be moved to another run: the
run id, evidence path, console prefix and chain all disagree.

Fail-closed rules implemented by ``verify_evidence``
----------------------------------------------------
* missing ``run.json``, sidecars, PNGs, PPMs (when declared), console or
  summary -> fail;
* PNG chunk CRC/zlib/filter/IEND/trailing-byte damage -> fail; PNGs must be
  8-bit non-interlaced gray/RGB/RGBA/palette (the lossless forms we capture);
* PNG file hash, raw-RGB hash or dimensions disagree with the sidecar -> fail;
* PNG and declared PPM pixels disagree -> fail;
* capture time outside the run's start/finish window (stale or future) -> fail;
* sidecar run id differs, capture ids repeat, chain is broken, a run id or
  capture id exists in another evidence directory -> fail (wrong-run);
* console prefix hash/truncation, marker offset or missing provenance marker
  -> fail;
* any emulator-drawn page marker in a captured prefix -> fail (G8);
* a passing run with no linked captures, or a summary frame reference with no
  sidecar, -> fail.

Limitations (deliberate)
------------------------
* This is evidence hygiene, not a signature.  There is no secret key or trusted
  clock, so a determined forger who rewrites every manifest consistently can
  still produce a self-consistent set.  The checks stop accidental stale,
  corrupted, copied or missing artifacts, which is the observed failure mode.
* It does not prove that a screen is the correct shipped screen, nor that the
  guest was booted with ``snapshot=on``; visual acceptance and QEMU policy stay
  with the witness/matrix layer.
* Filesystem mtimes are not used: a git checkout rewrites them.  Capture and
  run times come from the manifests and are range-checked against each other.
* Existing pre-contract evidence (no ``run.json``/sidecars) is reported as
  unlinked and fails closed rather than being silently trusted.

Usage
-----
    # Audit a sealed run (exit 0 only when every check passes)
    python3 tools/frame_provenance.py verify --evidence evidence/<run>

    # Capture-side API (one recorder per run)
    python3 tools/frame_provenance.py record-run --evidence evidence/<run> \
        --witness six_tile_witness --tiles media
    python3 tools/frame_provenance.py record-frame --evidence evidence/<run> \
        --png evidence/<run>/01-media-open.png --stream media --sequence 3 \
        --console /path/to/live/console.log
    python3 tools/frame_provenance.py finish-run --evidence evidence/<run> \
        --summary evidence/<run>/summary.json \
        --console /path/to/live/console.log --pass --tag final

    # Self-test with synthetic artifacts (no QEMU)
    python3 tools/frame_provenance.py --self-test

In-process witness hook (one recorder per boot, then one capture per save):

    rec = frame_provenance.RunRecorder(EV, witness='six_tile_witness',
                                       tiles=SELECTED)
    rec.start()
    # after server.save_png(EV / '01-media-open.png'):
    rec.capture(EV / '01-media-open.png', stream=frame_stream,
                sequence=frame_sequence, console_path=run_dir / 'console.log',
                require_markers=False)  # verifier still requires a marker
    rec.finish(summary_path=EV / 'summary.json',
               console_path=run_dir / 'console.log', pass_=ok, tag=tag)

``finish`` copies the live console to ``<evidence>/console.log``; sidecars
store that relative path, so a committed evidence directory remains
self-contained.  Capture-side integration is intentionally not wired into a
witness in this lane (no QEMU/runtime validation was permitted); the contract is
tested offline and existing unsealed evidence fails closed.

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import re
import secrets
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]

RUN_SCHEMA = 'nac.run.v1'
FRAME_SCHEMA = 'nac.frame.v1'
REPORT_SCHEMA = 'nac.frame-provenance-report.v1'
RUN_FILE = 'run.json'
FRAME_SUFFIX = '.frame.json'
CONSOLE_FILE = 'console.log'

EXPECTED_SIZE = (1920, 720)
MAX_IMAGE_BYTES = 128 * 1024 * 1024
MAX_PIXELS = 20_000_000
MAX_CONSOLE_PREFIX = 64 * 1024 * 1024
FUTURE_SKEW_S = 300.0
TIME_TOLERANCE_S = 2.0
CHAIN_ZERO = '0' * 64
RUN_ID_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.:-]{7,127}$')
SHA_RE = re.compile(r'^[0-9a-f]{64}$')

# The marker lines a real bridge writes.  A shell command echo can contain the
# bare words (e.g. a grep invocation), so the GLDIAG pattern requires the
# full in-process line and command-shaped lines are never accepted.
PROVENANCE_MARKERS = (
    re.compile(r'NAC_RT_GLDIAG swap#\d+ draw_fb=\d+ read_fb=\d+ '
               r'exposed=\d+ renderer=\S'),
    re.compile(r'(?:^|[^A-Za-z0-9_])NAC_RT_BRIDGE_LOADED(?:\s|$)'),
    re.compile(r'NAC_RT_STREAM_CONNECTED=(?:\d{1,3}\.){3}\d{1,3}:\d+'),
)
FORBIDDEN_MARKERS = (
    re.compile(r'NAC_PAYLOAD_MENU_ENABLED'),
    re.compile(r'NAC_RT_WHDSHELL_REQUEST=1'),
    re.compile(r'PORTAL_MENU'),
)
CAPTURE_SKIP_MARKER = re.compile(r'NAC_RT_CAPTURE_SKIP')
MARKER_PATTERNS = PROVENANCE_MARKERS + FORBIDDEN_MARKERS + (
    CAPTURE_SKIP_MARKER,
    re.compile(r'NAC_HMI_TRACE requestShow name='),
    re.compile(r'NAC_TILE_HOME_GUEST'),
)

_COMMAND_SHAPED = (
    'grep', 'tail ', 'head ', 'busybox', '2>/dev/null', ' | ', 'sh /tmp',
    'cat /tmp', 'wc -l', 'echo ', 'sed ', 'awk ',
)

# Public report problem codes (kept explicit so tests and reviewers can pin
# them; adding a code is cheap, silently renaming one is not).
CODES = {
    'RUN_DIR_MISSING': 'evidence directory is missing',
    'RUN_MANIFEST_MISSING': 'run.json is missing',
    'RUN_MANIFEST_INVALID': 'run.json is not valid JSON/object',
    'RUN_SCHEMA_UNKNOWN': 'run.json schema is not nac.run.v1',
    'RUN_ID_INVALID': 'run id is empty/invalid/duplicated',
    'RUN_TIME_INVALID': 'run start/finish time is invalid or inverted',
    'RUN_NOT_FINISHED': 'run is still marked running (crash/stale)',
    'RUN_FUTURE': 'run finish time is in the future',
    'RUN_STALE': 'run is older than the requested maximum age',
    'RUN_SCAN_ROOT_MISSING': 'cross-run scan root is missing',
    'RUN_EVIDENCE_MISMATCH': 'run.json points at a different evidence path',
    'RUN_DUPLICATE_ID': 'same run id appears in another evidence directory',
    'RUN_SUMMARY_MISSING': 'summary.json is missing',
    'RUN_SUMMARY_HASH_MISMATCH': 'summary.json does not match run.json',
    'RUN_VERDICT_MISMATCH': 'run and summary pass flags disagree',
    'RUN_NO_LINKED_CAPTURES': 'a passing run has no linked captures',
    'FRAME_SIDECAR_INVALID': 'frame sidecar is not valid JSON/object',
    'FRAME_SCHEMA_UNKNOWN': 'frame sidecar schema is not nac.frame.v1',
    'FRAME_RUN_MISMATCH': 'frame sidecar belongs to another run',
    'FRAME_CAPTURE_ID_INVALID': 'capture id is missing/invalid/duplicated',
    'FRAME_ARTIFACT_DUPLICATE': 'two captures reference the same PNG',
    'FRAME_INDEX_GAP': 'capture indexes are not contiguous',
    'FRAME_CHAIN_MISMATCH': 'capture hash chain is broken',
    'FRAME_COUNT_MISMATCH': 'run frame count or chain does not match sidecars',
    'FRAME_PATH_INVALID': 'frame/console path escapes the evidence directory',
    'FRAME_PNG_MISSING': 'captured PNG is missing',
    'FRAME_PNG_UNLINKED': 'PNG in the run directory has no sidecar',
    'FRAME_PNG_HASH_MISMATCH': 'PNG bytes do not match the sidecar hash/size',
    'FRAME_PNG_CORRUPT': 'PNG structure/CRC/zlib/filter is corrupt',
    'FRAME_RGB_HASH_MISMATCH': 'raw RGB pixels do not match the sidecar hash',
    'FRAME_DIM_MISMATCH': 'frame dimensions are not the expected size',
    'FRAME_BLACK': 'captured frame is all black',
    'FRAME_NONBLACK_MISMATCH': 'non-black pixel count does not match sidecar',
    'FRAME_PPM_MISSING': 'declared raw PPM is missing',
    'FRAME_PPM_HASH_MISMATCH': 'PPM bytes do not match the sidecar hash/size',
    'FRAME_PPM_CORRUPT': 'PPM header/pixel length is corrupt',
    'FRAME_PIXELS_DISAGREE': 'PPM and PNG pixels disagree',
    'FRAME_CONSOLE_MISSING': 'linked console copy is missing',
    'FRAME_CONSOLE_TRUNCATED': 'console is shorter than the capture prefix',
    'FRAME_CONSOLE_PREFIX_MISMATCH': 'console prefix hash does not match',
    'FRAME_MARKER_MISSING': 'no real bridge marker in the capture prefix',
    'FRAME_MARKER_OFFSET_MISMATCH': 'marker text/offset is not in the console',
    'FRAME_DRAWN_PAGE': 'emulator-drawn page marker in the capture prefix',
    'FRAME_CAPTURE_SKIP': 'capture-skip marker in the capture prefix',
    'FRAME_TIME_INVALID': 'capture time is invalid/inconsistent',
    'FRAME_TIME_BEFORE_RUN': 'capture predates the run (stale)',
    'FRAME_MTIME_STALE': 'frame file mtime predates the run (stale copy)',
    'FRAME_TIME_AFTER_RUN': 'capture postdates the run',
    'FRAME_TIME_FUTURE': 'capture time is in the future',
    'FRAME_SUMMARY_REF_MISSING': 'summary frame reference has no sidecar',
    'FRAME_SUMMARY_HASH_MISMATCH': 'summary frame hash disagrees with sidecar',
    'FRAME_SUMMARY_FIELD_MISMATCH': 'summary frame field disagrees with sidecar',
}


class FrameIntegrityError(Exception):
    """A frame artifact or manifest cannot be trusted."""


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _is_sha(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA_RE.fullmatch(value))


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_num(value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')


def _iso_from_unix(value: float) -> str:
    return datetime.fromtimestamp(value, timezone.utc).isoformat(
        timespec='milliseconds').replace('+00:00', 'Z')


def parse_iso(value: Any) -> float | None:
    """Parse an ISO-8601 timestamp to UTC seconds, or return None."""
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith('Z'):
        text = text[:-1] + '+00:00'
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'.{path.name}.tmp.{os.getpid()}.{secrets.token_hex(4)}')
    try:
        with open(tmp, 'wb') as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass


def _atomic_write_json(path: Path, obj: Any) -> None:
    _atomic_write_bytes(path, (json.dumps(obj, indent=2, sort_keys=True) + '\n').encode())


def _display_path(path: Path) -> str:
    """Repo-relative when possible, absolute otherwise."""
    resolved = Path(path).resolve()
    try:
        return resolved.relative_to(ROOT).as_posix()
    except ValueError:
        return str(resolved)


def _resolve_inside(root: Path, rel: Any, what: str) -> Path:
    """Resolve a manifest-relative path and refuse traversal/symlink escape."""
    if not isinstance(rel, str) or not rel.strip():
        raise FrameIntegrityError(f'{what}: path is empty')
    candidate = Path(rel)
    if candidate.is_absolute():
        raise FrameIntegrityError(f'{what}: absolute path is not portable: {rel!r}')
    full = (root / candidate).resolve()
    try:
        full.relative_to(root.resolve())
    except ValueError:
        raise FrameIntegrityError(f'{what}: path escapes {root}: {rel!r}') from None
    return full


def _rel_to_root(root: Path, path: Path, what: str) -> str:
    full = Path(path).resolve()
    try:
        return full.relative_to(root.resolve()).as_posix()
    except ValueError:
        raise FrameIntegrityError(
            f'{what}: artifact must live under the evidence directory: {path}') from None


def _git_identity() -> dict:
    """Best-effort git pin; never a reason to fail a capture."""
    if not shutil.which('git'):
        return {}
    out = {}
    for key, args in (
        ('head', ['rev-parse', 'HEAD']),
        ('branch', ['rev-parse', '--abbrev-ref', 'HEAD']),
    ):
        try:
            proc = subprocess.run(
                ['git', '-C', str(ROOT), *args], capture_output=True, text=True,
                timeout=5)
        except (OSError, subprocess.SubprocessError):
            continue
        if proc.returncode == 0 and proc.stdout.strip():
            out[key] = proc.stdout.strip()
    return out


# ---------------------------------------------------------------------------
# Strict image decoders (stdlib only; no Pillow, no third-party decoder)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Raster:
    width: int
    height: int
    rgb: bytes
    kind: str  # 'png' | 'ppm'


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    body = kind + payload
    return struct.pack('>I', len(payload)) + body + struct.pack(
        '>I', zlib.crc32(body) & 0xFFFFFFFF)


def encode_png(width: int, height: int, rgb: bytes) -> bytes:
    """Minimal canonical 8-bit RGB PNG encoder (for tests/self-test only)."""
    if width <= 0 or height <= 0 or len(rgb) != width * height * 3:
        raise FrameIntegrityError('encode_png: bad dimensions/payload')
    rows = bytearray()
    stride = width * 3
    for y in range(height):
        rows.append(0)
        rows += rgb[y * stride:(y + 1) * stride]
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    out += _png_chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    out += _png_chunk(b'IDAT', zlib.compress(bytes(rows), 6))
    out += _png_chunk(b'IEND', b'')
    return bytes(out)


def _unfilter(raw: bytes, width: int, height: int, bpp: int) -> bytes:
    stride = width * bpp
    if len(raw) != height * (stride + 1):
        raise FrameIntegrityError(
            f'PNG pixel stream is {len(raw)} bytes, expected '
            f'{height * (stride + 1)}')
    out = bytearray(stride * height)
    prev = bytearray(stride)
    pos = 0
    for y in range(height):
        filt = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if filt == 0:
            pass
        elif filt == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 0xFF
        else:
            raise FrameIntegrityError(f'PNG uses unknown filter type {filt}')
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return bytes(out)


def decode_png(data: bytes, *, where: str = '<png>') -> Raster:
    """Decode an 8-bit non-interlaced PNG, validating every structural rule.

    The standard library's zlib validates its own stream, but PNG chunk CRCs
    and IEND/trailing-byte rules are ours to enforce.  A file that Pillow can
    open but that has a bad chunk CRC is corrupt evidence and must fail.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise FrameIntegrityError(f'{where}: not bytes')
    if len(data) > MAX_IMAGE_BYTES:
        raise FrameIntegrityError(f'{where}: file exceeds {MAX_IMAGE_BYTES} bytes')
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise FrameIntegrityError(f'{where}: missing PNG signature')
    pos = 8
    chunk_index = 0
    ihdr: tuple[int, int, int, int, int, int, int] | None = None
    palette: bytes | None = None
    idat = bytearray()
    after_idat = False
    saw_iend = False
    while pos < len(data):
        if len(data) - pos < 12:
            raise FrameIntegrityError(f'{where}: truncated chunk header')
        length = struct.unpack('>I', data[pos:pos + 4])[0]
        if length > MAX_IMAGE_BYTES:
            raise FrameIntegrityError(f'{where}: chunk length {length} is absurd')
        end = pos + 12 + length
        if end > len(data):
            raise FrameIntegrityError(f'{where}: truncated chunk payload')
        ctype = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack('>I', data[pos + 8 + length:end])[0]
        actual_crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise FrameIntegrityError(
                f'{where}: bad CRC for {ctype!r} chunk at offset {pos}')
        pos = end
        if chunk_index == 0 and ctype != b'IHDR':
            raise FrameIntegrityError(f'{where}: first chunk is not IHDR')
        if ctype == b'IHDR':
            if ihdr is not None or chunk_index != 0:
                raise FrameIntegrityError(f'{where}: duplicate/misplaced IHDR')
            if length != 13:
                raise FrameIntegrityError(f'{where}: IHDR length is {length}, not 13')
            ihdr = struct.unpack('>IIBBBBB', payload)
        elif ctype == b'PLTE':
            if ihdr is None or idat:
                raise FrameIntegrityError(f'{where}: PLTE after IDAT')
            if not payload or len(payload) % 3:
                raise FrameIntegrityError(f'{where}: bad PLTE length')
            if len(payload) > 256 * 3:
                raise FrameIntegrityError(f'{where}: PLTE has too many entries')
            palette = bytes(payload)
        elif ctype == b'IDAT':
            if after_idat:
                raise FrameIntegrityError(f'{where}: IDAT chunks are not contiguous')
            idat += payload
        elif ctype == b'IEND':
            if length != 0:
                raise FrameIntegrityError(f'{where}: IEND payload is not empty')
            if pos != len(data):
                raise FrameIntegrityError(f'{where}: trailing bytes after IEND')
            saw_iend = True
            break
        else:
            if ihdr is None:
                raise FrameIntegrityError(f'{where}: chunk before IHDR')
            if idat:
                after_idat = True
            if not (ctype[0] & 0x20):
                raise FrameIntegrityError(
                    f'{where}: unknown critical chunk {ctype!r}')
        chunk_index += 1
    if ihdr is None:
        raise FrameIntegrityError(f'{where}: no IHDR')
    if not saw_iend:
        raise FrameIntegrityError(f'{where}: no IEND (truncated file)')
    if not idat:
        raise FrameIntegrityError(f'{where}: no IDAT')

    width, height, depth, color, compression, filter_method, interlace = ihdr
    if width <= 0 or height <= 0:
        raise FrameIntegrityError(f'{where}: dimensions {width}x{height}')
    if width * height > MAX_PIXELS:
        raise FrameIntegrityError(
            f'{where}: {width}x{height} exceeds {MAX_PIXELS} pixels')
    if depth != 8:
        raise FrameIntegrityError(f'{where}: bit depth {depth}, only 8 supported')
    if compression != 0 or filter_method != 0:
        raise FrameIntegrityError(f'{where}: unsupported compression/filter method')
    if interlace != 0:
        raise FrameIntegrityError(f'{where}: interlaced PNG is not accepted')
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color)
    if channels is None:
        raise FrameIntegrityError(f'{where}: unsupported color type {color}')
    if color == 3 and palette is None:
        raise FrameIntegrityError(f'{where}: palette image has no PLTE')

    decomp = zlib.decompressobj()
    try:
        raw = decomp.decompress(bytes(idat)) + decomp.flush()
    except zlib.error as exc:
        raise FrameIntegrityError(f'{where}: zlib error: {exc}') from None
    if not decomp.eof:
        raise FrameIntegrityError(f'{where}: zlib stream is truncated')
    if decomp.unused_data or decomp.unconsumed_tail:
        raise FrameIntegrityError(f'{where}: trailing data in zlib stream')

    pixels = _unfilter(raw, width, height, channels)
    if color == 2:
        return Raster(width, height, pixels, 'png')
    if color == 6:
        rgb = bytearray(width * height * 3)
        for i in range(width * height):
            rgb[i * 3:i * 3 + 3] = pixels[i * 4:i * 4 + 3]
        return Raster(width, height, bytes(rgb), 'png')
    if color == 0:
        rgb = bytearray(width * height * 3)
        for i, value in enumerate(pixels):
            rgb[i * 3:i * 3 + 3] = bytes((value, value, value))
        return Raster(width, height, bytes(rgb), 'png')
    if color == 4:
        rgb = bytearray(width * height * 3)
        for i in range(width * height):
            value = pixels[i * 2]
            rgb[i * 3:i * 3 + 3] = bytes((value, value, value))
        return Raster(width, height, bytes(rgb), 'png')
    # Palette (color type 3): pixels are indexes into PLTE.
    entries = len(palette) // 3
    rgb = bytearray(width * height * 3)
    for i, index in enumerate(pixels):
        if index >= entries:
            raise FrameIntegrityError(f'{where}: palette index {index} out of range')
        rgb[i * 3:i * 3 + 3] = palette[index * 3:index * 3 + 3]
    return Raster(width, height, bytes(rgb), 'png')


def _ppm_tokens(data: bytes) -> tuple[list[bytes], int]:
    """Return the four header tokens and the offset of the pixel payload."""
    tokens: list[bytes] = []
    pos = 0
    while len(tokens) < 4:
        while pos < len(data) and data[pos:pos + 1].isspace():
            pos += 1
        if pos < len(data) and data[pos:pos + 1] == b'#':
            while pos < len(data) and data[pos:pos + 1] not in (b'\n', b'\r'):
                pos += 1
            continue
        start = pos
        while pos < len(data) and not data[pos:pos + 1].isspace():
            pos += 1
        if start == pos:
            raise FrameIntegrityError('PPM: truncated header')
        tokens.append(data[start:pos])
    if pos >= len(data) or not data[pos:pos + 1].isspace():
        raise FrameIntegrityError('PPM: header is not followed by whitespace')
    if data[pos:pos + 2] == b'\r\n':
        pos += 2
    else:
        pos += 1
    return tokens, pos


def decode_ppm(data: bytes, *, where: str = '<ppm>') -> Raster:
    """Decode a strict binary P6 PPM with maxval 255 and exact pixel length."""
    if not isinstance(data, (bytes, bytearray)):
        raise FrameIntegrityError(f'{where}: not bytes')
    if len(data) > MAX_IMAGE_BYTES:
        raise FrameIntegrityError(f'{where}: file exceeds {MAX_IMAGE_BYTES} bytes')
    tokens, offset = _ppm_tokens(bytes(data))
    if tokens[0] != b'P6':
        raise FrameIntegrityError(f'{where}: not a binary P6 PPM')
    try:
        width = int(tokens[1])
        height = int(tokens[2])
        maxval = int(tokens[3])
    except ValueError:
        raise FrameIntegrityError(f'{where}: non-numeric PPM header') from None
    if width <= 0 or height <= 0:
        raise FrameIntegrityError(f'{where}: dimensions {width}x{height}')
    if width * height > MAX_PIXELS:
        raise FrameIntegrityError(
            f'{where}: {width}x{height} exceeds {MAX_PIXELS} pixels')
    if maxval != 255:
        raise FrameIntegrityError(f'{where}: maxval {maxval}, only 255 supported')
    rgb = bytes(data[offset:])
    want = width * height * 3
    if len(rgb) != want:
        raise FrameIntegrityError(
            f'{where}: {len(rgb)} pixel bytes, expected exactly {want}')
    return Raster(width, height, rgb, 'ppm')


def read_raster(path: Path) -> Raster:
    path = Path(path)
    data = path.read_bytes()
    suffix = path.suffix.lower()
    if suffix == '.png':
        return decode_png(data, where=str(path))
    if suffix == '.ppm':
        return decode_ppm(data, where=str(path))
    raise FrameIntegrityError(f'{path}: unsupported frame extension {suffix!r}')


def nonblack_count(rgb: bytes) -> int:
    return sum(1 for i in range(0, len(rgb), 3) if rgb[i:i + 3] != b'\x00\x00\x00')


# ---------------------------------------------------------------------------
# Console marker extraction
# ---------------------------------------------------------------------------

def _command_shaped(text: str) -> bool:
    low = text.lower()
    return any(token in low for token in _COMMAND_SHAPED)


def marker_records(console: bytes, patterns: Sequence[re.Pattern] = MARKER_PATTERNS
                   ) -> list[dict]:
    """Return {'text', 'offset'} for real marker lines in console bytes.

    Offsets are byte offsets in the console file, so verification does not
    depend on decoding lossy serial bytes.  Command-shaped echoes are skipped:
    a grep command line contains marker words but is not bridge output.
    """
    records: list[dict] = []
    offset = 0
    seen: set[tuple[int, str]] = set()
    for raw_line in console.splitlines(keepends=True):
        text = raw_line.rstrip(b'\r\n').decode('utf-8', 'replace')
        if text and not _command_shaped(text) and any(
                pattern.search(text) for pattern in patterns):
            key = (offset, text)
            if key not in seen:
                records.append({'text': text, 'offset': offset})
                seen.add(key)
        offset += len(raw_line)
    return records


def _has_provenance(records: Iterable[Mapping]) -> bool:
    for rec in records:
        text = str(rec.get('text') or '')
        if any(pattern.search(text) for pattern in PROVENANCE_MARKERS):
            return True
    return False


def _has_forbidden(records: Iterable[Mapping]) -> bool:
    for rec in records:
        text = str(rec.get('text') or '')
        if any(pattern.search(text) for pattern in FORBIDDEN_MARKERS):
            return True
    return False


# ---------------------------------------------------------------------------
# Capture-side recorder
# ---------------------------------------------------------------------------

class RunRecorder:
    """Seal one witness run and its captures.

    One recorder is created per evidence directory.  ``start`` refuses to
    reuse a directory that already has a ``run.json`` (a stale evidence tree is
    a fail-closed condition); ``attach`` resumes a run that is still marked
    running so separate capture commands can append to the same chain.
    """

    def __init__(self, evidence_dir: Path, *, witness: str, tiles: Sequence[str] = (),
                 run_id: str | None = None) -> None:
        self.evidence = Path(evidence_dir).expanduser().resolve()
        self.witness = str(witness)
        self.tiles = list(tiles)
        self.requested_run_id = run_id
        self.run: dict | None = None
        self.index = 0
        self.prev_chain = CHAIN_ZERO
        self.finished = False

    # -- lifecycle ---------------------------------------------------------

    def start(self, *, started_unix: float | None = None) -> dict:
        if self.run is not None:
            raise FrameIntegrityError('recorder already started/attached')
        self.evidence.mkdir(parents=True, exist_ok=True)
        run_path = self.evidence / RUN_FILE
        if run_path.exists():
            raise FrameIntegrityError(
                f'{run_path} already exists; use a fresh evidence directory '
                'instead of appending to a stale run')
        now = time.time() if started_unix is None else float(started_unix)
        run_id = self.requested_run_id or (
            time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(now)) + '-' +
            secrets.token_hex(6))
        if not RUN_ID_RE.fullmatch(run_id):
            raise FrameIntegrityError(f'run id is not valid: {run_id!r}')
        self.run = {
            'schema': RUN_SCHEMA,
            'run_id': run_id,
            'witness': self.witness,
            'tiles': self.tiles,
            'evidence': _display_path(self.evidence),
            'started_unix': now,
            'started_at': _iso_from_unix(now),
            'started_monotonic_ns': time.monotonic_ns(),
            'pid': os.getpid(),
            'host': {
                'node': platform.node(),
                'platform': platform.platform(),
                'machine': platform.machine(),
            },
            'git': _git_identity(),
            'status': 'running',
            'frame_count': 0,
            'pass': None,
        }
        _atomic_write_json(run_path, self.run)
        return self.run

    @classmethod
    def attach(cls, evidence_dir: Path) -> 'RunRecorder':
        evidence = Path(evidence_dir).expanduser().resolve()
        run_path = evidence / RUN_FILE
        try:
            run = json.loads(run_path.read_text())
        except (OSError, ValueError) as exc:
            raise FrameIntegrityError(f'{run_path}: cannot load run manifest: {exc}') from None
        if not isinstance(run, dict) or run.get('schema') != RUN_SCHEMA:
            raise FrameIntegrityError(f'{run_path}: not a {RUN_SCHEMA} manifest')
        if run.get('status') != 'running':
            raise FrameIntegrityError(
                f'{run_path}: run is {run.get("status")!r}, not running; '
                'a finished run is immutable')
        rec = cls(evidence, witness=str(run.get('witness') or 'attach'),
                  tiles=run.get('tiles') or [], run_id=run.get('run_id'))
        rec.run = run
        sidecars = sorted(evidence.rglob(f'*{FRAME_SUFFIX}'),
                          key=lambda p: p.name)
        # Chain is defined by capture_index, not by filename.
        entries = []
        for path in sidecars:
            try:
                entry = json.loads(path.read_text())
            except (OSError, ValueError) as exc:
                raise FrameIntegrityError(f'{path}: invalid sidecar: {exc}') from None
            entries.append((path, entry))
        entries.sort(key=lambda item: item[1].get('capture_index', -1))
        prev = CHAIN_ZERO
        for expected, (path, entry) in enumerate(entries):
            if entry.get('capture_index') != expected:
                raise FrameIntegrityError(f'{path}: capture_index gap at {expected}')
            if entry.get('prev_capture_sha256') != prev:
                raise FrameIntegrityError(f'{path}: capture chain mismatch')
            prev = sha256_bytes(path.read_bytes())
        rec.index = len(entries)
        rec.prev_chain = prev
        return rec

    def capture(self, png_path: Path, *, stream: str, sequence: int,
                ppm_path: Path | None = None, console_path: Path | None = None,
                markers: Sequence[str] = (), captured_unix: float | None = None,
                captured_monotonic_ns: int | None = None,
                require_markers: bool = True) -> dict:
        """Validate and seal one saved PNG (and optional PPM)."""
        if self.run is None:
            raise FrameIntegrityError('recorder not started/attached')
        if self.finished:
            raise FrameIntegrityError('run is already finished')
        png_path = Path(png_path).expanduser().resolve()
        if not png_path.is_file():
            raise FrameIntegrityError(f'captured PNG is missing: {png_path}')
        png_bytes = png_path.read_bytes()
        png_raster = decode_png(png_bytes, where=str(png_path))
        png_rel = _rel_to_root(self.evidence, png_path, 'png')

        ppm_rec = None
        if ppm_path is not None:
            ppm_path = Path(ppm_path).expanduser().resolve()
            if not ppm_path.is_file():
                raise FrameIntegrityError(f'raw PPM is missing: {ppm_path}')
            ppm_bytes = ppm_path.read_bytes()
            ppm_raster = decode_ppm(ppm_bytes, where=str(ppm_path))
            if (ppm_raster.width, ppm_raster.height) != (
                    png_raster.width, png_raster.height):
                raise FrameIntegrityError('PNG and PPM dimensions disagree')
            if ppm_raster.rgb != png_raster.rgb:
                raise FrameIntegrityError('PNG and PPM pixels disagree')
            ppm_rec = {
                'path': _rel_to_root(self.evidence, ppm_path, 'ppm'),
                'sha256': sha256_bytes(ppm_bytes),
                'size': len(ppm_bytes),
            }

        stream = str(stream).strip()
        if not stream:
            raise FrameIntegrityError('stream is empty')
        if not _is_int(sequence) or sequence < 0:
            raise FrameIntegrityError(f'sequence is not a non-negative int: {sequence!r}')

        now = time.time() if captured_unix is None else float(captured_unix)
        mono = (time.monotonic_ns() if captured_monotonic_ns is None
                else int(captured_monotonic_ns))
        started = float(self.run['started_unix'])
        if now < started - TIME_TOLERANCE_S:
            raise FrameIntegrityError(
                f'capture time {now} predates run start {started}')
        if mono < int(self.run['started_monotonic_ns']):
            raise FrameIntegrityError('capture monotonic time predates run start')

        console_rec, marker_recs = self._console_link(console_path)
        for marker in markers:
            marker = str(marker)
            if marker not in [rec['text'] for rec in marker_recs]:
                raise FrameIntegrityError(
                    f'caller marker is not in the console prefix: {marker[:120]!r}')
        if require_markers and not _has_provenance(marker_recs):
            raise FrameIntegrityError(
                'no NAC_RT_GLDIAG/NAC_RT_BRIDGE_LOADED/NAC_RT_STREAM_CONNECTED '
                'marker in the console prefix')
        if _has_forbidden(marker_recs):
            raise FrameIntegrityError(
                'emulator-drawn page marker in the console prefix (G8)')

        sidecar = {
            'schema': FRAME_SCHEMA,
            'run_id': self.run['run_id'],
            'capture_id': 'cap-' + secrets.token_hex(16),
            'capture_index': self.index,
            'prev_capture_sha256': self.prev_chain,
            'stream': stream,
            'sequence': sequence,
            'captured_unix': now,
            'captured_at': _iso_from_unix(now),
            'captured_monotonic_ns': mono,
            'width': png_raster.width,
            'height': png_raster.height,
            'rgb_sha256': sha256_bytes(png_raster.rgb),
            'nonblack': nonblack_count(png_raster.rgb),
            'png': {
                'path': png_rel,
                'sha256': sha256_bytes(png_bytes),
                'size': len(png_bytes),
            },
            'ppm': ppm_rec,
            'console': console_rec,
            'markers': marker_recs,
        }
        sidecar_path = png_path.with_name(png_path.stem + FRAME_SUFFIX)
        if sidecar_path.exists():
            raise FrameIntegrityError(f'sidecar already exists: {sidecar_path}')
        payload = (json.dumps(sidecar, indent=2, sort_keys=True) + '\n').encode()
        _atomic_write_bytes(sidecar_path, payload)
        self.prev_chain = sha256_bytes(payload)
        self.index += 1
        return {'sidecar': str(sidecar_path), **sidecar}

    def _console_link(self, console_path: Path | None) -> tuple[dict | None, list[dict]]:
        """Snapshot the console prefix and extract marker lines."""
        if console_path is None:
            existing = self.evidence / CONSOLE_FILE
            if existing.is_file():
                console_path = existing
        if console_path is None:
            return None, []
        console_path = Path(console_path).expanduser().resolve()
        if not console_path.is_file():
            raise FrameIntegrityError(f'console is missing: {console_path}')
        data = console_path.read_bytes()
        if len(data) > MAX_CONSOLE_PREFIX:
            raise FrameIntegrityError(
                f'console prefix exceeds {MAX_CONSOLE_PREFIX} bytes')
        return ({
            'path': CONSOLE_FILE,
            'prefix_size': len(data),
            'prefix_sha256': sha256_bytes(data),
        }, marker_records(data))

    def finish(self, *, summary_path: Path | None = None,
               console_path: Path | None = None,
               pass_: bool | None = None, tag: str | None = None,
               extra: Mapping[str, Any] | None = None) -> dict:
        if self.run is None:
            raise FrameIntegrityError('recorder not started/attached')
        if self.finished:
            return self.run
        console_rec = None
        source = Path(console_path).expanduser().resolve() if console_path else None
        dest = self.evidence / CONSOLE_FILE
        if source is not None:
            if not source.is_file():
                raise FrameIntegrityError(f'console is missing: {source}')
            if source != dest:
                _atomic_write_bytes(dest, source.read_bytes())
        if dest.is_file():
            data = dest.read_bytes()
            console_rec = {
                'path': CONSOLE_FILE,
                'sha256': sha256_bytes(data),
                'size': len(data),
            }
        summary_rec = None
        if summary_path is not None:
            summary = Path(summary_path).expanduser().resolve()
            if not summary.is_file():
                raise FrameIntegrityError(f'summary is missing: {summary}')
            data = summary.read_bytes()
            summary_rec = {
                'path': _rel_to_root(self.evidence, summary, 'summary'),
                'sha256': sha256_bytes(data),
                'size': len(data),
            }
        now = time.time()
        self.run.update({
            'status': 'finished',
            'finished_unix': now,
            'finished_at': _iso_from_unix(now),
            'finished_monotonic_ns': time.monotonic_ns(),
            'frame_count': self.index,
            'capture_chain_sha256': self.prev_chain,
            'console': console_rec,
            'summary': summary_rec,
            'pass': (None if pass_ is None else bool(pass_)),
            'tag': tag,
        })
        if extra:
            for key, value in extra.items():
                if key in self.run:
                    raise FrameIntegrityError(
                        f'extra field would overwrite run field {key!r}')
                self.run[key] = value
        _atomic_write_json(self.evidence / RUN_FILE, self.run)
        self.finished = True
        return self.run


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def _problem(code: str, message: str, artifact: Any = None) -> dict:
    if code not in CODES:
        raise AssertionError(f'unknown problem code {code!r}')
    out = {'code': code, 'message': message}
    if artifact is not None:
        out['artifact'] = str(artifact)
    return out


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text())


def _add(problems: list[dict], code: str, message: str, artifact: Any = None) -> None:
    problems.append(_problem(code, message, artifact))


def _iter_frame_refs(value: Any, path: str = '') -> Iterator[tuple[str, dict]]:
    """Yield dicts that look like a witness summary frame reference."""
    if isinstance(value, dict):
        keys = set(value)
        frame_like = (
            'sha256' in keys and (
                'png' in keys or 'ppm' in keys or 'w' in keys or 'h' in keys
                or 'stream' in keys or 'sequence' in keys))
        if frame_like:
            yield path or '<root>', value
            return
        for key, child in value.items():
            yield from _iter_frame_refs(child, f'{path}.{key}' if path else str(key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _iter_frame_refs(child, f'{path}[{index}]')


def _summary_frame_refs(summary: Any) -> list[tuple[str, dict]]:
    return list(_iter_frame_refs(summary))


def _validate_run(run: dict, root: Path, *, now: float,
                  allow_unfinished: bool) -> list[dict]:
    problems: list[dict] = []
    if run.get('schema') != RUN_SCHEMA:
        _add(problems, 'RUN_SCHEMA_UNKNOWN',
             f'run.json schema is {run.get("schema")!r}, expected {RUN_SCHEMA!r}')
        return problems
    run_id = run.get('run_id')
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        _add(problems, 'RUN_ID_INVALID', f'run_id is invalid: {run_id!r}')
    started = run.get('started_unix')
    if not _is_num(started) or float(started) <= 0:
        _add(problems, 'RUN_TIME_INVALID',
             f'started_unix is invalid: {started!r}')
        started = None
    else:
        started = float(started)
        parsed = parse_iso(run.get('started_at'))
        if parsed is None or abs(parsed - started) > TIME_TOLERANCE_S:
            _add(problems, 'RUN_TIME_INVALID',
                 'started_at does not match started_unix')
        if started > now + FUTURE_SKEW_S:
            _add(problems, 'RUN_FUTURE', 'run start is in the future')
    mono = run.get('started_monotonic_ns')
    if not _is_int(mono) or mono < 0:
        _add(problems, 'RUN_TIME_INVALID',
             f'started_monotonic_ns is invalid: {mono!r}')
    evidence = run.get('evidence')
    if not isinstance(evidence, str) or not evidence.strip():
        _add(problems, 'RUN_EVIDENCE_MISMATCH', 'run.evidence is empty')
    else:
        ref = Path(evidence)
        resolved = ref.resolve() if ref.is_absolute() else (ROOT / ref).resolve()
        if resolved != root.resolve():
            _add(problems, 'RUN_EVIDENCE_MISMATCH',
                 f'run.evidence={evidence!r} resolves to {resolved}, '
                 f'not {root}')
    status = run.get('status')
    if status not in ('running', 'finished'):
        _add(problems, 'RUN_MANIFEST_INVALID',
             f'run.status is {status!r}, expected running/finished')
    if status == 'running' and not allow_unfinished:
        _add(problems, 'RUN_NOT_FINISHED',
             'run is still running (crashed or never finalized)')
    finished = run.get('finished_unix')
    if status == 'finished':
        if not _is_num(finished) or float(finished) <= 0:
            _add(problems, 'RUN_TIME_INVALID',
                 f'finished_unix is invalid: {finished!r}')
        else:
            finished = float(finished)
            parsed = parse_iso(run.get('finished_at'))
            if parsed is None or abs(parsed - finished) > TIME_TOLERANCE_S:
                _add(problems, 'RUN_TIME_INVALID',
                     'finished_at does not match finished_unix')
            if started is not None and finished < started - TIME_TOLERANCE_S:
                _add(problems, 'RUN_TIME_INVALID',
                     f'run finished ({finished}) before it started ({started})')
            if finished > now + FUTURE_SKEW_S:
                _add(problems, 'RUN_FUTURE', 'run finish is in the future')
            fmono = run.get('finished_monotonic_ns')
            if (not _is_int(fmono) or not _is_int(mono)
                    or fmono < mono):
                _add(problems, 'RUN_TIME_INVALID',
                     'finished_monotonic_ns is invalid/inverted')
    frame_count = run.get('frame_count')
    if not _is_int(frame_count) or frame_count < 0:
        _add(problems, 'RUN_MANIFEST_INVALID',
             f'frame_count is invalid: {frame_count!r}')
    chain = run.get('capture_chain_sha256')
    if status == 'finished' and chain is not None and not _is_sha(chain):
        _add(problems, 'RUN_MANIFEST_INVALID',
             f'capture_chain_sha256 is invalid: {chain!r}')
    if run.get('pass') is not None and not isinstance(run.get('pass'), bool):
        _add(problems, 'RUN_MANIFEST_INVALID',
             f'pass is {run.get("pass")!r}, expected bool/null')
    return problems


def _validate_summary(run: dict, root: Path) -> tuple[list[dict], Any | None]:
    problems: list[dict] = []
    ref = run.get('summary')
    if ref is None:
        return problems, None
    if not isinstance(ref, dict):
        _add(problems, 'RUN_SUMMARY_MISSING',
             'run.summary is not an object')
        return problems, None
    try:
        path = _resolve_inside(root, ref.get('path'), 'summary')
    except FrameIntegrityError as exc:
        _add(problems, 'FRAME_PATH_INVALID', str(exc), ref.get('path'))
        return problems, None
    if not path.is_file():
        _add(problems, 'RUN_SUMMARY_MISSING', f'summary is missing: {path}', path)
        return problems, None
    data = path.read_bytes()
    if ref.get('size') != len(data):
        _add(problems, 'RUN_SUMMARY_HASH_MISMATCH',
             f'summary size {len(data)} != {ref.get("size")!r}', path)
    if ref.get('sha256') != sha256_bytes(data):
        _add(problems, 'RUN_SUMMARY_HASH_MISMATCH',
             'summary bytes do not match run.json', path)
    try:
        summary = json.loads(data)
    except ValueError as exc:
        _add(problems, 'RUN_SUMMARY_HASH_MISMATCH',
             f'summary is not valid JSON: {exc}', path)
        return problems, None
    if run.get('pass') is True and isinstance(summary, dict) and summary.get('pass') is False:
        _add(problems, 'RUN_VERDICT_MISMATCH',
             'run says pass=true but summary says pass=false', path)
    if run.get('pass') is False and isinstance(summary, dict) and summary.get('pass') is True:
        _add(problems, 'RUN_VERDICT_MISMATCH',
             'run says pass=false but summary says pass=true', path)
    return problems, summary


def _parse_sidecar(path: Path) -> tuple[dict | None, list[dict], str | None]:
    problems: list[dict] = []
    try:
        entry = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        _add(problems, 'FRAME_SIDECAR_INVALID',
             f'cannot parse sidecar: {exc}', path)
        return None, problems, None
    if not isinstance(entry, dict):
        _add(problems, 'FRAME_SIDECAR_INVALID',
             'sidecar is not a JSON object', path)
        return None, problems, None
    if entry.get('schema') != FRAME_SCHEMA:
        _add(problems, 'FRAME_SCHEMA_UNKNOWN',
             f'sidecar schema is {entry.get("schema")!r}', path)
        return None, problems, None
    return entry, problems, sha256_bytes(path.read_bytes())


def _verify_sidecar(entry: dict, path: Path, root: Path, run: dict, *,
                    now: float, expected_size: tuple[int, int],
                    check_mtime: bool = True) -> list[dict]:
    problems: list[dict] = []
    run_id = run.get('run_id')
    if entry.get('run_id') != run_id:
        _add(problems, 'FRAME_RUN_MISMATCH',
             f'sidecar run_id={entry.get("run_id")!r} != {run_id!r}', path)
    capture_id = entry.get('capture_id')
    if not isinstance(capture_id, str) or not capture_id.startswith('cap-'):
        _add(problems, 'FRAME_CAPTURE_ID_INVALID',
             f'capture_id is invalid: {capture_id!r}', path)
    index = entry.get('capture_index')
    if not _is_int(index) or index < 0:
        _add(problems, 'FRAME_INDEX_GAP',
             f'capture_index is invalid: {index!r}', path)
    if not _is_sha(entry.get('prev_capture_sha256')):
        _add(problems, 'FRAME_CHAIN_MISMATCH',
             'prev_capture_sha256 is missing/invalid', path)
    stream = entry.get('stream')
    if not isinstance(stream, str) or not stream.strip():
        _add(problems, 'FRAME_SUMMARY_FIELD_MISMATCH',
             f'stream is invalid: {stream!r}', path)
    sequence = entry.get('sequence')
    if not _is_int(sequence) or sequence < 0:
        _add(problems, 'FRAME_SUMMARY_FIELD_MISMATCH',
             f'sequence is invalid: {sequence!r}', path)

    captured = entry.get('captured_unix')
    if not _is_num(captured) or float(captured) <= 0:
        _add(problems, 'FRAME_TIME_INVALID',
             f'captured_unix is invalid: {captured!r}', path)
    else:
        captured = float(captured)
        parsed = parse_iso(entry.get('captured_at'))
        if parsed is None or abs(parsed - captured) > TIME_TOLERANCE_S:
            _add(problems, 'FRAME_TIME_INVALID',
                 'captured_at does not match captured_unix', path)
        started = run.get('started_unix')
        finished = run.get('finished_unix')
        if _is_num(started) and captured < float(started) - TIME_TOLERANCE_S:
            _add(problems, 'FRAME_TIME_BEFORE_RUN',
                 f'capture {captured} predates run start {started} (stale)', path)
        if _is_num(finished) and captured > float(finished) + TIME_TOLERANCE_S:
            _add(problems, 'FRAME_TIME_AFTER_RUN',
                 f'capture {captured} postdates run finish {finished}', path)
        if captured > now + FUTURE_SKEW_S:
            _add(problems, 'FRAME_TIME_FUTURE',
                 f'capture {captured} is in the future', path)
    mono = entry.get('captured_monotonic_ns')
    if not _is_int(mono) or mono < 0:
        _add(problems, 'FRAME_TIME_INVALID',
             f'captured_monotonic_ns is invalid: {mono!r}', path)
    else:
        started_m = run.get('started_monotonic_ns')
        finished_m = run.get('finished_monotonic_ns')
        if _is_int(started_m) and mono < started_m:
            _add(problems, 'FRAME_TIME_BEFORE_RUN',
                 'capture monotonic time predates run start', path)
        if _is_int(finished_m) and mono > finished_m:
            _add(problems, 'FRAME_TIME_AFTER_RUN',
                 'capture monotonic time postdates run finish', path)

    width = entry.get('width')
    height = entry.get('height')
    if (width, height) != expected_size:
        _add(problems, 'FRAME_DIM_MISMATCH',
             f'sidecar dimensions {width}x{height} != '
             f'{expected_size[0]}x{expected_size[1]}', path)
    rgb_sha = entry.get('rgb_sha256')
    if not _is_sha(rgb_sha):
        _add(problems, 'FRAME_RGB_HASH_MISMATCH',
             f'rgb_sha256 is invalid: {rgb_sha!r}', path)

    png_ref = entry.get('png')
    if not isinstance(png_ref, dict):
        _add(problems, 'FRAME_PNG_MISSING', 'sidecar has no png object', path)
        return problems
    try:
        png_path = _resolve_inside(root, png_ref.get('path'), 'png')
    except FrameIntegrityError as exc:
        _add(problems, 'FRAME_PATH_INVALID', str(exc), path)
        return problems
    if not png_path.is_file():
        _add(problems, 'FRAME_PNG_MISSING', f'PNG is missing: {png_path}', png_path)
        return problems
    png_bytes = png_path.read_bytes()
    if check_mtime and _is_num(run.get('started_unix')):
        mtime = png_path.stat().st_mtime
        if mtime < float(run['started_unix']) - 300.0:
            _add(problems, 'FRAME_MTIME_STALE',
                 f'PNG mtime {mtime:.0f} predates run start '
                 f'{run["started_unix"]:.0f} by more than 300s', png_path)
    if png_ref.get('size') != len(png_bytes):
        _add(problems, 'FRAME_PNG_HASH_MISMATCH',
             f'PNG size {len(png_bytes)} != {png_ref.get("size")!r}', png_path)
    if png_ref.get('sha256') != sha256_bytes(png_bytes):
        _add(problems, 'FRAME_PNG_HASH_MISMATCH',
             'PNG bytes do not match the sidecar', png_path)
    try:
        png_raster = decode_png(png_bytes, where=str(png_path))
    except FrameIntegrityError as exc:
        _add(problems, 'FRAME_PNG_CORRUPT', str(exc), png_path)
        png_raster = None
    if png_raster is not None:
        if (png_raster.width, png_raster.height) != (width, height):
            _add(problems, 'FRAME_DIM_MISMATCH',
                 f'PNG is {png_raster.width}x{png_raster.height}, sidecar '
                 f'{width}x{height}', png_path)
        if sha256_bytes(png_raster.rgb) != rgb_sha:
            _add(problems, 'FRAME_RGB_HASH_MISMATCH',
                 'PNG raw RGB hash does not match the sidecar', png_path)
        nonblack = nonblack_count(png_raster.rgb)
        if isinstance(entry.get('nonblack'), int) and entry['nonblack'] != nonblack:
            _add(problems, 'FRAME_NONBLACK_MISMATCH',
                 f'nonblack={nonblack} != sidecar {entry["nonblack"]}', png_path)
        if nonblack == 0:
            _add(problems, 'FRAME_BLACK', 'captured PNG is all black', png_path)

    ppm_ref = entry.get('ppm')
    if ppm_ref is not None:
        if not isinstance(ppm_ref, dict):
            _add(problems, 'FRAME_PPM_MISSING', 'ppm is not an object', path)
        else:
            try:
                ppm_path = _resolve_inside(root, ppm_ref.get('path'), 'ppm')
            except FrameIntegrityError as exc:
                _add(problems, 'FRAME_PATH_INVALID', str(exc), path)
                ppm_path = None
            if ppm_path is not None:
                if not ppm_path.is_file():
                    _add(problems, 'FRAME_PPM_MISSING',
                         f'PPM is missing: {ppm_path}', ppm_path)
                else:
                    ppm_bytes = ppm_path.read_bytes()
                    if check_mtime and _is_num(run.get('started_unix')):
                        mtime = ppm_path.stat().st_mtime
                        if mtime < float(run['started_unix']) - 300.0:
                            _add(problems, 'FRAME_MTIME_STALE',
                                 f'PPM mtime {mtime:.0f} predates run start '
                                 f'{run["started_unix"]:.0f} by more than 300s',
                                 ppm_path)
                    if ppm_ref.get('size') != len(ppm_bytes):
                        _add(problems, 'FRAME_PPM_HASH_MISMATCH',
                             f'PPM size {len(ppm_bytes)} != '
                             f'{ppm_ref.get("size")!r}', ppm_path)
                    if ppm_ref.get('sha256') != sha256_bytes(ppm_bytes):
                        _add(problems, 'FRAME_PPM_HASH_MISMATCH',
                             'PPM bytes do not match the sidecar', ppm_path)
                    try:
                        ppm_raster = decode_ppm(ppm_bytes, where=str(ppm_path))
                    except FrameIntegrityError as exc:
                        _add(problems, 'FRAME_PPM_CORRUPT', str(exc), ppm_path)
                        ppm_raster = None
                    if ppm_raster is not None and png_raster is not None:
                        if ppm_raster.rgb != png_raster.rgb:
                            _add(problems, 'FRAME_PIXELS_DISAGREE',
                                 'PPM and PNG pixels disagree', ppm_path)

    console_ref = entry.get('console')
    if not isinstance(console_ref, dict):
        _add(problems, 'FRAME_CONSOLE_MISSING',
             'sidecar has no console prefix', path)
    else:
        try:
            console_path = _resolve_inside(root, console_ref.get('path'), 'console')
        except FrameIntegrityError as exc:
            _add(problems, 'FRAME_PATH_INVALID', str(exc), path)
            console_path = None
        if console_path is not None:
            if not console_path.is_file():
                _add(problems, 'FRAME_CONSOLE_MISSING',
                     f'linked console is missing: {console_path}', console_path)
            else:
                console_bytes = console_path.read_bytes()
                size = console_ref.get('prefix_size')
                if not _is_int(size) or size < 0:
                    _add(problems, 'FRAME_CONSOLE_PREFIX_MISMATCH',
                         f'console prefix_size is invalid: {size!r}', console_path)
                elif len(console_bytes) < size:
                    _add(problems, 'FRAME_CONSOLE_TRUNCATED',
                         f'console has {len(console_bytes)} bytes, prefix needs '
                         f'{size}', console_path)
                elif sha256_bytes(console_bytes[:size]) != console_ref.get('prefix_sha256'):
                    _add(problems, 'FRAME_CONSOLE_PREFIX_MISMATCH',
                         'console prefix hash does not match the sidecar',
                         console_path)
                markers = entry.get('markers')
                if not isinstance(markers, list) or not markers:
                    _add(problems, 'FRAME_MARKER_MISSING',
                         'sidecar has no console marker lines', path)
                    markers = []
                for position, marker in enumerate(markers):
                    if not isinstance(marker, dict):
                        _add(problems, 'FRAME_MARKER_OFFSET_MISMATCH',
                             f'marker[{position}] is not an object', path)
                        continue
                    text = marker.get('text')
                    offset = marker.get('offset')
                    if not isinstance(text, str) or not text:
                        _add(problems, 'FRAME_MARKER_OFFSET_MISMATCH',
                             f'marker[{position}] has no text', path)
                        continue
                    if not _is_int(offset) or offset < 0:
                        _add(problems, 'FRAME_MARKER_OFFSET_MISMATCH',
                             f'marker[{position}] has no valid offset', path)
                        continue
                    encoded = text.encode('utf-8')
                    prefix_limit = size if _is_int(size) and size >= 0 else len(console_bytes)
                    if offset + len(encoded) > prefix_limit:
                        _add(problems, 'FRAME_MARKER_OFFSET_MISMATCH',
                             f'marker[{position}] runs past the capture prefix',
                             path)
                    elif console_bytes[offset:offset + len(encoded)] != encoded:
                        _add(problems, 'FRAME_MARKER_OFFSET_MISMATCH',
                             f'marker[{position}] text/offset is not in the '
                             'console', path)
                if markers and not _has_provenance(markers):
                    _add(problems, 'FRAME_MARKER_MISSING',
                         'no real bridge marker in the capture prefix', path)
                if markers and _has_forbidden(markers):
                    _add(problems, 'FRAME_DRAWN_PAGE',
                         'emulator-drawn page marker in the capture prefix', path)
                if any(CAPTURE_SKIP_MARKER.search(str(m.get('text') or ''))
                       for m in markers if isinstance(m, dict)):
                    _add(problems, 'FRAME_CAPTURE_SKIP',
                         'NAC_RT_CAPTURE_SKIP in the capture prefix', path)
    return problems


def _check_chain(entries: list[tuple[Path, dict, str]], run: dict,
                 problems: list[dict]) -> list[tuple[Path, dict, str]]:
    ordered = sorted(entries, key=lambda item: item[1].get('capture_index', -1))
    prev = CHAIN_ZERO
    for expected, (path, entry, digest) in enumerate(ordered):
        if entry.get('capture_index') != expected:
            _add(problems, 'FRAME_INDEX_GAP',
                 f'capture_index {entry.get("capture_index")!r} at position '
                 f'{expected}', path)
        if entry.get('prev_capture_sha256') != prev:
            _add(problems, 'FRAME_CHAIN_MISMATCH',
                 'prev_capture_sha256 does not match the previous sidecar', path)
        prev = digest
    if run.get('capture_chain_sha256') != prev:
        _add(problems, 'FRAME_COUNT_MISMATCH',
             f'run capture_chain_sha256={run.get("capture_chain_sha256")!r} '
             f'!= computed {prev!r}')
    if run.get('frame_count') != len(ordered):
        _add(problems, 'FRAME_COUNT_MISMATCH',
             f'run frame_count={run.get("frame_count")!r} != '
             f'{len(ordered)} sidecars')
    return ordered


def _cross_run_duplicates(root: Path, run: dict, entries: list[tuple[Path, dict, str]],
                          scan_root: Path | None, problems: list[dict]) -> None:
    if scan_root is None:
        return
    scan_root = Path(scan_root).expanduser().resolve()
    if not scan_root.is_dir():
        _add(problems, 'RUN_SCAN_ROOT_MISSING',
             f'scan root is missing: {scan_root}', scan_root)
        return
    own_capture_ids = {entry.get('capture_id') for _, entry, _ in entries}
    for dirpath, dirnames, filenames in os.walk(scan_root, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '__pycache__')]
        if RUN_FILE not in filenames:
            continue
        other_run_path = Path(dirpath) / RUN_FILE
        try:
            other = json.loads(other_run_path.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(other, dict) or other.get('schema') != RUN_SCHEMA:
            continue
        other_resolved = Path(dirpath).resolve()
        if other_resolved == root.resolve():
            continue
        if other.get('run_id') == run.get('run_id'):
            _add(problems, 'RUN_DUPLICATE_ID',
                 f'same run_id also appears at {other_run_path}', other_run_path)
        if not own_capture_ids:
            continue
        for sidecar in other_resolved.rglob(f'*{FRAME_SUFFIX}'):
            try:
                entry = json.loads(sidecar.read_text())
            except (OSError, ValueError):
                continue
            if not isinstance(entry, dict) or entry.get('schema') != FRAME_SCHEMA:
                continue
            if entry.get('capture_id') in own_capture_ids:
                _add(problems, 'FRAME_CAPTURE_ID_INVALID',
                     f'capture_id {entry.get("capture_id")!r} is also at '
                     f'{sidecar}', sidecar)


def _check_summary_refs(summary: Any, entries: list[tuple[Path, dict, str]],
                        problems: list[dict]) -> None:
    if summary is None:
        return
    by_png: dict[str, dict] = {}
    by_rgb: dict[str, dict] = {}
    for path, entry, _ in entries:
        png_ref = entry.get('png') or {}
        name = Path(str(png_ref.get('path') or '')).name
        if name:
            by_png[name] = entry
        rgb = entry.get('rgb_sha256')
        if isinstance(rgb, str):
            by_rgb[rgb] = entry
    refs = _summary_frame_refs(summary)
    for where, ref in refs:
        sha = ref.get('sha256')
        if not _is_sha(sha):
            _add(problems, 'FRAME_SUMMARY_HASH_MISMATCH',
                 f'{where}: sha256 is missing/invalid')
            continue
        png_name = Path(str(ref.get('png') or '')).name if ref.get('png') else ''
        entry = by_png.get(png_name) or by_rgb.get(sha)
        if entry is None:
            _add(problems, 'FRAME_SUMMARY_REF_MISSING',
                 f'{where}: summary references {png_name or sha}, but no '
                 'linked sidecar exists')
            continue
        if entry.get('rgb_sha256') != sha:
            _add(problems, 'FRAME_SUMMARY_HASH_MISMATCH',
                 f'{where}: summary sha256={sha} != sidecar '
                 f'{entry.get("rgb_sha256")}')
        field_map = {'w': 'width', 'h': 'height',
                     'stream': 'stream', 'sequence': 'sequence'}
        for key, entry_key in field_map.items():
            if key in ref and ref[key] != entry.get(entry_key):
                _add(problems, 'FRAME_SUMMARY_FIELD_MISMATCH',
                     f'{where}: {key}={ref[key]!r} != sidecar '
                     f'{entry.get(entry_key)!r}')


def verify_evidence(evidence_dir: Path, *, scan_root: Path | None = None,
                    now: float | None = None, allow_unfinished: bool = False,
                    expected_size: tuple[int, int] = EXPECTED_SIZE,
                    max_age_seconds: float | None = None,
                    allow_unlinked_pngs: bool = False,
                    check_mtime: bool = True) -> dict:
    """Audit one sealed run; return a report with ``pass`` and problems."""
    root = Path(evidence_dir).expanduser().resolve()
    now = time.time() if now is None else float(now)
    report = {
        'schema': REPORT_SCHEMA,
        'tool': 'frame_provenance',
        'evidence': str(root),
        'run_id': None,
        'pass': False,
        'problems': [],
        'warnings': [],
        'checked': {'sidecars': 0, 'frames': 0},
        'limits': [
            'No signature/trusted clock: a forger who rewrites every manifest '
            'consistently is not detectable.',
            'Proves artifact identity, PNG integrity and run linkage; it does '
            'not prove the screen is the correct shipped screen.',
            'Filesystem mtimes are not used (git checkout rewrites them); '
            'capture/run times come from the manifests.',
            'Pre-contract evidence without run.json/sidecars is unlinked and '
            'fails closed.',
            'Only 8-bit non-interlaced PNGs are accepted; other valid PNG '
            'forms fail closed.',
        ],
    }
    problems = report['problems']

    if not root.is_dir():
        _add(problems, 'RUN_DIR_MISSING', f'evidence directory is missing: {root}')
        return report
    run_path = root / RUN_FILE
    if not run_path.is_file():
        _add(problems, 'RUN_MANIFEST_MISSING',
             f'{run_path} is missing; this evidence predates the run-linkage '
             'contract or was never sealed')
        return report
    try:
        run = _load_json(run_path)
    except (OSError, ValueError) as exc:
        _add(problems, 'RUN_MANIFEST_INVALID',
             f'cannot parse {run_path}: {exc}', run_path)
        return report
    if not isinstance(run, dict):
        _add(problems, 'RUN_MANIFEST_INVALID',
             f'{run_path} is not a JSON object', run_path)
        return report
    report['run_id'] = run.get('run_id')
    problems.extend(_validate_run(run, root, now=now,
                                  allow_unfinished=allow_unfinished))

    if max_age_seconds is not None:
        finished = run.get('finished_unix')
        if _is_num(finished) and now - float(finished) > float(max_age_seconds):
            _add(problems, 'RUN_STALE',
                 f'run finished {now - float(finished):.0f}s ago, older than '
                 f'--max-age-hours')

    summary_problems, summary = _validate_summary(run, root)
    problems.extend(summary_problems)

    sidecar_paths = sorted(root.rglob(f'*{FRAME_SUFFIX}'))
    parsed: list[tuple[Path, dict, str]] = []
    for path in sidecar_paths:
        entry, side_problems, digest = _parse_sidecar(path)
        problems.extend(side_problems)
        if entry is not None and digest is not None:
            parsed.append((path, entry, digest))
    report['checked']['sidecars'] = len(parsed)
    report['checked']['frames'] = len(parsed)
    ordered = _check_chain(parsed, run, problems)

    seen_capture_ids: dict[str, Path] = {}
    seen_pngs: dict[str, Path] = {}
    for path, entry, _ in ordered:
        capture_id = entry.get('capture_id')
        if isinstance(capture_id, str):
            if capture_id in seen_capture_ids:
                _add(problems, 'FRAME_CAPTURE_ID_INVALID',
                     f'capture_id {capture_id!r} repeats within the run '
                     f'(also {seen_capture_ids[capture_id]})', path)
            else:
                seen_capture_ids[capture_id] = path
        png_ref = entry.get('png') or {}
        png_rel = png_ref.get('path') if isinstance(png_ref, dict) else None
        if isinstance(png_rel, str):
            try:
                png_key = _resolve_inside(root, png_rel, 'png').as_posix()
            except FrameIntegrityError:
                png_key = None
            if png_key is not None:
                if png_key in seen_pngs:
                    _add(problems, 'FRAME_ARTIFACT_DUPLICATE',
                         f'PNG {png_rel!r} is referenced by another capture '
                         f'({seen_pngs[png_key]})', path)
                else:
                    seen_pngs[png_key] = path

    for path, entry, _ in ordered:
        problems.extend(_verify_sidecar(
            entry, path, root, run, now=now, expected_size=expected_size,
            check_mtime=check_mtime))

    _check_summary_refs(summary, ordered, problems)
    _cross_run_duplicates(root, run, ordered, scan_root, problems)

    if not allow_unlinked_pngs:
        linked = set()
        for _, entry, _ in ordered:
            ref = entry.get('png') or {}
            if isinstance(ref, dict) and isinstance(ref.get('path'), str):
                try:
                    linked.add(_resolve_inside(root, ref['path'], 'png').resolve())
                except FrameIntegrityError:
                    pass
        for png in sorted(root.rglob('*.png')):
            if png.resolve() not in linked:
                _add(problems, 'FRAME_PNG_UNLINKED',
                     f'PNG has no sidecar in the sealed run: {png}', png)

    if run.get('pass') is True and not ordered:
        _add(problems, 'RUN_NO_LINKED_CAPTURES',
             'run says pass=true but there are no linked captures')
    if run.get('frame_count') == 0 and ordered:
        _add(problems, 'FRAME_COUNT_MISMATCH',
             'run says frame_count=0 but sidecars exist')

    report['pass'] = not problems
    return report


# ---------------------------------------------------------------------------
# Synthetic self-test (no QEMU, no repo evidence)
# ---------------------------------------------------------------------------

def _selftest_console() -> bytes:
    return (
        'guest boot\r\n'
        'NAC_RT_BRIDGE_LOADED\r\n'
        'NAC_RT_GLDIAG swap#0 draw_fb=0 read_fb=0 exposed=1 '
        'renderer=Gallium 0.4 on softpipe\r\n'
        'NAC_RT_STREAM_CONNECTED=10.0.2.2:5556\r\n'
        'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml\r\n'
    ).encode()


def _make_selftest_run(base: Path, *, size=(8, 8), console: bytes | None = None,
                       png_rgb: bytes | None = None,
                       require_markers: bool = True) -> tuple[Path, RunRecorder]:
    evidence = base / 'evidence' / 'run1'
    evidence.mkdir(parents=True)
    console_bytes = _selftest_console() if console is None else console
    live = base / 'live-console.log'
    live.write_bytes(console_bytes)
    width, height = size
    rgb = png_rgb if png_rgb is not None else bytes(
        (x * 7 + y * 13) & 0xFF for y in range(height) for x in range(width)
        for _ in range(3))
    png_path = evidence / 'frame.png'
    png_path.write_bytes(encode_png(width, height, rgb))
    ppm_path = evidence / 'frame.ppm'
    ppm_path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + rgb)
    rec = RunRecorder(evidence, witness='frame_provenance_selftest',
                      tiles=['media'])
    rec.start()
    rec.capture(png_path, ppm_path=ppm_path, stream='media', sequence=1,
                console_path=live, require_markers=require_markers)
    summary = {
        'pass': True,
        'detail': {'media': {'open': True, 'frame': {
            'w': width, 'h': height, 'stream': 'media', 'sequence': 1,
            'sha256': sha256_bytes(rgb), 'png': 'frame.png',
        }}},
    }
    summary_path = evidence / 'summary.json'
    summary_path.write_text(json.dumps(summary))
    rec.finish(summary_path=summary_path, console_path=live, pass_=True,
               tag='final')
    return evidence, rec


def run_self_test(verbose: bool = True) -> int:
    checks = 0

    def check(report: dict, ok: bool, label: str) -> None:
        nonlocal checks
        if bool(report.get('pass')) != ok:
            raise AssertionError(
                f'FRAME-PROVENANCE SELF-TEST FAIL: {label}: '
                f'pass={report.get("pass")} problems={report.get("problems")}')
        checks += 1
        if verbose:
            print(f'PASS {label}', flush=True)

    def codes(report: dict) -> set[str]:
        return {p['code'] for p in report.get('problems', [])}

    with tempfile.TemporaryDirectory(prefix='frame-provenance-selftest-') as td:
        base = Path(td)
        ev, _ = _make_selftest_run(base / 'good')
        good = verify_evidence(ev, expected_size=(8, 8))
        check(good, True, 'sealed run with intact PNG/PPM/console passes')

        # Missing PNG.
        missing = base / 'missing-png'
        shutil.copytree(ev, missing)
        (missing / 'frame.png').unlink()
        report = verify_evidence(missing, expected_size=(8, 8))
        check(report, False, 'missing PNG fails closed')
        assert 'FRAME_PNG_MISSING' in codes(report), codes(report)

        # Corrupted PNG (CRC mismatch) with a sidecar updated to its bytes so
        # only the decoder can catch it.
        corrupt = base / 'corrupt-png'
        shutil.copytree(ev, corrupt)
        png = corrupt / 'frame.png'
        data = bytearray(png.read_bytes())
        data[40] ^= 0xFF
        png.write_bytes(data)
        _restamp_png_sidecar(corrupt, png)
        report = verify_evidence(corrupt, expected_size=(8, 8))
        check(report, False, 'PNG with a bad chunk CRC fails closed')
        assert 'FRAME_PNG_CORRUPT' in codes(report), codes(report)

        # Wrong raw-RGB hash in the sidecar (but PNG bytes/hash intact).
        wrong_hash = base / 'wrong-rgb-hash'
        shutil.copytree(ev, wrong_hash)
        _mutate_sidecar(wrong_hash, lambda d: d.__setitem__('rgb_sha256', 'f' * 64),
                        reseal=True)
        report = verify_evidence(wrong_hash, expected_size=(8, 8))
        check(report, False, 'wrong raw-RGB hash fails closed')
        assert 'FRAME_RGB_HASH_MISMATCH' in codes(report), codes(report)

        # Stale capture before run start.
        stale = base / 'stale'
        shutil.copytree(ev, stale)
        _mutate_sidecar(
            stale,
            lambda d: (d.__setitem__('captured_unix', d['captured_unix'] - 500),
                       d.__setitem__('captured_at', _iso_from_unix(
                           d['captured_unix'] - 500)),
                       d.__setitem__('captured_monotonic_ns',
                                     d['captured_monotonic_ns'] - 500_000_000)),
            reseal=True)
        report = verify_evidence(stale, expected_size=(8, 8))
        check(report, False, 'stale capture predating the run fails closed')
        assert 'FRAME_TIME_BEFORE_RUN' in codes(report), codes(report)

        # Wrong run id.
        wrong_run = base / 'wrong-run'
        shutil.copytree(ev, wrong_run)
        _mutate_sidecar(wrong_run, lambda d: d.__setitem__('run_id', 'another-run'),
                        reseal=True)
        report = verify_evidence(wrong_run, expected_size=(8, 8))
        check(report, False, 'sidecar from another run fails closed')
        assert 'FRAME_RUN_MISMATCH' in codes(report), codes(report)

        # Console replaced/truncated.
        bad_console = base / 'bad-console'
        shutil.copytree(ev, bad_console)
        (bad_console / CONSOLE_FILE).write_bytes(b'guest boot\r\n')
        report = verify_evidence(bad_console, expected_size=(8, 8))
        check(report, False, 'truncated/replaced console fails closed')
        assert ('FRAME_CONSOLE_TRUNCATED' in codes(report)
                or 'FRAME_CONSOLE_PREFIX_MISMATCH' in codes(report)), codes(report)

        # Missing console.
        no_console = base / 'no-console'
        shutil.copytree(ev, no_console)
        (no_console / CONSOLE_FILE).unlink()
        report = verify_evidence(no_console, expected_size=(8, 8))
        check(report, False, 'missing console fails closed')
        assert 'FRAME_CONSOLE_MISSING' in codes(report), codes(report)

        # Non-black frame replaced with an all-black PNG + matching hashes.
        black = base / 'black'
        shutil.copytree(ev, black)
        black_rgb = bytes(8 * 8 * 3)
        (black / 'frame.png').write_bytes(encode_png(8, 8, black_rgb))
        (black / 'frame.ppm').write_bytes(b'P6\n8 8\n255\n' + black_rgb)
        _restamp_png_sidecar(black, black / 'frame.png', rgb=black_rgb,
                             ppm=black / 'frame.ppm')
        report = verify_evidence(black, expected_size=(8, 8))
        check(report, False, 'all-black frame fails closed')
        assert 'FRAME_BLACK' in codes(report), codes(report)

        # Broken chain (delete a sidecar without updating run.json).
        broken_chain = base / 'broken-chain'
        shutil.copytree(ev, broken_chain)
        next((broken_chain).glob(f'*{FRAME_SUFFIX}')).unlink()
        report = verify_evidence(broken_chain, expected_size=(8, 8))
        check(report, False, 'deleted sidecar breaks the chain')
        assert 'FRAME_COUNT_MISMATCH' in codes(report), codes(report)

        # Duplicate run id in another evidence directory.
        dup = base / 'duplicate'
        shutil.copytree(ev, dup / 'run-a')
        shutil.copytree(ev, dup / 'run-b')
        _retarget_run_evidence(dup / 'run-a')
        _retarget_run_evidence(dup / 'run-b')
        report = verify_evidence(dup / 'run-a', scan_root=dup,
                                 expected_size=(8, 8))
        check(report, False, 'duplicate run id across directories fails closed')
        assert 'RUN_DUPLICATE_ID' in codes(report), codes(report)

        # A passing run with no captures.
        empty = base / 'empty'
        empty.mkdir()
        empty_console = base / 'empty-console.log'
        empty_console.write_bytes(_selftest_console())
        rec = RunRecorder(empty, witness='frame_provenance_selftest')
        rec.start()
        empty_summary = empty / 'summary.json'
        empty_summary.write_text('{"pass": true}')
        rec.finish(summary_path=empty_summary, console_path=empty_console,
                   pass_=True)
        report = verify_evidence(empty, expected_size=(8, 8))
        check(report, False, 'passing run with no linked captures fails closed')
        assert 'RUN_NO_LINKED_CAPTURES' in codes(report), codes(report)

        # Unfinished run.
        unfinished = base / 'unfinished'
        unfinished.mkdir()
        u_console = base / 'unfinished-console.log'
        u_console.write_bytes(_selftest_console())
        rec = RunRecorder(unfinished, witness='frame_provenance_selftest')
        rec.start()
        report = verify_evidence(unfinished, expected_size=(8, 8))
        check(report, False, 'unfinished run fails closed')
        assert 'RUN_NOT_FINISHED' in codes(report), codes(report)

        # Pre-contract evidence (no run.json).
        legacy = base / 'legacy'
        legacy.mkdir()
        (legacy / 'frame.png').write_bytes(encode_png(8, 8, bytes(192)))
        report = verify_evidence(legacy, expected_size=(8, 8))
        check(report, False, 'unsealed pre-contract evidence fails closed')
        assert 'RUN_MANIFEST_MISSING' in codes(report), codes(report)

    if verbose:
        print(f'\nFRAME-PROVENANCE SELF-TEST PASS: {checks} checks, 0 QEMU, '
              'synthetic PNG/PPM/console only', flush=True)
    return 0


def _retarget_run_evidence(evidence: Path) -> None:
    """Point a copied run manifest at its new directory (test helper)."""
    run_path = evidence / RUN_FILE
    run = json.loads(run_path.read_text())
    run['evidence'] = _display_path(evidence)
    run_path.write_text(json.dumps(run, indent=2, sort_keys=True) + '\n')


def _restamp_png_sidecar(evidence: Path, png: Path, *, rgb: bytes | None = None,
                         ppm: Path | None = None) -> None:
    """Update a sidecar's file hashes to match new bytes (decoder tests)."""
    sidecar = next(evidence.glob(f'*{FRAME_SUFFIX}'))
    entry = json.loads(sidecar.read_text())
    data = png.read_bytes()
    entry['png'] = {'path': png.name, 'sha256': sha256_bytes(data), 'size': len(data)}
    if rgb is not None:
        entry['rgb_sha256'] = sha256_bytes(rgb)
        entry['nonblack'] = nonblack_count(rgb)
    if ppm is not None:
        pdata = ppm.read_bytes()
        entry['ppm'] = {'path': ppm.name, 'sha256': sha256_bytes(pdata),
                        'size': len(pdata)}
    _write_sidecar(sidecar, entry)
    _reseal_chain(evidence)


def _mutate_sidecar(evidence: Path, mutate, *, reseal: bool = False) -> None:
    sidecar = next(evidence.glob(f'*{FRAME_SUFFIX}'))
    entry = json.loads(sidecar.read_text())
    mutate(entry)
    _write_sidecar(sidecar, entry)
    if reseal:
        _reseal_chain(evidence)


def _write_sidecar(path: Path, entry: dict) -> None:
    path.write_text(json.dumps(entry, indent=2, sort_keys=True) + '\n')


def _reseal_chain(evidence: Path) -> None:
    """Recompute the capture chain after a synthetic sidecar mutation."""
    run_path = evidence / RUN_FILE
    run = json.loads(run_path.read_text())
    prev = CHAIN_ZERO
    sidecars = sorted(evidence.glob(f'*{FRAME_SUFFIX}'))
    for index, path in enumerate(sidecars):
        entry = json.loads(path.read_text())
        entry['capture_index'] = index
        entry['prev_capture_sha256'] = prev
        _write_sidecar(path, entry)
        prev = sha256_bytes(path.read_bytes())
    run['frame_count'] = len(sidecars)
    run['capture_chain_sha256'] = prev
    run_path.write_text(json.dumps(run, indent=2, sort_keys=True) + '\n')


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _cmd_verify(args) -> int:
    size = EXPECTED_SIZE
    if args.size:
        try:
            w, h = (int(part) for part in args.size.lower().split('x', 1))
        except ValueError:
            print('frame-provenance: --size must be WxH', file=sys.stderr)
            return 2
        size = (w, h)
    scan_root = args.scan_root
    if scan_root is None:
        evidence_root = (ROOT / 'evidence').resolve()
        try:
            Path(args.evidence).resolve().relative_to(evidence_root)
            scan_root = evidence_root
        except ValueError:
            pass
    report = verify_evidence(
        args.evidence, scan_root=scan_root, allow_unfinished=args.allow_unfinished,
        expected_size=size,
        max_age_seconds=(None if args.max_age_hours is None
                         else float(args.max_age_hours) * 3600.0),
        allow_unlinked_pngs=args.allow_unlinked_pngs,
        check_mtime=not args.no_mtime_check)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for problem in report['problems']:
            artifact = f" artifact={problem['artifact']}" if problem.get('artifact') else ''
            print(f"FRAME_PROVENANCE FAIL code={problem['code']}{artifact} "
                  f"{problem['message']}", flush=True)
        if report['pass']:
            print(f"FRAME_PROVENANCE PASS evidence={report['evidence']} "
                  f"run_id={report['run_id']} "
                  f"frames={report['checked']['frames']}", flush=True)
        else:
            print(f"FRAME_PROVENANCE FAIL evidence={report['evidence']} "
                  f"run_id={report['run_id']} "
                  f"problems={len(report['problems'])}", flush=True)
    return 0 if report['pass'] else 1


def _cmd_record_run(args) -> int:
    tiles = [t for t in (args.tiles or '').split(',') if t]
    rec = RunRecorder(args.evidence, witness=args.witness, tiles=tiles,
                      run_id=args.run_id)
    run = rec.start()
    print(f"FRAME_PROVENANCE RUN_STARTED run_id={run['run_id']} "
          f"evidence={rec.evidence}", flush=True)
    return 0


def _cmd_record_frame(args) -> int:
    rec = RunRecorder.attach(args.evidence)
    result = rec.capture(
        args.png, stream=args.stream, sequence=args.sequence,
        ppm_path=args.ppm, console_path=args.console,
        markers=args.marker or (), require_markers=not args.no_marker_check)
    print(f"FRAME_PROVENANCE CAPTURED sidecar={result['sidecar']} "
          f"capture_id={result['capture_id']}", flush=True)
    return 0


def _cmd_finish_run(args) -> int:
    rec = RunRecorder.attach(args.evidence)
    pass_ = None
    if args.pass_run:
        pass_ = True
    elif args.fail_run:
        pass_ = False
    run = rec.finish(summary_path=args.summary, console_path=args.console,
                     pass_=pass_, tag=args.tag)
    print(f"FRAME_PROVENANCE RUN_FINISHED run_id={run['run_id']} "
          f"frames={run['frame_count']} status={run['status']}", flush=True)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--self-test', action='store_true',
                    help='run synthetic fail-closed checks; no QEMU')
    sub = ap.add_subparsers(dest='command')

    verify = sub.add_parser('verify', help='audit one sealed run')
    verify.add_argument('--evidence', type=Path, required=True)
    verify.add_argument('--scan-root', type=Path, default=None,
                        help='also reject the same run/capture id in another '
                             'run.json under this directory')
    verify.add_argument('--size', default='1920x720',
                        help='expected WxH (default 1920x720)')
    verify.add_argument('--allow-unfinished', action='store_true',
                        help='do not fail a run still marked running')
    verify.add_argument('--max-age-hours', type=float, default=None,
                        help='fail when the run finished longer ago than this')
    verify.add_argument('--json', action='store_true', help='print the report JSON')
    verify.add_argument('--allow-unlinked-pngs', action='store_true',
                        help='do not fail PNGs in the run directory that have '
                             'no sidecar (not recommended for acceptance)')
    verify.add_argument('--no-mtime-check', action='store_true',
                        help='do not reject frame files whose mtime predates '
                             'the run by more than 300s')
    verify.set_defaults(func=_cmd_verify)

    start = sub.add_parser('record-run', help='create run.json in a fresh directory')
    start.add_argument('--evidence', type=Path, required=True)
    start.add_argument('--witness', required=True)
    start.add_argument('--tiles', default='')
    start.add_argument('--run-id', default=None)
    start.set_defaults(func=_cmd_record_run)

    frame = sub.add_parser('record-frame', help='seal one captured PNG/PPM')
    frame.add_argument('--evidence', type=Path, required=True)
    frame.add_argument('--png', type=Path, required=True)
    frame.add_argument('--ppm', type=Path, default=None)
    frame.add_argument('--stream', required=True)
    frame.add_argument('--sequence', type=int, required=True)
    frame.add_argument('--console', type=Path, default=None)
    frame.add_argument('--marker', action='append', default=[])
    frame.add_argument('--no-marker-check', action='store_true',
                       help='write an unlinked sidecar for a known no-claim run')
    frame.set_defaults(func=_cmd_record_frame)

    finish = sub.add_parser('finish-run', help='finalize run.json after the witness')
    finish.add_argument('--evidence', type=Path, required=True)
    finish.add_argument('--summary', type=Path, default=None)
    finish.add_argument('--console', type=Path, default=None)
    finish.add_argument('--tag', default=None)
    group = finish.add_mutually_exclusive_group()
    group.add_argument('--pass', dest='pass_run', action='store_true')
    group.add_argument('--fail', dest='fail_run', action='store_true')
    finish.set_defaults(func=_cmd_finish_run)

    args = ap.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if not getattr(args, 'command', None):
        ap.print_help()
        return 2
    try:
        return args.func(args)
    except FrameIntegrityError as exc:
        print(f'frame-provenance: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
