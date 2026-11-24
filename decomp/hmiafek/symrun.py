#!/usr/bin/env python3
"""Tiny symbolic reg tracker: follow movw/movt/ldr-literal/adr and report args at BL sites."""
import sys, struct, bisect
sys.path.insert(0,'.')
from elftool import ELF, exidx_funcs
from callgraph import load, sec_of, vaddr_to_off, read32, str_at

def track_func(e, fstart, fend):
    text = e.sec('.text')
    base = text['offset']; addr0 = text['addr']
    code = e.data[base:base+text['size']]
    i = (vaddr_to_off(e, fstart) - base) & ~3
    iend = min((vaddr_to_off(e, fend) - base), len(code))
    regs = {}   # reg -> value
    events = [] # (addr, kind, reg, value)
    # ARM pass (4-byte aligned) then Thumb pass (2-byte) — mixed; do a combined scan:
    # We'll do two passes and merge events sorted by addr.
    def acoff(v): return base + (v - addr0)
    # ARM
    i = (vaddr_to_off(e, fstart) - base) & ~3
    while i < iend and i+4 <= len(code):
        v = addr0 + i
        w = struct.unpack_from('<I', code, i)[0]
        cond = w >> 28
        # skip if not AL and not likely code? keep all, cond doesn't matter for tracking (approx)
        op = w & 0x0FF00000
        if (w & 0xFFB00000) == 0xE3000000:  # MOVW
            rd = (w>>12)&0xF; imm = ((w>>16)&0xF)<<12 | (w&0xFFF)
            regs[rd] = imm & 0xFFFF; events.append((v,'movw',rd,imm&0xFFFF))
        elif (w & 0xFFB00000) == 0xE3400000:  # MOVT
            rd = (w>>12)&0xF; imm = ((w>>16)&0xF)<<12 | (w&0xFFF)
            if rd in regs: regs[rd] = (regs[rd] & 0xFFFF) | (imm<<16)
            else: regs[rd] = imm<<16
            events.append((v,'movt',rd,imm<<16))
        elif (w & 0x0F1F0000) == 0x051F0000:  # ldr rt,[pc,#imm]
            rt=(w>>12)&0xF; imm=w&0xFFF; lv = read32(e, v+8+imm)
            if lv is not None: regs[rt]=lv; events.append((v,'ldr',rt,lv))
        elif (w & 0x0F1F0000) == 0x041F0000:
            rt=(w>>12)&0xF; imm=w&0xFFF; lv = read32(e, v+8-imm)
            if lv is not None: regs[rt]=lv; events.append((v,'ldr-',rt,lv))
        elif (w & 0x0FBF0000) == 0xE28F0000:  # add rt, pc, #imm (ADR)
            rt=(w>>12)&0xF; imm=w&0xFFF; regs[rt]=v+8+imm; events.append((v,'adr',rt,v+8+imm))
        elif (w & 0xFF000000) == 0xEB000000:  # BL
            events.append((v,'bl',None, (v+8+(((w&0xFFFFFF)^(0x800000))-0x800000 if False else 0))))
        i += 4
    # Thumb pass
    i = (vaddr_to_off(e, fstart) - base) & ~1
    while i < iend and i+2 <= len(code):
        v = addr0 + i
        hw1 = struct.unpack_from('<H', code, i)[0]
        if (hw1 & 0xF800) == 0xF000 or (hw1 & 0xF800) == 0xF800:  # 32-bit thumb-2
            if i+4<=len(code):
                hw2 = struct.unpack_from('<H', code, i+2)[0]
                # MOVW: 11110 i 10 0100 imm4 | 0 imm3 rd imm8
                if (hw1 & 0xFBF0) == 0xF240 and (hw2 & 0x8F00) == 0x0000:
                    rd = (hw2>>8)&0xF
                    imm = ((hw1>>4)&0xF)<<12 | ((hw1&1)<<11) | ((hw2>>12)&0x7)<<8 | (hw2&0xFF)
                    regs[rd] = imm & 0xFFFF; events.append((v,'movw',rd,imm&0xFFFF))
                elif (hw1 & 0xFBF0) == 0xF2C0 and (hw2 & 0x8F00) == 0x0000:
                    rd = (hw2>>8)&0xF
                    imm = ((hw1>>4)&0xF)<<12 | ((hw1&1)<<11) | ((hw2>>12)&0x7)<<8 | (hw2&0xFF)
                    if rd in regs: regs[rd] = (regs[rd]&0xFFFF) | ((imm&0xFFFF)<<16)
                    else: regs[rd] = (imm&0xFFFF)<<16
                    events.append((v,'movt',rd,(imm&0xFFFF)<<16))
                elif (hw1 & 0xF800) == 0xF000 and (hw2 & 0xD000) == 0xD000:  # BL
                    S=(hw1>>10)&1; imm10=hw1&0x3FF; J1=(hw2>>13)&1; J2=(hw2>>11)&1; imm11=hw2&0x7FF
                    I1 = 0 if (S^J1) else 1; I2 = 0 if (S^J2) else 1
                    imm32 = (S<<24)|(I1<<23)|(I2<<22)|(imm10<<12)|(imm11<<1)
                    if imm32 & 0x1000000: imm32 -= 0x2000000
                    events.append((v,'bl',None, v+4+imm32))
                i += 4
                continue
        elif (hw1 & 0xF800) == 0x4800:  # ldr rt,[pc,#imm8*4]
            rt = hw1&0xFF; imm=(hw1&0xFF)*4
            lv = read32(e, ((v+4)&~3)+imm)
            if lv is not None: regs[rt]=lv; events.append((v,'ldr',rt,lv))
        i += 2
    return events, regs

def analyze_calls(e, plt_substr, site_window=0x200):
    """for each BL->PLT(import matching substr), report reg args (r0..r3) resolved to strings/funcs"""
    t = {a:n for a,n in e.plt.items() if n and plt_substr in n}
    results=[]
    for site, tgt, label, mode in e.scan_calls(t):
        fs = bisect.bisect_right(exidx_funcs(e), site)-1
        starts = exidx_funcs(e)
        fstart = starts[fs] if fs>=0 else e.sec('.text')['addr']
        fend = min([s for s in starts if s>fstart], default=fstart+0x1000)
        events, _ = track_func(e, fstart, fend)
        # reg state at site: replay events up to site
        state={}
        for va,kind,rd,val in events:
            if va>site: break
            if kind in ('movw','movt','ldr','ldr-','adr') and rd is not None:
                if kind=='movw': state[rd]=val&0xFFFF
                elif kind=='movt':
                    state[rd] = (state.get(rd,0)&0xFFFF) | (val&0xFFFF0000)
                else: state[rd]=val
        args={}
        for r in (0,1,2,3):
            v = state.get(r)
            if v is None: continue
            s = str_at(e, v)
            if s and len(s)>=2: args[f'r{r}']=f'str "{s[:100]}"'
            else:
                fn = None
                for f in e.funcs:
                    if f['value']<=v < f['value']+max(f['size'],4): fn=f['name']; break
                imp = e.inv_plt.get(v)
                args[f'r{r}']= f'0x{v:08x}' + (f' PLT:{imp}' if imp else (f' FUNC:{fn}' if fn else ''))
        results.append((site, label, mode, fstart, args))
    return results

if __name__=='__main__':
    e = load(sys.argv[1])
    for site, label, mode, fs, args in analyze_calls(e, sys.argv[2]):
        print(f"CALL 0x{site:08x} [{mode}] func@0x{fs:08x} -> {label}")
        for k,v in args.items(): print(f"    {k} = {v}")
