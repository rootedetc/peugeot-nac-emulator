#!/usr/bin/env python3
"""Thorough, dependency-free ELF32 (little-endian ARM) parser for the viv-shim RE task.

Extracts section headers, dynamic symbols, and BOTH REL and RELA relocation tables,
and resolves each R_ARM_JUMP_SLOT / R_ARM_GLOB_DAT / R_ARM_ABS32 / R_ARM_RELATIVE /
R_ARM_COPY to a symbol name. Also resolves the effective GOT slot address of each
ARM PLT stub (from objdump -d text) so PLT <-> GOT <-> symbol can be correlated.

Usage:
  viv_elf.py info ELF                - sections + DT_NEEDED + dyn summary
  viv_elf.py imports ELF [regex]     - undefined dynamic symbols (imports)
  viv_elf.py gotsyms ELF [regex]     - JUMP_SLOT/GLOB_DAT relocs -> (GOT addr, sym, type)
  viv_elf.py relocs ELF [regex]      - all relocations resolved to names
  viv_elf.py plt ELF ASMFILE         - PLT stub addrs + effective GOT load addr
  viv_elf.py xref ELF ASMFILE SYM    - all `bl <SYM@plt>` call sites with surrounding args
  viv_elf.py strings ELF REGEX       - printable strings (ARM ELF safe)
"""
import sys, struct, re

R_ARM = {
    0:'NONE', 1:'PC24', 2:'ABS32', 3:'REL32', 4:'LDR_PC_G0', 5:'ABS16',
    6:'ABS12', 7:'THM_ABS5', 8:'ABS8', 9:'SBREL32', 10:'THM_CALL',
    11:'THM_PC8', 12:'AMP_VCALL9', 13:'SWI24', 14:'THM_SWI8',
    15:'XPC25', 16:'THM_XPC22', 17:'TLS_DTPMOD32', 18:'TLS_DTPOFF32',
    19:'TLS_TPOFF32', 20:'COPY', 21:'GLOB_DAT', 22:'JUMP_SLOT',
    23:'RELATIVE', 24:'GOTOFF32', 25:'BASE_PREL', 26:'GOT_BREL',
    27:'PLT32', 28:'CALL', 29:'JUMP24', 30:'THM_JUMP24',
    32:'GOT_PREL', 100:'THM_JUMP11', 101:'THM_JUMP8',
    160:'IRELATIVE',
}
SHT = {0:'NULL',1:'PROGBITS',2:'SYMTAB',3:'STRTAB',4:'RELA',5:'HASH',
       6:'DYNAMIC',7:'NOTE',8:'NOBITS',9:'REL',10:'SHLIB',11:'DYNSYM',
       14:'INIT_ARRAY',15:'FINI_ARRAY',16:'PREINIT_ARRAY',17:'GROUP',
       0x6ffffff6:'GNU_HASH',0x6ffffffd:'GNU_verdef',0x6ffffffe:'GNU_verneed',
       0x6fffffff:'GNU_versym',0x70000001:'ARM_EXIDX',0x70000003:'ARM_ATTRIBUTES'}

