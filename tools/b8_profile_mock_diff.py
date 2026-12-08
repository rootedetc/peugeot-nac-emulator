#!/usr/bin/env python3
"""Static behaviour diff for the two ProfileManagement stub builds (B8 det).

Package ``zeron/fleet-b8-det``. Offline only: it links the *previous* revision of
``nac_profile_mock.c`` from git and the working copy with the same guest
toolchain flags (``emulator-rt/guest-src/build_profile_mock.sh --check`` does the
working copy), then compares the two ARM32 ``.text`` bodies at the level the
stock schedule is visible: the ``cmp`` immediates.

Why this exists: the deterministic delivery is a RUNTIME knob
(``NAC_PROFILE_DET=1``), so the default lane must keep the 2026-12 schedule. The
tracked guest binary is NOT reproducible from today's ``tools/zig`` (it was
committed with an older toolchain of the same 0.14 / glibc-2.18 lineage: same
sizes for the shared .rodata strings, +8 insns throughout .text), so byte
equality cannot be claimed. What CAN be claimed and is checked here:

  * the stock schedule's constants in the OLD build are ``#0xd`` (13 ticks) and
    ``#0x2c`` (44 ticks) - the *compiler* subtracts 1 from each ``ticks >= N``
    test; the source constants 15/45 are the ones the simulation uses, and the
    build script's marker guard keeps them;
  * the NEW build still contains both constants (the stock branch is intact),
    plus the deterministic branch's own states;
  * the new code is reachable from the same single constructor, which requests
    the same two names and nothing else (checked on the source by the unit
    tests, and on the binary by the dynsym/rodata checks below).

Exit 0 = the report printed, nothing asserted that is not measured. This is a
DIFF REPORT, not a pass/fail gate: `tests/test_profile_mock_det.py` is the gate.
"""
from __future__ import annotations

import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_profile_mock.c"
ZIG = ROOT / "tools/zig/zig"
FW = ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
TMP = Path("/tmp/nac-profile-mock-diff")

# The revision the treatment is compared AGAINST: the last source before B8
# det landed. It must NOT be `HEAD:` - on this branch HEAD *is* the change, so
# `git show HEAD:...` makes "old" and "new" the same file and the report says
# nothing (that bug shipped once; tests/test_b8_det_forwarding.py pins this).
# Override with B8_DET_DIFF_BASE when the file changes again.
DEFAULT_BASE = "31a7f19d"


def diff_base() -> str:
    return os.environ.get("B8_DET_DIFF_BASE") or DEFAULT_BASE

CMP = {
    # instruction bits 27..26 = 00, 25 = 1, 24..21 = 1010 (CMP imm -> ALU with S,
    # opcode 1010, Rn = 0) : 0x0350_0000 | (Rn<<16==0) | imm12
}


def build(text: bytes, tag: str) -> Path | None:
    """Assemble+link one revision with the same flags as the guest build."""
    try:
        import capstone  # noqa: F401
    except ImportError:
        print("SKIP: capstone missing (run with the repo venv: .venv/bin/python)")
        return None
    TMP.mkdir(parents=True, exist_ok=True)
    c = TMP / (tag + ".c")
    c.write_bytes(text)
    o, so = TMP / (tag + ".o"), TMP / (tag + ".so")
    env = {"ZIG_CACHE_DIR": "/tmp/zig-cache", "ZIG_GLOBAL_CACHE_DIR": "/tmp/zig-global-cache",
           "TMPDIR": "/tmp", "PATH": "/usr/bin:/bin"}
    r = subprocess.run([str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
                        "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
                        "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
                        "-fPIC", "-c", "-o", str(o), str(c)],
                       capture_output=True, text=True, env=env)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        return None
    r = subprocess.run([str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
                        "--hash-style=both", "--allow-shlib-undefined", "-o", str(so),
                        str(o), str(FW / "usr/lib/libdbus-1.so.3"),
                        str(FW / "lib/libc.so.6")], capture_output=True, text=True, env=env)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        return None
    return so


def sections(blob: bytes) -> dict:
    e_shoff = struct.unpack_from("<I", blob, 0x20)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", blob, 0x2E)
    shstr = struct.unpack_from("<I", blob, e_shoff + e_shstrndx * e_shentsize + 16)[0]
    out = {}
    for i in range(e_shnum):
        o = e_shoff + i * e_shentsize
        name, _typ, _flags, addr, off, size = struct.unpack_from("<IIIIII", blob, o)
        nm = blob[shstr + name:blob.index(b"\0", shstr + name)].decode()
        out[nm] = (addr, off, size)
    return out


