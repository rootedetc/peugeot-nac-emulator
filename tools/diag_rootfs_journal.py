#!/usr/bin/env python3
"""Diagnose the rootfs-sd.img journal state (read-only).

SYMPTOM this was written for (2026-12-01):

    JBD2: no valid journal superblock found
    EXT4-fs (mmcblk3): error loading journal
    mount: mounting /dev/mmcblk3 on /mnt/root failed: Invalid argument

That boot failure was HOST-STATE: the SD image had been re-staged with a
different sha256 (584156d1..., not the pristine 6c83c8b1...). The lead restored
it from the boot bundle and added tools/check_rootfs_image.py, which is the
authoritative guard (it is in tools/check_host.sh).

IMPORTANT LIMIT, found by running this tool against the PRISTINE image:
`s_journal_inum` is 8 on BOTH the broken and the pristine image, and inode 8 is
a `../bin/busybox` symlink in both. A healthy boot also never prints a JBD2
line at all (measured: 0 JBD2 occurrences in three good boots) because ext4
only touches the journal when the filesystem is dirty / RECOVER is set.
So the facts this tool reports do NOT by themselves explain a mount failure and
must never be presented as a root cause. It is kept as:

  * a cheap read-only description of the superblock fields that decide journal
    handling, useful when a JBD2 error is actually on the console;
  * a pointer to the real guard (`check_rootfs_image.py` sha256).

Use check_rootfs_image.py to decide whether to boot. Use this only to explain a
JBD2 line you have already seen.

Usage: python3 tools/diag_rootfs_journal.py [--image PATH] [--json OUT]
Exit:  0 = report produced (this tool no longer renders a pass/fail verdict)
       2 = image missing / unreadable superblock
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
JBD2_MAGIC = 0xC03B3998

COMPAT = {0x1: "DIR_PREALLOC", 0x2: "IMAGIC_INODES", 0x4: "HAS_JOURNAL",
          0x8: "EXT_ATTR", 0x10: "RESIZE_INODE", 0x20: "DIR_INDEX"}
INCOMPAT = {0x1: "COMPRESSION", 0x2: "FILETYPE", 0x4: "RECOVER",
            0x8: "JOURNAL_DEV", 0x10: "META_BG", 0x40: "EXTENTS",
            0x80: "64BIT", 0x100: "MMP", 0x200: "FLEX_BG"}
RO_COMPAT = {0x1: "SPARSE_SUPER", 0x2: "LARGE_FILE", 0x4: "BTREE_DIR",
             0x8: "HUGE_FILE", 0x10: "GDT_CSUM", 0x20: "DIR_NLINK",
             0x40: "EXTRA_ISIZE", 0x80: "QUOTA", 0x100: "BIGALLOC",
             0x200: "METADATA_CSUM", 0x400: "REPLICA", 0x800: "READONLY"}


def flags(value: int, table: dict[int, str]) -> list[str]:
    return [name for bit, name in table.items() if value & bit]


def read_superblock(f) -> dict:
    f.seek(1024)
    sb = f.read(1024)
    if len(sb) < 1024:
        raise ValueError("short superblock")
    magic = struct.unpack_from("<H", sb, 0x38)[0]
    if magic != 0xEF53:
        raise ValueError(f"bad magic 0x{magic:04x}")
    return {
        "magic": f"0x{magic:04x}",
        "block_size": 1024 << struct.unpack_from("<I", sb, 0x18)[0],
        "inodes_count": struct.unpack_from("<I", sb, 0x00)[0],
        "blocks_count": struct.unpack_from("<I", sb, 0x04)[0],
        "first_data_block": struct.unpack_from("<I", sb, 0x14)[0],
        "inode_size": struct.unpack_from("<H", sb, 0x58)[0],
        "inodes_per_group": struct.unpack_from("<I", sb, 0x28)[0],
        "compat": struct.unpack_from("<I", sb, 0x5C)[0],
        "incompat": struct.unpack_from("<I", sb, 0x60)[0],
        "ro_compat": struct.unpack_from("<I", sb, 0x64)[0],
        "journal_inum": struct.unpack_from("<I", sb, 0xE0)[0],
    }


def describe_inode(f, block_size: int, itable: int, index: int,
                   inode_size: int) -> dict:
    off = block_size + itable * block_size + (index - 1) * inode_size
    f.seek(off)
    raw = f.read(inode_size)
    if len(raw) < 40:
        return {"readable": False}
    mode = struct.unpack_from("<H", raw, 0)[0]
    size = struct.unpack_from("<I", raw, 4)[0]
    first_block = struct.unpack_from("<I", raw, 40)[0]
    kind = {0x8000: "regular", 0xA000: "symlink", 0x4000: "directory",
            0xC000: "socket", 0x2000: "chardev", 0x6000: "blockdev",
            0x1000: "fifo"}.get(mode & 0xF000, "none")
    entry = {"index": index, "mode": f"0o{mode:o}", "kind": kind,
             "size": size, "first_block": first_block}
    if kind == "symlink" and size < 60:
        entry["target"] = raw[40:40 + size].decode("utf-8", "replace")
    return entry


def scan_for_journal(f, sb: dict) -> dict:
    """Look for any block whose first 4 bytes are the JBD2 magic."""
    bs = sb["block_size"]
    itable = None
    f.seek((sb["first_data_block"] + 1) * bs)
    gd = f.read(64)
    if len(gd) < 32:
        return {"scanned": False}
    itable = struct.unpack_from("<I", gd, 8)[0]
    if not itable:
        return {"scanned": False, "why": "group0 inode_table is 0"}

    inode_size = sb["inode_size"] or 128
    ipg = sb["inodes_per_group"]
    total = sb["inodes_count"]
    groups = (total + ipg - 1) // ipg
    hits = []
    for g in range(groups):
        f.seek((sb["first_data_block"] + 1) * bs + g * 64)
        gd = f.read(64)
        if len(gd) < 32:
            break
        gtable = struct.unpack_from("<I", gd, 8)[0]
        if not gtable:
            continue
        for n in range(1, ipg + 1):
            num = g * ipg + n
            if num > total:
                break
            off = bs + gtable * bs + (n - 1) * inode_size
            f.seek(off)
            raw = f.read(inode_size)
            if len(raw) < 40:
                continue
            if (struct.unpack_from("<H", raw, 0)[0] & 0xF000) != 0x8000:
                continue
            blk = struct.unpack_from("<I", raw, 40)[0]
            if not blk or blk >= sb["blocks_count"]:
                continue
            f.seek(blk * bs)
            head = f.read(4)
            if len(head) == 4 and struct.unpack(">I", head)[0] == JBD2_MAGIC:
                hits.append({"inode": num, "block": blk})
                if len(hits) > 8:
                    return {"scanned": True, "hits": hits}
    return {"scanned": True, "hits": hits, "groups": groups}


def sample_stability(path: Path, seconds: float = 3.0) -> dict:
    def digest():
        h = hashlib.md5()
        with path.open("rb") as f:
            for off in (1024, 4096 * 4, 1 << 20, 256 << 20):
                f.seek(off)
                h.update(f.read(65536))
        return h.hexdigest()
    first = digest()
    if seconds:
        time.sleep(seconds)
    second = digest()
    return {"sample1": first, "sample2": second, "stable": first == second}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", default=str(DEFAULT))
    ap.add_argument("--json", default=None, help="write the report here")
    ap.add_argument("--no-sample", action="store_true")
    a = ap.parse_args()
    path = Path(a.image)
    if not path.is_file():
        print(f"NO IMAGE {path}")
        return 2

    report: dict = {"image": str(path), "size": path.stat().st_size}
    with path.open("rb") as f:
        try:
            sb = read_superblock(f)
        except ValueError as exc:
            print(f"UNREADABLE SUPERBLOCK: {exc}")
            return 2
        report["superblock"] = sb
        report["compat_flags"] = flags(sb["compat"], COMPAT)
        report["incompat_flags"] = flags(sb["incompat"], INCOMPAT)
        report["ro_compat_flags"] = flags(sb["ro_compat"], RO_COMPAT)

        has_journal = bool(sb["compat"] & 0x4)
        report["has_journal"] = has_journal

        f.seek((sb["first_data_block"] + 1) * sb["block_size"])
        gd = f.read(64)
        itable = struct.unpack_from("<I", gd, 8)[0] if len(gd) >= 32 else 0
        report["group0_inode_table"] = itable
        report["journal_inode_named"] = describe_inode(
            f, sb["block_size"], itable, sb["journal_inum"], sb["inode_size"] or 128)

    with path.open("rb") as f:
        report["journal_scan"] = scan_for_journal(f, sb)
    if not a.no_sample:
        report["stability"] = sample_stability(path)

    hits = report["journal_scan"].get("hits") or []
    jnamed = report["journal_inode_named"]
    report["real_journal_found"] = bool(hits)

    print(f"image {path} ({report['size']:,} bytes)")
    print(f"  superblock magic={sb['magic']} block={sb['block_size']} "
          f"inodes={sb['inodes_count']} groups={report['journal_scan'].get('groups', '?')}")
    print(f"  compat   = 0x{sb['compat']:08x} {report['compat_flags']}")
    print(f"  incompat = 0x{sb['incompat']:08x} {report['incompat_flags']}")
    print(f"  HAS_JOURNAL advertised: {has_journal}")
    print(f"  RECOVER (incompat 0x4) set: {bool(sb['incompat'] & 0x4)}  "
          f"<- journal is only read when this is set or the fs is dirty")
    print(f"  s_journal_inum = {sb['journal_inum']} -> inode kind="
          f"{jnamed.get('kind')} mode={jnamed.get('mode')}"
          + (f" target={jnamed.get('target')!r}" if jnamed.get("target") else ""))
    print(f"  JBD2 magic hits: {len(hits)} {hits[:3]}")
    if "stability" in report:
        print(f"  image stable across {3}s: {report['stability']['stable']}")

    # Deliberately NOT a verdict. See the module docstring: these fields are the
    # same on the known-broken and the known-pristine image, so deriving a
    # pass/fail here would manufacture a cause that does not exist. The sha256
    # guard (tools/check_rootfs_image.py) is the decision point.
    print("NOTE: no pass/fail verdict from this tool. Decide with "
          "`python3 tools/check_rootfs_image.py` (ROOTFS_IMAGE_OK required).")
    report["verdict"] = None

    if a.json:
        Path(a.json).write_text(json.dumps(report, indent=2) + "\n")
        print(f"report written to {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
