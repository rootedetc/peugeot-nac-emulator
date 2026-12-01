#!/usr/bin/env python3
"""Pin the SD rootfs image the emulator boots (host-state guard).

The image is a gitignored boot asset, so a bad re-stage is invisible to git.
On 2026-12-01 a re-stage left `rootfs-sd.img` with a broken ext4 journal
(sha256 584156d1...), and every stock/diagnostic boot died at
`JBD2: no valid journal superblock found` / `mounting /dev/mmcblk3 failed`.
The pristine bundle copy is 6c83c8b1... (the same hash the instant-boot
evidence records as `rootfs_base_untouched`).

This check is read-only and fails closed: it does not repair anything.
Usage:
    python3 tools/check_rootfs_image.py            # check, exit 1 on mismatch
    python3 tools/check_rootfs_image.py --print    # print the current hash
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
EXPECTED = "6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d"


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", dest="show", action="store_true",
                    help="print the current hash and exit 0")
    ap.add_argument("--expected", default=EXPECTED)
    args = ap.parse_args()
    if not IMAGE.is_file():
        print(f"ROOTFS_IMAGE_MISSING path={IMAGE}", file=sys.stderr)
        return 1
    got = sha256(IMAGE)
    if args.show:
        print(got)
        return 0
    if got != args.expected:
        print("ROOTFS_IMAGE_MISMATCH", file=sys.stderr)
        print(f"  path     : {IMAGE}", file=sys.stderr)
        print(f"  expected : {args.expected}", file=sys.stderr)
        print(f"  got      : {got}", file=sys.stderr)
        print("  effect   : boot dies at 'JBD2: no valid journal superblock found'",
              file=sys.stderr)
        print("  repair   : extract the pristine image from the boot bundle, e.g.",
              file=sys.stderr)
        print("             tar --zstd -xf dist/nac-boot-bundle.tar.zst "
              "./firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img", file=sys.stderr)
        return 1
    print(f"ROOTFS_IMAGE_OK sha256={got}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
