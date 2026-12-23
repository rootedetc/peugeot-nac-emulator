#!/usr/bin/env python3
"""Build a RAM-only cpio.gz display-payload overlay when the base initrd
rt-stock-full.cpio.gz was built without --with-display.

Why:
  run-native-qemu.sh --stock-os with NAC_STOCK_GAL_SHIM=1 stages
  zz-mesa-wayland.conf on Qt5 Wayland client units (LD_LIBRARY_PATH=/tmp/nac-mesa-client,
  LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri). When rt-stock-full.cpio.gz was built
  without --with-display, stage.sh logs NAC_FULLOS_STAGE_DISPLAY payload=0
  reason=no-payload, prepare.sh cannot extract the stock data tarballs, the HMI
  renders black and Qt5 Wayland clients crash (SIGSEGV in availableSize() /
  Vivante libEGL).

  This packer checks whether a base initrd already carries the complete display
  payload (nac-full/with-display + nac/mesa + nac/assets) and otherwise packs
  the exact same members stock_full_boot.py --with-display does:
    * the Mesa runtime libraries gal-bind.sh links into /tmp/nac-mesa-client
      plus swrast_dri.so;
    * the /nac/assets data tree (readwrite-data.tar.gz, ui-app-data-resource.tar.gz,
      the WHD/Pixel artwork) with the bulky media fixtures skipped;
    * the /nac helper files (datetimedisp-seed.sh, libNacPclSeed.so,
      libNacAfwInit.so, libNacX11Grab.so, libEmpty.so).
  RAM-only; no shipped firmware bytes are modified.
"""
from __future__ import annotations

import argparse
import fnmatch
import gzip
import os
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Must stay in sync with emulator-rt/guest/stock-overlay/gal-shim/gal-bind.sh.
MESA_LIB_PATTERNS = (
    'libEGL.so*',
    'libGLESv2.so*',
    'libglapi.so*',
    'libgbm.so*',
    'libdrm*.so*',
    'libLLVM-3.8.so*',
    'libstdc++.so*',
    'libgcc_s.so*',
    'libX11-xcb.so*',
    'libX11.so*',
    'libXau.so*',
    'libXdmcp.so*',
    'libxcb*.so*',
    'libxshmfence.so*',
    'libbsd.so*',
    'libedit.so*',
    'libelf*.so*',
    'libexpat.so*',
    'libffi.so*',
    'libsensors.so*',
    'libtinfo.so*',
    'libz.so*',
)

# Asset subtrees the stock UI never needs (large media fixtures; parity with
# tools/stock_full_boot.py build_image --with-display).
ASSET_SKIP = ('media-cas', 'media-jukebox', 'media-jukebox-alt')

# /nac helpers packed by build_image --with-display.
DISPLAY_HELPERS = (
    'datetimedisp-seed.sh',
    'libNacPclSeed.so',
    'libNacAfwInit.so',
    'libNacX11Grab.so',
    'libEmpty.so',
)

# The complete payload a --with-display base carries. A base missing any of
# these cannot render the stock HMI (readwrite-data/ui-app-data supply the QML
# and datastore trees; swrast supplies EGL/GLES).
REQUIRED_BASE_MEMBERS = (
    'nac-full/with-display',
    'nac/mesa/dri/swrast_dri.so',
    'nac/assets/readwrite-data.tar.gz',
    'nac/assets/ui-app-data-resource.tar.gz',
)


def _iter_cpio_names(raw: bytes):
    pos = 0
    n = len(raw)
    while pos + 110 <= n:
        if raw[pos:pos + 6] != b'070701':
            pos += 1
            continue
        nsize = int(raw[pos + 94:pos + 102], 16)
        fsize = int(raw[pos + 54:pos + 62], 16)
        name_end = pos + 110 + nsize
        if name_end > n:
            break
        name = raw[pos + 110:name_end - 1].decode('utf-8', 'replace').lstrip('./')
        yield name
        pos = (name_end + 3) & ~3
        pos = (pos + fsize + 3) & ~3


def base_has_mesa_display(base: Path) -> bool:
    """Return True iff base initramfs already contains the display payload."""
    if not base.is_file():
        return False
    raw = gzip.decompress(base.read_bytes())
    needed = set(REQUIRED_BASE_MEMBERS)
    for name in _iter_cpio_names(raw):
        if name in needed:
            needed.discard(name)
            if not needed:
                return True
    return False


