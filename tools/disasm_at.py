#!/usr/bin/env python3
"""Disassemble at an arbitrary address in an ELF (works for .so with vaddrs and .ko with section-relative)."""
import sys
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_LITTLE_ENDIAN

path = sys.argv[1]
addr = int(sys.argv[2], 0)
length = int(sys.argv[3], 0) if len(sys.argv) > 3 else 256
with open(path, "rb") as f:
    elf = ELFFile(f)
    sec = None
    for s in elf.iter_sections():
        a = s["sh_addr"]
        if s["sh_type"] != "SHT_NOBITS" and s["sh_size"]:
            if a != 0 and a <= addr < a + s["sh_size"]:
                sec = s; break
            if a == 0 and s.name == ".text" and addr < s["sh_size"]:
                sec = s; break
    if sec is None:
        print("no containing section"); sys.exit(1)
    a = sec["sh_addr"]
    data = sec.data()
    off = addr - a
    code = data[off:off + length]
    print(f"# {path} section {sec.name} (base 0x{a:x}) at 0x{addr:x}, {length} bytes")
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM | CS_MODE_LITTLE_ENDIAN)
    for ins in md.disasm(code, addr):
        print(f"0x{ins.address:08x}:  {ins.bytes.hex():<12} {ins.mnemonic:<10} {ins.op_str}")
