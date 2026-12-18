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
* ``stage``     -- build the opt-in RAM cpio, copy the verified stock
                   ``ntw.ko`` into it unchanged, and create a blank disposable
                   persist backing image for a snapshot-only QEMU drive.
* ``report``    -- print the verified framing/unit facts this module relies
                   on (single source for the honesty boundary).

VUC lane (``rtpreg:/dev/vuc_can``): ``frame`` encodes one RTP-framed payload
for the write-only ``vuc_sim`` char devices. The encoder refuses to guess the
unverified SOF/FC constants -- callers must pass them explicitly.

Guest overlay helpers::

    python3 tools/stock_persist_vuc.py image --out emulator-rt/storage/mnt-wt.img
    python3 tools/stock_persist_vuc.py udev-rule --device mmcblk3
    python3 tools/stock_persist_vuc.py stage --out-dir /tmp/vuc-persist \
        --mask-list emulator-rt/guest/stock-overlay/mask.list --ntw-ko /path/to/ntw.ko

The stock hook returns the appended cpio path and
``-drive ...,snapshot=on -device usb-storage,...`` arguments separately.
The stock mount units remain unchanged; their two masks are removed only in
the appended RAM overlay. The shipped service owns creation of
``/run/data_mnt_wt_mounted`` once the mount succeeds.
"""
from __future__ import annotations

import argparse
import gzip
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
from pathlib import Path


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
# --usb-mp3 owns usb-bus.0 and its medium is /dev/sda in the guest
# (emulator-rt/guest/stock-overlay/native-audio/nac-native-audio.sh). The
# persist medium therefore takes its own controller: the guest probes usb-bus.0
# first (verified: "usb-storage 1-1" -> scsi0 -> sda in
# evidence/w90-native-stock-unified-2026-12-18-slot1), so with both media
# attached the mp3 stick keeps sda and the persist disk is a later sdX. Its
# identity never depends on that name: the guest shim resolves it by ext4
# label (PERSIST_FS_LABEL), exactly like the shipped eMMC rule resolves by
# medium type instead of by device name.
PERSIST_MP3_USB_BUS = 'usb-bus.0'
PERSIST_USB_BUS = 'usb-bus.1'
# ext4 volume label of the disposable backing image (16-char ext4 limit).
PERSIST_FS_LABEL = 'persist'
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
    """Format ``path`` as ext4 compatible with the shipped Linux 3.10 kernel."""
    # e2fsprogs 1.47+ enables metadata_csum, 64bit, and orphan_file (0x2000)
    # by default, which Linux 3.10 rejects with "unsupported optional features".
    compat_opts = ['-O', '^metadata_csum,^64bit,^orphan_file']
    mkfs = shutil.which('mkfs.ext4')
    if mkfs:
        command = [mkfs, '-F', '-q', *compat_opts, '-L', 'persist', str(path)]
    else:
        mke2fs = shutil.which('mke2fs')
        if not mke2fs:
            raise RuntimeError('mkfs.ext4 or mke2fs not found; cannot format '
                               'the disposable persist image')
        command = [mke2fs, '-F', '-t', 'ext4', '-q', *compat_opts, '-L',
                   'persist', str(path)]
    subprocess.run(command, check=True)


def qemu_drive_args(image, snapshot=True, drive_id='datamount'):
    """QEMU ``-drive`` argv for the persist medium (``snapshot=on`` default).

    The stock images are never served from this helper without
    ``snapshot=on``; the flag is a parameter only so tests can pin the
    contract.
    """
    return ['-drive', 'file=%s,if=none,id=%s,format=raw,snapshot=%s'
            % (image, drive_id, 'on' if snapshot else 'off')]


def qemu_usb_storage_args(image, snapshot=True, drive_id='nacpersist',
                          bus=PERSIST_USB_BUS):
    """Return QEMU args attaching persist storage on its own USB bus.

    The native stock lane reserves ``usb-bus.3`` for its USB tablet and
    ``usb-bus.0`` for the ``--usb-mp3`` medium (which the stock guest expects
    as ``/dev/sda``), so the persist disk defaults to ``usb-bus.1``.
    """
    if bus == 'usb-bus.3':
        raise ValueError('usb-bus.3 is reserved for the USB tablet')
    return qemu_drive_args(image, snapshot=snapshot, drive_id=drive_id) + [
        '-device', 'usb-storage,drive=%s,bus=%s' % (drive_id, bus)]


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


def udev_rule_label_text(label=PERSIST_FS_LABEL, link='persist'):
    """The guest-side udev shim mapping the persist *filesystem* to /dev/persist.

    Keyed on the medium (the ext4 volume label), not on a kernel name: the
    kernel name of a USB disk depends on probe order, and the ``--usb-mp3``
    medium is ``/dev/sda``, so a name-keyed rule would alias the mp3 stick.
    The shipped eMMC-only rule keys on ``ATTRS{type}=="MMC"`` for the same
    reason. ``ID_FS_LABEL`` comes from udev's own blkid probe, so no extra
    guest tool is needed.
    """
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,15}', label or ''):
        raise ValueError('unsafe or too long filesystem label: %r' % (label,))
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*', link or ''):
        raise ValueError('unsafe symlink name: %r' % (link,))
    return (
        '# /dev/persist shim -- generated by tools/stock_persist_vuc.py.\n'
        '# Keys on the persist filesystem label (the medium), not on a kernel\n'
        '# name: the emulator lane serves it as a QEMU USB disk whose sdX\n'
        '# letter depends on probe order, and --usb-mp3 owns /dev/sda.\n'
        'ACTION=="add|change", SUBSYSTEM=="block", ENV{ID_FS_LABEL}=="%s", '
        'SYMLINK+="%s", ENV{PROVIDES_PERSIST_LINK}="true"\n' % (label, link))


def _newc_archive(entries):
    """Build a deterministic newc archive from {name: (mode, content)}."""
    output = bytearray()
    ino = 1
    for name in sorted(entries):
        mode, content = entries[name]
        name_bytes = name.encode('utf-8') + b'\0'
        content = bytes(content)
        fields = (ino, mode, 0, 0, 2 if stat.S_ISDIR(mode) else 1, 0,
                  len(content), 0, 0, 0, 0, len(name_bytes), 0)
        output.extend(b'070701')
        output.extend(''.join('%08x' % value for value in fields).encode('ascii'))
        output.extend(name_bytes)
        output.extend(b'\0' * (-len(output) % 4))
        output.extend(content)
        output.extend(b'\0' * (-len(output) % 4))
        ino += 1
    trailer = b'TRAILER!!!\0'
    fields = (ino, stat.S_IFREG | 0o644, 0, 0, 1, 0, 0,
              0, 0, 0, 0, len(trailer), 0)
    output.extend(b'070701')
    output.extend(''.join('%08x' % value for value in fields).encode('ascii'))
    output.extend(trailer)
    output.extend(b'\0' * (-len(output) % 4))
    return bytes(output)


def build_stock_overlay(out_dir, mask_list, ntw_ko, device=None, size_mib=8,
                        gal_shim=False, label=PERSIST_FS_LABEL):
    """Stage a stock-OS VUC/persist overlay and disposable backing image.

    ``ntw.ko`` is copied byte-for-byte from the read-only stock rootfs into
    the temporary initramfs as a fallback module source. The ext4 backing
    image is disposable and QEMU writes only to its snapshot overlay.

    ``device`` pins the guest kernel name in the udev shim (offline tests and
    fixed-slot hosts); ``None`` -- the emulator lane's mode -- emits the
    label-keyed rule instead, so the shim never depends on the sdX letter the
    guest happens to assign.
    """
    out_dir = Path(out_dir)
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError('refusing to overwrite staged output in %s' % out_dir)
    removed = {'Data-mnt\\x2dwt.mount', 'Data-mnt-wt.service'}
    if gal_shim:
        removed.add('wayland.service')
    mask_lines = Path(mask_list).read_text().splitlines()
    effective_mask = ''.join(line + '\n' for line in mask_lines
                             if line not in removed)
    if not removed.issubset(set(mask_lines)):
        raise ValueError('mask list does not contain both persist unit masks')
    ntw_path = Path(ntw_ko)
    if not ntw_path.is_file():
        raise RuntimeError(
            'guest ntw.ko not found: %s -- set NAC_ASSETS to the populated '
            'firmware checkout (the module is read from the unpacked rootfs, '
            'never written)' % ntw_ko)
    ntw_bytes = ntw_path.read_bytes()
    if not ntw_bytes:
        raise ValueError('ntw.ko is empty: %s' % ntw_ko)
    if device:
        persist_rule = udev_rule_text(device)
        rule_kind = 'kernel-name'
    else:
        persist_rule = udev_rule_label_text(label)
        rule_kind = 'fs-label'
    overlay = Path(__file__).resolve().parents[1] / 'emulator-rt' / 'guest' / \
        'stock-overlay' / 'vuc-persist'
    helper = (overlay / 'nac-vuc-persist.sh').read_bytes()
    unit = (overlay / 'nac-vuc-persist.service').read_bytes()

    out_dir.mkdir(parents=True, exist_ok=True)
    image = out_dir / 'mnt-wt.img'
    build_persist_image(image, size_mib=size_mib, fs='ext4')

    entries = {
        'nac-full': (stat.S_IFDIR | 0o755, b''),
        'nac-full/mask.list': (stat.S_IFREG | 0o644,
                               effective_mask.encode('utf-8')),
        'nac-full/scripts': (stat.S_IFDIR | 0o755, b''),
        'nac-full/scripts/nac-vuc-persist.sh': (
            stat.S_IFREG | 0o755, helper),
        'nac-full/scripts/nac-vuc-persist.rules': (
            stat.S_IFREG | 0o644, persist_rule.encode('utf-8')),
        'nac-full/scripts/modules': (stat.S_IFDIR | 0o755, b''),
        'nac-full/scripts/modules/ntw.ko': (stat.S_IFREG | 0o644, ntw_bytes),
        'nac-full/run': (stat.S_IFDIR | 0o755, b''),
        'nac-full/run/systemd': (stat.S_IFDIR | 0o755, b''),
        'nac-full/run/systemd/system': (stat.S_IFDIR | 0o755, b''),
        'nac-full/run/systemd/system/nac-vuc-persist.service': (
            stat.S_IFREG | 0o644, unit),
        'nac-full/run/systemd/system/sysinit.target.wants': (
            stat.S_IFDIR | 0o755, b''),
        'nac-full/run/systemd/system/sysinit.target.wants/'
        'nac-vuc-persist.service': (
            stat.S_IFLNK | 0o777, b'../nac-vuc-persist.service'),
    }
    archive_path = out_dir / 'vuc-persist.cpio.gz'
    with archive_path.open('wb') as raw:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as zipped:
            zipped.write(_newc_archive(entries))
    return {'image': str(image), 'cpio': str(archive_path), 'device': device,
            'label': label, 'rule': rule_kind}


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
    p_rule.add_argument('--device', default=None,
                        help='pin a kernel name (default: key on the label)')
    p_rule.add_argument('--label', default=PERSIST_FS_LABEL,
                        help='filesystem label keyed on when --device is unset')
    p_stage = sub.add_parser('stage', help='build the stock-OS RAM overlay')
    p_stage.add_argument('--out-dir', required=True)
    p_stage.add_argument('--mask-list', required=True)
    p_stage.add_argument('--ntw-ko', required=True)
    p_stage.add_argument('--device', default=None,
                         help='pin the guest kernel name in the udev shim')
    p_stage.add_argument('--label', default=PERSIST_FS_LABEL)
    p_stage.add_argument('--size-mib', type=int, default=8)
    p_stage.add_argument('--gal-shim', action='store_true',
                         help='preserve the GAL shim unmask of wayland.service')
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
        if args.device:
            print(udev_rule_text(args.device), end='')
        else:
            print(udev_rule_label_text(args.label), end='')
    elif args.cmd == 'stage':
        staged = build_stock_overlay(args.out_dir, args.mask_list, args.ntw_ko,
                                     device=args.device,
                                     size_mib=args.size_mib,
                                     gal_shim=args.gal_shim,
                                     label=args.label)
        print('NAC_VUC_PERSIST_IMAGE=%s' % staged['image'])
        print('NAC_VUC_PERSIST_CPIO=%s' % staged['cpio'])
        print('NAC_VUC_PERSIST_DEVICE=%s'
              % (staged['device'] or 'label:' + staged['label']))
    elif args.cmd == 'frame':
        frame = encode_frame(bytes.fromhex(args.payload_hex), sof=int(args.sof, 0),
                             fc=int(args.fc, 0), length_bytes=args.length_bytes)
        print(frame.hex())
    else:  # pragma: no cover - argparse rejects this first
        parser.error('a subcommand is required')
    return 0


if __name__ == '__main__':
    sys.exit(main())
