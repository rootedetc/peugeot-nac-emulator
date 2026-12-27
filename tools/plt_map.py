#!/usr/bin/env python3
"""Direct `BL` call sites of one imported symbol in an ARM ELF32 (PIE or .so).

Why this exists: `tools/find_plt_callers.py` requires a `.rel.plt` section whose
`sh_link` indexes `.dynsym`, and assumes the gABI `PLT0 at .plt+0, entry N at
.plt+8+N*12` layout. The shipped binaries break both assumptions:

  * `/usr/bin/mms` and friends use a **reverse-linked** dynamic section list, so
    `sh_link` is meaningless and the older tool refuses them ("no .rel.plt");
  * this toolchain emits a **5-instruction PLT0 (20 bytes)**, so entry 0 is at
    `.plt+0x14` and the `.plt+8+N*12` rule labels every stub with the *previous*
    relocation's symbol. A scan built on that rule reported 1935 call sites for
    `fork` in a binary that imports it once — a silent wrong answer.

This tool does the smallest correct thing: it takes the authoritative
stub -> symbol map from `objdump -d -j .plt` (binutils decodes the real stub
instructions and reads the real relocations), then scans `.text` for `BL`
targets equal to that stub address. No GOT arithmetic, no layout assumption.

Read-only: it never writes its input.

Usage:
  python3 tools/plt_map.py <elf>                    # dump every stub
  python3 tools/plt_map.py <elf> <symbol>           # stub + all BL call sites
  python3 tools/plt_map.py <elf> --at 0x40b14       # resolve one BL site
"""
from __future__ import annotations

import re
import shutil
import struct
import subprocess
import sys


def _objdump() -> str:
    for cand in ("objdump", "llvm-objdump", "arm-linux-gnueabihf-objdump"):
        path = shutil.which(cand)
        if path:
            return path
    raise SystemExit("no objdump on PATH")


def _elf32(path: str):
    d = open(path, "rb").read()
    if d[:4] != b"\x7fELF" or d[4] != 1 or d[5] != 1:
        raise SystemExit(f"{path}: not little-endian ELF32")
    return d


def _sections(d: bytes) -> list[dict]:
    e_shoff = struct.unpack_from("<I", d, 0x20)[0]
    e_shentsize, e_shnum = struct.unpack_from("<HH", d, 0x2E)
    e_shstrndx = struct.unpack_from("<H", d, 0x32)[0]
    if not e_shoff:
        return []
    shstr_off = struct.unpack_from("<I", d, e_shoff + e_shstrndx * e_shentsize + 0x10)[0]
    out = []
    for i in range(e_shnum):
        base = e_shoff + i * e_shentsize
        name_off, typ, flags, addr, off, size = struct.unpack_from("<IIIIII", d, base)
        end = d.index(b"\0", shstr_off + name_off)
        out.append(dict(name=d[shstr_off + name_off:end].decode("ascii", "replace"),
                        typ=typ, addr=addr, off=off, size=size))
    return out


def stub_map(objdump: str, path: str) -> list[tuple[int, str]]:
    """[(stub_vaddr, symbol)] in .plt order, straight from objdump."""
    out = subprocess.run([objdump, "-d", "-j", ".plt", path],
                         capture_output=True, text=True).stdout
    return [(int(a, 16), n) for a, n in
            re.findall(r"^([0-9a-f]+) <([^>]+)@plt>:", out, re.M)]


def text_section(d: bytes) -> dict | None:
    return next((s for s in _sections(d) if s["name"] == ".text"), None)


def bl_sites(d: bytes, text: dict, stubs: set[int]) -> list[tuple[int, int]]:
    out = []
    for i in range(text["size"] // 4):
        word = struct.unpack_from("<I", d, text["off"] + i * 4)[0]
        if word >> 24 != 0xEB:  # BL (cond=0xE, op=0xB)
            continue
        imm = word & 0xFFFFFF
        if imm & 0x800000:
            imm -= 0x1000000
        site = text["addr"] + i * 4
        tgt = site + 8 + imm * 4
        if tgt in stubs:
            out.append((site, tgt))
    return out


def resolve_site(d: bytes, site: int) -> int | None:
    text = text_section(d)
    if text is None or not (text["addr"] <= site < text["addr"] + text["size"]):
        return None
    word = struct.unpack_from("<I", d, text["off"] + site - text["addr"])[0]
    if word >> 24 != 0xEB:
        return None
    imm = word & 0xFFFFFF
    if imm & 0x800000:
        imm -= 0x1000000
    return site + 8 + imm * 4


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    path = argv[1]
    d = _elf32(path)
    od = _objdump()
    stubs = stub_map(od, path)
    if not stubs:
        print(f"{path}: no PLT stubs resolved")
        return 1
    stub_addr = {a: n for a, n in stubs}
    text = text_section(d)

    if len(argv) > 2 and argv[2] == "--at":
        site = int(argv[3], 16)
        tgt = resolve_site(d, site)
        if tgt is None:
            print(f"0x{site:08x}: not an ARM BL inside .text")
            return 1
        print(f"0x{site:08x}: BL 0x{tgt:08x} -> {stub_addr.get(tgt, '(not a PLT stub)')}")
        return 0

    if len(argv) > 2:
        want = argv[2]
        entries = [(a, n) for a, n in stubs if n == want]
        if not entries:
            print(f"{want}: no PLT stub")
            return 1
        addrs = {a for a, _ in entries}
        print(f"{want}: stub(s) {[hex(a) for a in sorted(addrs)]}")
        sites = bl_sites(d, text, addrs) if text else []
        for site, tgt in sites:
            print(f"  call 0x{site:08x} -> stub 0x{tgt:08x}")
        print(f"{want}: {len(sites)} direct call site(s)")
        return 0

    for a, n in stubs:
        print(f"  stub 0x{a:08x} {n}")
    print(f"{len(stubs)} stub(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
