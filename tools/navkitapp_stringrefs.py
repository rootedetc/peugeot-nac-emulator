#!/usr/bin/env python3
"""Which code references a rodata string in a shipped ELF32/ARM binary?

Host-side helper for the nav pre-bus-ownership lane
(`notes/re/nav-prebus-death-2026-12-07.md`). macOS `objdump` cannot open ELF,
the guest-side disassembler is not available offline, and a hand-written
"no reference found" claim must not be made from a partial decoder. This walks
every 4-byte word of `.text` and decodes the three PC-relative forms the ARM
compiler emits for string addresses:

  * `LDR  rT, [pc, #+/-imm12]`      (0xE59Fxxxx family, ARM, cond ignored)
  * `ADD  rT, pc, #imm8 ROR 2*rot` (0xE28Fxxxx) / `SUB` (0xE24Fxxxx)
  * literal-pool words consumed by VFP/older Thumb stubs: a bare word `w`
    whose value `pool_va + 8 + w` equals the target

Usage:
    python3 tools/navkitapp_stringrefs.py <elf> <va> [<va> ...]

`va` is the **virtual address** of the string (the address the runtime sees),
not a file offset; the script maps sections itself. Read-only: the file is
opened once and nothing runs, nothing patches.
"""
from __future__ import annotations

import struct
import sys

SHT_PROGBITS = 1
EM_ARM = 40


class Elf:
    def __init__(self, path: str):
        self.d = open(path, 'rb').read()
        d = self.d
        self.machine = struct.unpack_from('<H', d, 0x12)[0]
        e_shoff = struct.unpack_from('<I', d, 0x20)[0]
        e_shentsize = struct.unpack_from('<H', d, 0x2E)[0]
        e_shnum = struct.unpack_from('<H', d, 0x30)[0]
        e_shstrndx = struct.unpack_from('<H', d, 0x32)[0]
        secs = []
        for i in range(e_shnum):
            f = struct.unpack_from('<10I', d, e_shoff + i * e_shentsize)
            secs.append({'name': f[0], 'type': f[1], 'addr': f[3], 'off': f[4],
                         'size': f[5]})
        strtab = secs[e_shstrndx]
        for s in secs:
            o = strtab['off'] + s['name']
            s['name'] = d[o:d.index(b'\0', o)].decode('latin1')
        self.secs = secs

    def section(self, name: str):
        for s in self.secs:
            if s['name'] == name:
                return s
        raise SystemExit(f'no section {name} in this file')

    def va_to_off(self, va: int):
        for s in self.secs:
            if s['type'] == SHT_PROGBITS and s['addr'] and \
                    s['addr'] <= va < s['addr'] + s['size']:
                return s['off'] + (va - s['addr'])
        return None

    def cstring(self, va: int, cap: int = 120) -> str:
        off = self.va_to_off(va)
        if off is None:
            return ''
        end = self.d.find(b'\0', off, off + cap)
        if end < 0:
            end = off + cap
        return self.d[off:end].decode('latin1')


def refs(elf: Elf, target: int):
    """[(site_va, kind)] for every instruction/word that materialises `target`."""
    text = elf.section('.text')
    out = []
    d = elf.d
    same_page = None   # literals are only pooled sometimes; keep both forms
    for o in range(text['off'], text['off'] + text['size'] - 4, 4):
        va = text['addr'] + (o - text['off'])
        w = struct.unpack_from('<I', d, o)[0]
        pc = (va + 8) & 0xffffffff
        if (w >> 24) & 0xf == 0x5 and ((w >> 26) & 3) == 1:
            imm = w & 0xfff
            addr = (pc + imm if (w >> 23) & 1 else pc - imm) & 0xffffffff
            if addr == target:
                out.append((va, 'ldr'))
        if (w & 0x0def0000) == 0x028f0000:      # ADD/SUB, pc, imm
            imm8 = w & 0xff
            rot = ((w >> 8) & 0xf) * 2
            roi = ((imm8 >> rot) | (imm8 << (32 - rot))) & 0xffffffff \
                if rot else imm8
            addr = (pc + roi if w & 0x00400000 else pc - roi) & 0xffffffff
            if addr == target:
                out.append((va, 'addpc'))
        if w and w < (1 << 31) and (pc + w) & 0xffffffff == target:
            out.append((va, 'pool'))
    return out


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip().splitlines()[0], file=sys.stderr)
        print(f'usage: {argv[0]} <elf> <va> [<va> ...]', file=sys.stderr)
        return 2
    elf = Elf(argv[1])
    if elf.machine != EM_ARM:
        print(f'machine={elf.machine} is not EM_ARM(40)', file=sys.stderr)
        return 1
    rc = 0
    for arg in argv[2:]:
        va = int(arg, 16)
        hits = refs(elf, va)
        tag = 'REF' if hits else 'NOREF'
        print(f'{tag} {va:08x} {elf.cstring(va)!r}')
        for site, kind in hits:
            print(f'    {site:08x} {kind}')
        rc = rc or (0 if hits else 3)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv))
