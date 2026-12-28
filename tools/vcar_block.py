#!/usr/bin/env python3
"""One-process vcar overlay block for run-native-qemu.sh."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import host_build_cache  # noqa: E402
import native_virtual_car_probe  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tmp", required=True, type=Path)
    ap.add_argument("--assets", required=True, type=Path)
    ap.add_argument("--zig", required=True)
    ap.add_argument("--prepare-only", default="0")
    args = ap.parse_args(argv)
    assets = args.assets
    zig = args.zig
    out = args.tmp / "vcar.cpio.gz"
    statusline = args.tmp / "libNacStatuslineShm.so"
    mock_vehicle = args.tmp / "libNacMockVehicle.so"
    rootfs = assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
    old_assets = os.environ.get("NAC_ASSETS")
    os.environ["NAC_ASSETS"] = str(assets)
    try:
        rc = host_build_cache.main([
            "--name", "statusline-shm",
            "--out", str(statusline),
            "--out-env", "NAC_STATUSLINE_OUT",
            "--out-env", "NAC_STATUSLINE_OBJ",
            "--key-file", "emulator-rt/guest-src/build_statusline_shm.sh",
            "--key-file", "emulator-rt/guest-src/nac_statusline_shm.c",
            "--key-file-optional", str(rootfs / "lib/libc.so.6"),
            "--tool", zig,
            "--", "sh", "emulator-rt/guest-src/build_statusline_shm.sh",
        ])
        if rc:
            return rc
        rc = host_build_cache.main([
            "--name", "mock-vehicle",
            "--out", str(mock_vehicle),
            "--out-env", "NAC_MOCK_VEHICLE_OUT",
            "--out-env", "NAC_MOCK_VEHICLE_OBJ",
            "--key-file", "emulator-rt/guest-src/build_mock_vehicle.sh",
            "--key-file", "emulator-rt/guest-src/nac_mock_vehicle.c",
            "--key-file", "emulator-rt/guest-src/nac_climate_state.h",
            "--key-file", "emulator-rt/guest-src/nac_drive_state.h",
            "--key-file-optional", str(rootfs / "lib/libc.so.6"),
            "--key-file-optional", str(rootfs / "usr/lib/libdbus-1.so.3"),
            "--tool", zig,
            "--", "sh", "emulator-rt/guest-src/build_mock_vehicle.sh",
        ])
        if rc:
            return rc
        native_virtual_car_probe.build_overlay_file(out, statusline, mock_vehicle)
        print(f"NAC_STOCK_VCAR overlay={out} mock_vehicle={mock_vehicle}")
        if args.prepare_only == "1":
            listing = subprocess.run(
                ["sh", "-c",
                 f"gzip -dc \"{out}\" | cpio -it 2>/dev/null | "
                 "grep -E 'libNac(MockVehicle|StatuslineShm|PclSeed)\\.so' | "
                 "sed 's/^/NAC_STOCK_VCAR_HELPER /'"],
                check=False, text=True, capture_output=True)
            sys.stdout.write(listing.stdout)
        return 0
    finally:
        if old_assets is None:
            os.environ.pop("NAC_ASSETS", None)
        else:
            os.environ["NAC_ASSETS"] = old_assets


if __name__ == "__main__":
    raise SystemExit(main())
