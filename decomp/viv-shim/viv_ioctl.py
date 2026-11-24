#!/usr/bin/env python3
"""Find every `bl <ioctl@plt>` (or open/mmap/close) call site in objdump -d ARM text,
and backtrack to resolve the ioctl command constant placed in r1 (movw/movt/mov/ldr-lit),
plus the open() path string in r0. Uses objdump's `@ 0xADDR` literal-pool annotations.

Usage: viv_ioctl.py ELF ASMFILE [ioctl|open|mmap|all]
"""
import sys, re, struct
sys.path.insert(0, '/Users/marko/Documents/peugeot/decomp/viv-shim')
from viv_elf import ELF

asm_path = sys.argv[2]
mode = sys.argv[3] if len(sys.argv)>3 else 'all'
e = ELF(sys.argv[1])
lines = open(asm_path, errors='replace').read().splitlines()
ire = re.compile(r'^\s*([0-9a-f]+):\s+([0-9a-f]{2,8})\s+(.*)$')
fre = re.compile(r'^\s*([0-9a-f]+)\s+<([^>]+)>:\s*$')
lit = re.compile(r'\]\s*@\s*(0x[0-9a-f]+)')

ins=[]; cur='?'
for ln in lines:
    m=fre.match(ln)
    if m: cur=m.group(2); continue
    m=ire.match(ln)
    if m: ins.append((int(m.group(1),16), m.group(2), m.group(3).strip(), cur))

def word(v):
    o=e.v2o(v)
    return None if o is None else struct.unpack_from(e.end+'I',e.d,o)[0]
def cstr(v):
    o=e.v2o(v)
    if o is None: return None
    c=e.d[o:o+160]; n=c.find(b'\0'); s=c if n<0 else c[:n]
    if s and all(32<=b<127 for b in s): return s.decode('latin1')
    return None

def litpool(text):
    m=lit.search(text)
    if not m: return None
    return word(int(m.group(1),16))

def backtrack_r(i, reg, n=30):
    """Walk back <=n insns to find the last value assigned to reg (movw/movt/mov/ldr-lit)."""
    hi=None; val=None
    for j in range(i-1, max(-1,i-n), -1):
        t=ins[j][2]
        mm=re.search(r'movt\s+'+reg+r'\s*,\s*#(0x[0-9a-f]+|\d+)', t)
        if mm: hi=int(mm.group(1),0)<<16; continue
        mm=re.search(r'movw\s+'+reg+r'\s*,\s*#(0x[0-9a-f]+|\d+)', t)
        if mm:
            val=(hi or 0)|int(mm.group(1),0); break
        mm=re.search(r'mov\s+'+reg+r'\s*,\s*#(0x[0-9a-f]+|\d+)', t)
        if mm and val is None:
            val=int(mm.group(1),0); break
        if re.match(r'ldr\s+'+reg+r'\s*,\s*\[pc', t):
            w=litpool(t)
            if w is not None: val=w; break
        if re.match(r'ldr\s+'+reg+r'\s*,\s*\[sp', t):
            val='<from-stack>'; break
    return val

def backtrack_openpath(i, n=30):
    for j in range(i-1, max(-1,i-n), -1):
        a,w,t,f=ins[j]
        if re.match(r'ldr\s+r0\s*,\s*\[pc', t):
            p=litpool(t)
            if p is not None:
                s=cstr(p)
                if s: return (a,s)
        # add r0, pc, rX  (PIC string)
    return None

for i,(a,w,t,f) in enumerate(ins):
    if 'bl' not in t: continue
    if 'ioctl@plt' in t and mode in ('ioctl','all'):
        cmd=backtrack_r(i,'r1')
        print('IOCTL  @0x%06x  %-28s cmd=%s' % (a, f[:28], hex(cmd) if isinstance(cmd,int) else str(cmd)))
    if re.search(r'open(64)?@plt', t) and mode in ('open','all'):
        p=backtrack_openpath(i)
        print('OPEN   @0x%06x  %-28s path=%s' % (a, f[:28], p[1] if p else '?'))
    if 'mmap@plt' in t and mode in ('mmap','all'):
        print('MMAP   @0x%06x  %-28s' % (a, f[:28]))
