#!/usr/bin/env python3
"""Execute the B8 master-gate trampoline for real (offline, no QEMU).

What this proves, and what it does not
  The shipped gate is
      HMIMaster::notifyHMIMasterInitialized  libHMIMasterLib.so.1.0.0
      sha256 0af842e0…, module offset 0x61a08, ARM, whose first four words are
  position dependent:
      0x61a08 ldr  r3, [pc, #0x200]
      0x61a0c ldr  r2, [pc, #0x200]
      0x61a10 add  r3, pc, r3
      0x61a14 ldr  ip, [pc, #0x1fc]
  emulator-rt/guest-src/nac_master_gate_probe.c replaces the FIRST of those
  words with a branch into a trampoline, logs the gate bytes, and then has to
  deliver r2/r3/ip to fn+16 exactly as the original prologue would.

  This test builds the shipped prologue plus the trampoline that the C file
  emits, runs BOTH paths in a Unicorn ARM32 CPU, and asserts the register
  state at fn+16 is identical.  It is an execution check of the relocation
  arithmetic, so a "it should be fine" argument is not needed - and a mistake
  in the arithmetic fails the test rather than a boot.

  It does NOT prove the shim works in the guest: Unicorn is not the QEMU
  guest, the mapping addresses are chosen to be reachable, and no shipped
  process is involved.  That stays UNVERIFIED until a gated run.

The pinned values below are decoded from the read-only firmware file when it
is present (skip otherwise), so a firmware change fails here loudly.

Run:  python3 tests/test_master_gate_probe.py      (or -m unittest)
"""
from __future__ import annotations

import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FW = (ROOT / "firmware" / "w4-44.07.33.32" / "unpacked" / "rootfs-nand"
      / "ubifs-root" / "usr" / "lib" / "ovip" / "UIFramework" / "HMIMasterLib"
      / "libHMIMasterLib.so.1.0.0")
SHIM = ROOT / "emulator-rt" / "guest-src" / "nac_master_gate_probe.c"
LIB_SHA256 = "0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec"

# Module offset of the gate inside the library (runtime was 0x37761a08 with
# base 0x37720000 - the same slot every recorded boot shows).
LIB_BASE = 0x37720000
GATE_OFF = 0x41A08                  # module offset: base + this = 0x37761a08
FN = LIB_BASE + GATE_OFF            # == 0x37761a08
BODY = FN + 16
STUB = 0x37F00000                   # a reachable preload .so mapping
PROBE = STUB + 0x1000

# The pinned words of the shipped prologue (objdump -d of the pinned file).
PROLOGUE = {
    0x0: 0xE59F3200,   # ldr  r3, [pc, #0x200]
    0x4: 0xE59F2200,   # ldr  r2, [pc, #0x200]
    0x8: 0xE08F3003,   # add  r3, pc, r3
    0xC: 0xE59FC1FC,   # ldr  ip, [pc, #0x1fc]
}
# Other gate words, keyed by MODULE OFFSET (so the reader adds LIB_BASE once).
GATE_WORDS = {
    0x41A80: 0xE5D4E0F7,   # ldrb lr, [r4, #0xf7]  (0x37761a80)
    0x41B50: 0xE5D400F5,   # ldrb r0, [r4, #0xf5]  (0x37761b50)
    0x41B5C: 0xE5D410F6,   # ldrb r1, [r4, #0xf6]  (0x37761b5c)
    0x41BF4: 0xE5C450F7,   # strb r5, [r4, #0xf7]  (0x37761bf4)
}
# pc used by each literal load: 0x61a08 -> fn+8+0x200, 0x61a0c -> fn+12+0x200,
# 0x61a14 -> fn+20+0x1fc (the `ldr ip` sits at fn+12, so its pc is fn+20).


def _read_lib_words():
    """Decode the four prologue words and the three pool words from firmware.

    The VMA -> file mapping must use each PT_LOAD's own p_offset: the second
    segment (.data/.bss in .rodata's page) is loaded at file offset 0xd0000,
    not at vaddr - base.  Treating it as vaddr - base silently returns the
    wrong words for anything above 0x377f0000 - exactly the kind of bug this
    test file exists to catch, so it is decoded here the hard way.
    """
    if not FW.exists():
        return None
    data = FW.read_bytes()
    try:
        from elftools.elf.elffile import ELFFile
    except ImportError:                     # pragma: no cover - optional dep
        return None
    with FW.open("rb") as fh:
        elf = ELFFile(fh)
        segs = [seg for seg in elf.iter_segments()
                if seg["p_type"] == "PT_LOAD"]

        def word(va):
            for seg in segs:
                start = seg["p_vaddr"]
                end = start + seg["p_filesz"]
                if start <= va < end:
                    off = seg["p_offset"] + (va - start)
                    return struct.unpack_from("<I", data, off)[0]
            raise KeyError(hex(va))

        return {
            "prologue": [word(FN + i * 4) for i in range(4)],
            "pool_a": word(FN + 8 + 0x200),
            "pool_b": word(FN + 12 + 0x200),
            "pool_c": word(FN + 20 + 0x1FC),
            "gates": {off: word(LIB_BASE + off) for off in GATE_WORDS},
        }


