#!/usr/bin/env python3
"""Minimal ELF32/ELF64 parser: DT_NEEDED, dynsym imports/exports, strings search.
Usage:
  elf.py imports FILE [pattern-regex]   - undefined dynamic symbols (optionally filtered)
  elf.py exports FILE [pattern-regex]   - defined dynamic symbols
  elf.py needed FILE                    - DT_NEEDED list
  elf.py strings FILE REGEX             - printable strings matching regex
  elf.py all FILE                       - summary
"""
import sys, struct, re

def parse(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'\x7fELF'
    is64 = d[4] == 2
    end = '<' if d[5] == 1 else '>'
    if is64:
        e_shoff, = struct.unpack_from(end+'Q', d, 0x28)
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from(end+'HHH', d, 0x3a)
        fmt, sz = end+'IIQQQQIIQQ', 64
    else:
        e_shoff, = struct.unpack_from(end+'I', d, 0x20)
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from(end+'HHH', d, 0x2e)
        fmt, sz = end+'IIIIIIIIII', 40
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i*e_shentsize
        secs.append(struct.unpack_from(fmt, d, off))
    shstr = secs[e_shstrndx]
    def shname(s):
        o = shstr[4] + s[0]
        e = d.index(b'\0', o)
        return d[o:e].decode('latin1')
    out = {'secs': {}, 'is64': is64, 'end': end, 'data': d}
    for s in secs:
        out['secs'][shname(s)] = s
    return out

def dynsyms(e, want_undef):
    ds = e['secs'].get('.dynsym'); st = e['secs'].get('.dynstr')
    if not ds or not st: return []
    data, strd = e['data'], st[4]
    n = ds[5] // (24 if e['is64'] else 16)
    res = []
    for i in range(n):
        off = ds[4] + i*(24 if e['is64'] else 16)
        if e['is64']:
            st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from(e['end']+'IBBHQQ', data, off)
        else:
            st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from(e['end']+'IIIBBH', data, off)
        o = strd + st_name
        name = data[o:data.index(b'\0', o)].decode('latin1')
        undef = st_shndx == 0
        if undef == want_undef and name:
            res.append(name)
    return res

def needed(e):
    d = e['secs'].get('.dynamic')
    if not d: return []
    strd = e['secs']['.dynstr'][4]; data = e['data']
    res, off = [], d[4]
    while True:
        tag, val = struct.unpack_from(e['end']+('qQ' if e['is64'] else 'iI'), data, off)
        if tag == 0: break
        if tag == 1:
            o = strd + val
            res.append(data[o:data.index(b'\0', o)].decode('latin1'))
        off += 16 if e['is64'] else 8
    return res

def strings(e, rx):
    pat = re.compile(rx.encode('latin1'), re.IGNORECASE)
    out, cur = [], bytearray()
    for b in e['data']:
        if 32 <= b < 127: cur.append(b)
        else:
            if len(cur) >= 4 and pat.search(bytes(cur)): out.append(cur.decode('latin1'))
            cur = bytearray()
    if len(cur) >= 4 and pat.search(bytes(cur)): out.append(cur.decode('latin1'))
    return out

if __name__ == '__main__':
    cmd = sys.argv[1]; path = sys.argv[2]
    e = parse(path)
    if cmd == 'needed':
        for n in needed(e): print(n)
    elif cmd == 'imports':
        rx = sys.argv[3] if len(sys.argv) > 3 else None
        for s in dynsyms(e, True):
            if rx is None or re.search(rx, s, re.I): print(s)
    elif cmd == 'exports':
        rx = sys.argv[3] if len(sys.argv) > 3 else None
        for s in dynsyms(e, False):
            if rx is None or re.search(rx, s, re.I): print(s)
    elif cmd == 'strings':
        for s in strings(e, sys.argv[3]): print(s)
    elif cmd == 'all':
        print('is64:', e['is64'], 'secs:', ' '.join(sorted(e['secs'])))
        print('NEEDED:', needed(e))