def _resolve_guest_root(assets: Path | None = None) -> Path | None:
    """Locate emulator-rt/guest (assets + helper blobs) under ROOT or assets."""
    candidates: list[Path] = [ROOT / 'emulator-rt/guest']
    env_assets = os.environ.get('NAC_ASSETS')
    if env_assets:
        candidates.append(Path(env_assets) / 'emulator-rt/guest')
    if assets is not None:
        candidates.append(assets / 'emulator-rt/guest')
    for cand in candidates:
        if (cand / 'assets/readwrite-data.tar.gz').is_file():
            return cand
    return None


def resolve_mesa_root(assets: Path | None = None) -> Path | None:
    """Locate emulator-rt/guest/mesa under assets, NAC_ASSETS, or ROOT."""
    candidates: list[Path] = []
    if assets is not None:
        candidates.append(assets / 'emulator-rt/guest/mesa')
    env_assets = os.environ.get('NAC_ASSETS')
    if env_assets:
        candidates.append(Path(env_assets) / 'emulator-rt/guest/mesa')
    candidates.append(ROOT / 'emulator-rt/guest/mesa')
    for cand in candidates:
        if (cand / 'dri/swrast_dri.so').is_file() and (cand / 'lib').is_dir():
            return cand
    return None


def _cpio_entry(name: str, mode: int, data: bytes, ino: int) -> bytes:
    name_b = name.encode('utf-8') + b'\x00'
    hdr = (
        f'070701'
        f'{ino:08x}'
        f'{mode:08x}'
        f'{0:08x}{0:08x}'
        f'{1:08x}{0:08x}'
        f'{len(data):08x}'
        f'{0:08x}{0:08x}{0:08x}{0:08x}'
        f'{len(name_b):08x}'
        f'{0:08x}'
    ).encode('ascii')
    out = bytearray(hdr + name_b)
    while len(out) % 4:
        out.append(0)
    out.extend(data)
    while len(out) % 4:
        out.append(0)
    return bytes(out)


def _matches_mesa_lib(name: str) -> bool:
    return any(fnmatch.fnmatch(name, pat) for pat in MESA_LIB_PATTERNS)


def _add_tree(buf: bytearray, src: Path, dest: str, ino: int,
              skip: tuple[str, ...] = ()) -> tuple[int, int]:
    """Add a directory tree to `buf`; return (next ino, file count)."""
    count = 0
    buf.extend(_cpio_entry(dest, 0o040755, b'', ino))
    ino += 1
    for entry in sorted(src.iterdir(), key=lambda p: p.name):
        if entry.name in skip or entry.name.startswith('._') or entry.name in ('.DS_Store', '__pycache__'):
            continue
        child = f'{dest}/{entry.name}'
        info = entry.lstat()
        if stat.S_ISLNK(info.st_mode):
            buf.extend(_cpio_entry(child, 0o120777,
                                   os.readlink(entry).encode('utf-8'), ino))
            ino += 1
            count += 1
        elif stat.S_ISDIR(info.st_mode):
            ino, sub = _add_tree(buf, entry, child, ino, skip)
            count += sub
        elif stat.S_ISREG(info.st_mode):
            mode = 0o100755 if (info.st_mode & 0o111) else 0o100644
            buf.extend(_cpio_entry(child, mode, entry.read_bytes(), ino))
            ino += 1
            count += 1
    return ino, count


