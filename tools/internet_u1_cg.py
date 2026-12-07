#!/usr/bin/env python3
"""Symbol-aware call graph / disassembly for the Internet U1 package
(read-only, host-side).

Why this exists: on this host there is no decompiler (REA needs Ghidra >= 12.2,
host has 12.1.4) and capstone's whole-section `md.disasm()` gives up at the
first non-code word (measured: 1 instruction for a 700 KB .text). Two further
facts shape the method:

* the shipped libs are *prelinked*, so nearly every intra-object call is a
  direct BL/BLX that lands on a real symbol; callee identity is therefore
  taken from the branch target address, resolved against the dynamic symbol
  table (exact hit = the name; a hit inside a sized symbol = NAME+0xN);
* the PLT veneer -> import map is NOT recoverable on these files (measured on
  A3: 133 veneer words, 177 `.rel.plt` relocations, none of the reloc offsets
  inside `.plt`, GOT slots zeroed before lazy binding). This tool therefore
  never invents library-import names; `veneers` is a diagnostic only.

Commands
  funcs   <elf>                   defined sized symbols inside .text
  callers <elf> <regex> [arm|thumb]
                                  sites whose branch target resolves to <regex>
  callswithin <elf> <regex> [arm|thumb]
                                  every branch made by matched symbols
  dis     <elf> <hexaddr> <n> [arm|thumb]
  str     <elf> <hexaddr> [len]
  veneers <elf>                   raw PLT/GOT diagnostic

Read-only: the file is opened, never written or executed.
"""
from __future__ import annotations

import re
import struct
import sys

from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB, CS_MODE_LITTLE_ENDIAN


def dec(thumb):
    m = Cs(CS_ARCH_ARM, (CS_MODE_THUMB if thumb else CS_MODE_ARM) | CS_MODE_LITTLE_ENDIAN)
    m.detail = True
    return m


def plt_veneer_map(elf, f):
    """PLT veneer vaddr -> imported symbol name.

    Best-effort diagnostic only: on the shipped files this map comes out
    empty or partial because the prelinked GOT slots for PLT entries are not
    resolvable from the section data before lazy binding. Kept so the
    measurement is reproducible; do not rely on its output for claims.
    """
    rel_names = set()
    for secname in (".rel.plt", ".rel.dyn"):
        s = elf.get_section_by_name(secname)
        if s is None:
            continue
        symtab = elf.get_section(s["sh_link"])
        for r in s.iter_relocations():
            if r["r_info_sym"]:
                rel_names.add(symtab.get_symbol(r["r_info_sym"]).name)
    text = elf.get_section_by_name(".text")
    tbase, tend = text["sh_addr"], text["sh_addr"] + text["sh_size"]
    plt = elf.get_section_by_name(".plt")
    got = elf.get_section_by_name(".got")
    if plt is None or got is None:
        return {}, 0
    pbase = plt["sh_addr"]
    pdata = plt.data()
    gbase = got["sh_addr"]
    gdata = got.data()
    out = {}
    for pos in range(16, len(pdata) - 15, 16):
        w0, w1, w2, w3 = struct.unpack("<IIII", pdata[pos:pos + 16])
        if w0 == 0xE52DE004 and w1 == 0xE59FE004:
            slot = pbase + pos + 12
        elif ((w0 & 0xFFFFF000) == 0xE28FC000 and
              (w1 & 0xFFFFF000) == 0xE28CC000 and
              (w2 & 0xFFFFF000) == 0xE5BCF000):
            slot = pbase + pos + 8 + (w0 & 0xFFF) + (w1 & 0xFFF) + (w2 & 0xFFF)
        else:
            continue
        off = slot - gbase
        if not (0 <= off <= len(gdata) - 4):
            continue
        target = struct.unpack("<I", gdata[off:off + 4])[0]
        for shift in (0x8000, 0):
            cand = target - shift
            if tbase <= cand < tend:
                out[pbase + pos] = f"sub_{cand:x}"
                break
        else:
            out[pbase + pos] = f"ext_{target:x}"
    return out, len(rel_names)


def symbols(elf):
    out = []
    for secname in (".dynsym", ".symtab"):
        s = elf.get_section_by_name(secname)
        if s is None:
            continue
        for sym in s.iter_symbols():
            if not sym.name or sym["st_shndx"] == "SHN_UNDEF":
                continue
            out.append((sym["st_value"] & ~1, sym["st_size"], sym.name))
    out.sort()
    return out


