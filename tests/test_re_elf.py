#!/usr/bin/env python3
"""Regression tests for tools/re_elf.py (offline, no firmware needed).

Why this test exists
--------------------
The SWL verifier pass (notes/re/swl-verifier-2026-12-07.md §9 caveat,
2026-12-07) found `tools/re_elf.py` unpacking the ELF32 header tail as
`"HHIIIIIHHHHHH"` and then reading `phnum=e[8]`, `shnum=e[10]`,
`shstrndx=e[11]`. For that format string the fields actually land at

    e_phentsize=e[8]  e_phnum=e[9]  e_shentsize=e[10]
    e_shnum=e[11]     e_shstrndx=e[12]

so the reader walked `e_phentsize` (32) program headers instead of 5 on
`libsecuUtils.so` and printed bogus segments (`type=0x3f7`, `type=0x0`).

The tests below build ELF32 headers by hand, so they pin the field indices
without depending on any firmware file. A second test uses the pinned
`libsecuUtils.so` when the read-only firmware tree happens to be present
(it is gitignored and optional); otherwise it is reported as skipped, never
as a pass.
"""
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import re_elf  # noqa: E402

FW_LIB = (ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
          "/usr/lib/libsecuUtils.so")
LIBSECUUTILS_SHA256 = "952dbf6e8a96144131960815919236963ece6d681a8db61d2f406491c8b22485"


def elf32_header(*, etype=3, machine=40, phoff=0x34, shoff=0x1000,
                 phentsize=32, phnum=5, shentsize=40, shnum=0, shstrndx=0,
                 data_byteorder=1):
    """A 52-byte ELF32 header whose every field has a distinct test value."""
    e_ident = b"\x7fELF" + bytes([1, data_byteorder, 1]) + b"\0" * 9
    tail = struct.pack("<HHIIIIIHHHHHH",
                       etype, machine, 1, 0x1000, phoff, shoff, 0,
                       52, phentsize, phnum, shentsize, shnum, shstrndx)
    return e_ident + tail


class Elf32HeaderIndexTest(unittest.TestCase):
    PHNUM = 5
    SHNUM = 60
    SHSTRNDX = 59

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.blob = elf32_header(phnum=self.PHNUM, shnum=self.SHNUM,
                                 shstrndx=self.SHSTRNDX)
        self.data = self.blob + b"\0" * (0x1000 + 64 * 40)

    def tearDown(self):
        self.tmp.cleanup()

    def test_phnum_is_e9_not_phentsize(self):
        h = re_elf.ehdr(self.data)
        self.assertFalse(h["is64"])
        self.assertEqual(h["phentsize"], 32)
        self.assertEqual(h["phnum"], self.PHNUM,
                         "e_phnum must come from tail index 9 (e[8] is "
                         "e_phentsize: the 2026-12-07 mis-index)")
        self.assertNotEqual(h["phnum"], 32)

    def test_shnum_and_shstrndx_follow(self):
        h = re_elf.ehdr(self.data)
        self.assertEqual(h["shnum"], self.SHNUM)
        self.assertEqual(h["shstrndx"], self.SHSTRNDX)

    def test_phdrs_walks_exactly_phnum_entries(self):
        phoff = 0x52
        blob = elf32_header(phnum=3, shnum=0, phoff=phoff)
        body = b"\0" * (phoff - 0x34)
        for i in range(3):
            body += struct.pack("<IIIIIIII", 1, 0x100 * i, 0x8000 + 0x1000 * i,
                                0x8000 + 0x1000 * i, 0x100, 0x100, 5, 0x1000)
        data = blob + body
        h = re_elf.ehdr(data)
        phdrs = re_elf.phdrs(data, h)
        self.assertEqual(len(phdrs), 3)
        self.assertEqual([p["type"] for p in phdrs], [1, 1, 1])
        self.assertEqual([p["vaddr"] for p in phdrs],
                         [0x8000, 0x9000, 0xA000])

    def test_cli_reports_five_phdrs(self):
        """The `phdr` subcommand prints exactly phnum rows (no bogus types)."""
        path = Path(self.tmp.name) / "fake.so"
        phoff = 0x52
        body = b"\0" * (phoff - 0x34) + b"".join(struct.pack("<IIIIIIII", 1, i * 0x10, 0x37720000 + i * 0x1000,
                                    0x37720000 + i * 0x1000, 0x100, 0x100, 5, 0x1000)
                        for i in range(5))
        path.write_bytes(elf32_header(phnum=5, shoff=0x400, shnum=0,
                                      phoff=phoff) + body)
        out = subprocess.run([sys.executable, str(ROOT / "tools/re_elf.py"),
                              "phdr", str(path)],
                             capture_output=True, text=True, check=True)
        lines = [ln for ln in out.stdout.splitlines() if ln.startswith("#")]
        self.assertEqual(len(lines), 5, out.stdout)
        types = [ln.split()[1] for ln in lines]
        self.assertTrue(all(t == "type=1" for t in types), out.stdout)


@unittest.skipUnless(FW_LIB.is_file(), "pinned libsecuUtils.so not present "
                                       "(firmware tree is gitignored/optional)")
class PinnedLibsecuUtilsTest(unittest.TestCase):
    """The exact artifact the SWL note pinned: 5 program headers, not 32."""

    def test_sha_and_phnum(self):
        import hashlib
        digest = hashlib.sha256(FW_LIB.read_bytes()).hexdigest()
        self.assertEqual(digest, LIBSECUUTILS_SHA256)
        data = FW_LIB.read_bytes()
        h = re_elf.ehdr(data)
        phdrs = re_elf.phdrs(data, h)
        self.assertEqual(h["phnum"], 5)
        self.assertEqual(len(phdrs), 5)
        # PT_LOAD entries 1 and 2 carry the note's file-offset == vaddr -
        # 0x37720000 relation; the 32-header walk produced type=0x3f7 rows.
        loads = [p for p in phdrs if p["type"] == 1]
        self.assertEqual([p["vaddr"] for p in loads], [0x37720000, 0x3778d000])
        self.assertEqual([p["off"] for p in loads], [0, 413696])
        # The pre-fix walk (32 headers) printed a bogus type=0x3f7 row; the
        # real header has no such segment type (GNU eh frame etc. new).
        self.assertNotIn(0x3F7, [p["type"] for p in phdrs])


if __name__ == "__main__":
    unittest.main()
