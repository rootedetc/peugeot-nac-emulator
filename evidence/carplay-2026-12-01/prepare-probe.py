#!/usr/bin/env python3
"""Create the B6 probe copy of the shipped CarPlayAL (f3-carplay-b6).

The shipped library refuses to start the CarPlay application at its FIRST line
of event handling: ``CCarPlayApplication::onStartApplication()`` calls
``CCarPlayDiagnosis::isCarPlayAvailable()`` and, when it returns false, prints

    CPAL_Main :: onStartApplication CarPlay session is not enabled

and calls ``HmiAfwkBase::emitStopApplication()`` before any UI exists (see
decomp/libCarPlayAL.c "onStartApplication" @37d49ca8 and
"isCarPlayAvailable" @37d831bc).

For the second evidence window we answer the question "is anything besides that
gate broken?" by neutralising exactly that gate: in
``isCarPlayAvailable`` the return value is loaded from ``this+8`` at
0x37d832c4 (``ldrb r0,[r0,#0x14]``) and the routine returns it at
0x37d832e4 (``ldrb r0,[r8,#8]``). The two "not available" debug strings are
selected from that same field, so the copy patches the LOAD at 0x37d832c4 to
``mov r0,#1`` - the log line then names the alternative the shipped code would
have taken had the gate passed.

This is a probe of the EMBEDDED CODE PATH, not a configuration change:
``true`` is not a hardware answer, no SSW/telecoding value is written anywhere,
and nothing is installed. The probe copy is written once to the extracted
rootfs mirror (inside emulator-rt/images, which is gitignored build output), is
never used as a boot image, and is bind-mounted over the shipped path inside
the guest's RAM overlay only (see f3-combined-boot.sh). The shipped file and
every firmware/NAND/eMMC/SWL artifact stay byte-identical; both sha256 values
are printed here and stored next to the evidence.

Usage:
    python3 evidence/carplay-2026-12-01/prepare-probe.py [--check]

Exit status 0 = probe copy present and exactly one 8-byte site differs.
"""
from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0'
DST = ROOT / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/Conn/libCarPlayAL.so.1.probe'
SHA_FILE = ROOT / 'evidence/carplay-2026-12-01/f3-probe-sha256.txt'

# vaddr -> file offset is identity for this ELF (PT_LOAD[0] vaddr 0x37d00000,
# offset 0); the constant below is the file offset of the instruction.
SITE_OFF = 0x37d832c4 - 0x37d00000
SITE_VA = 0x37d832c4
BEFORE = struct.pack('<II', 0xe59d0004, 0xe5d01014)  # ldr r0,[sp,#4] ; ldrb r1,[r0,#0x14]
AFTER = struct.pack('<II', 0xe3a00001, 0xe1a00000)   # mov r0,#1      ; mov r0,r0


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main(argv: list[str]) -> int:
    check = '--check' in argv
    if not SRC.is_file():
        raise SystemExit(f'missing shipped library: {SRC}')
    original = SRC.read_bytes()
    if original[SITE_OFF:SITE_OFF + 8] != BEFORE:
        raise SystemExit(f'unexpected bytes at 0x{SITE_VA:x}: '
                         f'{original[SITE_OFF:SITE_OFF + 8].hex()} (want {BEFORE.hex()})')
    probe = bytearray(original)
    probe[SITE_OFF:SITE_OFF + 8] = AFTER
    probe = bytes(probe)
    if check:
        if not DST.is_file():
            raise SystemExit(f'probe copy missing: {DST}')
        if DST.read_bytes() != probe:
            raise SystemExit('probe copy differs from the deterministic rebuild')
    else:
        DST.write_bytes(probe)
        print(f'probe copy written: {DST.relative_to(ROOT)}')
    lines = [
        f'shipped {SRC.relative_to(ROOT)} sha256={sha(original)}',
        f'probe   {DST.relative_to(ROOT)} sha256={sha(probe)}',
        f'site    0x{SITE_VA:x} file_off=0x{SITE_OFF:x} '
        f'before={BEFORE.hex()} after={AFTER.hex()}',
        'meaning ldr r0,[sp,#4]; ldrb r1,[r0,#0x14]  ->  mov r0,#1; mov r0,r0 '
        '(isCarPlayAvailable() returns true)',
        'scope   one 8-byte window; every other byte identical '
        f'({sum(a != b for a, b in zip(original, probe))} bytes differ)',
        'honesty vehicle_tested=false installable=false; no firmware image written',
    ]
    SHA_FILE.parent.mkdir(parents=True, exist_ok=True)
    SHA_FILE.write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
