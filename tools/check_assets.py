#!/usr/bin/env python3
"""Check that the out-of-band assets needed by this project are present.

The firmware, the firmware images and the third-party clones are intentionally
NOT in git (size + proprietary bytes; see ASSETS.md / REPOS.md). This script
reports exactly what is missing before a build/boot, without modifying anything.

Usage:
  python3 tools/check_assets.py            # required firmware + toolchain
  python3 tools/check_assets.py --repos    # also check the optional repos/
"""
from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FW = ROOT / "firmware" / "w4-44.07.33.32"
AUTO = FW / "extract/SWL/001315031692686757/Firmware/AUTO"
ZIG = ROOT / "tools/zig/zig"
ZIG_VERSION = "0.14.1"

# (path, minimum size, note). Sizes are the reviewed local sizes; a different
# exact firmware revision may differ, so only the minimum is enforced.
REQUIRED = (
    (FW / "emulator/images/rootfs-sd.img", 900 * 1024 * 1024, "boot SD rootfs (1.0 GiB)"),
    (FW / "emulator/images/zImage", 1 * 1024 * 1024, "kernel"),
    (FW / "emulator/images/board-rt.dtb", 30 * 1024, "diagnostic lane DTB"),
    (FW / "emulator/images/board-headless.dtb", 30 * 1024, "stock lane DTB"),
    (FW / "emulator/images/earlyaudio-dynamic-emmc.cpio", 3 * 1024 * 1024, "stock initramfs"),
    (FW / "unpacked/rootfs-nand/ubifs-root", 100 * 1024 * 1024, "unpacked rootfs (libs/assets)"),
    (AUTO / "1010110/NAC_B2/OVIP/readwrite-data.tar.gz", 300 * 1024, "RW data tar"),
    (AUTO / "Universes/ui-app-data-resource.tar.gz", 3 * 1024 * 1024, "app data"),
    (AUTO / "Universes/ui-gm-wvga.tar.gz", 30 * 1024 * 1024, "GM welcome asset"),
    (AUTO / "Universes/ui-pixel-wvga.tar.gz", 100 * 1024 * 1024, "Pixel ambiance assets"),
    (AUTO / "Universes/ui-pixel-hd.tar.gz", 100 * 1024 * 1024, "Pixel_hd WHD sidebar assets"),
    (ZIG, 10 * 1024 * 1024, "Zig 0.14.1 toolchain (external)"),
)
# Minimal boot bundle (tools/make_boot_bundle.sh): no full unpacked rootfs, no
# 800 MB universe tars — only the runtime libs, busybox, small tars and the
# pre-extracted Pixel/Pixel_hd art under emulator-rt/guest/assets.
STAGED = (
    (FW / "emulator/images/rootfs-sd.img", 900 * 1024 * 1024, "boot SD rootfs"),
    (FW / "emulator/images/zImage", 1 * 1024 * 1024, "kernel"),
    (FW / "emulator/images/board-rt.dtb", 30 * 1024, "diagnostic DT"),
    (FW / "emulator/images/board-headless.dtb", 30 * 1024, "stock lane DT"),
    (FW / "emulator/images/earlyaudio-dynamic-emmc.cpio", 3 * 1024 * 1024, "stock initramfs"),
    (AUTO / "1010110/NAC_B2/OVIP/readwrite-data.tar.gz", 300 * 1024, "RW data tar"),
    (AUTO / "Universes/ui-app-data-resource.tar.gz", 3 * 1024 * 1024, "app data"),
    (FW / "unpacked/rootfs-nand/ubifs-root/bin/busybox", 200 * 1024, "busybox"),
    (FW / "unpacked/rootfs-nand/ubifs-root/lib/libc-2.18.so", 500 * 1024, "guest libc"),
    (FW / "unpacked/rootfs-nand/ubifs-root/lib/libdl-2.18.so", 10 * 1024, "guest libdl"),
    (FW / "unpacked/rootfs-nand/ubifs-root/usr/lib/libdbus-1.so.3", 100 * 1024, "guest libdbus"),
    (ROOT / "emulator-rt/guest/assets/readwrite-data.tar.gz", 300 * 1024, "staged RW tar"),
    (ROOT / "emulator-rt/guest/assets/ui-app-data-resource.tar.gz", 3 * 1024 * 1024, "staged app data"),
    (ROOT / "emulator-rt/guest/assets/factory-welcome.png", 10 * 1024, "staged GM welcome"),
    (ROOT / "emulator-rt/guest/assets/factory-peugeot-welcome.png", 10 * 1024, "staged Peugeot welcome"),
    (ROOT / "emulator-rt/guest/assets/pixel-ambiance/FOND_Utilitaires.png", 1024, "staged Pixel art"),
    (ROOT / "emulator-rt/guest/assets/pixel-whd/FOND_trame_whd.png", 1024, "staged Pixel_hd art"),
    (ZIG, 10 * 1024 * 1024, "Zig 0.14.1 toolchain (external)"),
)
DEBS = ROOT / "emulator-rt" / "debs"
OPTIONAL_REPOS = (
    ("psa_NAC-emulator", "https://github.com/mxtpasontop/psa_NAC-emulator.git", "472cb17"),
    ("peugeot-nac-android-auto-fullscreen", "https://github.com/Steprant/peugeot-nac-android-auto-fullscreen.git", "e8945ba"),
    ("arduino-psa-diag", "https://github.com/ludwig-v/arduino-psa-diag.git", "c1409e6"),
    ("arduino-psa-nac_rcc_cirocco", "https://github.com/ludwig-v/arduino-psa-nac_rcc_cirocco.git", "d21cc90"),
)


