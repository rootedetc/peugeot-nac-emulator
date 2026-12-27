#!/usr/bin/env python3
"""Check that the out-of-band assets needed by this project are present.

The firmware, the firmware images and the third-party clones are intentionally
NOT in git (size + proprietary bytes; see ASSETS.md / REPOS.md). This script
reports exactly what is missing before a build/boot, without modifying anything.

Usage:
  python3 tools/check_assets.py            # required firmware + toolchain
  python3 tools/check_assets.py --repos    # also check the optional repos/
  python3 tools/check_assets.py --doctor   # QEMU/Zig/rootfs/WHD/audio/map host doctor
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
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


ROOTFS_REL = Path("firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img")
OWNER_CHECKOUT_FALLBACK = Path("Documents") / "peugeot"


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


def doctor_asset_roots(environ=None) -> list[Path]:
    """Checkout roots --doctor searches, matching the native launcher.

    Worktree first, then ``NAC_ASSETS``. When this tree has no ``firmware/``
    directory and ``NAC_ASSETS`` is unset, also try ``$HOME/Documents/peugeot``
    — the same fallback ``run-native-qemu.sh`` uses for an isolated worktree.
    An explicit ``NAC_ASSETS`` never silently falls through to that checkout.
    """
    env = os.environ if environ is None else environ
    roots = [ROOT]
    assets = env.get("NAC_ASSETS")
    if assets:
        candidate = Path(assets)
        if candidate not in roots:
            roots.append(candidate)
        return roots
    if not (ROOT / "firmware").is_dir():
        home = Path(env["HOME"]) if env.get("HOME") else Path.home()
        fallback = home / OWNER_CHECKOUT_FALLBACK
        if fallback not in roots:
            roots.append(fallback)
    return roots


def doctor_candidates(path: Path, environ=None) -> list[Path]:
    """Every doctor lookup for a worktree-relative asset."""
    try:
        relative = path.relative_to(ROOT)
    except ValueError:
        return [path]
    return [root / relative for root in doctor_asset_roots(environ)]


def doctor_resolve(path: Path, environ=None) -> tuple[Path, list[Path]]:
    """First existing doctor candidate, plus every path that was tried."""
    tried = doctor_candidates(path, environ)
    for candidate in tried:
        if candidate.exists():
            return candidate, tried
    return path, tried


def native_error(path: Path) -> SystemExit:
    tried = " | ".join(str(candidate) for candidate in asset_candidates(path))
    return SystemExit(
        f"Missing native asset {path}\n"
        f"  tried    : {tried}\n"
        f"  hint     : set NAC_ASSETS to a checkout holding the staged native"
        f" bundle (see ASSETS.md)")


def _ensure_tools_path() -> None:
    tools = str(Path(__file__).resolve().parent)
    if tools not in sys.path:
        sys.path.insert(0, tools)


def qemu_install_candidates(environ=None) -> list[Path]:
    """Unified nine-patch QEMU locations, matching the native launcher."""
    env = os.environ if environ is None else environ
    explicit = env.get("NAC_VUC_QEMU") or env.get("NAC_QEMU")
    if explicit:
        return [Path(explicit)]
    home = Path(env["HOME"]) if env.get("HOME") else Path.home()
    return [
        home / "nac-qemu-native-vuc" / "qemu-system-arm",
        home / "nac-qemu-native" / "qemu-system-arm",
    ]


def qemu_has_gal2d(path: Path) -> bool:
    """Reuse the carousel probe helper so doctor does not duplicate the marker."""
    _ensure_tools_path()
    from w91_carousel_probe import qemu_has_gal2d as _has
    return _has(path)


def doctor_qemu(environ=None) -> dict:
    env = os.environ if environ is None else environ
    tried = qemu_install_candidates(env)
    chosen = None
    fallback = None
    problems = []
    explicit = bool(env.get("NAC_VUC_QEMU") or env.get("NAC_QEMU"))
    for candidate in tried:
        if candidate.is_file() and candidate.stat().st_size > 0:
            if fallback is None:
                fallback = candidate
            if explicit or qemu_has_gal2d(candidate):
                chosen = candidate
                break
    if chosen is None:
        chosen = fallback
    if chosen is None:
        return {
            "ok": False,
            "path": None,
            "gal2d": False,
            "detail": "no qemu-system-arm at %s"
                      % " | ".join(str(path) for path in tried),
            "hint": "build the unified nine-patch QEMU with "
                    "sh tools/build_qemu_native.sh",
        }
    if not os.access(chosen, os.X_OK):
        problems.append("not executable")
    gal2d = qemu_has_gal2d(chosen)
    if not gal2d:
        problems.append("binary lacks nac-gal2d (nine-patch unified build required)")
    return {
        "ok": not problems,
        "path": str(chosen),
        "gal2d": gal2d,
        "detail": "nac-gal2d present" if not problems else "; ".join(problems),
        "hint": None if not problems else
                "rebuild with sh tools/build_qemu_native.sh so the binary "
                "carries the nine-patch set including nac-gal2d",
    }


def doctor_zig(environ=None) -> dict:
    path, tried = doctor_resolve(ZIG, environ)
    problem = zig_problem(path)
    present = path.is_file()
    return {
        "ok": present and problem is None,
        "path": str(path),
        "tried": [str(candidate) for candidate in tried],
        "detail": "Zig %s" % ZIG_VERSION if problem is None and present
                  else (problem or "missing"),
        "hint": None if present and problem is None else
                "install the pinned Zig %s at tools/zig/zig, or set "
                "NAC_ASSETS to the populated checkout (see ASSETS.md)"
                % ZIG_VERSION,
    }


def doctor_rootfs(environ=None) -> dict:
    _ensure_tools_path()
    import check_rootfs_image as rootfs
    expected = ROOT / ROOTFS_REL
    image, tried = doctor_resolve(expected, environ)
    tried_s = [str(path) for path in tried]
    if not image.is_file():
        return {
            "ok": False,
            "path": None,
            "sha256": None,
            "detail": "rootfs-sd.img missing under %s" % ROOTFS_REL.as_posix(),
            "hint": "restore %s from the boot bundle, or set NAC_ASSETS to "
                    "the checkout that holds it" % ROOTFS_REL.as_posix(),
            "tried": tried_s,
        }
    digest = rootfs.sha256(image)
    ok = digest == rootfs.EXPECTED
    return {
        "ok": ok,
        "path": str(image),
        "sha256": digest,
        "tried": tried_s,
        "detail": ("sha256=%s" % digest) if ok else
                  ("sha256 mismatch expected=%s got=%s"
                   % (rootfs.EXPECTED, digest)),
        "hint": None if ok else
                "restore the pristine %s from the boot bundle"
                % ROOTFS_REL.as_posix(),
    }


def doctor_whd(environ=None) -> dict:
    archive = AUTO / "Universes/ui-pixel-hd.tar.gz"
    found, tried = doctor_resolve(archive, environ)
    minimum = 100 * 1024 * 1024
    if found.is_file() and size(found) >= minimum:
        return {
            "ok": True,
            "path": str(found),
            "fallback": False,
            "tried": [str(path) for path in tried],
            "detail": "ui-pixel-hd.tar.gz %0.1f MiB" % (size(found) / 1024 / 1024),
            "hint": None,
        }
    _ensure_tools_path()
    from w91_carousel_probe import has_whd_fallback_assets, resolve_assets
    assets = resolve_assets()
    fallback = has_whd_fallback_assets(assets)
    if not fallback:
        fallback = has_whd_fallback_assets(ROOT)
    env = os.environ if environ is None else environ
    if not fallback:
        for root in doctor_asset_roots(env):
            if has_whd_fallback_assets(root):
                fallback = True
                break
    return {
        "ok": fallback,
        "path": str(found),
        "fallback": fallback,
        "tried": [str(path) for path in tried],
        "detail": ("archive missing; committed Pixel/Pixel_hd fallback present"
                   if fallback else "ui-pixel-hd.tar.gz missing and no fallback art"),
        "hint": None if fallback else
                "restore ui-pixel-hd.tar.gz under the W4 asset tree, or set "
                "NAC_ASSETS (see ASSETS.md)",
    }


def doctor_audio(environ=None) -> dict:
    env = os.environ if environ is None else environ
    system = os.uname().sysname if hasattr(os, "uname") else sys.platform
    _ensure_tools_path()
    if system == "Darwin":
        # Modern macOS keeps AudioToolbox in the dyld shared cache, so the
        # framework Mach-O may be a dangling on-disk symlink. Reuse the
        # streamer's ctypes loader instead of Path.exists().
        framework = Path("/System/Library/Frameworks/AudioToolbox.framework")
        ok = False
        detail = "AudioToolbox framework missing"
        try:
            from macos_coreaudio_stream import _load_audiotoolbox
            _load_audiotoolbox()
            ok = True
            detail = "AudioToolbox CoreAudio"
        except Exception as exc:
            if framework.is_dir():
                detail = "AudioToolbox load failed (%s)" % type(exc).__name__
            else:
                detail = "AudioToolbox framework missing"
        return {
            "ok": ok,
            "host": "Darwin",
            "player": "CoreAudio" if ok else None,
            "detail": detail,
            "hint": None if ok else
                    "macOS --audio-live needs AudioToolbox; this host cannot play PCM",
        }
    if system == "Linux":
        from linux_pcm_stream import PlayerNotFound, find_player, player_name
        try:
            path = find_player(env=env)
        except PlayerNotFound as exc:
            return {
                "ok": False,
                "host": "Linux",
                "player": None,
                "detail": str(exc),
                "hint": "install paplay, pw-cat or aplay, or set NAC_AUDIO_PLAYER",
            }
        return {
            "ok": True,
            "host": "Linux",
            "player": player_name(path),
            "path": path,
            "detail": "%s (%s)" % (player_name(path), path),
            "hint": None,
        }
    return {
        "ok": False,
        "host": system,
        "player": None,
        "detail": "no audio player helper for %s" % system,
        "hint": "native --audio-live is supported on macOS and Linux",
    }


def doctor_owner_map(environ=None) -> dict:
    """Optional: only fails when a supplied owner map cannot mount on Linux 3.10."""
    env = os.environ if environ is None else environ
    candidates = []
    for key in ("NAC_NAV_MAP_IMG", "NAC_NAV_MAP"):
        if env.get(key):
            candidates.append(Path(env[key]))
    home = Path(env["HOME"]) if env.get("HOME") else Path.home()
    candidates.append(home / "nac-owner-map-w4" / "nac-owner-map-w4.ext4")
    image = next((path for path in candidates if path.is_file()), None)
    if image is None:
        return {
            "ok": True,
            "optional": True,
            "skipped": True,
            "path": None,
            "detail": "no owner map image supplied",
            "hint": "optional: set NAC_NAV_MAP_IMG to a read-only ext4 map image",
        }
    _ensure_tools_path()
    from native_nav_map_preflight import inspect_ext4_linux310_features
    report = inspect_ext4_linux310_features(str(image), None)
    unsupported = list(report.get("unsupported_linux310") or ())
    error = report.get("error")
    ok = (not error) and (not unsupported) and bool(report.get("ok"))
    return {
        "ok": ok,
        "optional": True,
        "skipped": False,
        "path": str(image),
        "features": report,
        "detail": ("Linux 3.10 compatible ext4" if ok else
                   "unsupported ext4 features: %s" % ",".join(unsupported or
                                                              [error or "unreadable"])),
        "hint": None if ok else report.get("remediation"),
    }


def run_doctor(environ=None) -> int:
    env = os.environ if environ is None else environ
    system = os.uname().sysname if hasattr(os, "uname") else sys.platform
    checks = [
        ("qemu-9patch-gal2d", doctor_qemu(environ), True),
        ("zig", doctor_zig(environ), True),
        ("rootfs-sha256", doctor_rootfs(environ), True),
        ("whd-archive", doctor_whd(environ), True),
        ("audio-player", doctor_audio(environ), True),
        ("owner-map-ext4", doctor_owner_map(environ), False),
    ]
    print("DOCTOR host=%s" % system)
    roots = doctor_asset_roots(env)
    print("  asset roots: %s" % " | ".join(str(root) for root in roots))
    failed = 0
    for name, result, required in checks:
        if result.get("skipped"):
            state = "SKIP"
        elif result.get("ok"):
            state = "OK  "
        elif required:
            state = "FAIL"
            failed += 1
        else:
            state = "FAIL"
            failed += 1
        path = result.get("path") or ""
        extra = ("  " + path) if path else ""
        print("  %s %-18s %s%s" % (state, name, result.get("detail") or "", extra))
        if not result.get("ok"):
            for tried in result.get("tried") or ():
                print("       tried: %s" % tried)
        if result.get("hint") and not result.get("ok"):
            print("       hint: %s" % result["hint"])
        elif result.get("skipped") and result.get("hint"):
            print("       hint: %s" % result["hint"])
    print("\n" + ("DOCTOR OK" if not failed else "DOCTOR FAIL %d check(s)" % failed))
    print("vehicle_tested=false installable=false installability_verified=false")
    return 0 if not failed else 1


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
    ap.add_argument("--doctor", action="store_true",
                    help="QEMU nine-patch/nac-gal2d, Zig, rootfs SHA-256, WHD, audio player, optional owner map")
    args = ap.parse_args()
    if args.doctor:
        return run_doctor()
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
