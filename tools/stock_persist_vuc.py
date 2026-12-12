#!/usr/bin/env python3
"""Disposable /dev/persist backing image + VUC RTP frame helpers (Wave 60).

Offline helpers for the stock-OS lane (``run-native-qemu.sh --stock-os``).
Everything here is byte-crafting and file plumbing; no QEMU run, no firmware
writes, no vehicle. Nothing here edits shipped image bytes: the backing image
is a separate sparse file, and the guest overlay is opt-in.

Persist lane (``Data-mnt-wt.mount`` / ``Data-mnt-wt.service``):

* ``image``     -- build a sparse raw backing image the lane can serve with
                   QEMU ``snapshot=on`` (``-drive ...,snapshot=on``) so the
                   shipped images never change.
* ``udev-rule`` -- emit the guest-side udev shim that maps the persist medium
                   to ``/dev/persist``. The stock eMMC-only rule cannot fire
                   in QEMU (the rootfs card is ``ATTRS{type}=="SD"`` and the
                   usb-storage medium does not match ``mmcblk[0-9]p4``), so
                   the alias must be created explicitly.
* ``report``    -- print the verified framing/unit facts this module relies
                   on (single source for the honesty boundary).

VUC lane (``rtpreg:/dev/vuc_can``): ``frame`` encodes one RTP-framed payload
for the write-only ``vuc_sim`` char devices. The encoder refuses to guess the
unverified SOF/FC constants -- callers must pass them explicitly.

Guest overlay usage (documented, opt-in)::

    python3 tools/stock_persist_vuc.py image --out emulator-rt/storage/mnt-wt.img
    python3 tools/stock_persist_vuc.py udev-rule --device mmcblk3

The generated rule plus the QEMU drive args below are the whole guest-side
contract: ``Data-mnt-wt.service`` creates ``/run/data_mnt_wt_mounted`` once
early-init sees the mount, exactly as on shipped units.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import struct
import subprocess
import sys


class FrameFormatError(ValueError):
    """A frame buffer does not decode under the module's framing rules."""


# ---------------------------------------------------------------------------
# Verified facts (notes/re/vuc-sim-emmc-storage-2026-12-12.md, 2026-12-12)
# ---------------------------------------------------------------------------

# rtp_parser_buf .bss symbol size -- the parser buffer ceiling in bytes.
PARSER_BUF_BYTES = 0x100
# The parser's pull loop clamps each kfifo read to this many bytes
# (cmp r4, #512 in rtp_start_parser).
KFIFO_PULL_CLAMP_BYTES = 512
# The RTP channel the write-only vuc_sim char devices sit behind.
RTP_CHANNEL = 'rtpreg:/dev/vuc_can'
# Shipped mount-unit facts the helper relies on (Data-mnt-wt.* in the NAND
# rootfs). Kept as data so tests pin what the lane actually depends on.
PERSIST_MOUNT_POINT = '/Data/mnt-wt'
PERSIST_MARKER_FILE = '/run/data_mnt_wt_mounted'

_FRAME_HEADER_BYTES = 2  # SOF + FC on the wire; the length field is on top.


def _length_field_bytes(length_bytes):
    """Validate the caller's length-field width; returns the width."""
    if length_bytes not in (1, 2):
        raise ValueError('length_bytes must be 1 or 2, got %r' % (length_bytes,))
    return length_bytes


def max_payload_bytes(length_bytes=1):
    """Largest payload a frame may carry under the parser-buffer ceiling.

    The frame (header + payload) has to fit in one ``rtp_parser_buf``
    (256 bytes), so the cap is the header size subtracted from 256. The
    header itself is SOF + FC + the length field.
    """
    return PARSER_BUF_BYTES - (2 + length_bytes)


def encode_frame(payload, sof, fc, length_bytes=1):
    """Encode one RTP-framed VUC payload.

    ``sof`` and ``fc`` must be passed explicitly -- there is no default,
    because the shipped module's SOF byte value and FC bit semantics were
    never extracted (open item in notes/re/vuc-sim-emmc-storage-2026-12-12.md)
    and guessing them would fabricate verified-looking frames.

    ``length_bytes`` selects the length-field width (1 by default, 2 for a
    big-endian 16-bit field). The wire width is itself unverified; the
    convention only exists so the encoder and validator agree with each
    other.
    """
    if not isinstance(payload, (bytes, bytearray, memoryview)):
        raise TypeError('payload must be bytes, got %r' % type(payload).__name__)
    payload = bytes(payload)
    _length_field_bytes(length_bytes)
    for name, value in (('sof', sof), ('fc', fc)):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError('%s must be an int byte value' % name)
        if not 0 <= value <= 0xFF:
            raise ValueError('%s out of range 0..255: %r' % (name, value))
    if not 0 <= len(payload) <= max_payload_bytes(length_bytes):
        raise ValueError('payload of %d bytes exceeds the %d-byte parser-buffer '
                         'frame cap' % (len(payload), PARSER_BUF_BYTES))
    return (struct.pack('>BB', sof, fc) + len(payload).to_bytes(length_bytes, 'big')
            + payload)