def size(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    total = 0
    for base, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += (Path(base) / name).stat().st_size
            except OSError:
                pass
    return total


def resolve(path: Path) -> Path:
    """Where to look for an out-of-band asset: this worktree first, then NAC_ASSETS.

    Firmware, images and the Zig toolchain are not in git (see ASSETS.md), so a
    populated checkout usually holds them once and isolated worktrees point
    ``NAC_ASSETS`` at it - the same convention as ``tools/check_rootfs_image.py``
    and ``run-native-qemu.sh``. A worktree's own copy always wins, so a partly
    staged worktree still fails on the file it is actually missing instead of
    silently borrowing it.
    """
    if path.exists():
        return path
    assets = os.environ.get("NAC_ASSETS")
    if not assets:
        return path
    try:
        relative = path.relative_to(ROOT)
    except ValueError:
        return path
    candidate = Path(assets) / relative
    return candidate if candidate.exists() else path


def asset_candidates(path: Path) -> list[Path]:
    """Every location resolve() considered, for actionable native errors."""
    tried = [path]
    assets = os.environ.get("NAC_ASSETS")
    if assets:
        try:
            tried.append(Path(assets) / path.relative_to(ROOT))
        except ValueError:
            pass
    return tried


def native_error(path: Path) -> SystemExit:
    tried = " | ".join(str(candidate) for candidate in asset_candidates(path))
    return SystemExit(
        f"Missing native asset {path}\n"
        f"  tried    : {tried}\n"
        f"  hint     : set NAC_ASSETS to a checkout holding the staged native"
        f" bundle (see ASSETS.md)")


def zig_problem(path: Path) -> str | None:
    """Why the Zig toolchain cannot build here, or None when it can.

    Size alone is not enough: a truncated download or a binary for another
    OS/arch passes the length check and then breaks prepare_rt.py.
    """
    if not path.is_file():
        return "not a regular file"
    if not os.access(path, os.X_OK):
        return "not executable"
    try:
        proc = subprocess.run([str(path), "version"], capture_output=True,
                              text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        return f"cannot run ({type(exc).__name__})"
    version = (proc.stdout or "").strip()
    if proc.returncode != 0:
        return f"`zig version` exited {proc.returncode}"
    if version != ZIG_VERSION:
        return f"version {version or 'unknown'} != {ZIG_VERSION}"
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repos", action="store_true", help="also check optional repos/")
    ap.add_argument("--staged", action="store_true",
                    help="check the minimal boot bundle layout (tools/fetch_boot_bundle.sh)")
    ap.add_argument("--native", action="store_true", help="native prerequisites except separately pinned SD")
    args = ap.parse_args()
    if args.native:
        for path, minimum, note in STAGED:
            if path.name in {"zImage", "board-rt.dtb", "earlyaudio-dynamic-emmc.cpio", "libdbus-1.so.3", "zig"}:
                actual = resolve(path)
                if not actual.is_file() or size(actual) < minimum:
                    raise native_error(path)
        for path in (ZIG, ROOT / "emulator-rt/images/rt-stock-full.cpio.gz"):
            actual = resolve(path)
            if not actual.is_file() or not size(actual):
                raise native_error(path)
        return 0
    required = STAGED if args.staged else REQUIRED
    label = "STAGED BOOT BUNDLE" if args.staged else "REQUIRED ASSETS"
    missing = []
    print(label)
    for path, minimum, note in required:
        found = resolve(path)
        present = found.exists()
        actual = size(found) if present else 0
        problem = zig_problem(found) if path == ZIG else None
        ok = present and actual >= minimum and problem is None
        if problem:
            note = f"{note}; {problem}"
        shown = str(path.relative_to(ROOT))
        if found != path:
            shown = f"{shown} -> {found}"
        print(f"  {'OK  ' if ok else 'MISS'} {shown}  "
              f"{actual/1024/1024:8.1f} MiB  ({note})")
        if not ok:
            missing.append(path)
    debs = sorted(DEBS.glob("*.deb"))
    print(f"\nDEBIAN PACKAGES: {len(debs)} in emulator-rt/debs "
          f"(render-packages.json {'present' if (DEBS/'render-packages.json').is_file() else 'MISSING'})")
    if len(debs) < 50:
        print("  WARN: expected the 58 pinned jessie debs (see ASSETS.md)")
    if args.repos:
        print("\nOPTIONAL REPOS (repos/<name>)")
        for name, url, pin in OPTIONAL_REPOS:
            path = ROOT / "repos" / name
            state = "OK" if path.is_dir() else "MISS"
            print(f"  {state} {name}  (vendored; {url} @ {pin})")
    print("\n" + ("ASSETS OK" if not missing else f"MISSING {len(missing)} required asset(s)"))
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
