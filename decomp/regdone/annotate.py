#!/usr/bin/env python3
"""Annotate an objdump -d dump of an ARM32 ELF.
Resolves:
  - BL targets (objdump already labels PLT names; we add local dynsym names)
  - pc-relative literal pools + GOT slots (R_ARM_RELATIVE addend / GLOB_DAT sym)
  - pc-relative string refs (ldr rd,[pc,#imm] where literal lands in .rodata)
Usage: annotate.py ELFFILE DISASMFILE
"""
import sys, struct, re
sys.path.insert(0, '/Users/marko/Documents/peugeot/decomp/afw-callerref')
from elf32 import ELF

elf = ELF(sys.argv[1])
syms = elf.dynsyms()
by_val = {}
for s in syms:
    if s['shndx'] != 0 and s['value']:
        by_val.setdefault(s['value'], s['name'])

# relocation map: r_offset (a GOT slot addr or data addr) -> description
reloc_map = {}
for sec in elf.sections:
    if sec['name'].startswith('.rel'):
        is_rela = sec['type'] == 4
        entsz = sec['entsize'] or (12 if is_rela else 8)
        for i in range(sec['size'] // entsz):
            off = sec['offset'] + i * entsz
            if is_rela:
                r_offset, r_info, r_addend = struct.unpack_from('<IIi', elf.data, off)
            else:
                r_offset, r_info = struct.unpack_from('<II', elf.data, off)
                r_addend = 0
            symidx = r_info >> 8
            rtype = r_info & 0xff
            name = syms[symidx]['name'] if symidx < len(syms) else '?'
            if rtype == 23:  # R_ARM_RELATIVE
                reloc_map[r_offset] = ('REL', r_addend)
            elif rtype in (21, 22):  # GLOB_DAT / JUMP_SLOT
                reloc_map[r_offset] = ('SYM', name)

def read_cstr(addr):
    b = elf.read(addr, 300)
    if b is None: return None
    e = b.find(b'\0')
    if e < 0: e = len(b)
    s = b[:e]
    if len(s) < 3: return None
    try:
        t = s.decode('utf-8')
    except UnicodeDecodeError:
        return None
    if all(32 <= ord(c) < 127 for c in t):
        return t
    return None

def describe_addr(addr):
    """Return a description for a data address: string, reloc target, or symbol."""
    parts = []
    s = read_cstr(addr)
    if s: parts.append('"%s"' % s[:110])
    if addr in reloc_map:
        kind, v = reloc_map[addr]
        if kind == 'REL':
            parts.append('REL->0x%x' % v)
            s2 = read_cstr(v)
            if s2: parts.append('RELSTR "%s"' % s2[:110])
            if v in by_val: parts.append('SYM ' + by_val[v][:70])
        else:
            parts.append('SYM ' + v[:80])
    if not parts and addr in by_val:
        parts.append('SYM ' + by_val[addr][:80])
    if not parts:
        b = elf.read(addr, 4)
        if b:
            parts.append('=0x%x' % struct.unpack('<I', b)[0])
    return ' '.join(parts)

lines = open(sys.argv[2]).read().splitlines()
regs = {}
out = []
for ln in lines:
    m = re.match(r'\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.*)', ln)
    ann = ''
    if m:
        addr = int(m.group(1), 16)
        word = int(m.group(2), 16)
        ins = m.group(3).strip()
        op = ins.split()[0] if ins else ''
        rd = (word >> 12) & 0xF
        rn = (word >> 16) & 0xF
        handled = False
        # ldr rd, [pc, #imm]  (ARM LDR literal, U=+/-)
        if (word & 0x0FFF0000) in (0x059F0000, 0x051F0000):
            handled = True
            imm = word & 0xFFF
            lit = addr + 8 + imm if (word & 0x00800000) else addr + 8 - imm
            b = elf.read(lit, 4)
            val = struct.unpack('<I', b)[0] if b else None
            regs[rd] = ('abs', lit, val)
            ann = ' ; lit@0x%x' % lit + ((' =0x%x' % val) if val is not None else '')
            s = read_cstr(lit)
            if s: ann += ' "%s"' % s[:110]
        # add rd, rn, rs / add rd, rn, #imm  (data-processing, register or imm)
        elif (word & 0x0C000000) == 0 and ((word >> 21) & 0xF) == 4:  # ADD
            handled = True
            if rn == 15:
                if (word & 0x02000000):  # immediate
                    imm = word & 0xFFF
                    regs[rd] = ('pc', addr + 8 + imm, None)
                else:
                    rs = word & 0xF
                    if rs in regs and regs[rs][0] == 'abs':
                        _, lit, val = regs[rs]
                        regs[rd] = ('abs', (addr + 8 + val) if val is not None else None, None)
                    elif rs in regs and regs[rs][0] == 'pc':
                        regs[rd] = ('pc', None, None)
            elif rn in regs and (word & 0x02000000) == 0:
                rs = word & 0xF
                if rs in regs and regs[rn][0] == 'abs' and regs[rs][0] == 'imm':
                    base = regs[rn][1]
                    regs[rd] = ('abs', (base + regs[rs][1]) if base is not None else None, None)
        # add rd, pc, #imm via e28f
        elif (word & 0x0FFF0000) == 0x028F0000:
            handled = True
            imm = word & 0xFFF
            regs[rd] = ('pc', addr + 8 + imm, None)
        # mov rd, #imm (incl. movw-ish approximations for e3a0xxxx)
        elif (word & 0x0C000000) == 0 and ((word >> 21) & 0xF) == 13 and (word & 0x02000000):  # MOV imm
            handled = True
            regs[rd] = ('imm', word & 0xFFF, None)
        # ldr rd, [rn, #imm] (word, pre-indexed, positive/negative)
        elif (word & 0x0C100000) == 0x04100000 and ((word >> 20) & 1):
            handled = True
            if (word & 0x06000000) == 0x04000000:  # immediate offset (bits 27-25 = 010)
                imm = word & 0xFFF
                if not (word & 0x00800000): imm = -imm
            else:  # register offset
                rs = word & 0xF
                imm = 0
                if rs in regs:
                    imm = regs[rs][2] if regs[rs][0]=='abs' else regs[rs][1]
                if imm is None: imm = 0
            if rn in regs and regs[rn][0] == 'abs':
                base = regs[rn][1]
                if base is not None:
                    tgt = base + imm
                    regs[rd] = ('abs', tgt, None)
                    d = describe_addr(tgt)
                    if d: ann = ' ; [r%d+0x%x] 0x%x %s' % (rn, imm, tgt, d)
        # ldr rd, [rn] (no offset)
        elif (word & 0x0CFF0000) == 0x04100000 and (word & 0xFFF) == 0 and ((word >> 20) & 1):
            handled = True
            if rn in regs and regs[rn][0] == 'abs':
                base = regs[rn][1]
                if base is not None:
                    regs[rd] = ('abs', base, None)
                    d = describe_addr(base)
                    if d: ann = ' ; [r%d] 0x%x %s' % (rn, base, d)
        # mov rd, rs
        if op == 'mov' and (word & 0x0C000000) == 0 and ((word >> 21) & 0xF) == 13 and not (word & 0x02000000):
            handled = True
            rs = word & 0xF
            if rs in regs: regs[rd] = regs[rs]
        # any other write to rd invalidates (conservative): str/mov/etc.
        if not handled and op not in ('ldr','str','push','pop','ldm','stm','cmp','cmn','tst','teq','b','bl','bx','blx') and rd != 15:
            regs.pop(rd, None)
    out.append(ln + ann)
print('\n'.join(out))
