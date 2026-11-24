#!/usr/bin/env python3
"""Minimal ARM32 ELF inspector: sections, dynsym, relocs, PLT map, string xrefs, BL call-site scan."""
import struct, sys, re

class ELF:
    def __init__(self, path):
        self.path = path
        self.data = open(path,'rb').read()
        d = self.data
        assert d[:4]==b'\x7fELF'
        self.is64 = d[4]==2
        self.ei_class = d[4]; self.ei_data = d[5]  # 1=LE
        assert not self.is64, "32-bit only"
        (self.e_type, self.e_machine, self.e_version, self.e_entry, self.e_phoff,
         self.e_shoff, self.e_flags, self.e_ehsize, self.e_phentsize, self.e_phnum,
         self.e_shentsize, self.e_shnum, self.e_shstrndx) = struct.unpack_from('<HHIIIIIHHHHHH', d, 0x10)
        self.sections = []
        for i in range(self.e_shnum):
            off = self.e_shoff + i*self.e_shentsize
            name,typ,flags,addr,offset,size,link,info,align,entsize = struct.unpack_from('<10I', d, off)
            self.sections.append(dict(nameoff=name,type=typ,flags=flags,addr=addr,offset=offset,size=size,link=link,info=info,align=align,entsize=entsize,idx=i))
        shstr = self.sections[self.e_shstrndx]
        for s in self.sections:
            o = shstr['offset']+s['nameoff']; e = d.index(b'\0',o)
            s['name'] = d[o:e].decode('utf8','replace')
        self.sec_by_name = {}
        for s in self.sections: self.sec_by_name.setdefault(s['name'], s)
        # dynamic
        self.dyn = {}
        dyn = self.sec_by_name.get('.dynamic')
        if dyn:
            p = dyn['offset']; end = p+dyn['size']
            while p < end:
                tag,val = struct.unpack_from('<iI', d, p); p += 8
                self.dyn.setdefault(tag, []).append(val)
                if tag==0: break
        self.dynstr = self.sec_by_name.get('.dynstr')
    def dstr(self, off):
        o = self.dynstr['offset']+off; e = self.data.index(b'\0',o)
        return self.data[o:e].decode('utf8','replace')
    def sec(self, name): return self.sec_by_name.get(name)
    def symbols(self):
        out = []
        for sn in ('.dynsym','.symtab'):
            s = self.sec(sn)
            if not s: continue
            strs = self.sections[s['link']]
            p = s['offset']; end = p+s['size']
            while p < end:
                nm, value, size, info, other, shndx = struct.unpack_from('<IIIBBH', self.data, p); p += 16
                o = strs['offset']+nm; e = self.data.index(b'\0',o)
                name = self.data[o:e].decode('utf8','replace')
                out.append(dict(name=name, value=value, size=size, info=info, shndx=shndx, bind=info>>4, type=info&0xf, table=sn))
        return out
    def dynsyms(self):
        return [s for s in self.symbols() if s['table']=='.dynsym']
    def relocs(self):
        """yield (got_addr, symname_or_None, type, addend)"""
        out = []
        for sn in ('.rel.dyn','.rel.plt'):
            s = self.sec(sn)
            if not s: continue
            es = s['entsize'] if s['entsize'] in (8,12) else 8
            p = s['offset']; end = p+s['size']
            while p < end:
                off, info = struct.unpack_from('<II', self.data, p); p += es
                rtype = info & 0xff; rsym = info >> 8
                name = None
                if rsym:
                    sy = self.sec('.dynsym')
                    nm = struct.unpack_from('<I', self.data, sy['offset']+rsym*16)[0]
                    name = self.dstr(nm)
                addend = None
                if rtype == 23:  # JUMP_SLOT reads addend from GOT in REL; ARM REL has no addend
                    pass
                out.append(dict(offset=off, type=rtype, sym=rsym, name=name, table=sn))
        return out
    def plt_map(self):
        """Map PLT stub virtual addr -> imported symbol name (ARM PLT: stubs at .plt)."""
        res = {}
        plt = self.sec('.plt')
        relplt = self.sec('.rel.plt')
        if not plt or not relplt: return res
        # ARM PLT stub: add ip, pc, #... ; ldr pc, [ip, #...] ; each stub 12 bytes (3 instrs), first entry 20 bytes header
        # stub i (i>=1) at plt.addr + 20 + (i-1)*12 ; jmpslot i-1 in .rel.plt
        relocs = self.relocs()
        jslots = [r for r in relocs if r['table']=='.rel.plt']
        stub = plt['addr'] + 20
        for i, r in enumerate(jslots):
            res[stub + i*12] = r['name']
        return res
    def strings(self, minlen=4):
        out = []
        for m in re.finditer(rb'[\x20-\x7e]{%d,}' % minlen, self.data):
            # find owning section for vaddr
            s = m.start(); e = m.end()
            sec = None
            for sec in self.sections:
                if sec['offset'] <= s < sec['offset']+sec['size'] and sec['type'] != 8:
                    secname = sec['name']; vaddr = sec['addr'] + (s - sec['offset']); break
            else:
                secname = '?'; vaddr = None
            out.append(dict(offset=s, vaddr=vaddr, sec=secname, text=self.data[s:e].decode('ascii','replace')))
        return out
    def scan_calls(self, targets):
        """Scan executable sections for ARM/Thumb BL to target vaddrs. targets: dict addr->label. Returns list of (call_site_vaddr, target_addr, label, mode)."""
        res = []
        text = self.sec('.text')
        if not text: return res
        base = text['offset']; addr0 = text['addr']; code = self.data[base:base+text['size']]
        n = len(code)
        # ARM BL: 0xEB000000 mask 0xFF000000
        for i in range(0, n-4, 4):
            w = struct.unpack_from('<I', code, i)[0]
            if (w & 0xFF000000) == 0xEB000000:
                imm = w & 0xFFFFFF
                if imm & 0x800000: imm -= 0x1000000
                target = addr0 + i + 8 + (imm << 2)
                if target in targets:
                    res.append((addr0+i, target, targets[target], 'arm'))
        # Thumb-2 BL: hw1 11110 S imm10, hw2 11 J1 1 J2 imm11 (BL) -> 0xF000-0xF7FF hw1, hw2 0xD000-0xDFFF
        for i in range(0, n-4, 2):
            hw1, hw2 = struct.unpack_from('<HH', code, i)
            if (hw1 & 0xF800) == 0xF000 and (hw2 & 0xD000) == 0xD000:
                S = (hw1 >> 10) & 1; imm10 = hw1 & 0x3FF
                J1 = (hw2 >> 13) & 1; J2 = (hw2 >> 11) & 1; imm11 = hw2 & 0x7FF
                I1 = 0 if (S ^ J1) else 1
                I2 = 0 if (S ^ J2) else 1
                imm32 = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1)
                if imm32 & 0x1000000: imm32 -= 0x2000000
                target = addr0 + i + 4 + imm32
                if target in targets:
                    res.append((addr0+i, target, targets[target], 'thumb'))
        return res