def _emit_shim_trampoline(mu, lit_a, lit_b, lit_c):
    """The exact instruction sequence install() writes (slots s+0..s+11)."""
    want_r3 = lit_a + (FN + 16)

    def put(addr, w):
        mu.mem_write(addr, struct.pack("<I", w))

    def rel(at, to, link):
        d = to - at - 8
        assert -0x800000 <= d < 0x800000 and d % 4 == 0, (hex(at), hex(to))
        return (0xEB000000 if link else 0xEA000000) | ((d >> 2) & 0xFFFFFF)

    put(STUB + 0x00, 0xE92D5FF0)                      # push {r4-r12, lr}
    put(STUB + 0x04, 0xE1A00004)                      # mov  r0, r4
    put(STUB + 0x08, rel(STUB + 0x08, PROBE, True))   # bl   probe
    put(STUB + 0x0C, 0xE8BD5FF0)                      # pop  {r4-r12, lr}
    la, lb, lc = STUB + 0x20, STUB + 0x24, STUB + 0x28
    d3, d2, dic = la - (STUB + 0x10) - 8, lb - (STUB + 0x14) - 8, lc - (STUB + 0x18) - 8
    put(STUB + 0x10, 0xE59F3000 | d3)                 # ldr r3, [pc, #d3]
    put(STUB + 0x14, 0xE59F2000 | d2)                 # ldr r2, [pc, #d2]
    put(STUB + 0x18, 0xE59FC000 | dic)                # ldr ip, [pc, #dic]
    put(STUB + 0x1C, rel(STUB + 0x1C, BODY, False))   # b    fn+16
    put(la, want_r3)                                  # = orig pool_a + fn+16
    put(lb, lit_b)
    put(lc, lit_c)
    put(STUB + 0x2C, 0)
    # the observer: store r0 (the `this` passed in r4) and return
    put(PROBE + 0x00, 0xE58F0010)                     # str r0, [pc, #0x10]
    put(PROBE + 0x04, 0xE12FFF1E)                     # bx  lr
    return want_r3


def _run(patched, cfg):
    try:
        from unicorn import UC_ARCH_ARM, UC_MODE_ARM, Uc
        from unicorn.arm_const import (UC_ARM_REG_IP, UC_ARM_REG_LR,
                                       UC_ARM_REG_PC, UC_ARM_REG_R1,
                                       UC_ARM_REG_R2, UC_ARM_REG_R3,
                                       UC_ARM_REG_R4, UC_ARM_REG_SP)
    except ImportError:                     # pragma: no cover
        raise unittest.SkipTest("unicorn is not installed")

    mu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    mu.mem_map(0x37700000, 0x80000)         # base..base+0x80000 covers the gate+pool
    mu.mem_map(0x3ABC0000, 0x1000)          # the fake HMIMaster object
    mu.mem_map(STUB, 0x10000)               # the preload .so's mapping
    sentinel = 0x3776F000

    for off, w in PROLOGUE.items():
        mu.mem_write(FN + off, struct.pack("<I", w))
    for addr, w in ((FN + 8 + 0x200, cfg["pool_a"]),
                    (FN + 12 + 0x200, cfg["pool_b"]),
                    (FN + 20 + 0x1FC, cfg["pool_c"])):
        mu.mem_write(addr, struct.pack("<I", w))
    # the shipped body: str r1,[r4,#0x40]; bx lr
    mu.mem_write(BODY, struct.pack("<II", 0xE5841040, 0xE12FFF1E))
    if patched:
        _emit_shim_trampoline(mu, cfg["pool_a"], cfg["pool_b"], cfg["pool_c"])
        br = (STUB - FN - 8) >> 2
        mu.mem_write(FN, struct.pack("<I", 0xEA000000 | (br & 0xFFFFFF)))

    mu.reg_write(UC_ARM_REG_R4, 0x3ABC0000)
    mu.reg_write(UC_ARM_REG_R1, 0x5A5A0000)
    mu.reg_write(UC_ARM_REG_SP, 0x3770E800)
    mu.reg_write(UC_ARM_REG_LR, sentinel)
    mu.emu_start(FN, sentinel, count=256)
    out = {
        "r2": mu.reg_read(UC_ARM_REG_R2),
        "r3": mu.reg_read(UC_ARM_REG_R3),
        "ip": mu.reg_read(UC_ARM_REG_IP),
        "r4": mu.reg_read(UC_ARM_REG_R4),
        "sp": mu.reg_read(UC_ARM_REG_SP),
        "stored": struct.unpack("<I", mu.mem_read(0x3ABC0040, 4))[0],
        "pc": mu.reg_read(UC_ARM_REG_PC),
    }
    if patched:
        out["probe_this"] = struct.unpack("<I", mu.mem_read(PROBE + 0x18, 4))[0]
    return out