class ELF:
    def __init__(self, path):
        self.d = open(path,'rb').read()
        d = self.d
        assert d[:4]==b'\x7fELF', 'not ELF'
        assert d[4]==1, 'only ELF32 supported here'
        self.end = '<' if d[5]==1 else '>'
        e = self.end
        self.shoff, = struct.unpack_from(e+'I', d, 0x20)
        self.shentsize, self.shnum, self.shstrndx = struct.unpack_from(e+'HHH', d, 0x2e)
        self.phoff, = struct.unpack_from(e+'I', d, 0x1c)
        self.phentsize, self.phnum = struct.unpack_from(e+'HH', d, 0x2a)
        self.secs = []
        for i in range(self.shnum):
            o = self.shoff + i*self.shentsize
            s = struct.unpack_from(e+'IIIIIIIIII', d, o)  # sh_name..sh_entsize
            self.secs.append(dict(zip(
                ['name_off','type','flags','addr','offset','size','link','info','align','entsize'], s)))
        shstr = self.secs[self.shstrndx]
        stroff = shstr['offset']
        def nm(off):
            end = d.index(b'\0', stroff+off)
            return d[stroff+off:end].decode('latin1')
        for s in self.secs:
            s['name'] = nm(s['name_off'])
        self.by_name = {s['name']: s for s in self.secs}
        self.segs = []
        for i in range(self.phnum):
            ph = struct.unpack_from(e+'IIIIIIII', d, self.phoff+i*self.phentsize)
            p_type,p_off,p_vaddr,p_paddr,p_filesz,p_memsz,p_flags,p_align = ph
            if p_type==1:
                self.segs.append((p_vaddr,p_off,p_filesz))

    def v2o(self, v):
        for va,off,sz in self.segs:
            if va <= v < va+sz:
                return off+(v-va)
        return None

    def cstr(self, v, maxlen=256):
        o = self.v2o(v)
        if o is None: return None
        chunk = self.d[o:o+maxlen]
        end = chunk.find(b'\0')
        s = chunk if end<0 else chunk[:end]
        try: return s.decode('latin1')
        except: return None

    def dynsyms(self):
        ds = self.by_name.get('.dynsym'); st = self.by_name.get('.dynstr')
        if not ds or not st: return []
        d=self.d; stroff=st['offset']
        n = ds['size']//16
        out=[]
        for i in range(n):
            o = ds['offset']+i*16
            st_name,st_value,st_size,st_info,st_other,st_shndx = struct.unpack_from(self.end+'IIIBBH', d, o)
            end = d.index(b'\0', stroff+st_name)
            name = d[stroff+st_name:end].decode('latin1')
            out.append({'idx':i,'name':name,'value':st_value,'size':st_size,
                        'bind':st_info>>4,'type':st_info&0xf,'shndx':st_shndx})
        return out

    def needed(self):
        dyn = self.by_name.get('.dynamic'); st=self.by_name.get('.dynstr')
        if not dyn: return []
        d=self.d; stroff=st['offset']; out=[]; o=dyn['offset']
        while True:
            tag,val = struct.unpack_from(self.end+'iI', d, o)
            if tag==0: break
            if tag==1:
                end=d.index(b'\0', stroff+val)
                out.append(d[stroff+val:end].decode('latin1'))
            o+=8
        return out

    def relocs(self):
        """Return list of dicts: {sec, offset, type, type_name, sym_idx, sym_name, addend}"""
        out=[]
        syms=self.dynsyms()
        def symname(i):
            return syms[i]['name'] if 0<=i<len(syms) else '?%d'%i
        for s in self.secs:
            if s['type']==9:  # SHT_REL
                e=self.end
                for o in range(s['offset'], s['offset']+s['size'], 8):
                    r_offset, r_info = struct.unpack_from(e+'II', self.d, o)
                    sym=r_info>>8; typ=r_info&0xff
                    out.append({'sec':s['name'],'offset':r_offset,'type':typ,
                                'type_name':R_ARM.get(typ,'T%d'%typ),
                                'sym_idx':sym,'sym_name':symname(sym),'addend':None})
            elif s['type']==4:  # SHT_RELA
                e=self.end
                for o in range(s['offset'], s['offset']+s['size'], 12):
                    r_offset, r_info, r_add = struct.unpack_from(e+'IIi', self.d, o)
                    sym=r_info>>8; typ=r_info&0xff
                    out.append({'sec':s['name'],'offset':r_offset,'type':typ,
                                'type_name':R_ARM.get(typ,'T%d'%typ),
                                'sym_idx':sym,'sym_name':symname(sym),'addend':r_add})
        return out

    def plt_gots(self, asm_path):
        """Parse objdump -d ARM PLT stubs, compute effective GOT load address.
        Handles the common 3-insn form:
          add ip, pc, #0, #12      ; ip = pc(=addr+8)
          add ip, ip, #IMM1        ; ip += IMM1
          ldr pc, [ip, #IMM2]!    ; load from ip+IMM2
        and the short form `ldr pc, [pc, #X]`.
        """
        txt=open(asm_path,errors='replace').read().splitlines()
        # regex for an instruction line with bytes: "  addr: bytes \t text"
        ire = re.compile(r'^\s*([0-9a-f]+):\s+([0-9a-f]{2,8})\s+(.*)$')
        lbl = re.compile(r'^\s*([0-9a-f]+)\s+<(\S+@plt)>:')
        stubs=[]  # (name, [(addr, word, text), ...])
        cur=None
        for ln in txt:
            m=lbl.match(ln)
            if m:
                cur={'name':m.group(2),'addr':int(m.group(1),16),'ins':[]}
                stubs.append(cur); continue
            m=ire.match(ln)
            if m and cur is not None:
                cur['ins'].append((int(m.group(1),16), m.group(2), m.group(3).strip()))
        out=[]
        for st in stubs:
            got=None; form=None
            ins=st['ins']
            # long form
            if len(ins)>=3 and ins[0][2].startswith('add') and 'ip' in ins[0][2] or \
               (len(ins)>=3 and ins[0][2].startswith('add') and 'r12' in ins[0][2]):
                # decode addend immediates from text
                imm1=imm2=None
                a0,w0,t0=ins[0]
                # ip = addr+8 (pc)
                base=a0+8
                for (a,w,t) in ins[1:]:
                    mm=re.search(r'add\s+(?:ip|r12),\s*(?:ip|r12),\s*#(0x[0-9a-f]+|\d+)', t)
                    if mm: imm1=int(mm.group(1),0)
                    mm=re.search(r'ldr\s+pc,\s*\[(?:ip|r12),\s*#(0x[0-9a-f]+|\d+)\]!', t)
                    if mm: imm2=int(mm.group(1),0); laddr=a
                if imm1 is not None and imm2 is not None:
                    # ldr with writeback: effective = ip_after_add + imm2 ; ip_after_add = base+imm1
                    got=base+imm1+imm2
                    form='long'
            if got is None and ins:
                # short form: ldr pc, [pc, #X]  (addr+8+X) ; or add then ldr
                for (a,w,t) in ins:
                    mm=re.search(r'ldr\s+pc,\s*\[pc,\s*#(0x[0-9a-f]+|\d+)\]', t)
                    if mm:
                        got=a+8+int(mm.group(1),0); form='short'
            out.append((st['addr'], st['name'], got, form))
        return out

    def strings(self, rx):
        pat=re.compile(rx.encode('latin1'), re.I)
        cur=bytearray(); out=[]
        for b in self.d:
            if 32<=b<127: cur.append(b)
            else:
                if len(cur)>=4 and pat.search(bytes(cur)): out.append(cur.decode('latin1'))
                cur=bytearray()
        if len(cur)>=4 and pat.search(bytes(cur)): out.append(cur.decode('latin1'))
        return out

