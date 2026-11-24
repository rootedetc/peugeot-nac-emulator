#!/usr/bin/env python3
"""Minimal ARM32 ELF parser: sections, dynsym, .init_array, relocations, and a
BL/BLX call scanner to find cross-references between functions (no disassembler)."""
import struct, sys

class ELF:
    def __init__(self, path):
        self.path = path
        self.data = open(path, 'rb').read()
        d = self.data
        assert d[:4] == b'\x7fELF'
        self.ei_class = d[4]  # 1 = 32-bit
        self.ei_data = d[5]   # 1 = LE
        assert self.ei_class == 1 and self.ei_data == 1, "only ELF32 LE supported"
        (self.e_type, self.e_machine, self.e_version, self.e_entry, self.e_phoff,
         self.e_shoff, self.e_flags, self.e_ehsize, self.e_phentsize, self.e_phnum,
         self.e_shentsize, self.e_shnum, self.e_shstrndx) = struct.unpack_from('<HHIIIIIHHHHHH', d, 16)
        self.sections = []
        for i in range(self.e_shnum):
            off = self.e_shoff + i * self.e_shentsize
            (name, stype, flags, addr, offset, size, link, info, align, entsize) = struct.unpack_from('<IIIIIIIIII', d, off)
            self.sections.append(dict(name_off=name, type=stype, flags=flags, addr=addr,
                                      offset=offset, size=size, link=link, info=info,
                                      align=align, entsize=entsize))
        # section names
        shstr = self.sections[self.e_shstrndx]
        strtab = d[shstr['offset']:shstr['offset']+shstr['size']]
        for s in self.sections:
            end = strtab.index(b'\x00', s['name_off'])
            s['name'] = strtab[s['name_off']:end].decode('utf-8', 'replace')
        self.by_name = {s['name']: s for s in self.sections}

    def read(self, addr, size):
        """Read bytes by virtual address using section mapping."""
        for s in self.sections:
            if s['addr'] <= addr < s['addr'] + s['size'] and s['type'] != 8:
                off = s['offset'] + (addr - s['addr'])
                return self.data[off:off+size]
        return None

    def read_at_off(self, off, size):
        return self.data[off:off+size]

    def dynsyms(self):
        """Return list of (addr, size, bind, type, name) for .dynsym."""
        syms = []
        for secname in ('.dynsym',):
            if secname not in self.by_name: continue
            sec = self.by_name[secname]
            strsec = self.sections[sec['link']]
            strt = self.data[strsec['offset']:strsec['offset']+strsec['size']]
            n = sec['size'] // sec['entsize']
            for i in range(n):
                off = sec['offset'] + i*sec['entsize']
                (name_off, value, size, info, other, shndx) = struct.unpack_from('<IIIBBH', self.data, off)
                end = strt.index(b'\x00', name_off)
                name = strt[name_off:end].decode('utf-8', 'replace')
                syms.append(dict(idx=i, name=name, value=value, size=size,
                                 bind=info>>4, type=info&0xf, shndx=shndx, sec=secname))
        return syms

    def section(self, name):
        return self.by_name.get(name)

    def init_array(self):
        out = []
        for nm in ('.init_array', '.preinit_array'):
            s = self.by_name.get(nm)
            if not s: continue
            for i in range(s['size'] // 4):
                (v,) = struct.unpack_from('<I', self.data, s['offset'] + i*4)
                out.append((nm, v))
        return out

    def relocs(self, secname):
        """Parse .rel.* / .rela.* section: list of (offset, info, addend, symname)."""
        out = []
        syms = self.dynsyms()
        for s in self.sections:
            if s['name'] != secname: continue
            is_rela = s['type'] == 4
            entsz = s['entsize'] or (8 if not is_rela else 12)
            for i in range(s['size'] // entsz):
                off = s['offset'] + i*entsz
                if is_rela:
                    r_offset, r_info, r_addend = struct.unpack_from('<IIi', self.data, off)
                else:
                    r_offset, r_info = struct.unpack_from('<II', self.data, off)
                    r_addend = 0
                symidx = r_info >> 8
                rtype = r_info & 0xff
                name = syms[symidx]['name'] if symidx < len(syms) else '?'
                out.append(dict(offset=r_offset, type=rtype, sym=symidx, name=name, addend=r_addend))
        return out

def scan_bl_targets(elf, target_addr):
    """Scan executable sections for ARM/Thumb BL instructions targeting target_addr.
    Returns list of (addr_of_instruction, mode)."""
    hits = []
    for s in elf.sections:
        if not (s['flags'] & 0x4) or s['type'] == 8 or s['size'] < 4:  # SHF_EXECINSTR
            continue
        code = elf.data[s['offset']:s['offset']+s['size']]
        base = s['addr']
        # ARM mode: BL = cond 101 1 imm24  (0xEB...... for AL)
        for i in range(0, len(code)-4, 4):
            w = struct.unpack_from('<I', code, i)[0]
            if (w & 0xFE000000) == 0xEA000000:  # B/BL
                is_bl = (w & 0x01000000) != 0
                if not is_bl: continue
                imm = w & 0x00FFFFFF
                if imm & 0x00800000: imm -= 0x01000000
                tgt = base + i + 8 + imm*4
                if tgt == target_addr:
                    hits.append((base+i, 'ARM'))
        # Thumb mode: BL is 32-bit: hw1=0xF000..0xF7FF with hw2 high bits 11/10...
        for i in range(0, len(code)-4, 2):
            h1, h2 = struct.unpack_from('<HH', code, i)
            if (h1 & 0xF800) == 0xF000 and (h2 & 0xD000) == 0xD000:
                # BL: hw2 bits 14-12 = 11? and bit11? BL if (h2 & 0x1000) else BLX
                s_ = (h1 >> 10) & 1
                imm10 = h1 & 0x3FF
                j1 = (h2 >> 13) & 1
                j2 = (h2 >> 11) & 1
                imm11 = h2 & 0x7FF
                i1 = 0 if (j1 == s_) else 1
                i2 = 0 if (j2 == s_) else 1
                imm32 = (s_ << 24) | (i1 << 23) | (i2 << 22) | (imm10 << 12) | (imm11 << 1)
                if imm32 & (1 << 24): imm32 -= (1 << 25)
                # PC = addr of hw1 + 4, aligned to 4
                pc = (base + i + 4) & ~3
                tgt = pc + imm32
                if tgt == target_addr:
                    hits.append((base+i, 'THUMB'))
    return hits

if __name__ == '__main__':
    path = sys.argv[1]
    elf = ELF(path)
    print(f"== {path}")
    print(f"type={elf.e_type} machine={elf.e_machine} entry=0x{elf.e_entry:x}")
    print("sections:")
    for s in elf.sections:
        print(f"  {s['name']:20s} type={s['type']:2d} addr=0x{s['addr']:08x} off=0x{s['offset']:08x} size=0x{s['size']:x} flags=0x{s['flags']:x}")
    print("init_array:")
    for nm, v in elf.init_array():
        print(f"  {nm}: 0x{v:08x}")
    if len(sys.argv) > 2 and sys.argv[2] == 'bl':
        tgt = int(sys.argv[3], 0)
        print(f"BL scan for target 0x{tgt:x}:")
        for a, m in scan_bl_targets(elf, tgt):
            print(f"  call at 0x{a:08x} ({m})")