def build_mesa_display_overlay(mesa_root: Path, out: Path,
                               guest_root: Path | None = None) -> dict[str, int | str]:
    """Pack the complete --with-display /nac payload into a cpio.gz overlay."""
    dri_src = mesa_root / 'dri/swrast_dri.so'
    lib_dir = mesa_root / 'lib'
    if not dri_src.is_file() or not lib_dir.is_dir():
        raise FileNotFoundError(f'Mesa display payload incomplete under {mesa_root}')
    if guest_root is None:
        guest_root = _resolve_guest_root()
    assets_dir = guest_root / 'assets' if guest_root is not None else None
    if assets_dir is None or not (assets_dir / 'readwrite-data.tar.gz').is_file():
        raise FileNotFoundError(
            'display payload assets missing (emulator-rt/guest/assets)')
    for helper in DISPLAY_HELPERS:
        if not (guest_root / helper).is_file():
            raise FileNotFoundError(
                f'display payload helper missing: {guest_root / helper}')

    buf = bytearray()
    ino = 1
    for d in ('nac-full', 'nac', 'nac/mesa', 'nac/mesa/dri', 'nac/mesa/lib'):
        buf.extend(_cpio_entry(d, 0o040755, b'', ino))
        ino += 1

    buf.extend(_cpio_entry('nac-full/with-display', 0o100644, b'1\n', ino))
    ino += 1

    buf.extend(_cpio_entry('nac/mesa/dri/swrast_dri.so', 0o100755, dri_src.read_bytes(), ino))
    ino += 1

    lib_count = 0
    for entry in sorted(lib_dir.iterdir(), key=lambda p: p.name):
        if not _matches_mesa_lib(entry.name):
            continue
        member = f'nac/mesa/lib/{entry.name}'
        if entry.is_symlink():
            target = os.readlink(entry).encode('utf-8')
            buf.extend(_cpio_entry(member, 0o120777, target, ino))
        elif entry.is_file():
            buf.extend(_cpio_entry(member, 0o100755, entry.read_bytes(), ino))
        else:
            continue
        ino += 1
        lib_count += 1

    ino, asset_count = _add_tree(buf, assets_dir, 'nac/assets', ino,
                                 skip=ASSET_SKIP)
    for helper in DISPLAY_HELPERS:
        buf.extend(_cpio_entry(f'nac/{helper}', 0o100755,
                               (guest_root / helper).read_bytes(), ino))
        ino += 1

    buf.extend(_cpio_entry('TRAILER!!!', 0, b'', 0))
    out.parent.mkdir(parents=True, exist_ok=True)
    compressed = gzip.compress(bytes(buf), compresslevel=1, mtime=0)
    out.write_bytes(compressed)
    return {
        'out': str(out),
        'libs': lib_count,
        'assets': asset_count,
        'helpers': len(DISPLAY_HELPERS),
        'bytes': len(compressed),
        'mesa_root': str(mesa_root),
        'guest_root': str(guest_root),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check-base', type=Path, help='Exit 0 if base initrd has the display payload')
    ap.add_argument('--assets', type=Path, help='Asset root containing emulator-rt/guest')
    ap.add_argument('--mesa-root', type=Path, help='Explicit emulator-rt/guest/mesa directory')
    ap.add_argument('--guest-root', type=Path, help='Explicit emulator-rt/guest directory')
    ap.add_argument('--out', type=Path, help='Output cpio.gz path')
    args = ap.parse_args(argv)

    if args.check_base is not None:
        return 0 if base_has_mesa_display(args.check_base) else 1

    out_path = args.out
    if out_path is None and os.environ.get('NAC_MESA_DISPLAY_OUT'):
        out_path = Path(os.environ['NAC_MESA_DISPLAY_OUT'])
    if out_path is None:
        ap.error('--out (or NAC_MESA_DISPLAY_OUT) is required unless --check-base is used')

    mesa_root = args.mesa_root or resolve_mesa_root(args.assets)
    if mesa_root is None:
        sys.stderr.write(
            'build_mesa_display_overlay.py: missing emulator-rt/guest/mesa '
            '(dri/swrast_dri.so + lib/); set NAC_ASSETS to a populated checkout\n'
        )
        return 2
    guest_root = args.guest_root or _resolve_guest_root(args.assets)
    if guest_root is None:
        sys.stderr.write(
            'build_mesa_display_overlay.py: missing emulator-rt/guest/assets '
            '(readwrite-data.tar.gz + helpers); set NAC_ASSETS to a populated '
            'checkout\n'
        )
        return 2

    info = build_mesa_display_overlay(mesa_root, out_path, guest_root)
    print(
        f"NAC_MESA_DISPLAY_CPIO out={info['out']} libs={info['libs']} "
        f"assets={info['assets']} helpers={info['helpers']} "
        f"bytes={info['bytes']} src={info['mesa_root']} "
        f"guest_root={info['guest_root']}"
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
