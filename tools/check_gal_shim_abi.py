#!/usr/bin/env python3
"""Static ABI check for the software libGAL shim (offline, no QEMU).

The shipped output plugin libwlxs-viv-output.so imports exactly 32 libGAL
symbols (full verified list: notes/re/winston-fbdev-design-2026-12-12.md
§2.4). The separately delivered nac_gal_soft2d.c must export every one of
them or winston's runtime dlopen/dlsym of libGAL fails. This checker parses
the dynsym of the built libGAL.so with tools/re_elf.py (no external deps)
and reports missing / extra gco* symbols.

  python3 tools/check_gal_shim_abi.py emulator-rt/guest/libGAL.so
  python3 tools/check_gal_shim_abi.py libGAL.so \
      --plugin <rootfs>/usr/lib/libwlxs-viv-output.so

With --plugin the required set is taken from the plugin's own undefined
gco* imports (the authoritative source) and cross-checked against the
pinned 32-symbol list below; a mismatch is reported as evidence drift, not
silently ignored.

Exit 0 = the shim satisfies the surface; exit 1 = missing symbols or
parse failure. Static only: reads ELF files, never runs or flashes anything.
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import re_elf  # noqa: E402

# Pinned from libwlxs-viv-output.so .dynsym (winston-fbdev-design
# 2026-12-12 §2.4, artifact sha256 27bbda47…0b221).
REQUIRED_32 = frozenset({
    'gco2D_Blit', 'gco2D_DisableAlphaBlend', 'gco2D_EnableAlphaBlendAdvanced',
    'gco2D_FilterBlitEx2', 'gco2D_Flush', 'gco2D_SetClipping',
    'gco2D_SetGenericSource', 'gco2D_SetPixelMultiplyModeAdvanced',
    'gco2D_SetSource', 'gco2D_SetSourceGlobalColorAdvanced', 'gco2D_SetTarget',
    'gcoHAL_Commit', 'gcoHAL_Get2DEngine',
    'gcoOS_DeviceControl', 'gcoOS_InitLocalDisplayInfo',
    'gcoSURF_Construct', 'gcoSURF_ConstructWrapper', 'gcoSURF_CopyPixels',
    'gcoSURF_Destroy', 'gcoSURF_GetAlignedSize', 'gcoSURF_GetColorType',
    'gcoSURF_GetFormat', 'gcoSURF_GetSize', 'gcoSURF_GetTiling',
    'gcoSURF_Lock', 'gcoSURF_MapUserSurface', 'gcoSURF_QueryFormat',
    'gcoSURF_ReferenceSurface', 'gcoSURF_SetBuffer', 'gcoSURF_SetColorType',
    'gcoSURF_SetWindow', 'gcoSURF_Unlock',
})

DEFAULT_PLUGIN = (ROOT / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/'
                  'ubifs-root/usr/lib/libwlxs-viv-output.so')


def dynsyms(path: Path) -> list[dict]:
    data = re_elf.load(str(path))
    if len(data) < 20 or data[:4] != b'\x7fELF':
        raise SystemExit(f'{path}: not an ELF file')
    header = re_elf.ehdr(data)
    secs = re_elf.sections(data, header)
    dynsym = next((s for s in secs if s['type'] == 11), None)
    if dynsym is None:
        raise SystemExit(f'{path}: no dynsym section')
    dynstr = secs[dynsym['link']]
    strtab = data[dynstr['off']:dynstr['off'] + dynstr['size']]
    out = []
    for i in range(dynsym['size'] // 16):
        st_name, st_value, _st_size, _st_info, _st_other, st_shndx = \
            struct.unpack_from(header['end'] + 'IIIBBH',
                               data, dynsym['off'] + i * 16)
        end = strtab.find(b'\0', st_name)
        name = strtab[st_name:end].decode('latin-1')
        out.append({'name': name, 'value': st_value, 'shndx': st_shndx})
    return out


def defined_symbols(path: Path) -> set[str]:
    return {s['name'] for s in dynsyms(path)
            if s['name'] and s['shndx'] != 0}


def undefined_symbols(path: Path) -> set[str]:
    return {s['name'] for s in dynsyms(path)
            if s['name'] and s['shndx'] == 0}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('libgal', type=Path, help='the built libGAL.so to check')
    ap.add_argument('--plugin', type=Path, default=None,
                    help='shipped libwlxs-viv-output.so: derive the required '
                         'set from its undefined gco* imports (default: the '
                         'rootfs copy when the firmware tree is present)')
    args = ap.parse_args()

    if not args.libgal.is_file():
        raise SystemExit(f'{args.libgal}: missing (build it first with '
                         'emulator-rt/guest-src/build_gal_soft2d.sh)')

    required = set(REQUIRED_32)
    plugin = args.plugin if args.plugin is not None else (
        DEFAULT_PLUGIN if DEFAULT_PLUGIN.is_file() else None)
    if plugin is not None and plugin.is_file():
        plugin_und = {n for n in undefined_symbols(plugin) if n.startswith('gco')}
        print(f'plugin={plugin}')
        print(f'plugin_gco_imports n={len(plugin_und)}')
        if plugin_und != REQUIRED_32:
            print('EVIDENCE DRIFT: plugin imports differ from the pinned '
                  '32-symbol list:')
            for name in sorted(plugin_und - REQUIRED_32):
                print(f'  plugin-only: {name}')
            for name in sorted(REQUIRED_32 - plugin_und):
                print(f'  pinned-only: {name}')
        required = plugin_und
    else:
        print(f'plugin=absent (using the pinned {len(REQUIRED_32)}-symbol list)')

    exported = defined_symbols(args.libgal)
    gco_exported = {n for n in exported if n.startswith('gco')}
    missing = sorted(required - exported)
    print(f'shim={args.libgal} gco_exports n={len(gco_exported)} '
          f'required n={len(required)}')

    if missing:
        print('NAC_GAL_ABI_CHECK verdict=fail missing=' + ','.join(missing))
        return 1
    print('NAC_GAL_ABI_CHECK verdict=pass symbols=%d' % len(required))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
