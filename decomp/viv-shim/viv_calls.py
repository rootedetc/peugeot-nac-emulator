#!/usr/bin/env python3
"""Find every `bl <gco*@plt>` (or any symbol) call site in an ARM objdump -d dump,
attribute it to its containing function, and dump the preceding instructions that
set up the ARM AAPCS arguments (r0..r3) plus literal-pool values.

Usage: viv_calls.py ELF ASMFILE [SYMREGEX] [--ctx N] [--brief]
  --brief : one line per call (addr, caller, target, resolved r0..r3 immediates)
  default : full context blocks
"""
import sys, re, struct
sys.path.insert(0, '/Users/marko/Documents/peugeot/decomp/viv-shim')
from viv_elf import ELF

def main():
    elf_path, asm_path = sys.argv[1], sys.argv[2]
    symrx = sys.argv[3] if len(sys.argv)>3 else 'gco'
    ctx = 18
    brief = '--brief' in sys.argv
    if '--ctx' in sys.argv:
        ctx = int(sys.argv[sys.argv.index('--ctx')+1])
    e = ELF(elf_path)
    lines = open(asm_path, errors='replace').read().splitlines()

    # instruction line: "  addr: bytes \t text"
    ire = re.compile(r'^\s*([0-9a-f]+):\s+([0-9a-f]{2,8})\s+(.*)$')
    fre = re.compile(r'^\s*([0-9a-f]+)\s+<([^>]+)>:\s*$')
    blre = re.compile(r'\bbl\s+.*<([^>@]+)(@plt)?>')
    # objdump annotates the literal-pool target: "@ 0x49f4 <...>"
    ldrlit = re.compile(r'ldr\s+(r\d+),\s*\[pc,\s*#[^\]]*\]\s*@\s*(0x[0-9a-f]+)')

    ins = []  # (addr, word, text, func)
    curfunc='?'
    for ln in lines:
        m=fre.match(ln)
        if m:
            curfunc=m.group(2); continue
        m=ire.match(ln)
        if m:
            ins.append((int(m.group(1),16), m.group(2), m.group(3).strip(), curfunc))

    def word_at(v):
        o=e.v2o(v)
        if o is None: return None
        return struct.unpack_from(e.end+'I', e.d, o)[0]
    def cstr_at(v):
        o=e.v2o(v)
        if o is None: return None
        chunk=e.d[o:o+128]; end=chunk.find(b'\0'); s=chunk if end<0 else chunk[:end]
        if s and all(32<=b<127 for b in s): return s.decode('latin1')
        return None

    def resolve(pc_addr, text):
        """resolve a ldr rX,[pc,#imm] literal using objdump's @ 0xADDR annotation"""
        mm=ldrlit.search(text)
        if not mm: return None
        pool=int(mm.group(2),16)   # objdump-resolved literal-pool word address
        w=word_at(pool)
        if w is None: return None
        s=cstr_at(w)
        return ('str:%s'%s) if s else ('0x%08x'%w)

    pat=re.compile(symrx, re.I)
    calls=[]
    for i,(addr,word,text,func) in enumerate(ins):
        m=blre.search(text)
        if m and pat.search(m.group(1)):
            calls.append((i,addr,text,func,m.group(1)))

    if brief:
        print('%-10s %-34s %-40s %s' % ('callsite','caller','target','resolved-ldr'))
        for i,addr,text,func,tgt in calls:
            lits=[]
            for j in range(max(0,i-ctx), i):
                r=resolve(ins[j][0], ins[j][2])
                if r: lits.append('%s@%x=%s'%(ins[j][2].split()[0] if ins[j][2].split() else '?',ins[j][0],r))
            print('0x%06x  %-34s %-40s %s' % (addr,func[:34],tgt,'; '.join(lits[-6:])))
        print('\nTOTAL %s calls: %d' % (symrx, len(calls)))
        return

    for i,addr,text,func,tgt in calls:
        print('\n===== 0x%06x  %s  --> %s =====' % (addr, func, tgt))
        for j in range(max(0,i-ctx), min(len(ins), i+2)):
            a,w,t,f=ins[j]
            r=resolve(a,t)
            mark=' <<< CALL' if j==i else ''
            extra=('   ; LIT=%s'%r) if r else ''
            print('  %06x: %-10s %s%s%s' % (a,w,t,extra,mark))

if __name__=='__main__':
    main()
