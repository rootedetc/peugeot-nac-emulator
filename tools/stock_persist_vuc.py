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
                   persist backing image for a snapshot-only QEMU drive. The
                   module is resolved from the host unpacked rootfs first, then
                   from the shipped rootfs image with a read-only ``debugfs``
                   dump, and finally by leaving the copy out so the guest
                   modprobes its own ``/lib/modules`` module.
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

With neither ``--ntw-ko`` nor ``--rootfs-image`` the host module and the
checked-out rootfs image are resolved from ``NAC_ASSETS``/the checkout; the
image copy is dumped read-only with ``debugfs``, and ``--allow-guest-module``
lets staging proceed so the guest modprobes its own ``/lib/modules`` module.
The stock hook returns the appended cpio path and
``-drive ...,snapshot=on -device usb-storage,...`` arguments separately.
The stock mount units remain unchanged; their two masks are removed only in
the appended RAM overlay. The shipped service owns creation of
``/run/data_mnt_wt_mounted`` once the mount succeeds.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from host_e2fsprogs import find_e2fs_tool

import overlay_cache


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

# ---------------------------------------------------------------------------
# Guest ntw.ko resolution: host unpacked rootfs -> read-only rootfs image ->
# the guest's own /lib/modules copy (notes/re/vuc-sim-emmc-storage-2026-12-12.md)
# ---------------------------------------------------------------------------

KERNEL_RELEASE = '3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56'
FW_REL = 'firmware/w4-44.07.33.32'
# Guest path of the VUC module in the shipped rootfs. The stock-overlay guest
# scripts insmod /lib/modules/*/kernel/... from the booted image
# (emulator-rt/guest/stock-overlay/net.sh, prepare.sh), so that tree exists in
# the rootfs the emulator boots.
NTW_KO_GUEST_PATH = '/lib/modules/%s/kernel/oip/ntw.ko' % KERNEL_RELEASE
# Second candidate only: some rootfs layouts place modules under
# /usr/lib/modules. Whether this build does is unverified; a miss just moves
# on to the next source instead of being reported as a fact.
NTW_KO_GUEST_CANDIDATES = (NTW_KO_GUEST_PATH, '/usr' + NTW_KO_GUEST_PATH)
# Host copy in the unpacked NAND rootfs (already extracted; preferred source).
NTW_KO_HOST_REL = FW_REL + '/unpacked/rootfs-nand/ubifs-root' + NTW_KO_GUEST_PATH
# The shipped ext4 rootfs the stock lane boots. Only ever read: this module
# dumps the module out of it with ``debugfs`` (never ``-w``), never mounts it,
# never opens it for writing and never hands it to QEMU as a block backend.
ROOTFS_IMAGE_REL = FW_REL + '/emulator/images/rootfs-sd.img'


class NtwModuleNotFound(RuntimeError):
    """No readable guest ntw.ko (host tree, rootfs image or guest module)."""


def _asset_roots():
    """Checkout roots that may hold ``firmware/w4-44.07.33.32``.

    ``NAC_ASSETS`` is the explicit statement of where the assets live, so when
    it is set it is the only candidate: staging must never mix bytes from a
    tree the caller did not name. Without it the worktree and the owner's
    staging checkout are tried (the tools/firmware_assets.py convention).
    """
    env = os.environ.get('NAC_ASSETS')
    if env:
        return [Path(env)]
    out = [Path(__file__).resolve().parents[1]]
    home = os.environ.get('HOME')
    if home:
        out.append(Path(home) / 'Documents' / 'peugeot')
    return out


def _is_executable(path):
    return bool(path) and os.path.isfile(path) and os.access(path, os.X_OK)


def debugfs_binary(explicit=None):
    """The debugfs used for the read-only image dump, or None."""
    if explicit:
        # An explicitly named binary never falls back: a caller pointing at a
        # broken path must see the failure instead of another tool being used.
        return explicit if _is_executable(explicit) else None
    env = os.environ.get('NAC_DEBUGFS')
    if env:
        return env if _is_executable(env) else None
    return find_e2fs_tool('debugfs')


def _module_problem(data):
    """Why ``data`` cannot be a kernel module, or None when it can be one."""
    if not data:
        return 'empty'
    if data[:4] != b'\x7fELF':
        return 'not an ELF object'
    return None


