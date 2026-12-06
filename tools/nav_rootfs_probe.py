#!/usr/bin/env python3
"""Read-only ext4 lookups inside the boot SD image (host-side, no QEMU, no mount).

The nav strace prep needs one datum that must not be guessed: is `strace`
actually present in the SD rootfs that the nav lane boots?  The image is a
gitignored *firmware* asset, so this tool opens it read-only (`rb`), parses the
ext4 superblock / group descriptors / inode table itself and never writes a
byte.  It is deliberately dependency-free (no debugfs, e2fsprogs or root).

Usage:
    python3 tools/nav_rootfs_probe.py --path /usr/bin/strace
    python3 tools/nav_rootfs_probe.py --ls /usr/bin
    python3 tools/nav_rootfs_probe.py --image <other.img> --path /bin/busybox

Exit codes: 0 = found / listed, 1 = not found / unreadable, 2 = image missing.

Facts printed:
    NAV_ROOTFS_IMAGE path=<p> sha256=<h> bytes=<n>       (always first)
    NAV_ROOTFS_FILE path=<p> inode=<i> size=<n> type=<t> (when found)
    NAV_ROOTFS_MISSING path=<p>                          (when not found)
    NAV_ROOTFS_LS dir=<p> entries=<n>
    NAV_ROOTFS_LS_ENTRY name=<n> inode=<i> type=<t>
"""
import argparse
import hashlib
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG_REL = "w4-44.07.33.32/emulator/images/rootfs-sd.img"


def default_image() -> Path:
    """Locate the boot SD image read-only.

    Worktrees usually carry a `firmware` symlink; retired/clean worktrees do
    not, so fall back to `NAC_FIRMWARE` and then to the lead checkout's
    `firmware/` (the same sibling-default pattern `NAC_LAB_DIR` uses).  Only
    read access is ever needed.
    """
    candidates = []
    if os.environ.get("NAC_FIRMWARE"):
        candidates.append(Path(os.environ["NAC_FIRMWARE"]) / IMG_REL)
    candidates.append(ROOT / "firmware" / IMG_REL)
    candidates.append(Path.home() / "Documents/peugeot/firmware" / IMG_REL)
    for cand in candidates:
        if cand.is_file():
            return cand
    return candidates[0]


DEFAULT_IMAGE = default_image()

EXT4_MAGIC = 0xEF53
INCOMPAT_EXTENTS = 0x40
INCOMPAT_64BIT = 0x80
EXTENT_FL = 0x80000
S_IFMT = 0o170000
S_IFDIR = 0o040000
S_IFLNK = 0o120000
S_IFREG = 0o100000

TYPE_NAMES = {
    S_IFDIR: "dir",
    S_IFREG: "file",
    S_IFLNK: "symlink",
}


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


