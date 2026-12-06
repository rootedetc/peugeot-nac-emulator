#!/usr/bin/env python3
"""Minimal ELF32/64 reader for static RE (offline, no external deps).

Subcommands:
  va2off <elf> <hex_va> [len]   -> print file offset + bytes (hex + ascii)
  str <elf> <hex_va>           -> print NUL-terminated string at VA
  sec <elf>                    -> list sections with vaddr/offset/size
  phdr <elf>                   -> list program headers
  dynsym <elf> [regex]         -> list dynamic symbols
"""
import struct
import re
import sys


def load(path):
    data = open(path, "rb").read()
    return data


def ehdr(data):
    is64 = data[4] == 2
    end = "<" if data[5] == 1 else ">"
    if is64:
        e = struct.unpack_from(end + "HHIQQQIHHHHHH", data, 16)
        return dict(is64=True, end=end, etype=e[0], mach=e[1], phoff=e[4],
                    shoff=e[5], phnum=e[8], shnum=e[10], shstrndx=e[11])
    e = struct.unpack_from(end + "HHIIIIIHHHHHH", data, 16)
    return dict(is64=False, end=end, etype=e[0], mach=e[1], phoff=e[4],
                shoff=e[5], phnum=e[8], shnum=e[10], shstrndx=e[11])


def phdrs(data, h):
    out = []
    if h["is64"]:
        for i in range(h["phnum"]):
            p = struct.unpack_from(h["end"] + "IIQQQQQQ", data, h["phoff"] + i * 56)
            out.append(dict(type=p[0], flags=p[1], off=p[2], vaddr=p[3],
                            filesz=p[5], memsz=p[6]))
    else:
        for i in range(h["phnum"]):
            p = struct.unpack_from(h["end"] + "IIIIIIII", data, h["phoff"] + i * 32)
            out.append(dict(type=p[0], off=p[1], vaddr=p[2], filesz=p[4],
                            memsz=p[5], flags=p[6]))
    return out


def sections(data, h):
    out = []
    shstr = None
    if h["is64"]:
        fmt = h["end"] + "IIQQQQIIQQ"
        sz = 64
    else:
        fmt = h["end"] + "IIIIIIIIII"
        sz = 40
    raw = []
    n = max(0, min(h["shnum"], (len(data) - h["shoff"]) // sz))
    for i in range(n):
        s = struct.unpack_from(fmt, data, h["shoff"] + i * sz)
        raw.append(dict(nameoff=s[0], type=s[1], addr=s[3], off=s[4],
                        size=s[5], link=s[6], entsize=s[9]))
    if h["shstrndx"] < len(raw):
        st = raw[h["shstrndx"]]
        shstr = data[st["off"]:st["off"] + st["size"]]
    for s in raw:
        nm = b""
        if shstr is not None and s["nameoff"] < len(shstr):
            nm = shstr[s["nameoff"]:shstr.find(b"\0", s["nameoff"])]
        s["name"] = nm.decode(errors="replace")
        out.append(s)
    return out


def va2off(data, h, secs, va):
    for s in secs:
        if s["addr"] <= va < s["addr"] + s["size"] and s["type"] != 8:
            return s["off"] + (va - s["addr"])
    for p in phdrs(data, h):
        if p["type"] == 1 and p["vaddr"] <= va < p["vaddr"] + p["filesz"]:
            return p["off"] + (va - p["vaddr"])
    return None


def main():
    cmd = sys.argv[1]
    path = sys.argv[2]
    data = load(path)
    h = ehdr(data)
    secs = sections(data, h)
    if cmd == "sec":
        for s in secs:
            if s["size"]:
                print(f'{s["name"]:20s} vaddr=0x{s["addr"]:08x} off=0x{s["off"]:06x} size=0x{s["size"]:06x} type={s["type"]}')
    elif cmd == "phdr":
        for i, p in enumerate(phdrs(data, h)):
            print(f'#{i} type={p["type"]} vaddr=0x{p["vaddr"]:08x} off=0x{p["off"]:06x} filesz=0x{p["filesz"]:x} memsz=0x{p["memsz"]:x}')
    elif cmd == "va2off":
        va = int(sys.argv[3], 16)
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 32
        off = va2off(data, h, secs, va)
        if off is None:
            print("unmapped")
        else:
            b = data[off:off + n]
            print(f"off=0x{off:x} bytes={b.hex()}")
            print("ascii:", "".join(chr(c) if 32 <= c < 127 else "." for c in b))
    elif cmd == "str":
        va = int(sys.argv[3], 16)
        off = va2off(data, h, secs, va)
        if off is None:
            print("unmapped")
        else:
            e = data.find(b"\0", off)
            print(repr(data[off:e].decode("latin-1")))
    elif cmd == "dynsym":
        pat = sys.argv[3] if len(sys.argv) > 3 else "."
        rx = re.compile(pat)
        dynsym = next(s for s in secs if s["type"] == 11)
        dynstr = secs[dynsym["link"]]
        strtab = data[dynstr["off"]:dynstr["off"] + dynstr["size"]]
        n = dynsym["size"] // 16
        for i in range(n):
            st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from(
                h["end"] + "IIIBBH", data, dynsym["off"] + i * 16)
            e = strtab.find(b"\0", st_name)
            nm = strtab[st_name:e].decode(errors="replace")
            if rx.search(nm):
                print(f"0x{st_value:08x} size=0x{st_size:x} shndx={st_shndx} {nm}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
