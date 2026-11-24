#!/usr/bin/env python3
"""Call-site + literal-pool analysis for ARM32 ELF."""
import sys, struct
sys.path.insert(0,'.')
from elftool import ELF

def load(path):
    e = ELF(path)
    syms = [s for s in e.symbols() if s['name'] and s['shndx']!=0]
    syms.sort(key=lambda s:(s['value'], -s['size']))
    e.funcs = syms
    e.plt = e.plt_map()
    e.inv_plt = {v:k for k,v in e.plt.items()}
    # string lookup by vaddr
    e.str_at = {}
    for st in e.strings():
        if st['vaddr'] is not None:
            e.str_at[st['vaddr']] = st['text']
    return e

def enclosing(e, addr):
    prev=None
    for s in e.funcs:
        if s['value']<=addr: prev=s
        else: break
    if prev and addr < prev['value']+max(prev['size'],4):
        return prev
    return prev  # best effort

def sec_of(e, vaddr):
    for s in e.sections:
        if s['addr'] and s['addr']<=vaddr<s['addr']+s['size'] and s['type']!=8:
            return s
    return None

def vaddr_to_off(e, v):
    s = sec_of(e, v)
    if not s: return None
    return s['offset'] + (v - s['addr'])

def read32(e, v):
    o = vaddr_to_off(e, v)
    if o is None or o+4>len(e.data): return None
    return struct.unpack_from('<I', e.data, o)[0]

def str_at(e, v):
    return e.str_at.get(v)

def literal_loads(e, start, end):
    """Return list of (instr_vaddr, reg, literal_value) for ARM ldr rt,[pc,#imm] and Thumb ldr rt,[pc,#imm] in [start,end)."""
    out=[]
    text = e.sec('.text')
    base = text['offset']; addr0 = text['addr']
    s_off = vaddr_to_off(e, start); e_off = vaddr_to_off(e, end)
    if s_off is None: return out
    code = e.data[base:base+text['size']]
    def coff(v): return base + (v-addr0)
    i0 = s_off - base; i1 = min(e_off - base, len(code))
    # ARM
    i = i0 & ~3
    while i < i1:
        if i+4<=len(code):
            w = struct.unpack_from('<I', code, i)[0]
            if (w & 0x0F1F0000) == 0x051F0000:  # ldr rt,[pc,#+imm]
                rt = (w>>12)&0xF; imm = w&0xFFF
                lit_addr = addr0+i+8+imm
                lv = read32(e, lit_addr)
                if lv is not None: out.append((addr0+i, f'r{rt}', lv, 'arm', lit_addr))
            elif (w & 0x0F1F0000) == 0x041F0000:  # ldr rt,[pc,#-imm]
                rt = (w>>12)&0xF; imm = w&0xFFF
                lit_addr = addr0+i+8-imm
                lv = read32(e, lit_addr)
                if lv is not None: out.append((addr0+i, f'r{rt}', lv, 'arm-', lit_addr))
        i += 4
    # Thumb (2-byte aligned)
    i = i0 & ~1
    while i+2 <= i1 and i+2<=len(code):
        hw = struct.unpack_from('<H', code, i)[0]
        if (hw & 0xF800) == 0x4800:  # ldr rt,[pc,#imm8*4]
            rt = hw&0xFF; imm = (hw&0xFF)*4
            lit_addr = ((addr0+i+4) & ~3) + imm
            lv = read32(e, lit_addr)
            if lv is not None: out.append((addr0+i, f'r{rt}', lv, 'thumb', lit_addr))
        i += 2
    return out

def all_calls(e, target_addrs):
    """scan .text for BL to any target; returns [(site, target, mode)]"""
    targets = {a: a for a in target_addrs}
    return e.scan_calls(targets)

def calls_to_import(e, substr):
    """all call sites (via PLT) of imports whose name contains substr"""
    t = {a:n for a,n in e.plt.items() if n and substr in n}
    res=[]
    for site, tgt, label, mode in e.scan_calls(t):
        res.append((site, tgt, label, mode))
    return res

if __name__=='__main__':
    e = load(sys.argv[1])
    cmd = sys.argv[2]
    if cmd=='plt':
        pat = sys.argv[3] if len(sys.argv)>3 else ''
        for a,n in sorted(e.plt.items()):
            if pat in n: print(f"PLT 0x{a:08x} -> {n}")
    elif cmd=='calls':
        pat = sys.argv[3]
        for site, tgt, label, mode in calls_to_import(e, pat):
            f = enclosing(e, site)
            print(f"CALL 0x{site:08x} [{mode}] -> {label}  in {f['name'] if f else '?'} @0x{f['value']:08x}" if f else f"CALL 0x{site:08x} -> {label}")
    elif cmd=='func':
        name = sys.argv[3]
        for s in e.symbols():
            if s['name']==name and s['shndx']!=0:
                print(f"FUNC 0x{s['value']:08x} size={s['size']} {name}")
    elif cmd=='lits':
        # lits <funcname-substr> : literal loads inside functions matching substr
        pat = sys.argv[3]
        for f in e.funcs:
            if pat in f['name'] and f['type']==2:
                end = f['value']+max(f['size'],4)
                print(f"== {f['name']} @0x{f['value']:08x} size={f['size']}")
                for va, reg, lv, mode, lit in literal_loads(e, f['value'], end):
                    s = str_at(e, lv)
                    if s and len(s)>=3:
                        print(f"   0x{va:08x} {reg} <- 0x{lv:08x}  \"{s[:80]}\"")
                    elif e.inv_plt.get(lv) or (sec_of(e,lv) and sec_of(e,lv)['name']=='.text'):
                        nm = e.inv_plt.get(lv)
                        fn = enclosing(e, lv)
                        print(f"   0x{va:08x} {reg} <- 0x{lv:08x}  {nm or ('FUNC '+fn['name'] if fn else '?')}")
    elif cmd=='callers':
        # callers <funcname-substr>: direct BL calls to functions matching
        t={}
        for f in e.funcs:
            if sys.argv[3] in f['name'] and f['type']==2:
                t[f['value']] = f['name']
        for site, tgt, label, mode in e.scan_calls(t):
            f = enclosing(e, site)
            print(f"CALL 0x{site:08x} [{mode}] -> {label} @0x{tgt:08x}   from {f['name'] if f else '?'} @0x{f['value']:08x}" if f else f"CALL 0x{site:08x} -> {label}")
