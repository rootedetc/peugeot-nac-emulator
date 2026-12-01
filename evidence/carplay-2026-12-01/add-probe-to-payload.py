#!/usr/bin/env python3
"""Add this lane's files to a payload built by another prepare_rt.py run.

A fresh worktree starts without emulator-rt/images, and the host is busy with
other lanes' builds, so this writes a NEW initrd that is the donor's members
plus one extra gzip/tar member holding this lane's scripts (the donor file is
only read, never modified).

Every lane already boots such a multi-member initrd: tools/qemu_rt3.py starts
QEMU with ``-kernel <firmware zImage> -initrd <rt.cpio.gz>``, so the leading
zImage bytes are passed through unchanged and the guest initramfs is the
concatenation of all gzip members (GNU tar semantics, which the busybox inside
the payload implements). The extra member carries exactly two regular files
under ``nac/`` - the same prefix enter-guest-rt.sh copies to /tmp/nac.

Usage:
    python3 add-probe-to-payload.py <donor.cpio.gz> <out.cpio.gz>
"""
from __future__ import annotations

import gzip
import io
import sys
import tarfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = [
    ROOT / 'emulator-rt/guest/f3-carplay-probe.sh',
    ROOT / 'emulator-rt/guest/f3-carplay-entry.sh',
]


def split_members(data: bytes) -> tuple[bytes, list[bytes]]:
    """Kernel prefix + the donor's gzip members, in order."""
    at = data.find(b'\x1f\x8b\x08')
    if at < 0:
        raise SystemExit('no gzip member found in the donor payload')
    head, rest = data[:at], data[at:]
    members = []
    while rest:
        d = zlib.decompressobj(31)
        d.decompress(rest)
        used = len(rest) - len(d.unused_data)
        if used <= 0:
            raise SystemExit('empty gzip member in the donor payload')
        members.append(rest[:used])
        rest = rest[used:]
    return head, members


def lane_member() -> bytes:
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode='w', format=tarfile.GNU_FORMAT) as tar:
        for path in FILES:
            if not path.is_file():
                raise SystemExit(f'missing lane file: {path}')
            payload = path.read_bytes()
            info = tarfile.TarInfo(f'nac/{path.name}')
            info.size = len(payload)
            info.mode = 0o755
            info.uid = info.gid = 0
            info.mtime = 0
            tar.addfile(info, io.BytesIO(payload))
        tar.addfile(tarfile.TarInfo('nac/'), None)
    return gzip.compress(raw.getvalue(), mtime=0)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        raise SystemExit(__doc__)
    donor, out = Path(argv[0]), Path(argv[1])
    head, members = split_members(donor.read_bytes())
    extra = lane_member()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(head + b''.join(members) + extra)
    print(f'payload: {out} = kernel prefix {len(head):,} B + {len(members)} donor '
          f'member(s) + {len(extra):,} B lane member, {out.stat().st_size:,} B total')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
