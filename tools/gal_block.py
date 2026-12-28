#!/usr/bin/env python3
"""One-process GAL block for run-native-qemu.sh.

Runs the three content-addressed guest library builds through
tools/host_build_cache.py in-process, then invokes
tools/build_gal_shim_overlay.py in the same interpreter so warm boots pay one
Python startup instead of four. Emits the same markers/logs as the shell
block, and preserves every env knob/build input. vehicle_tested=false,
installable=false.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_gal_shim_overlay  # noqa: E402
import host_build_cache  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tmp", required=True, type=Path)
    ap.add_argument("--assets", required=True, type=Path)
    ap.add_argument("--zig", required=True)
    ap.add_argument("--base", required=True, type=Path)
    ap.add_argument("--mode", choices=("stub", "shim"), required=True)
    ap.add_argument("--gal-shim", default="0")
    ap.add_argument("--gal2d", default="0")
    ap.add_argument("--stock-ui", default="0")
    ap.add_argument("--prepare-only", default="0")
    ap.add_argument("--diag", default="0")
    ap.add_argument("--home-call", default="0")
    ap.add_argument("--home-bus", default="0")
    ap.add_argument("--vuc-watch", default="0")
    ap.add_argument("--mt-touch", default="0")
    ap.add_argument("--mt-touch-out", type=Path)
    ap.add_argument("--jukebox", default="0")
    ap.add_argument("--jukebox-out", type=Path)
    args = ap.parse_args(argv)
    env = os.environ
    assets = args.assets
    zig = args.zig
    gal_dir = args.tmp / "gal"
    gal_dir.mkdir(parents=True, exist_ok=True)
    libgal = gal_dir / "libGAL.so"
    wayland_egl = gal_dir / "libNacWaylandEgl.so"
    gal2d_map = gal_dir / "libNacGal2dMap.so"

    if args.gal_shim == "1":
        cache_argv = [
            "--name", "gal-soft2d",
            "--out", str(libgal), "--out-env", "NAC_GAL_SOFT2D_OUT",
            "--key-file", "emulator-rt/guest-src/build_gal_soft2d.sh",
            "--key-file-optional",
            env.get("NAC_GAL_SOFT2D_SRC",
                    "emulator-rt/guest-src/nac_gal_soft2d.c"),
            "--key-file-optional",
            env.get("NAC_GAL_FMT_EXACT_HEADER", "/nonexistent"),
            "--key-file-optional",
            str(assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
                "ubifs-root/lib/libc.so.6"),
            "--key-file-optional",
            str(ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
                "ubifs-root/lib/libc.so.6"),
            "--key-env", "NAC_GAL_FMT_EXACT_HEADER",
            "--key-env", "NAC_GAL_EXTRA_LIBS",
            "--tool", zig,
            "--", "sh", "emulator-rt/guest-src/build_gal_soft2d.sh",
        ]
        rc = host_build_cache.main(cache_argv)
        if rc:
            return rc
        rootfs = (assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
                  "ubifs-root")
        if args.home_call == "1":
            subprocess.run([
                zig, "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
                "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
                "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
                "-fPIC", "-c", "emulator-rt/guest-src/nac_dbus_call.c",
                "-o", str(gal_dir / "home-call.o"),
            ], check=True)
            subprocess.run([
                zig, "ld.lld", "-m", "armelf_linux_eabi", "-shared",
                "--hash-style=both", "--allow-shlib-undefined",
                "-o", str(gal_dir / "libNacHomeCall.so"),
                str(gal_dir / "home-call.o"),
                str(rootfs / "usr/lib/libdbus-1.so.3"),
                str(rootfs / "lib/libc.so.6"),
            ], check=True)
        if args.home_bus == "1":
            gio = rootfs / "usr/lib"
            subprocess.run([
                zig, "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
                "-mcpu=cortex_a9", "-Os",
                f"-Wl,-T,emulator-rt/guest-src/nac_home_bus.ld",
                "-DNAC_GUEST", "-o", str(gal_dir / "nac-home-bus"),
                "emulator-rt/guest-src/nac_home_bus.c",
                str(gio / "libgio-2.0.so.0"),
                str(gio / "libgobject-2.0.so.0"),
                str(gio / "libgthread-2.0.so.0"),
                str(gio / "libglib-2.0.so.0"), "-lpthread",
            ], check=True)
        if args.vuc_watch == "1":
            subprocess.run([
                zig, "cc", "-target", "arm-linux-musleabihf",
                "-mcpu=cortex_a9", "-Os", "-static",
                "-o", str(gal_dir / "nac-vuc-watch"),
                "emulator-rt/guest-src/nac_vuc_watch.c",
            ], check=True)
        rc = host_build_cache.main([
            "--name", "wayland-egl",
            "--out", str(wayland_egl), "--out-env", "NAC_WAYLAND_EGL_OUT",
            "--key-file", "emulator-rt/guest-src/build_wayland_egl.sh",
            "--key-file-optional",
            env.get("NAC_WAYLAND_EGL_SRC",
                    "emulator-rt/guest-src/nac_wayland_egl.c"),
            "--key-file-optional",
            str(assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
                "ubifs-root/lib/libc.so.6"),
            "--key-file-optional",
            str(ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
                "ubifs-root/lib/libc.so.6"),
            "--key-env", "NAC_WAYLAND_EGL_HOST",
            "--tool", zig,
            "--", "sh", "emulator-rt/guest-src/build_wayland_egl.sh",
        ])
        if rc:
            return rc
        if args.gal2d == "1":
            rc = host_build_cache.main([
                "--name", "gal2d-map",
                "--out", str(gal2d_map),
                "--out-env", "NAC_GAL2D_MAP_OUT",
                "--key-file", "emulator-rt/guest-src/build_gal2d_map.sh",
                "--key-file-optional",
                env.get("NAC_GAL2D_MAP_SRC",
                        "emulator-rt/guest-src/nac_gal2d_map.c"),
                "--key-file-optional",
                str(assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
                    "ubifs-root/lib/libc.so.6"),
                "--key-file-optional",
                str(ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
                    "ubifs-root/lib/libc.so.6"),
                "--key-env", "NAC_GAL2D_MAP_SRC",
                "--tool", zig,
                "--", "sh", "emulator-rt/guest-src/build_gal2d_map.sh",
            ])
            if rc:
                return rc

    if args.mt_touch == "1" and args.mt_touch_out:
        args.mt_touch_out.parent.mkdir(parents=True, exist_ok=True)
        rc = host_build_cache.main([
            "--name", "mt-touch-bridge",
            "--out", str(args.mt_touch_out),
            "--out-env", "NAC_MT_OUT",
            "--key-file",
            "emulator-rt/guest-src/build_nac_mt_touch_bridge.sh",
            "--key-file", "emulator-rt/guest-src/nac_mt_touch_bridge.c",
            "--tool", zig,
            "--", "sh", "emulator-rt/guest-src/build_nac_mt_touch_bridge.sh",
        ])
        if rc:
            return rc
    if args.jukebox == "1" and args.jukebox_out:
        args.jukebox_out.parent.mkdir(parents=True, exist_ok=True)
        import contextlib
        with contextlib.redirect_stdout(sys.stderr):
            rc = host_build_cache.main([
                "--name", "jukebox-count",
                "--out", str(args.jukebox_out),
                "--key-file",
                "emulator-rt/guest-src/build_jukebox_count.sh",
                "--key-file", "emulator-rt/guest-src/nac_jukebox_count.c",
                "--tool", zig,
                "--", "sh", "emulator-rt/guest-src/build_jukebox_count.sh",
                "{out}",
            ])
        if rc:
            return rc
        args.jukebox_out.chmod(0o755)

    overlay_argv = [
        "--mode", args.mode, "--base", str(args.base),
        "--out", str(args.tmp / "gal.cpio.gz"),
    ]
    if args.gal_shim == "1":
        overlay_argv += ["--libgal", str(libgal),
                         "--wayland-egl", str(wayland_egl)]
        if args.gal2d == "1":
            overlay_argv += ["--gal2d-map", str(gal2d_map)]
    if args.stock_ui == "1":
        overlay_argv.append("--stock-ui")
    if args.diag == "1":
        overlay_argv.append("--diag")
    if args.prepare_only == "1":
        overlay_argv.append("--print-listing")
    old_assets = env.get("NAC_ASSETS")
    env["NAC_ASSETS"] = str(assets)
    try:
        return build_gal_shim_overlay.main(overlay_argv)
    finally:
        if old_assets is None:
            env.pop("NAC_ASSETS", None)
        else:
            env["NAC_ASSETS"] = old_assets


if __name__ == "__main__":
    raise SystemExit(main())