def main():
    cmd=sys.argv[1]; path=sys.argv[2]
    e=ELF(path)
    if cmd=='info':
        print('DT_NEEDED:', e.needed())
        print('sections:')
        for s in e.secs:
            print('  %-18s type=%-10s addr=0x%08x off=0x%06x size=0x%06x link=%d info=%d' %
                  (s['name'], SHT.get(s['type'],str(s['type'])), s['addr'], s['offset'], s['size'], s['link'], s['info']))
        print('dynsym count:', len(e.dynsyms()))
    elif cmd=='imports':
        rx=sys.argv[3] if len(sys.argv)>3 else None
        for s in e.dynsyms():
            if s['shndx']==0 and s['name'] and (not rx or re.search(rx,s['name'],re.I)):
                print('%4d  %s' % (s['idx'], s['name']))
    elif cmd=='gotsyms' or cmd=='relocs':
        rx=sys.argv[3] if len(sys.argv)>3 else None
        for r in e.relocs():
            if cmd=='gotsyms' and r['type'] not in (21,22): continue
            if rx and not re.search(rx, r['sym_name'], re.I): continue
            extra='' if r['addend'] is None else ' addend=%d'%r['addend']
            print('%-10s 0x%08x  %-10s sym[%d]=%s%s' %
                  (r['sec'], r['offset'], r['type_name'], r['sym_idx'], r['sym_name'], extra))
    elif cmd=='plt':
        asm=sys.argv[3]
        for addr,name,got,form in e.plt_gots(asm):
            print('0x%06x  %-40s got=0x%08x  form=%s' % (addr,name,got if got else 0,form))
    elif cmd=='xref':
        asm=sys.argv[3]; sym=sys.argv[4]
        lines=open(asm,errors='replace').read().splitlines()
        for i,ln in enumerate(lines):
            if ('bl' in ln and '<%s@plt>'%sym in ln):
                print('---- call at: %s' % ln.strip())
                for j in range(max(0,i-12), min(len(lines),i+3)):
                    print('   %s' % lines[j].rstrip())
    elif cmd=='strings':
        for s in e.strings(sys.argv[3]): print(s)

if __name__=='__main__':
    main()