def _read_module(path):
    """Return (bytes, None) for a usable module file, else (None, reason)."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        return None, str(exc)
    problem = _module_problem(data)
    if problem:
        return None, problem
    return data, None


def extract_module_from_image(image, guest_paths=NTW_KO_GUEST_CANDIDATES,
                              debugfs=None, timeout=120):
    """Dump the guest ``ntw.ko`` out of a rootfs ext4 image (read-only).

    ``debugfs`` is invoked without ``-w`` -- its default read-only open -- on
    the shipped image, and the dump lands in a private scratch directory this
    function creates and removes, so nothing shipped is written and the image
    is not even mounted. Every candidate path is validated (non-empty ELF
    object) before it is accepted; a partial or bogus dump is rejected rather
    than staged. Returns ``(bytes, guest_path)``.

    Raises ``NtwModuleNotFound`` naming the image, the missing e2fsprogs or
    every guest path tried, so the caller can fall back to the guest's own
    ``/lib/modules`` module.
    """
    image = Path(image)
    binary = debugfs_binary(debugfs)
    if binary is None:
        raise NtwModuleNotFound(
            'debugfs (e2fsprogs) not found; cannot dump the guest module out '
            'of %s (install e2fsprogs or stage the unpacked rootfs)' % image)
    if not image.is_file():
        raise NtwModuleNotFound('rootfs image not found: %s' % image)
    scratch = Path(tempfile.mkdtemp(prefix='nac-ntw-ko-'))
    attempts = []
    try:
        for index, guest in enumerate(guest_paths):
            out = scratch / ('ntw-%d.ko' % index)
            command = [binary, '-R', 'dump %s %s' % (guest, out), str(image)]
            try:
                completed = subprocess.run(
                    command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                    timeout=timeout, check=False)
            except (OSError, subprocess.SubprocessError) as exc:
                attempts.append('%s: %s' % (guest, exc))
                continue
            if not out.is_file():
                detail = 'not dumped'
                if completed.stderr:
                    detail = completed.stderr.decode(
                        'utf-8', 'replace').strip().splitlines()[-1]
                attempts.append('%s: %s' % (guest, detail))
                continue
            data, problem = _read_module(out)
            if problem is None:
                return data, guest
            attempts.append('%s: %s' % (guest, problem))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    raise NtwModuleNotFound(
        '%s: %s' % (image, '; '.join(attempts) or 'no guest path candidates'))


def resolve_ntw_module(ntw_ko=None, *, roots=None, images=None,
                       allow_guest_module=False,
                       guest_paths=NTW_KO_GUEST_CANDIDATES, debugfs=None):
    """Resolve the guest ``ntw.ko`` in order of authority.

    ``host``  -- an explicit ``ntw_ko`` path, else the unpacked NAND rootfs copy
                 under each of ``roots``;
    ``image`` -- the shipped ext4 rootfs image, dumped read-only with
                 ``debugfs`` (``images``, else ``root/ROOTFS_IMAGE_REL``);
    ``guest`` -- the guest's own ``/lib/modules`` module. The guest helper
                 modprobes it before it looks at the staged copy, so staging
                 can proceed without a host copy. Only taken when
                 ``allow_guest_module`` is set; otherwise
                 ``NtwModuleNotFound`` is raised with every attempt recorded.

    ``roots`` defaults to ``_asset_roots()``; pass ``roots=[]``/``images=[]``
    to keep a caller fully explicit. Returns a dict with ``ntw_bytes``,
    ``ntw_source`` (``'host'``/``'image'``/``'guest'``), ``ntw_ko`` (host path,
    or None), ``image``, ``guest_path``, ``sha256`` and ``attempts``. Nothing
    is written: the image dump is read-only and the staged copy is the
    caller's own file.
    """
    if roots is None:
        roots = _asset_roots()
    roots = [Path(root) for root in roots]
    if ntw_ko is not None:
        host_candidates = [Path(ntw_ko)]
    else:
        host_candidates = [root / NTW_KO_HOST_REL for root in roots]
    if images is None:
        image_candidates = [root / ROOTFS_IMAGE_REL for root in roots]
    else:
        image_candidates = [Path(image) for image in images]

    attempts = []
    for candidate in host_candidates:
        data, problem = _read_module(candidate)
        if problem is None:
            return {'ntw_ko': str(candidate), 'ntw_bytes': data,
                    'ntw_source': 'host', 'image': None, 'guest_path': None,
                    'sha256': hashlib.sha256(data).hexdigest(),
                    'attempts': attempts}
        attempts.append('host %s: %s' % (candidate, problem))
    for image in image_candidates:
        try:
            data, guest = extract_module_from_image(
                image, guest_paths=guest_paths, debugfs=debugfs)
        except NtwModuleNotFound as exc:
            attempts.append('image %s' % (exc,))
            continue
        return {'ntw_ko': None, 'ntw_bytes': data, 'ntw_source': 'image',
                'image': str(image), 'guest_path': guest,
                'sha256': hashlib.sha256(data).hexdigest(),
                'attempts': attempts}
    if not image_candidates:
        attempts.append('image: no rootfs image candidate')
    if allow_guest_module:
        return {'ntw_ko': None, 'ntw_bytes': None, 'ntw_source': 'guest',
                'image': None, 'guest_path': NTW_KO_GUEST_PATH,
                'sha256': None, 'attempts': attempts}
    raise NtwModuleNotFound(
        'guest ntw.ko not found: set NAC_ASSETS to the populated firmware '
        'checkout (host copy %s), or point --rootfs-image at the read-only '
        'rootfs-sd.img so debugfs can dump %s out of it, or pass '
        '--allow-guest-module to let the guest modprobe its own copy; the '
        'module is read, never written. attempts: %s'
        % (host_candidates[0] if host_candidates else '(none)', guest_paths[0],
           '; '.join(attempts) or '(none)'))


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
    mkfs = find_e2fs_tool('mkfs.ext4')
    if mkfs:
        command = [mkfs, '-F', '-q', *compat_opts, '-L', 'persist', str(path)]
    else:
        mke2fs = find_e2fs_tool('mke2fs')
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


def build_stock_overlay(out_dir, mask_list, ntw_ko=None, device=None,
                        size_mib=8, gal_shim=False, label=PERSIST_FS_LABEL,
                        *, roots=None, images=None, debugfs=None,
                        allow_guest_module=False):
    """Stage a stock-OS VUC/persist overlay and disposable backing image.

    ``ntw.ko`` is read from the read-only stock rootfs and copied into the
    temporary initramfs byte-for-byte as a fallback module source. It is
    resolved through ``resolve_ntw_module``: the host unpacked rootfs copy
    first, then a read-only ``debugfs`` dump out of the shipped rootfs image,
    and -- with ``allow_guest_module`` -- nothing at all, so the guest
    modprobes its own ``/lib/modules`` copy. The storage half of the lane does
    not depend on the module, so staging never fails just because the host
    checkout lacks the unpacked NAND root. The ext4 backing image is disposable
    and QEMU writes only to its snapshot overlay.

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
    module = resolve_ntw_module(ntw_ko, roots=roots, images=images,
                                debugfs=debugfs,
                                allow_guest_module=allow_guest_module)
    ntw_bytes = module['ntw_bytes']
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
    archive_path = out_dir / 'vuc-persist.cpio.gz'

    entries = {
        'nac-full': (stat.S_IFDIR | 0o755, b''),
        'nac-full/mask.list': (stat.S_IFREG | 0o644,
                               effective_mask.encode('utf-8')),
        'nac-full/scripts': (stat.S_IFDIR | 0o755, b''),
        'nac-full/scripts/nac-vuc-persist.sh': (
            stat.S_IFREG | 0o755, helper),
        'nac-full/scripts/nac-vuc-persist.rules': (
            stat.S_IFREG | 0o644, persist_rule.encode('utf-8')),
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
    if ntw_bytes is not None:
        # Only a verified module is ever staged: an empty or bogus source is
        # refused by resolve_ntw_module instead of shipped as a fake copy.
        entries['nac-full/scripts/modules'] = (stat.S_IFDIR | 0o755, b'')
        entries['nac-full/scripts/modules/ntw.ko'] = (
            stat.S_IFREG | 0o644, ntw_bytes)

    def write_cpio(target):
        with Path(target).open('wb') as raw:
            with gzip.GzipFile(filename='', mode='wb', fileobj=raw,
                               mtime=0) as zipped:
                zipped.write(_newc_archive(entries))

    mkfs = find_e2fs_tool('mkfs.ext4') or find_e2fs_tool('mke2fs')
    material = [
        'code=' + overlay_cache.fingerprint_file(Path(__file__)),
        'effective_mask=' + overlay_cache.sha256_bytes(
            effective_mask.encode('utf-8')),
        'persist_rule=' + overlay_cache.sha256_bytes(persist_rule.encode('utf-8')),
        'helper=' + overlay_cache.sha256_bytes(helper),
        'unit=' + overlay_cache.sha256_bytes(unit),
        'module_sha256=' + str(module['sha256']),
        'module_source=' + str(module['ntw_source']),
        'module_ko=' + str(module['ntw_ko']),
        'module_guest=' + str(module['guest_path']),
        'device=' + str(device or ''),
        'label=' + label,
        'size_mib=' + str(size_mib),
        'gal_shim=' + ('1' if gal_shim else '0'),
        'mkfs=' + (overlay_cache.tool_fingerprint(Path(mkfs)) if mkfs
                   else 'missing'),
        'codec=gzip-file-mtime0',
    ]
    overlay_cache.cached_files('stock-persist-overlay', material, {
        'mnt-wt.img': {
            'dest': image,
            'producer': lambda target: build_persist_image(
                target, size_mib=size_mib, fs='ext4'),
            'mode': 0o644,
        },
        'vuc-persist.cpio.gz': {
            'dest': archive_path,
            'producer': write_cpio,
            'mode': 0o644,
        },
    })
    return {'image': str(image), 'cpio': str(archive_path), 'device': device,
            'label': label, 'rule': rule_kind,
            'ntw_source': module['ntw_source'],
            'ntw_ko': module['ntw_ko'] or module['guest_path'],
            'ntw_sha256': module['sha256']}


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
    p_stage.add_argument('--ntw-ko', default=None,
                         help='host guest ntw.ko (default: the unpacked NAND '
                              'rootfs copy under NAC_ASSETS/the checkout)')
    p_stage.add_argument('--rootfs-image', action='append', default=None,
                         dest='rootfs_images',
                         help='read-only ext4 rootfs image to dump ntw.ko out '
                              'of with debugfs when no host copy is readable '
                              '(default: the checked-out rootfs-sd.img)')
    p_stage.add_argument('--allow-guest-module', action='store_true',
                         help='stage the storage half even without a host '
                              'module; the guest modprobes its own '
                              '/lib/modules copy')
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
        try:
            staged = build_stock_overlay(
                args.out_dir, args.mask_list, args.ntw_ko,
                device=args.device, size_mib=args.size_mib,
                gal_shim=args.gal_shim, label=args.label,
                images=args.rootfs_images,
                allow_guest_module=args.allow_guest_module)
        except (NtwModuleNotFound, FileExistsError, ValueError) as exc:
            # Fail closed with the full attempt list on one stderr line; the
            # launcher classifies a non-zero hook status itself.
            print('stock_persist_vuc: stage: %s' % exc, file=sys.stderr)
            return 1
        print('NAC_VUC_PERSIST_IMAGE=%s' % staged['image'])
        print('NAC_VUC_PERSIST_CPIO=%s' % staged['cpio'])
        print('NAC_VUC_PERSIST_DEVICE=%s'
              % (staged['device'] or 'label:' + staged['label']))
        print('NAC_VUC_PERSIST_NTW_SOURCE=%s' % staged['ntw_source'])
        print('NAC_VUC_PERSIST_NTW_KO=%s' % staged['ntw_ko'])
    elif args.cmd == 'frame':
        frame = encode_frame(bytes.fromhex(args.payload_hex), sof=int(args.sof, 0),
                             fc=int(args.fc, 0), length_bytes=args.length_bytes)
        print(frame.hex())
    else:  # pragma: no cover - argparse rejects this first
        parser.error('a subcommand is required')
    return 0


if __name__ == '__main__':
    sys.exit(main())
