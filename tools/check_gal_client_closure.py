#!/usr/bin/env python3
"""Check a stock client's libGAL dependency closure against a libGAL build.

Isolates the stock HMI `status=127` under the software libGAL shim (offline,
no QEMU): the global libGAL bind replaces the vendor lib for EVERY process,
so the HMI's EGL/GLES stack (libEGL.so.1 -> libGAL.so, libGLESv2.so.2 ->
libGAL.so + libVSC.so, libVSC.so -> libGAL.so) resolves its gco* imports
against the shim. The shim implements the 32-symbol 2D surface of
libwlxs-viv-output.so; the EGL/GLES closure imports 319 distinct gco*
symbols. The first unresolved lazy call exits via the glibc loader fatal
path — `code=exited, status=127` with `symbol lookup error: <lib>:
undefined symbol: <gco...>` on the unit's stderr (journal-only unless the
opt-in NAC_STOCK_GAL_DIAG=1 drop-in mirrors it to the console).

  python3 tools/check_gal_client_closure.py                 # defaults below
  python3 tools/check_gal_client_closure.py --libgal <libGAL.so> --strict

Exit 0 = every gco* import of the closure is provided; exit 1 = missing
symbols (with --strict; default prints and exits 0 for reporting).

Read-only: parses ELF files from the rootfs; never runs the guest.
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import re_elf  # noqa: E402

DEFAULT_ROOT = (ROOT / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root')
DEFAULT_CLIENT = DEFAULT_ROOT / ('usr/bin/ovip/HMIInternalApplication/'
                                 'HMIInternalApplication')
DEFAULT_SHIM = ROOT / 'emulator-rt/guest/libGAL.so'
DEFAULT_VENDOR = DEFAULT_ROOT / 'usr/lib/libGAL.so'

SEARCH_DIRS = ('usr/lib', 'lib', 'usr/lib/ovip/AppFwk/Core',
               'usr/lib/ovip/UIFramework', 'usr/lib/ovip/AppFwk/Domains',
               'usr/lib/qt5/plugins/platforms',
               'usr/bin/ovip/HMIInternalApplication')


def elf_dynamic(path: Path):
    data = re_elf.load(str(path))
    h = re_elf.ehdr(data)
    secs = re_elf.sections(data, h)
    dynsym = next((s for s in secs if s['type'] == 11), None)
    needed, undef = [], set()
    if dynsym:
        strsec = secs[dynsym['link']]
        st = data[strsec['off']:strsec['off'] + strsec['size']]
        for i in range(dynsym['size'] // 16):
            nm, _val, _sz, _info, _oth, shndx = struct.unpack_from(
                h['end'] + 'IIIBBH', data, dynsym['off'] + i * 16)
            e = st.find(b'\0', nm)
            name = st[nm:e].decode('latin-1')
            if not name:
                continue
            if shndx == 0:
                undef.add(name)
        for s in secs:
            if s['type'] == 6:
                ds = data[secs[s['link']]['off']:][:secs[s['link']]['size']]
                for i in range(s['size'] // 8):
                    tag, val = struct.unpack_from(h['end'] + 'iI', data,
                                                  s['off'] + i * 8)
                    if tag == 1:
                        e = ds.find(b'\0', val)
                        needed.append(ds[val:e].decode('latin-1'))
                    elif tag == 0:
                        break
                break
    return data, h, secs, needed, undef


def resolve(root: Path, soname: str):
    for d in SEARCH_DIRS:
        p = root / d / soname
        if p.exists():
            return p
    return None


def closure(client: Path, root: Path):
    seen: dict[str, tuple[list, set]] = {}
    queue = [client]
    while queue:
        p = queue.pop(0)
        real = p.resolve()
        key = str(real)
        if key in seen:
            continue
        data, h, secs, needed, undef = elf_dynamic(real)
        seen[key] = (needed, undef)
        for soname in needed:
            r = resolve(root, soname)
            if r is not None:
                queue.append(r)
    return seen


def libgal_exports(path: Path) -> set:
    data, h, secs, _needed, undef = elf_dynamic(path)
    dynsym = next((s for s in secs if s['type'] == 11), None)
    strsec = secs[dynsym['link']]
    st = data[strsec['off']:strsec['off'] + strsec['size']]
    out = set()
    for i in range(dynsym['size'] // 16):
        nm, _val, _sz, _info, _oth, shndx = struct.unpack_from(
            h['end'] + 'IIIBBH', data, dynsym['off'] + i * 16)
        e = st.find(b'\0', nm)
        name = st[nm:e].decode('latin-1')
        if name and shndx != 0:
            out.add(name)
    return out


def first_call_candidates(client: Path, root: Path, missing: set) -> list:
    """gco* calls reachable from eglGetDisplay (DFS encounter order).

    Encounter order approximates the execution path along the first branch
    of each function; the runtime-first call is confirmed by the
    NAC_STOCK_GAL_DIAG=1 console line, not by this heuristic.
    """
    egl = resolve(root, 'libEGL.so.1')
    if egl is None:
        return []
    data, h, secs, _needed, _undef = elf_dynamic(egl)
    dynsym = next((s for s in secs if s['type'] == 11), None)
    strsec = secs[dynsym['link']]
    st = data[strsec['off']:strsec['off'] + strsec['size']]

    def syms():
        for i in range(dynsym['size'] // 16):
            nm, val, _sz, info, _oth, shndx = struct.unpack_from(
                h['end'] + 'IIIBBH', data, dynsym['off'] + i * 16)
            e = st.find(b'\0', nm)
            yield st[nm:e].decode('latin-1'), val, shndx, info & 0xf

    relplt = next((s for s in secs if s['name'] == '.rel.plt'), None)
    got2sym = {}
    if relplt:
        for i in range(relplt['size'] // 8):
            off, info = struct.unpack_from(h['end'] + 'II', data,
                                           relplt['off'] + i * 8)
            if info & 0xff == 22:  # R_ARM_JUMP_SLOT
                nm = struct.unpack_from(h['end'] + 'I', data,
                                        dynsym['off'] + (info >> 8) * 16)[0]
                e = st.find(b'\0', nm)
                got2sym[off] = st[nm:e].decode('latin-1')

    def va2off(va):
        return re_elf.va2off(data, h, secs, va)

    def arm_imm(word):
        rot = (word >> 8) & 0xf
        val = word & 0xff
        return ((val >> (2 * rot)) | (val << (32 - 2 * rot))) & 0xffffffff \
            if rot else val

    plt = next((s for s in secs if s['name'] == '.plt'), None)
    if plt is None:
        return []
    plt_lo, plt_hi = plt['addr'] + 20, plt['addr'] + plt['size']
    plt_map = {}
    for entry in range(plt_lo, plt_hi, 12):
        off = va2off(entry)
        if off is None:
            continue
        w0, w1, w2 = struct.unpack_from('<III', data, off)
        if (w0 & 0x0fff0000) != 0x028f0000 or (w1 & 0x0fff0000) != 0x028c0000:
            continue
        got = entry + 8 + arm_imm(w0) + arm_imm(w1) + (w2 & 0xfff)
        if got in got2sym:
            plt_map[entry] = got2sym[got]

    funcs = {val: name for name, val, shndx, k in syms()
             if shndx and k == 2 and val}
    start = next((val for name, val, shndx, _k in syms()
                  if name == 'eglGetDisplay' and shndx), None)
    if start is None:
        return []
    seen = set()
    order = []

    def walk(addr, depth):
        if depth > 6 or addr in seen:
            return
        seen.add(addr)
        off = va2off(addr)
        if off is None:
            return
        for k in range(120):
            w = struct.unpack_from('<I', data, off + 4 * k)[0]
            if (w & 0x0f000000) == 0x0b000000:  # BL
                imm = w & 0x00ffffff
                if imm & 0x800000:
                    imm -= 0x1000000
                target = addr + 8 + 4 * imm
                if plt_lo <= target < plt_hi:
                    s = plt_map.get(target)
                    if s and s not in order:
                        order.append(s)
                elif target in funcs:
                    walk(target, depth + 1)
            elif w == 0xe12fff1e:  # bx lr
                break

    walk(start, 0)
    return [s for s in order if s in missing]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--client', type=Path, default=DEFAULT_CLIENT)
    ap.add_argument('--root', type=Path, default=DEFAULT_ROOT)
    ap.add_argument('--libgal', type=Path, default=None,
                    help='the libGAL to resolve against (default: the built '
                         'shim if present, else the vendor lib)')
    ap.add_argument('--strict', action='store_true',
                    help='exit 1 when symbols are missing')
    args = ap.parse_args()

    if not args.client.exists():
        raise SystemExit(f'client missing: {args.client}')
    libgal = args.libgal or (DEFAULT_SHIM if DEFAULT_SHIM.exists()
                             else DEFAULT_VENDOR)
    if not libgal.exists():
        raise SystemExit(f'--libgal missing: {libgal}')

    seen = closure(args.client, args.root)
    gco_by_lib = {Path(k).name: sorted(u for u in u if u.startswith('gco'))
                  for k, (_n, u) in seen.items()}
    gco_by_lib = {k: v for k, v in gco_by_lib.items() if v}
    all_gco = set().union(*gco_by_lib.values()) if gco_by_lib else set()
    # Scope-accurate resolution: a gco* import is satisfied if ANY library in
    # the closure exports it (e.g. the gcoWL_* glue lives in
    # libwayland-viv.so.0, not libGAL — winston-fbdev-design §2.5). The
    # closure's own libGAL.so member is REPLACED by --libgal (that is the
    # slot the global bind substitutes), so the vendor lib's exports never
    # mask what the shim is missing.
    exports = set()
    for k, (_n, u) in seen.items():
        if Path(k).name == 'libGAL.so':
            continue
        exports |= libgal_exports(Path(k))
    exports |= libgal_exports(libgal)
    missing = sorted(all_gco - exports)

    print(f'client={args.client.name} closure={len(seen)} libs '
          f'gco_imports={len(all_gco)} (from {len(gco_by_lib)} libs) '
          f'libgal={libgal.name} scope_exports={len(exports)}')
    for lib, g in sorted(gco_by_lib.items()):
        print(f'  {lib}: {len(g)} gco imports')
    candidates = first_call_candidates(args.client, args.root, set(missing))
    if missing:
        print(f'NAC_GAL_CLOSURE verdict=missing missing={len(missing)}')
        for name in candidates:
            print(f'  first-call candidate: {name}')
        out = ROOT / 'emulator-rt/build/gal-closure-missing.txt'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text('\n'.join(missing) + '\n')
        print(f'  full list: {out.relative_to(ROOT)}')
        return 1 if args.strict else 0
    print('NAC_GAL_CLOSURE verdict=complete')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
