#!/usr/bin/env python3
"""Assert the packed payload carries THIS tree's Media launcher.

Why this exists: data-fleet-3..5 booted and never printed a single
NAC_MMS_PROVIDER_* line, although nac-tile-apps.sh's start_media_provider()
echoes NAC_MMS_PROVIDER_ENV as its first action. Before spending another boot
on that, establish the cheap offline half: does the initramfs being handed to
QEMU actually contain the launcher from this working tree, or an older body?

It walks the real newc archive inside emulator-rt/images/rt.cpio.gz (no
extraction to disk) and compares md5 of the packed `nac/nac-tile-apps.sh` with
emulator-rt/guest/nac-tile-apps.sh. It also reports whether the packed body
still contains the hook marker, so "the hook is missing from the payload" and
"the hook is present but never ran" can never be confused.

A naive byte search over the concatenated archive is NOT sufficient: it reports
0 markers for a file that is in fact packed intact (measured on 2026-12-01).
This tool parses members; that is the difference between a datum and a bug.

Usage: python3 tools/check_payload_launcher.py [--payload PATH]
Exit:  0 = packed launcher == working tree and carries the hook
       1 = mismatch / missing (the reason is printed)
       2 = no payload (nothing has been built yet)
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PAYLOAD = ROOT / "emulator-rt/images/rt.cpio.gz"
LAUNCHER = "nac/nac-tile-apps.sh"
SOURCE = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
PROBE = "nac/nac-tile-srcprobe.sh"
HOOK_MARKER = b"NAC_MMS_PROVIDER_ENV"


def read_members(blob: bytes) -> dict[str, bytes]:
    """Parse a newc cpio archive into {name: data}."""
    members: dict[str, bytes] = {}
    pos = 0
    while pos + 110 <= len(blob):
        header = blob[pos:pos + 110]
        if header[:6] not in (b"070701", b"070702"):
            # Not a header start; step one byte and retry (concatenated archives
            # put a short gap between members in the base initrd).
            pos += 1
            continue
        try:
            filesize = int(header[54:62], 16)
            namesize = int(header[94:102], 16)
        except ValueError:
            pos += 1
            continue
        name = blob[pos + 110:pos + 110 + namesize - 1].decode("utf-8", "replace")
        data_start = pos + 110 + namesize
        data_start += (-data_start) % 4
        data = blob[data_start:data_start + filesize]
        if name == "TRAILER!!!":
            break
        members[name] = data
        pos = data_start + filesize
        pos += (-pos) % 4
    return members


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--payload", default=str(DEFAULT_PAYLOAD))
    a = ap.parse_args()
    payload = Path(a.payload)

    if not payload.is_file():
        print(f"NO PAYLOAD {payload} (build with tools/prepare_rt.py first)")
        return 2
    if not SOURCE.is_file():
        print(f"MISSING SOURCE {SOURCE}")
        return 1

    members = read_members(gzip.open(payload, "rb").read())
    source = SOURCE.read_bytes()
    src_md5 = hashlib.md5(source).hexdigest()

    packed = members.get(LAUNCHER)
    if packed is None:
        print(f"FAIL packed={LAUNCHER} present=0 members={len(members)}")
        return 1

    packed_md5 = hashlib.md5(packed).hexdigest()
    packed_hooks = packed.count(HOOK_MARKER)
    src_hooks = source.count(HOOK_MARKER)
    probe_packed = PROBE in members

    same = packed_md5 == src_md5 and packed == source
    print(f"packed={LAUNCHER} size={len(packed)} md5={packed_md5} "
          f"hook_markers={packed_hooks}")
    print(f"source={SOURCE.relative_to(ROOT)} size={len(source)} md5={src_md5} "
          f"hook_markers={src_hooks}")
    print(f"probe={PROBE} present={int(probe_packed)}")

    if not same:
        print("FAIL payload launcher != working tree (rebuild before booting)")
        return 1
    if packed_hooks < 1:
        print("FAIL packed launcher does not contain the provider hook")
        return 1
    if not probe_packed:
        print("FAIL source probe missing from the payload")
        return 1
    print("OK payload launcher == working tree and carries the hook")
    return 0


if __name__ == "__main__":
    sys.exit(main())
