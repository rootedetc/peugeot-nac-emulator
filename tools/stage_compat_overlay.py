#!/usr/bin/env python3
"""Stage and content-address-cache the stock-lane compat overlay.

Mirrors the launcher's compat block (refreshed stage scripts + optional ARM
compatibility shims) and caches the finished compat.cpio.gz under
tools/final_staging.py keyed by the exact script/library/source/tool inputs and
env flags, so repeated boots skip the per-feature host-cache subprocesses and
cpio/gzip packing.  NAC_BUILD_CACHE=0 bypasses the cache and builds directly.
vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import final_staging
import host_build_cache  # noqa: E402
import overlay_cache  # noqa: E402

OVERLAY = ROOT / "emulator-rt/guest/stock-overlay"
REFRESHED = (
    ("broker.sh", "scripts/broker.sh"),
    ("report.sh", "scripts/report.sh"),
    ("stage.sh", "stage.sh"),
    ("prepare.sh", "scripts/prepare.sh"),
    ("net.sh", "scripts/net.sh"),
    ("scripts/compat-stage.sh", "scripts/compat-stage.sh"),
    ("scripts/gyro-fifo.sh", "scripts/gyro-fifo.sh"),
    ("scripts/sensordatatx-ready.sh", "scripts/sensordatatx-ready.sh"),
    ("scripts/sensordatatx-wait.sh", "scripts/sensordatatx-wait.sh"),
)
FEATURES = (
    ("vlow", "NAC_VLOW_STUB", "auto", "libNacVLowStub.so", None, "vlow_stub"),
    ("gyro", "NAC_GYRO_SLEEP", "auto", "libNacGyroSleep.so", None, "gyro_sleep"),
    ("erg", "NAC_ERG_DEFAULTS", "auto", "libNacErgDefaults.so", None, "erg_defaults"),
    ("luc", "NAC_LUC_COMPAT", "0", "libNacLucCompat.so", None, None),
    ("iio", "NAC_IIO_SHIM", "0", "libNacIioShim.so", "libNaciioShim.so", None),
    ("fb2", "NAC_FB2_SHIM", "0", "libNacFb2Shim.so", "libNacfb2Shim.so", None),
)
BUILT_STEMS = {"vlow": "vlow_stub", "gyro": "gyro_sleep", "erg": "erg_defaults"}


def _find_lib(assets: Path, lib: str, alt: str | None):
    for base in (ROOT / "emulator-rt/guest", assets / "emulator-rt/guest"):
        for name in ([lib] + ([alt] if alt else [])):
            path = base / name
            if path.is_file() and path.stat().st_size > 0:
                return path
    return None


def material_for(assets: Path, zig: str | None, prepare_only: bool,
                 env) -> list[str]:
    material = [
        "code=" + overlay_cache.fingerprint_file(Path(__file__)),
        f"prepare_only={1 if prepare_only else 0}",
        "codec=cpio-newc+gzip",
    ]
    for _name, flag, _default, _lib, _alt, _stem in FEATURES:
        material.append(f"env {flag}={env.get(flag, '<unset>')}")
    material.append("env NAC_LUC_UNIT=" + env.get("NAC_LUC_UNIT", "<unset>"))
    for rel, _dest in REFRESHED:
        material.append(f"script {rel} mode={(OVERLAY / rel).stat().st_mode}=" +
                        overlay_cache.fingerprint_file(OVERLAY / rel))
    for feature, flag, default, lib, alt, stem in FEATURES:
        for base_label, base in (("repo", ROOT / "emulator-rt/guest"),
                                 ("assets", assets / "emulator-rt/guest")):
            for name in ([lib] + ([alt] if alt else [])):
                path = base / name
                if path.is_file():
                    material.append(f"mode {base_label}/{name}={path.stat().st_mode}")
                material.append(
                    f"lib {feature} {base_label}/{name}=" +
                    overlay_cache.fingerprint_file(
                        base / name, required=False))
        enabled = env.get(flag, default)
        if enabled in ("auto", "1") and _find_lib(assets, lib, alt) is None:
            if stem and zig and os.access(zig, os.X_OK) and not prepare_only:
                builder = f"emulator-rt/guest-src/build_{stem}.sh"
                source = f"emulator-rt/guest-src/nac_{stem}.c"
                rootfs_lib = (assets / "firmware/w4-44.07.33.32/unpacked/"
                              "rootfs-nand/ubifs-root/lib")
                material.append(
                    f"build {feature} builder=" +
                    overlay_cache.fingerprint_file(ROOT / builder))
                material.append(
                    f"build {feature} source=" +
                    overlay_cache.fingerprint_file(ROOT / source))
                for dep in ("libc.so.6", "libdl.so.2"):
                    material.append(
                        f"build {feature} {dep}=" +
                        overlay_cache.fingerprint_file(
                            rootfs_lib / dep, required=False))
                material.append(
                    f"build {feature} zig=" + overlay_cache.tool_fingerprint(
                        Path(zig)))
    return material


def producer(work_root: Path, target: Path, assets: Path, zig: str | None,
             prepare_only: bool, env, markers: list[str]) -> None:
    compat_root = work_root / "nac-full"
    (compat_root / "scripts").mkdir(parents=True, exist_ok=True)
    for src_rel, dest_rel in REFRESHED:
        shutil.copy2(OVERLAY / src_rel, compat_root / dest_rel)

    def run_feature(feature, flag, default, lib, alt, stem):
        enabled = env.get(flag, default)
        if enabled == "0":
            return
        if enabled not in ("auto", "1"):
            markers.append(
                f"NAC_COMPAT feature={feature} enabled=0 reason=invalid-flag")
            return
        lib_path = _find_lib(assets, lib, alt)
        if lib_path is None and stem and zig and os.access(zig, os.X_OK) \
                and not prepare_only:
            builder = f"emulator-rt/guest-src/build_{stem}.sh"
            source = f"emulator-rt/guest-src/nac_{stem}.c"
            rootfs_lib = f"{assets}/firmware/w4-44.07.33.32/unpacked/" \
                "rootfs-nand/ubifs-root/lib"
            out_path = work_root / "_built" / lib
            out_path.parent.mkdir(parents=True, exist_ok=True)
            rc = host_build_cache.main([
                "--name", f"compat-{feature}",
                "--out", str(out_path), "--out-env", "NAC_COMPAT_OUT",
                "--key-file", builder, "--key-file", source,
                "--key-file-optional", f"{rootfs_lib}/libc.so.6",
                "--key-file-optional", f"{rootfs_lib}/libdl.so.2",
                "--tool", str(zig), "--", "sh", builder,
            ])
            if rc == 0 and out_path.is_file():
                lib_path = out_path
        if lib_path is None or not lib_path.is_file() \
                or lib_path.stat().st_size == 0:
            markers.append(
                f"NAC_COMPAT feature={feature} enabled=0 "
                f"reason=library-missing library={lib}")
            return
        if feature == "luc":
            unit = env.get("NAC_LUC_UNIT", "")
            if not unit or any(not (c.isalnum() or c in "_.@-") for c in unit):
                markers.append(
                    "NAC_COMPAT feature=luc enabled=0 reason=invalid-unit")
                return
        (compat_root / "helpers").mkdir(parents=True, exist_ok=True)
        (compat_root / "compat").mkdir(parents=True, exist_ok=True)
        dest_lib = compat_root / "helpers" / lib
        shutil.copyfile(lib_path, dest_lib)
        dest_lib.chmod(lib_path.stat().st_mode & 0o777)
        if feature == "luc":
            (compat_root / "compat/luc").write_text(
                env.get("NAC_LUC_UNIT", "") + "\n")
        else:
            (compat_root / "compat" / feature).write_text("")
        markers.append(
            f"NAC_COMPAT feature={feature} staged=1 mode={enabled}")

    for feature, flag, default, lib, alt, stem in FEATURES:
        run_feature(feature, flag, default, lib, alt, stem)
    target.parent.mkdir(parents=True, exist_ok=True)
    pipeline = "find nac-full -print | sort | cpio -o -H newc | gzip -c > \"$1\""
    subprocess.run(["sh", "-eu", "-c", pipeline, "sh", str(target)],
                   cwd=work_root, check=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--boot-initrd", required=True, type=Path)
    parser.add_argument("--assets", required=True, type=Path)
    parser.add_argument("--zig", default="")
    parser.add_argument("--prepare-only", default="0")
    args = parser.parse_args(argv)
    assets = args.assets
    zig = args.zig if args.zig else None
    prepare_only = str(args.prepare_only) == "1"
    env = os.environ
    material = material_for(assets, zig, prepare_only, env)
    markers: list[str] = []

    def produce():
        with tempfile.TemporaryDirectory(prefix="nac-compat-work-") as tmp:
            target = Path(tmp) / "compat.cpio.gz"
            producer(Path(tmp), target, assets, zig, prepare_only, env, markers)
            return target.read_bytes()

    final_staging.cached("compat-overlay", material, args.out, produce, markers)
    for line in markers:
        print(line, file=sys.stderr)
    with args.boot_initrd.open("ab") as boot:
        boot.write(args.out.read_bytes())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