def parse_frame(data, sof=None, fc=None, length_bytes=1):
    """Decode one RTP frame from ``data`` and validate its structure.

    Returns ``(payload, fields)`` where ``fields`` maps ``'sof'``, ``'fc'``,
    ``'length'`` and ``'length_bytes'``. Raises ``FrameFormatError`` when the
    buffer is too short for a frame, the declared length does not match the
    bytes actually present, or the leading bytes disagree with ``sof``/``fc``
    when those are given as expected values.
    """
    _length_field_bytes(length_bytes)
    data = bytes(data)
    if len(data) < _FRAME_HEADER_BYTES + 1:
        raise FrameFormatError('truncated frame header: %d byte(s)' % len(data))
    got_sof, got_fc = data[0], data[1]
    if sof is not None and got_sof != sof:
        raise FrameFormatError('SOF mismatch: expected 0x%02x, got 0x%02x'
                               % (sof, got_sof))
    if fc is not None and got_fc != fc:
        raise FrameFormatError('FC mismatch: expected 0x%02x, got 0x%02x'
                               % (fc, got_fc))
    declared = int.from_bytes(data[2:2 + length_bytes], 'big')
    if declared > max_payload_bytes(length_bytes):
        raise FrameFormatError('declared length %d exceeds the %d-byte frame cap'
                               % (declared, PARSER_BUF_BYTES))
    payload = data[_FRAME_HEADER_BYTES + length_bytes:]
    if len(payload) < declared:
        raise FrameFormatError('truncated payload: %d of %d declared byte(s)'
                               % (len(payload), declared))
    return payload, {'sof': got_sof, 'fc': got_fc, 'length': declared,
                     'length_bytes': length_bytes}


def iter_frames(data, limit=64):
    """Split a stream of back-to-back frames (the /dev/vuc_can write path).

    Yields ``(payload, fields)`` per frame. Stops cleanly at the end of the
    buffer; raises ``FrameFormatError`` on trailing partial data.
    """
    view = memoryview(bytes(data))
    frames = 0
    while view:
        declared = int.from_bytes(view[2:3], 'big')
        end = 3 + declared  # header (SOF + FC + length) + payload
        if len(view) < end:
            raise FrameFormatError('truncated frame: %d of %d byte(s)'
                                   % (len(view), end))
        chunk = view[:end]
        view = view[end:]
        frames += 1
        if frames > limit:
            raise FrameFormatError('frame stream exceeds the %d-frame guard'
                                   % limit)
        yield parse_frame(chunk)


def frame_framing_report():
    """What this module knows, and how: the honesty boundary as data.

    ``verified``   -- pinned by the shipped artifacts (notes/re/
                      vuc-sim-emmc-storage-2026-12-12.md).
    ``convention`` -- this module's own choice, needed to agree with itself;
                      not a claim about the shipped wire format.
    ``unverified`` -- open item; never guessed anywhere in this module.
    """
    return [
        ('verified', "RTP channel registered as 'rtpreg:/dev/vuc_can'"),
        ('verified', 'parser buffer ceiling 256 bytes (rtp_parser_buf .bss size)'),
        ('verified', 'parser pull loop clamps each kfifo read to 512 bytes'),
        ('verified', 'field order on the wire: SOF, FC, length, payload'),
        ('verified', 'vuc_sim char devices are write-only for userspace'),
        ('convention', 'length-field width 1 byte (2 supported); big-endian; '
                       'this is the helper convention, not a wire claim'),
        ('unverified', 'SOF byte value -- caller-supplied, never guessed'),
        ('unverified', 'FC bit semantics -- caller-supplied, never guessed'),
        ('unverified', 'RTP_SYNC_FRAME_OVIP / RTP_ADMIN_LEN values'),
    ]


# ---------------------------------------------------------------------------
# Persist lane helpers
# ---------------------------------------------------------------------------

def parse_size(text):
    """Parse a size like ``16M``, ``512K``, ``1G`` or a plain byte count."""
    text = str(text).strip().lower()
    units = {'k': 1024, 'm': 1024 ** 2, 'g': 1024 ** 3,
             'kb': 1024, 'mb': 1024 ** 2, 'gb': 1024 ** 3}
    if not text:
        raise ValueError('empty size')
    if text[-1].isdigit():
        size = int(text)
    else:
        for suffix in ('kb', 'mb', 'gb', 'k', 'm', 'g'):
            if text.endswith(suffix):
                size = int(text[:-len(suffix)]) * units[suffix]
                break
        else:
            raise ValueError('unknown size unit in %r' % text)
    if size <= 0:
        raise ValueError('size must be positive, got %r' % text)
    return size