def disasm(path: Path):
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
    blob = path.read_bytes()
    secs = sections(blob)
    addr, off, size = secs[".text"]
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    return list(md.disasm(blob[off:off + size], addr)), secs, blob


def exported(blob: bytes):
    """Names in .dynsym: a stub must export nothing of its own."""
    secs = sections(blob)
    addr, off, size = secs[".dynsym"]
    strtab = secs[".dynstr"]
    names = []
    for i in range(0, size, 16):
        st_name = struct.unpack_from("<I", blob, off + i)[0]
        if st_name:
            s = blob[strtab[1] + st_name:blob.index(b"\0", strtab[1] + st_name)]
            names.append(s.decode("latin-1"))
    return sorted(set(names))


def report(tag: str, path: Path) -> dict:
    ins, secs, blob = disasm(path)
    cmps = sorted({x.op_str.split(",")[-1].strip() for x in ins if x.mnemonic == "cmp"})
    calls = [x for x in ins if x.mnemonic in ("bl", "blx")]
    strings = sorted({s for s in (b"NAC_PROFILE_DET", b"NAC_PROFILE_MOCK_EDGES",
                                  b"NAC_MOCK_PROFILE_NOTIFY", b"notifyClient",
                                  b"com.ovip.afw.ProfileManagement",
                                  b"com.ovip.afw.ProfileManagementService")
                      if s in blob})
    print(f"== {tag}  ({path})")
    print(f"   .text bytes={secs['.text'][2]}  insns={len(ins)}  calls={len(calls)}")
    print(f"   cmp immediates: {cmps}")
    print(f"   strings present: {[s.decode() for s in strings]}")
    print(f"   dynsym exports: {exported(blob)}")
    return {"cmps": cmps, "strings": strings, "insns": len(ins)}


def main() -> int:
    base = diff_base()
    old_src = subprocess.run(["git", "show", base + ":emulator-rt/guest-src/nac_profile_mock.c"],
                             cwd=ROOT, capture_output=True, text=True)
    if old_src.returncode != 0:
        print(f"cannot read {base}:emulator-rt/guest-src/nac_profile_mock.c: "
              f"{old_src.stderr.strip()}", file=sys.stderr)
        return 2
    if "NAC_PROFILE_DET" in old_src.stdout:
        print(f"base {base} already contains the treatment: the diff would compare "
              "the change with itself. Set B8_DET_DIFF_BASE to the pre-change "
              "revision.", file=sys.stderr)
        return 2
    old_path = build(old_src.stdout.encode(), "old")
    new_path = build(SRC.read_bytes(), "new")
    if not old_path or not new_path:
        return 2
    old, new = report(f"old ({base})", old_path), report("new", new_path)
    print()
    # The stock schedule is `ticks >= 15` / `ticks >= 45`; the compiler emits the
    # pre-decremented constants. Both builds must carry them (the old one proves
    # the mapping, the new one proves the branch survived).
    verdict = 0
    for tag, r in (("old", old), ("new", new)):
        ok = "#0xd" in r["cmps"] and "#0x2c" in r["cmps"]
        verdict |= 0 if ok else 4
        print(f"{tag}: stock constants #0xd/#0x2c present: {ok}")
    old_det = b"NAC_PROFILE_DET" in old["strings"]
    new_det = b"NAC_PROFILE_DET" in new["strings"]
    # the control build must NOT carry the knob; the treatment must
    verdict |= 0 if (not old_det and new_det) else 4
    print(f"old has det marker: {old_det} (must be False)  new has det marker: {new_det}")
    print(f"\nVERDICT: {'PASS' if verdict == 0 else 'FAIL'} "
          "(stock branch intact in both, knob only in the new build)")
    print("NOTE: byte equality with the committed guest binary is NOT claimed: "
          "today's tools/zig compiles the same-old source 8 instructions larger "
          "(toolchain drift), so the only sound statement is 'same source "
          "behaviour + the new opt-in branch, in the same single constructor'.")
    return verdict


if __name__ == "__main__":
    sys.exit(main())