if __name__ == '__main__':
    e = ELF(sys.argv[1])
    cmd = sys.argv[2] if len(sys.argv)>2 else 'sections'
    if cmd=='sections':
        for s in e.sections: print(f"{s['name']:24s} addr=0x{s['addr']:08x} off=0x{s['offset']:08x} size=0x{s['size']:x} type={s['type']}")
    elif cmd=='dynsyms':
        for s in e.dynsyms():
            if s['name']: print(f"0x{s['value']:08x} sz={s['size']:5d} bind={s['bind']} type={s['type']} shndx={s['shndx']} {s['name']}")
    elif cmd=='undef':
        for s in e.dynsyms():
            if s['shndx']==0 and s['name']: print(s['name'])
    elif cmd=='relocs':
        for r in e.relocs(): print(f"0x{r['offset']:08x} type={r['type']} {r['name']}")
    elif cmd=='plt':
        for a,n in sorted(e.plt_map().items()): print(f"0x{a:08x} -> {n}")
    elif cmd=='strings':
        for st in e.strings():
            if st['vaddr'] is not None:
                print(f"0x{st['vaddr']:08x} {st['sec']:12s} {st['text']}")
            else:
                print(f"file:0x{st['offset']:06x} - {st['text']}")
    elif cmd=='grep':
        pat = sys.argv[3]
        rx = re.compile(pat, re.I if len(sys.argv)>4 else 0)
        for st in e.strings():
            if rx.search(st['text']):
                loc = f"0x{st['vaddr']:08x}" if st['vaddr'] is not None else f"file:0x{st['offset']:06x}"
                print(f"{loc} {st['sec']:12s} {st['text']}")

def exidx_funcs(e):
    """Recover function start addresses from .ARM.exidx (prel31 entries)."""
    s = e.sec('.ARM.exidx')
    if not s: return []
    out=[]
    p = s['offset']; end = p+s['size']
    while p+8 <= end:
        w0, w1 = struct.unpack_from('<II', e.data, p)
        # prel31: if w0 & 0x80000000: offset = w0 | 0x80000000 sign-extended (negative) else w0
        off = w0 & 0x7fffffff
        if w0 & 0x40000000: off -= 0x80000000
        start = s['addr'] + p - s['offset'] + off  # prel31 relative to location of w0
        if w1 != 1:  # skip self-referential 'cantunwind' entries (w1==1)
            out.append(start)
        p += 8
    return sorted(set(out))
