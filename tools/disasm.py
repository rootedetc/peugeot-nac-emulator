#!/usr/bin/env python3
"""Disassemble a function from an ARM ELF (e.g. a kernel module) with capstone.

Usage: disasm.py <elf> <symbol> [--max N]
Prints address, bytes, mnemonic, operands for the function body.
"""
import sys
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_LITTLE_ENDIAN

def main():
    path, sym = sys.argv[1], sys.argv[2]
    maxn = 400
    if "--max" in sys.argv:
        maxn = int(sys.argv[sys.argv.index("--max") + 1])
    with open(path, "rb") as f:
        elf = ELFFile(f)
        symtab = elf.get_section_by_name(".symtab")
        target = None
        for s in symtab.iter_symbols():
            if s.name == sym:
                target = s
                break
        if target is None:
            print(f"symbol {sym} not found"); sys.exit(1)
        addr = target["st_value"]
        size = target["st_size"]
        print(f"symbol {sym}: addr=0x{addr:x} size={size} (0x{size:x}) shndx={target['st_shndx']}")
        sec = elf.get_section(target["st_shndx"])
        a = sec["sh_addr"]
        data = sec.data()
        off = addr - a
        code = data[off:off + min(size, 0x100000)]
        print(f"section {sec.name} addr=0x{a:x}")
        md = Cs(CS_ARCH_ARM, CS_MODE_ARM | CS_MODE_LITTLE_ENDIAN)
        n = 0
        for ins in md.disasm(code, addr):
            print(f"0x{ins.address:08x}:  {ins.bytes.hex():<12} {ins.mnemonic:<10} {ins.op_str}")
            n += 1
            if n >= maxn:
                print("... (truncated)")
                break

if __name__ == "__main__":
    main()
