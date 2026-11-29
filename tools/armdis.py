#!/usr/bin/env python3
"""Minimal ARM32 disassembler for the nav lane (no capstone/pyelftools on host).

Only the encodings the nav lane needs: data-processing (imm/reg), single and
multi load/store (with PC-relative literal resolution), BL/BX/BLX/mov pc,
push/pop and the common AL conditions. Output is objdump-like enough to read a
function body and to see literal-pool values (GOT slots, vtables, addresses).

    python3 tools/armdis.py <elf> <hex-start> [<hex-stop>] [--symbols]

Read-only. Prints one instruction per line with resolved literals.
"""
from __future__ import annotations

import struct
import sys

COND = ["eq", "ne", "cs", "cc", "mi", "pl", "vs", "vc", "hi", "ls", "ge", "lt",
        "gt", "le", "", "nv"]


class Elf:
    def __init__(self, path: str):
        self.data = open(path, "rb").read()
        d = self.data
        self.segs = []
        e_phoff = struct.unpack_from("<I", d, 0x1C)[0]
        e_phnum = struct.unpack_from("<H", d, 0x2C)[0]
        for i in range(e_phnum):
            o = e_phoff + i * 32
            p_type, p_off, p_va, _, p_filesz, p_memsz = struct.unpack_from(
                "<IIIIII", d, o)
            if p_type == 1:
                self.segs.append((p_va, p_off, p_filesz, p_memsz))
        self.syms = {}
        e_shoff = struct.unpack_from("<I", d, 0x20)[0]
        e_shentsize, e_shnum = struct.unpack_from("<HH", d, 0x2E)
        for i in range(e_shnum):
            o = e_shoff + i * e_shentsize
            (name, typ, flags, addr, off, size, link, info, align,
             entsize) = struct.unpack_from("<IIIIIIIIII", d, o)
            if typ == 2 or typ == 11:  # SYMTAB or DYNSYM
                if not entsize:
                    continue
                strtab_off = None
                stro = e_shoff + link * e_shentsize
                strtab_off = struct.unpack_from("<I", d, stro + 16)[0]
                for j in range(size // entsize):
                    so = off + j * entsize
                    st_name, st_value, st_size, st_info, st_other, st_shndx = \
                        struct.unpack_from("<IIIBBH", d, so)
                    end = d.index(b"\0", strtab_off + st_name)
                    nm = d[strtab_off + st_name:end].decode("ascii", "replace")
                    if nm and st_value:
                        self.syms.setdefault(st_value, nm)

    def valid(self, va: int) -> bool:
        for base, off, filesz, memsz in self.segs:
            if base <= va < base + filesz:
                return True
        return False

    def word(self, va: int):
        for base, off, filesz, memsz in self.segs:
            if base <= va < base + filesz:
                return struct.unpack_from("<I", self.data, off + va - base)[0]
        return None

    def bytes_at(self, va: int, n: int):
        for base, off, filesz, memsz in self.segs:
            if base <= va < base + filesz:
                return self.data[off + va - base: off + va - base + n]
        return None

    def cstr(self, va: int, limit: int = 96):
        b = self.bytes_at(va, limit)
        if not b:
            return None
        z = b.find(b"\0")
        if z < 0:
            return None
        s = b[:z]
        try:
            t = s.decode("ascii")
        except UnicodeDecodeError:
            return None
        if len(t) >= 3 and all(32 <= ord(c) < 127 for c in t):
            return t
        return None


def sext(v: int, bits: int) -> int:
    if v & (1 << (bits - 1)):
        v -= 1 << bits
    return v


def ror(v: int, n: int) -> int:
    n &= 31
    return ((v >> n) | (v << (32 - n))) & 0xFFFFFFFF if n else v


def dis(elf: Elf, va: int, word: int) -> str:
    cond = word >> 28
    c = COND[cond]
    if word == 0xE1A00000:
        return "nop"
    if (word & 0x0FFFFFF0) == 0x012FFF10:
        return f"bx{c} r{word & 0xF}"
    if (word & 0x0FFFFFF0) == 0x012FFF30:
        return f"blx{c} r{word & 0xF}"
    if (word >> 25) == 0x7F:  # svc 0x...
        return f"svc{c} 0x{word & 0xFFFFFF:x}"
    if word >> 24 == 0xEB:  # BL
        off = sext(word & 0xFFFFFF, 24) * 4
        tgt = va + 8 + off
        name = elf.syms.get(tgt)
        return f"bl{c} 0x{tgt:08x}" + (f" <{name}>" if name else "")
    if word >> 24 == 0xEA:  # B
        off = sext(word & 0xFFFFFF, 24) * 4
        tgt = va + 8 + off
        name = elf.syms.get(tgt)
        return f"b{c} 0x{tgt:08x}" + (f" <{name}>" if name else "")
    if (word & 0x0E000000) == 0x08000000:  # LDM/STM
        p = (word >> 24) & 1
        u = (word >> 23) & 1
        s = (word >> 22) & 1
        w = (word >> 21) & 1
        l = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        regs = [i for i in range(16) if word & (1 << i)]
        if l and rn == 13 and not p and u and w and not s:
            return f"pop{c} {{{', '.join('r%d' % r for r in regs)}}}"
        if not l and rn == 13 and p and not u and w and not s:
            return f"push{c} {{{', '.join('r%d' % r for r in regs)}}}"
        mnem = ("ldm" if l else "stm") + ("ib" if p and u else
                                          "ia" if (not p and u) else
                                          "db" if p and not u else "da")
        return (f"{mnem}{c} r{rn}{'!' if w else ''}, "
                f"{{{', '.join('r%d' % r for r in regs)}}}")
    # single load/store
    if (word & 0x0C000000) == 0x04000000:
        p = (word >> 24) & 1
        u = (word >> 23) & 1
        b = (word >> 22) & 1
        w = (word >> 21) & 1
        l = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        rd = (word >> 12) & 0xF
        imm = word & 0xFFF
        mnem = ("ldr" if l else "str") + ("b" if b else "")
        # PLD hint
        if word == 0xF550F000:
            return "pld"
        if word & 0x0F7F0000 == 0x055F0000:
            return "pld"
        if rn == 15 and p and not w:
            off = imm if u else -imm
            tgt = va + 8 + off
            s = elf.cstr(tgt) if elf.valid(tgt) else None
            val = elf.word(tgt)
            extra = f" ; 0x{tgt:08x}"
            if val is not None:
                extra += f" = 0x{val:08x}"
            if s:
                extra += f' "{s}"'
            return f"{mnem}{c} r{rd}, [pc, #{'#' if False else ''}{off:+d}]{extra}"
        if rn == 15:
            return f"{mnem}{c} r{rd}, [pc, +{imm}] ?"
        base = f"r{rn}"
        offs = f"#{imm if u else -imm}"
        if p and w:
            return f"{mnem}{c} r{rd}, [{base}, {offs}]!"
        if p:
            return f"{mnem}{c} r{rd}, [{base}, {offs}]"
        return f"{mnem}{c} r{rd}, [{base}], {offs}"
    # data processing
    if (word & 0x0C000000) == 0:
        opcode = (word >> 21) & 0xF
        s = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        rd = (word >> 12) & 0xF
        imm_form = (word >> 25) & 1
        names = ["and", "eor", "sub", "rsb", "add", "adc", "sbc", "rsc",
                 "tst", "teq", "cmp", "cmn", "orr", "mov", "bic", "mvn"]
        nm = names[opcode]
        if imm_form:
            imm = ror(word & 0xFF, ((word >> 8) & 0xF) * 2)
            op2 = f"#0x{imm:x} ({imm})"
        else:
            rm = word & 0xF
            op2 = f"r{rm}"
            if word & 0x10:  # reg shift
                rs = (word >> 8) & 0xF
                typ = (word >> 5) & 3
                op2 = f"r{rm}, {'lsl lsl lsr asr ror'.split()[typ] if False else ['lsl','lsr','asr','ror'][typ]} r{rs}"
            elif word & 0x800:
                typ = (word >> 5) & 3
                amt = (word >> 7) & 0x1F
                op2 = f"r{rm}, {['lsl','lsr','asr','ror'][typ]} #{amt}"
        if opcode in (8, 9, 10, 11):
            return f"{nm}{c} r{rn}, {op2}"
        if opcode == 13 and not rn:
            return f"mov{s and 's' or ''}{c} ..." if False else f"mov{s and 's' or ''}{c} r{rd}, {op2}"
        suffix = "s" if s else ""
        return f"{nm}{suffix}{c} r{rd}, r{rn}, {op2}"
    if (word & 0x0E000090) == 0x00000090 and (word & 0x60) != 0:
        op = (word >> 5) & 3
        return f"{['mul','mla','?','?'][op]}? {{0x{word:08x}}}"
    return f".word 0x{word:08x}"


def main(argv):
    elf = Elf(argv[1])
    start = int(argv[2], 0)
    stop = int(argv[3], 0) if len(argv) > 3 and not argv[3].startswith("-") \
        else start + 0x100
    for va in range(start, stop, 4):
        w = elf.word(va)
        if w is None:
            print(f"0x{va:08x}: <unmapped>")
            continue
        print(f"0x{va:08x}: {w:08x}  {dis(elf, va, w)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