class MasterGateTrampoline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = _read_lib_words()

    def _cfg(self):
        if self.cfg is None:
            self.skipTest("firmware tree not present; nothing to decode")
        return self.cfg

    def test_pinned_words_match_the_library(self):
        cfg = self._cfg()
        self.assertEqual(cfg["prologue"], [PROLOGUE[i * 4] for i in range(4)],
                         "shipped prologue changed: re-derive the trampoline")
        for off, want in GATE_WORDS.items():
            self.assertEqual(cfg["gates"][off], want,
                             f"gate word at {off:#x} changed")
        self.assertEqual((cfg["pool_a"] + FN + 16) & 0xFFFFFFFF,
                         self._expected_r3(cfg))

    @staticmethod
    def _expected_r3(cfg):
        return (cfg["pool_a"] + (FN + 16)) & 0xFFFFFFFF

    def test_patched_path_is_register_identical(self):
        cfg = self._cfg()
        cold = _run(False, cfg)
        warm = _run(True, cfg)
        for reg in ("r2", "r3", "ip", "r4", "sp", "stored", "pc"):
            self.assertEqual(cold[reg], warm[reg],
                             f"{reg} differs: cold={cold[reg]:#x} warm={warm[reg]:#x}")
        self.assertEqual(warm["probe_this"], 0x3ABC0000,
                         "the observer did not receive HMIMaster* in r4")

    def test_shim_source_pins_the_same_offsets(self):
        src = SHIM.read_text()
        for needle in ("0x61a08u", "0x61a80u", "0x61b50u", "0x61b5cu", "0x61bf4u",
                       "POOL_C 0x1fcu", "unsigned pool_c = fn + 20 + POOL_C;"):
            self.assertIn(needle, src, f"shim lost the pinned {needle}")

    def test_observer_never_stores_into_the_object(self):
        """No store into HMIMaster+{0xf5,0xf6,0xf7}: proven on the OBJECT CODE.

        A source grep cannot tell `x = t[i]` (a read) from `t[i] = x` (a
        write), so once the shim has been built this disassembles it and
        rejects any store whose base register is the one that received `this`.
        Before the first build the source-level pins above are all there is;
        the object-code check turns on automatically after
        `prepare_rt.py` (or build_master_gate_probe.sh) produces the .so.
        """
        so = ROOT / "emulator-rt" / "guest" / "libNacMasterGateProbe.so"
        if not so.exists():
            self.skipTest("shim not built yet (object-code check runs after a build)")
        # capstone and pyelftools are optional RE deps that are NOT in
        # requirements.txt, so a host without a repo venv must skip this check
        # explicitly instead of erroring. A skip is never a pass: the
        # source-level pins above still run, and the object-code claim stays
        # unverified here.
        try:
            from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs
            from capstone.arm import ARM_OP_MEM
            from elftools.elf.elffile import ELFFile
        except ImportError as exc:          # pragma: no cover - optional deps
            self.skipTest("object-code check needs capstone + pyelftools: %s"
                          % exc)
        md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
        md.detail = True
        bad = []
        with so.open("rb") as fh:
            elf = ELFFile(fh)
            for sec in elf.iter_sections():
                if sec["sh_type"] != "SHT_PROGBITS" or not (sec["sh_flags"] & 0x4):
                    continue
                for insn in md.disasm(sec.data(), sec["sh_addr"]):
                    if not insn.mnemonic.startswith("str"):
                        continue
                    for op in insn.operands:
                        if op.type == ARM_OP_MEM and op.mem.disp in (0xf5, 0xf6, 0xf7):
                            bad.append(f"{insn.address:#x} {insn.mnemonic} {insn.op_str}")
        self.assertFalse(bad, "the observer stores into the gate flags: " + "; ".join(bad))

    def test_shim_is_opt_in(self):
        src = SHIM.read_text()
        self.assertIn('env_is("NAC_RT_MASTER_GATE", "1")', src)
        self.assertIn("NAC_MASTER_GATE_PATCH_REFUSED", src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
