#!/usr/bin/env python3
"""Scan objdump -d output of an ARM Thumb ELF for open()/ioctl() call sites and
resolve r0 path strings / r1 ioctl command constants.
Usage: disasm_scan.py ELF ASMFILE [open|ioctl|both]
"""
import sys, re, struct
sys.path.insert(0, '/Users/marko/Documents/peugeot/decomp/appshow')
from elf import parse

elf_path, asm_path = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else 'both'
e = parse(elf_path)
data = e['data']; end = e['end']

# program headers for vaddr->offset
if e['is64']:
    phoff, = struct.unpack_from(end+'Q', data, 0x20)
    phentsize, phnum = struct.unpack_from(end+'HH', data, 0x36)
    phfmt = end+'IIQQQQQQ'
else:
    phoff, = struct.unpack_from(end+'I', data, 0x1c)
    phentsize, phnum = struct.unpack_from(end+'HH', data, 0x2a)
    phfmt = end+'IIIIIIII'
segs = []
for i in range(phnum):
    ph = struct.unpack_from(phfmt, data, phoff + i*phentsize)
    if e['is64']:
        p_type, p_flags, p_off, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = ph
    else:
        p_type, p_off, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = ph
    if p_type == 1:
        segs.append((p_vaddr, p_off, p_filesz))

def v2o(v):
    for vaddr, off, sz in segs:
        if vaddr <= v < vaddr + sz:
            return off + (v - vaddr)
    return None

def cstr_at_vaddr(v, maxlen=128):
    o = v2o(v)
    if o is None: return None
    en = data.index(b'\0', o) if b'\0' in data[o:o+maxlen] else o+maxlen
    s = data[o:en]
    if all(32 <= b < 127 for b in s) and len(s) > 0:
        return s.decode()
    return None

def word_at_vaddr(v):
    o = v2o(v)
    if o is None: return None
    return struct.unpack_from(end+'I', data, o)[0]

lines = open(asm_path, errors='replace').read().splitlines()
insn_re = re.compile(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]+\s+)?(.*)$')
insns = []  # (addr, text)
for ln in lines:
    m = insn_re.match(ln)
    if m:
        insns.append((int(m.group(1), 16), m.group(2).strip()))
    elif insns and ln.strip() and not ln.startswith(' '):
        pass

# track current function label
func_re = re.compile(r'^[0-9a-f]+ <([^>]+)>:')
curfunc = '?'
results = {'open': [], 'ioctl': []}
for i, (addr, text) in enumerate(insns):
    m = func_re.match(text)
    if m:
        curfunc = m.group(1)
        continue
    if '<open@plt>' in text and 'bl' in text.split()[0:1] or ('bl' in text and '<open@plt>' in text):
        # find r0 setup: scan back
        r0 = None
        for j in range(i-1, max(0, i-25), -1):
            a2, t2 = insns[j]
            mm = re.match(r'ldr\s+r0, \[pc, #(0x[0-9a-f]+|\d+)\]', t2)
            if mm:
                imm = int(mm.group(1), 0)
                pool = ((a2 + 4) & ~3) + imm
                lit = word_at_vaddr(pool)
                if lit is not None:
                    r0 = cstr_at_vaddr(((a2 + 4) & ~3) + lit) or cstr_at_vaddr(lit)
                break
            mm = re.match(r'movw\s+r0, #(0x[0-9a-f]+|\d+)', t2)
            if mm:
                r0 = hex(int(mm.group(1), 0)); break
        results['open'].append((hex(addr), curfunc, r0))
    if 'bl' in text and '<ioctl@plt>' in text:
        r1 = None; r1_movt = None
        for j in range(i-1, max(0, i-30), -1):
            a2, t2 = insns[j]
            mm = re.match(r'movt\s+r1, #(0x[0-9a-f]+|\d+)', t2)
            if mm:
                r1_movt = int(mm.group(1), 0) << 16
                continue
            mm = re.match(r'movw\s+r1, #(0x[0-9a-f]+|\d+)', t2)
            if mm:
                r1 = (r1_movt or 0) | int(mm.group(1), 0); break
            mm = re.match(r'mov\s+r1, #(0x[0-9a-f]+|\d+)', t2)
            if mm and r1 is None:
                r1 = int(mm.group(1), 0); break
            mm = re.match(r'ldr\s+r1, \[pc, #(0x[0-9a-f]+|\d+)\]', t2)
            if mm:
                imm = int(mm.group(1), 0)
                pool = ((a2 + 4) & ~3) + imm
                lit = word_at_vaddr(pool)
                if lit is not None:
                    r1 = lit; break
        results['ioctl'].append((hex(addr), curfunc, hex(r1) if r1 is not None else '?'))

if mode in ('open', 'both'):
    print('== open() call sites (fd path):')
    for a, f, s in results['open']:
        print(f'  {a} {f}: {s}')
if mode in ('ioctl', 'both'):
    print('== ioctl() call sites (cmd in r1):')
    seen = {}
    for a, f, c in results['ioctl']:
        print(f'  {a} {f}: cmd={c}')
        seen.setdefault(c, []).append(f)
    print('== cmd -> functions summary:')
    for c, fs in sorted(seen.items()):
        print(f'  cmd={c}  n={len(fs)}  e.g. {fs[:4]}')