class Ext4:
    """Minimal read-only ext4 reader: superblock, group descriptors, inodes, dirs.

    Supports 32/64-bit group descriptors and extent-mapped inodes (what
    `mke2fs` produces by default), which covers the boot image.  Fragile for
    exotic layouts on purpose: it fails loudly (`ValueError`) instead of guessing.
    """

    def __init__(self, path: Path):
        self.path = path
        self.fh = path.open("rb")
        sb = self._read(1024, 1024)
        if struct.unpack_from("<H", sb, 0x38)[0] != EXT4_MAGIC:
            raise ValueError("not an ext2/3/4 image (bad superblock magic)")
        self.inodes_count = struct.unpack_from("<I", sb, 0x00)[0]
        self.block_size = 1024 << struct.unpack_from("<I", sb, 0x18)[0]
        self.blocks_per_group = struct.unpack_from("<I", sb, 0x20)[0]
        self.inodes_per_group = struct.unpack_from("<I", sb, 0x28)[0]
        self.first_data_block = struct.unpack_from("<I", sb, 0x14)[0]
        self.inode_size = struct.unpack_from("<H", sb, 0x58)[0]
        self.incompat = struct.unpack_from("<I", sb, 0x60)[0]
        self.is64 = bool(self.incompat & INCOMPAT_64BIT)
        self.desc_size = (
            struct.unpack_from("<H", sb, 0xFE)[0] if self.is64 else 32
        ) or 32
        self.has_extents = bool(self.incompat & INCOMPAT_EXTENTS)
        self.gd_block = self.first_data_block + 1

    # -- raw io -----------------------------------------------------------
    def _read(self, offset: int, length: int) -> bytes:
        self.fh.seek(offset)
        data = self.fh.read(length)
        if len(data) != length:
            raise ValueError(f"short read at {offset} ({len(data)}/{length})")
        return data

    def block(self, number: int) -> bytes:
        return self._read(number * self.block_size, self.block_size)

    # -- inodes -----------------------------------------------------------
    def _inode_offset(self, ino: int) -> int:
        group, index = divmod(ino - 1, self.inodes_per_group)
        gd = self._read(
            self.gd_block * self.block_size + group * self.desc_size,
            self.desc_size,
        )
        table = struct.unpack_from("<I", gd, 0x08)[0]
        if self.is64:
            table |= struct.unpack_from("<I", gd, 0x28)[0] << 32
        return table * self.block_size + index * self.inode_size

    def inode(self, ino: int) -> dict:
        raw = self._read(self._inode_offset(ino), self.inode_size)
        mode = struct.unpack_from("<H", raw, 0x00)[0]
        size = struct.unpack_from("<I", raw, 0x04)[0]
        size |= struct.unpack_from("<I", raw, 0x6C)[0] << 32  # i_size_high
        flags = struct.unpack_from("<I", raw, 0x20)[0]
        blocks = [struct.unpack_from("<I", raw, 0x28 + 4 * i)[0] for i in range(15)]
        return {"ino": ino, "mode": mode, "size": size, "flags": flags,
                "blocks": blocks}

    # -- data blocks ------------------------------------------------------
    def _extent_blocks(self, node: bytes, out: list) -> None:
        entries = struct.unpack_from("<H", node, 2)[0]
        depth = struct.unpack_from("<H", node, 6)[0]
        for i in range(entries):
            off = 12 + 12 * i
            logical, length, hi, lo = struct.unpack_from("<IHHI", node, off)
            if depth == 0:
                out.append((logical, length, (hi << 32) | lo))
            else:
                out.extend(self._walk_extent_block((hi << 32) | lo))

    def _walk_extent_block(self, block: int) -> list:
        node = self.block(block)
        out = []
        self._extent_blocks(node, out)
        return out

    def file_blocks(self, ino: int) -> list:
        """[(logical_block, length, physical_block)] for an extent-mapped inode."""
        info = self.inode(ino)
        if info["flags"] & EXTENT_FL:
            out = []
            self._extent_blocks(
                self._read(self._inode_offset(ino) + 0x28, 60), out
            )
            return sorted(out)
        # No extents: only the direct map is handled; enough for small dirs.
        return [(i, 1, blk) for i, blk in enumerate(info["blocks"][:12]) if blk]

    def read_file(self, ino: int, cap: int = 1 << 20) -> bytes:
        info = self.inode(ino)
        want = min(info["size"], cap)
        data = bytearray()
        for logical, length, physical in self.file_blocks(ino):
            if not length:
                continue
            chunk = self._read(physical * self.block_size, length * self.block_size)
            data.extend(chunk)
            if len(data) >= want:
                break
        return bytes(data[:want])

    # -- directories ------------------------------------------------------
    def listdir(self, ino: int) -> list:
        raw = self.read_file(ino)
        out = []
        pos = 0
        while pos + 8 <= len(raw):
            child, rec_len, name_len, _ft = struct.unpack_from("<IHBB", raw, pos)
            if rec_len < 8 or pos + rec_len > len(raw):
                break
            name = raw[pos + 8:pos + 8 + name_len]
            if child and name not in (b".", b".."):
                out.append((name.decode("utf-8", "replace"), child))
            pos += rec_len
        return out

    def lookup(self, path: str) -> dict | None:
        ino = 2  # ext4 root
        for part in [p for p in path.split("/") if p]:
            if TYPE_NAMES.get(self.inode(ino)["mode"] & S_IFMT) != "dir":
                return None
            match = [child for name, child in self.listdir(ino) if name == part]
            if not match:
                return None
            ino = match[0]
        info = self.inode(ino)
        mode = info["mode"] & S_IFMT
        return {
            "path": path,
            "ino": ino,
            "size": info["size"],
            "type": TYPE_NAMES.get(mode, oct(mode)),
            "mode": info["mode"],
        }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", type=Path, default=DEFAULT_IMAGE)
    ap.add_argument("--path", help="absolute guest path to look up, e.g. /usr/bin/strace")
    ap.add_argument("--ls", help="absolute guest directory to list")
    ap.add_argument("--no-hash", action="store_true",
                    help="skip the image sha256 (it reads the whole image)")
    args = ap.parse_args()

    if not args.image.is_file():
        print(f"NAV_ROOTFS_IMAGE_MISSING path={args.image}", file=sys.stderr)
        return 2
    digest = "skipped" if args.no_hash else sha256(args.image)
    print(f"NAV_ROOTFS_IMAGE path={args.image} sha256={digest} "
          f"bytes={args.image.stat().st_size}")

    try:
        fs = Ext4(args.image)
    except ValueError as exc:
        print(f"NAV_ROOTFS_UNREADABLE reason={exc}", file=sys.stderr)
        return 1

    rc = 1
    if args.ls:
        info = fs.lookup(args.ls)
        if not info or info["type"] != "dir":
            print(f"NAV_ROOTFS_MISSING path={args.ls}")
            return 1
        entries = fs.listdir(info["ino"])
        print(f"NAV_ROOTFS_LS dir={args.ls} entries={len(entries)}")
        for name, child in sorted(entries):
            ctype = TYPE_NAMES.get(fs.inode(child)["mode"] & S_IFMT, "other")
            print(f"NAV_ROOTFS_LS_ENTRY name={name} inode={child} type={ctype}")
            if args.path and f"{args.ls.rstrip('/')}/{name}" == args.path:
                rc = 0
    if args.path:
        info = fs.lookup(args.path)
        if info:
            print(f"NAV_ROOTFS_FILE path={info['path']} inode={info['ino']} "
                  f"size={info['size']} type={info['type']}")
            rc = 0
        else:
            print(f"NAV_ROOTFS_MISSING path={args.path}")
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
