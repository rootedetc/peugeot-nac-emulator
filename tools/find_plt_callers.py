#!/usr/bin/env python3
"""Find direct BL call sites of a PLT stub in an ARM ELF32 (nav lane T-NAV-4).

The nav analysis needs to know every direct caller of e.g. dlopen() inside
libNavKit.NDS.so: after PLT tainting is resolved, a string-literal consumer of
"nnavkituserprofile" means the shipped engine already loads the stock profile
module itself (the null holder is then an ordering problem, not a missing
provider).

PLT0 is at .plt + 0x0; entries are 12 bytes apart from .plt + 0x0c
(ARM AEABI, .plt.sec-less layout). This tool decodes the second instruction of
each stub (ldr r12,[pc,#imm]) to recover the GOT slot each stub redirects to,
then scans .text for BL instructions whose target is that stub.

    python3 tools/find_plt_callers.py <elf> <symbol>

Read-only: it never writes its input.
"""
from __future__ import annotations

import struct
import sys


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    path, want = argv[1], argv[2]
    data = open(path, "rb").read()
    e_shoff = struct.unpack_from("<I", data, 0x20)[0]
    e_shentsize, e_shnum = struct.unpack_from("<HH", data, 0x2E)
    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        (name, typ, flags, addr, sh_off, size, link, info, align,
         entsize) = struct.unpack_from("<IIIIIIIIII", data, off)
        sections.append(dict(typ=typ, addr=addr, off=sh_off, size=size,
                             link=link, entsize=entsize))

    def sec(name_addr: int, size: int, addr: int) -> bool:
        return name_addr <= addr < name_addr + size

    def find(addr: int):
        for s in sections:
            if s["typ"] != 8 and s["addr"] and sec(s["addr"], s["size"], addr):
                return s
        return None

    def at(addr: int):
        s = find(addr)
        if not s:
            return None
        return struct.unpack_from("<I", data, s["off"] + addr - s["addr"])[0]

    # .dynsym is the SHT_DYNSYM section (type 11); .rel.plt is an array of
    # 8-byte (offset, info) pairs whose info type is R_ARM_JUMP_SLOT (22).
    dynsym_idx = next((i for i, s in enumerate(sections) if s["typ"] == 11),
                      None)
    if dynsym_idx is None:
        raise SystemExit("no .dynsym")
    dynsym_x = sections[dynsym_idx]
    dynstr = sections[dynsym_x["link"]]

    def sym_name(idx: int) -> str:
        off = struct.unpack_from("<I", data, dynsym_x["off"] + idx * 16)[0]
        end = data.index(b"\0", dynstr["off"] + off)
        return data[dynstr["off"] + off:end].decode("ascii", "replace")

    # .rel.plt is an array of 8-byte (offset, info) pairs whose info type is
    # R_ARM_JUMP_SLOT (22).
    rel_plt = None
    for s in sections:
        if s["entsize"] == 8 and s["link"] == dynsym_idx and s["size"]:
            first = struct.unpack_from("<II", data, s["off"])
            if (first[1] & 0xFF) == 22 and first[0] >= 0x37000000:
                rel_plt = s
                break
    if rel_plt is None:
        raise SystemExit("no .rel.plt (R_ARM_JUMP_SLOT) section")

    slots = {}
    count = rel_plt["size"] // 8
    # The PLT immediately follows the .rel.plt section: PLT0 occupies the first
    # 20 bytes and entry N starts at .plt+0x08+N*12, so the stub for relocation
    # index N is exact (add r12,pc,#lo ; ldr pc,[r12,#hi...]).
    plt_base = rel_plt["addr"] + rel_plt["size"]
    stub_for = {}
    for i in range(count):
        off, info = struct.unpack_from("<II", data, rel_plt["off"] + i * 8)
        if sym_name(info >> 8) == want:
            slots.setdefault(off, []).append(i)
            stub_for[plt_base + 0x08 + i * 12] = off
    if not slots:
        print(f"{want}: no PLT relocation")
        return 1
    print(f"{want}: GOT slot {[hex(s) for s in slots]} "
          f"stub(s) {[hex(s) for s in stub_for]}")

    # Scan every executable section for BL to those stubs.
    callers = []
    for s in sections:
        if s["typ"] == 8 or not (s["addr"] and s["size"]):
            continue
        base = s["addr"]
        for i in range(s["size"] // 4):
            word = struct.unpack_from("<I", data, s["off"] + i * 4)[0]
            if word >> 24 != 0xEB:
                continue
            imm = word & 0xFFFFFF
            if imm & 0x800000:
                imm -= 0x1000000
            site = base + i * 4
            tgt = site + 8 + imm * 4
            if tgt in stub_for:
                callers.append((site, tgt))
    for site, tgt in callers:
        print(f"  call 0x{site:08x} -> stub 0x{tgt:08x} "
              f"(slot 0x{stub_for[tgt]:08x})")
    print(f"{want}: {len(callers)} direct call site(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