def owner(tab, addr):
    lo, hi, best = 0, len(tab) - 1, None
    while lo <= hi:
        mid = (lo + hi) // 2
        if tab[mid][0] <= addr:
            best = tab[mid]
            lo = mid + 1
        else:
            hi = mid - 1
    if best is None:
        return f"0x{addr:08x}"
    a, size, n = best
    if addr == a:
        return n
    if size and addr < a + size:
        return f"{n}+0x{addr - a:x}"
    return f"0x{addr:08x}"


def scan(data, base, thumb):
    """Word-walking resync scanner (capstone stops at the first bad word)."""
    md = dec(thumb)
    pos = 0
    n = len(data)
    while pos + 2 <= n:
        hit = None
        for ins in md.disasm(data[pos:pos + 4], base + pos):
            hit = ins
            break
        if hit is None:
            pos += 2
            continue
        yield hit
        pos += len(hit.bytes)


def modes():
    arg = sys.argv[-1]
    return [(False, "A"), (True, "T")] if arg not in ("arm", "thumb") else \
        ([(False, "A")] if arg == "arm" else [(True, "T")])


def main():
    cmd, path = sys.argv[1], sys.argv[2]
    with open(path, "rb") as f:
        elf = ELFFile(f)
        tab = symbols(elf)
        veneers, nrel = plt_veneer_map(elf, f)
        if cmd == "veneers":
            for a, n in sorted(veneers.items()):
                print(f"0x{a:08x} {n}")
            print(f"# {len(veneers)} veneers, {nrel} PLT relocation symbols")
            return

        def tname(tgt):
            if tgt in veneers:
                n = veneers[tgt]
                if n.startswith("sub_"):
                    return "SUBFN_" + owner(tab, int(n[4:], 16))
                return n
            return owner(tab, tgt)

        text = elf.get_section_by_name(".text")
        base, data = text["sh_addr"], text.data()
        if cmd == "funcs":
            for a, size, n in tab:
                if base <= a < base + len(data) and size:
                    print(f"0x{a:08x} {size:6d} {n}")
        elif cmd == "callers":
            pat = re.compile(sys.argv[3])
            for thumb, tag in modes():
                for ins in scan(data, base, thumb):
                    if ins.mnemonic in ("bl", "blx", "b", "b.w") and ins.operands:
                        op = ins.operands[0]
                        if getattr(op, "type", None) != 2:
                            continue
                        tgt = op.imm & ~1
                        name = tname(tgt)
                        if pat.search(name):
                            print(f"0x{ins.address:08x} {tag} {ins.mnemonic} -> "
                                  f"0x{tgt:08x} {name}   [in {owner(tab, ins.address)}]")
        elif cmd == "callswithin":
            pat = re.compile(sys.argv[3])
            for thumb, tag in modes():
                for ins in scan(data, base, thumb):
                    host = owner(tab, ins.address)
                    if not pat.search(host) or host.startswith("0x"):
                        continue
                    if ins.mnemonic in ("bl", "blx", "b", "b.w") and ins.operands:
                        op = ins.operands[0]
                        if getattr(op, "type", None) != 2:
                            continue
                        tgt = op.imm & ~1
                        print(f"0x{ins.address:08x} {tag} {ins.mnemonic} -> "
                              f"0x{tgt:08x} {tname(tgt)}   [in {host}]")
        elif cmd == "dis":
            addr = int(sys.argv[3], 0)
            n = int(sys.argv[4]) if len(sys.argv) > 4 else 40
            thumb = (sys.argv[5] == "thumb") if len(sys.argv) > 5 else True
            off = addr - base
            for ins in dec(thumb).disasm(data[off:off + n * 4], addr):
                note = ""
                if ins.mnemonic in ("bl", "blx", "b", "b.w") and ins.operands:
                    op = ins.operands[0]
                    if getattr(op, "type", None) == 2:
                        note = f"   ; {tname(op.imm & ~1)}"
                print(f"0x{ins.address:08x}:  {ins.bytes.hex():<12} {ins.mnemonic:<8} {ins.op_str}{note}")
        elif cmd == "str":
            addr = int(sys.argv[3], 0)
            n = int(sys.argv[4]) if len(sys.argv) > 4 else 128
            for s in elf.iter_sections():
                if s["sh_addr"] and s["sh_addr"] <= addr < s["sh_addr"] + s["sh_size"]:
                    f.seek(s["sh_offset"] + (addr - s["sh_addr"]))
                    print(f.read(n).split(b"\x00")[0].decode("latin-1"))
                    return
            print("<not mapped>")
        else:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