def build_persist_image(path, size_mib=8, fs='raw', formatter=None,
                        overwrite=False):
    """Create the disposable backing image for the ``/dev/persist`` lane.

    Writes a sparse image of ``size_mib`` MiB at ``path`` (created, never
    assumed to exist). ``fs='ext4'`` additionally formats it with
    ``mkfs.ext4`` -- matching the shipped mount usage -- when mkfs.ext4 is
    available; pass ``formatter`` to inject a custom formatting callable in
    tests. Returns the image path.
    """
    path = str(path)
    if not overwrite and os.path.lexists(path):
        raise FileExistsError('refusing to overwrite existing %s' % path)
    size = int(size_mib) * 1024 * 1024  # size_mib is in MiB, never bytes
    with open(path, 'wb') as handle:
        handle.truncate(size)
    if fs == 'ext4':
        if formatter is None:
            formatter = _format_ext4
        formatter(path)
    elif fs != 'raw':
        raise ValueError("fs must be 'raw' or 'ext4', got %r" % fs)
    return path


def _format_ext4(path):
    """Format ``path`` as ext4 (the shipped mount unit's filesystem)."""
    if not shutil.which('mkfs.ext4'):
        raise RuntimeError('mkfs.ext4 not found; cannot format the persist '
                           'image (install e2fsprogs or use fs=raw)')
    subprocess.run(['mkfs.ext4', '-F', '-q', '-L', 'persist', str(path)],
                   check=True)


def qemu_drive_args(image, snapshot=True, drive_id='datamount'):
    """QEMU ``-drive`` argv for the persist medium (``snapshot=on`` default).

    The stock images are never served from this helper without
    ``snapshot=on``; the flag is a parameter only so tests can pin the
    contract.
    """
    return ['-drive', 'file=%s,if=none,id=%s,format=raw,snapshot=%s'
            % (image, drive_id, 'on' if snapshot else 'off')]


def udev_rule_text(device, link='persist'):
    """The guest-side udev shim mapping ``device`` to ``/dev/persist``.

    Mirrors the shipped ``10-data-mount.rules`` SYMLINK+="persist" semantic
    (see notes/re/vuc-sim-emmc-storage-2026-12-12.md section 3) for the
    emulator lane, where the persist medium is a plain QEMU drive rather
    than the stock ``mmcblk[0-9]p4`` eMMC partition.
    """
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*', device or ''):
        raise ValueError('unsafe device name: %r' % (device,))
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*', link or ''):
        raise ValueError('unsafe symlink name: %r' % (link,))
    return (
        '# /dev/persist shim -- generated by tools/stock_persist_vuc.py '
        '(opt-in).\n'
        '# Keys on the device name, not on a medium-type attribute: the\n'
        '# emulator lane serves the persist medium as a plain QEMU drive.\n'
        'ACTION=="add|change", SUBSYSTEM=="block", KERNEL=="%s", '
        'SYMLINK+="%s", ENV{PROVIDES_PERSIST_LINK}="true"\n' % (device, link))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Persist-image / VUC frame helpers for the stock-OS lane.')
    sub = parser.add_subparsers(dest='cmd')
    sub.add_parser('report', help='print the verified framing facts')
    p_image = sub.add_parser('image', help='build the disposable backing image')
    p_image.add_argument('--out', required=True, help='image path to create')
    p_image.add_argument('--size-mib', type=int, default=8)
    p_image.add_argument('--fs', choices=('raw', 'ext4'), default='raw')
    p_rule = sub.add_parser('udev-rule', help='print the guest udev shim')
    p_rule.add_argument('--device', default='mmcblk3')
    p_frame = sub.add_parser('frame', help='encode one frame and print its hex')
    p_frame.add_argument('--payload-hex', required=True)
    p_frame.add_argument('--sof', required=True)
    p_frame.add_argument('--fc', required=True)
    p_frame.add_argument('--length-bytes', type=int, default=1, choices=(1, 2))
    args = parser.parse_args(argv)
    if args.cmd == 'report':
        for status, fact in frame_framing_report():
            print('%-12s %s' % (status + ':', fact))
    elif args.cmd == 'image':
        build_persist_image(args.out, size_mib=args.size_mib, fs=args.fs)
        print(args.out)
    elif args.cmd == 'udev-rule':
        print(udev_rule_text(args.device), end='')
    elif args.cmd == 'frame':
        frame = encode_frame(bytes.fromhex(args.payload_hex), sof=int(args.sof, 0),
                             fc=int(args.fc, 0), length_bytes=args.length_bytes)
        print(frame.hex())
    else:  # pragma: no cover - argparse rejects this first
        parser.error('a subcommand is required')
    return 0


if __name__ == '__main__':
    sys.exit(main())
