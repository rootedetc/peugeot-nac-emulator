#!/usr/bin/env python3
"""Read one ARM/Thumb function out of a shipped library without a disassembler.

Host-side helper for restricted sessions: macOS `objdump` cannot open ELF and
REA's ELF profiles need a Linux x64 host, but the ELF32 symbol table is plain
data. This script parses it (little-endian ELF32, ARM), prints the requested
function's raw bytes word by word and decodes the 16-bit Thumb groups a
boolean getter is built from (prologue, literal load, byte load, compare,
branch, return). The file is opened read-only; nothing runs, nothing patches.

    python3 tools/arm_symbol_disasm.py <lib.so> <mangled-symbol> [...]

A missing or ambiguous symbol exits 1 instead of guessing. The output is
evidence of bytes and encodings, not a Ghidra-quality decompilation: every
line carries its address so any claim can be re-checked against the file.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

SHT_SYMTAB, SHT_DYNSYM = 2, 11
EM_ARM = 40

# 16-bit Thumb encodings that matter for a getter: (mask, value) -> text.
THUMB_GROUPS = (
    (0xff00, 0xb500, 'PUSH {{.., lr}}  (prologue)'),
    (0xfe00, 0xb400, 'PUSH {{reglist}}'),
    (0xfe00, 0xbc00, 'POP  {{reglist}}'),
    (0xff87, 0xb000, 'ADD  sp, #imm  (epilogue)'),
    (0xff00, 0xbd00, 'POP  {{pc}}  (return)'),
    (0xff00, 0x4700, 'BX   rm  (return/branch)'),
    (0xff87, 0x4700, 'BLX  rm'),
    (0xf800, 0x4800, 'LDR  rT, [pc, #imm32]  (literal pool)'),
    (0xf800, 0x7800, 'LDRB rT, [rB, #imm5]  (byte field)'),
    (0xf800, 0x6800, 'LDR  rT, [rB, #imm5]'),
    (0xf800, 0x7000, 'STRB rT, [rB, #imm5]'),
    (0xf800, 0x6000, 'STR  rT, [rB, #imm5]'),
    (0xffc0, 0x2000, 'MOVS rD, #imm8'),
    (0xf800, 0x2800, 'CMP  rN, #imm8'),
    (0xff00, 0x3000, 'ADDS rD, #imm8'),
    (0xff00, 0x3800, 'SUBS rD, #imm8'),
    (0xf800, 0x4000, 'ALU  (ANDS/EORS/LSLS/... rD, rS)'),
    (0xff00, 0x4600, 'MOV  rD, rM'),
    (0xffff, 0x4770, 'BX   lr  (return rD)'),
    (0xf800, 0xe000, 'B    #imm11'),
    (0xff00, 0x0000, 'MOVS rD, rS (lsls #0)'),
    (0xffc0, 0x4040, 'EORS rD, rM (and friends)'),
    (0xf800, 0x9800, 'LDR  rD, [sp, #imm8]'),
    (0xf800, 0x9000, 'STR  rD, [sp, #imm8]'),
    (0xff00, 0x4400, 'ADD  rD, rM (high regs)'),
)


def sections(data):
    if data[:4] != b'\x7fELF' or data[4] != 1:
        raise ValueError('not an ELF32 file')
    if struct.unpack_from('<H', data, 18)[0] != EM_ARM:
        raise ValueError('not an ARM ELF')
    shoff, = struct.unpack_from('<I', data, 32)
    shentsize, shnum, shstrndx = struct.unpack_from('<HHH', data, 46)
    raw = [struct.unpack_from('<IIIIIIIIII', data, shoff + i * shentsize)
           for i in range(shnum)]
    strtab_off = raw[shstrndx][4]
    out = []
    for sh in raw:
        start = strtab_off + sh[0]
        out.append({'name': data[start:data.index(b'\0', start)].decode(),
                    'type': sh[1], 'addr': sh[3], 'off': sh[4], 'size': sh[5],
                    'link': sh[6], 'entsize': sh[9]})
    return out


def symbols(data, secs):
    """Symbol name -> (file offset, size, st_info kind, st_value, section).
    The file offset is ``section.offset + (st_value - section.addr)``: st_value
    is the link-time address inside the section's own address range, not a file
    offset (0x378c4a7c maps to file offset 0x11aa8+...). Both numbers are
    printed with every function so the mapping can be re-checked.
    """
    found = {}
    for sec in secs:
        if sec['type'] not in (SHT_SYMTAB, SHT_DYNSYM) or not sec['entsize']:
            continue
        link = secs[sec['link']]
        strtab = data[link['off']:link['off'] + link['size']]
        for i in range(sec['size'] // sec['entsize']):
            name_off, value, sz, info, _other, shndx = struct.unpack_from(
                '<IIIBBH', data, sec['off'] + i * sec['entsize'])
            if not name_off or not sz or shndx in (0, 0xfff0) or shndx >= len(secs):
                continue
            name = strtab[name_off:strtab.index(b'\0', name_off)].decode(
                'utf-8', 'replace')
            found.setdefault(name, (secs[shndx]['off'] + value - secs[shndx]['addr'], sz,
                                    info & 0xf, value, secs[shndx]['name']))
    return found


def _thumb_like(code: bytes) -> bool:
    """Conservative thumb guess from the first two 16-bit groups."""
    if len(code) < 4:
        return False
    first, second = struct.unpack_from('<HH', code, 0)
    return first & 0xff00 in (0xb500, 0xe92d) and \
        (second & 0xf800 in (0x4800, 0x9800, 0x2000, 0x4600, 0xb080)
         or second & 0xfe00 == 0xb400)


def decode_thumb(code: bytes, origin: int):
    lines, i = [], 0
    while i + 2 <= len(code):
        hw = struct.unpack_from('<H', code, i)[0]
        text = 'undefined'
        for mask, value, name in THUMB_GROUPS:
            if hw & mask == value:
                text = name
                break
        if hw >> 11 in (0b11101, 0b11110, 0b11111):
            hw2 = struct.unpack_from('<H', code, i + 2)[0] if i + 4 <= len(code) else 0
            text = f'thumb-2 32-bit ({hw:04x} {hw2:04x})'
            step = 4
        else:
            step = 2
        lines.append(f'  {origin + i:08x}  {code[i:i + step].hex()}  {text}')
        i += step
    return lines


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    data = Path(sys.argv[1]).read_bytes()
    print(f'//== {Path(sys.argv[1]).name} {len(data)} bytes', file=sys.stderr)
    secs = sections(data)
    print(f'//== {len(secs)} sections', file=sys.stderr)
    syms = symbols(data, secs)
    print(f'//== {len(syms)} named symbols', file=sys.stderr)
    status = 0
    for needle in sys.argv[2:]:
        hits = [name for name in syms if needle == name] or \
               [name for name in syms if needle in name]
        if len(hits) != 1:
            print(f'{needle}: {len(hits)} symbol match(es): {hits}', file=sys.stderr)
            status = 1
            continue
        name = hits[0]
        off, size, kind, st_value, sec_name = syms[name]
        code = data[off:off + size]
        # STT_ARM_TFUNC is 13; plain STT_FUNC (=2) may still be thumb.
        # Decide from the decoded stream: a prologue PUSH/POP pair with BX LR
        # is thumb; ARM starts with a push/mov and always uses 4-byte words.
        thumb = _thumb_like(code) or kind == 13 or bool(st_value & 1)
        print(f'//==== {name}\n// file=offsets are st_value as linked '
              f'({st_value:#x}) / size={size} / '
              f'{"thumb" if thumb else "arm"} / section={sec_name} / '
              f'file={Path(sys.argv[1]).name}')
        if thumb:
            print('\n'.join(decode_thumb(code, st_value & ~1)))
        else:
            for i in range(0, len(code) - 3, 4):
                print(f'  {st_value + i:08x}  {code[i:i + 4].hex()}')
    return status


if __name__ == '__main__':
    raise SystemExit(main())
