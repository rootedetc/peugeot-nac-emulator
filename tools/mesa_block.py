#!/usr/bin/env python3
"""One-process mesa display overlay block for run-native-qemu.sh."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_mesa_display_overlay as mesa  # noqa: E402
import host_build_cache  # noqa: E402
import overlay_cache  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tmp", required=True, type=Path)
    ap.add_argument("--assets", required=True, type=Path)
    ap.add_argument("--base", required=True, type=Path)
    args = ap.parse_args(argv)
    assets = args.assets
    base = args.base
    # Cache the base-payload verdict by base content + checker code.
    verdict_material = [
        "code=" + overlay_cache.fingerprint_file(Path(mesa.__file__)),
        "base=" + overlay_cache.fingerprint_file(base),
        "verdict=mesa-display-present",
    ]
    check_out = args.tmp / ".mesa-check-base"
    overlay_cache.cached_bytes(
        "mesa-check-base", verdict_material, check_out,
        lambda: b"1" if mesa.base_has_mesa_display(base) else b"0",
        mode=0o644)
    if check_out.read_bytes() == b"1":
        print("NAC_STOCK_MESA_DISPLAY state=present-in-base")
        return 0
    guest_root = ROOT / "emulator-rt/guest"
    if not (guest_root / "assets/readwrite-data.tar.gz").is_file():
        guest_root = assets / "emulator-rt/guest"
    old_assets = os.environ.get("NAC_ASSETS")
    os.environ["NAC_ASSETS"] = str(assets)
    try:
        return host_build_cache.main([
            "--name", "mesa-display",
            "--out", str(args.tmp / "mesa-display.cpio.gz"),
            "--out-env", "NAC_MESA_DISPLAY_OUT",
            "--key-file", "tools/build_mesa_display_overlay.py",
            "--key-tree", str(guest_root / "assets"),
            "--key-file", str(guest_root / "datetimedisp-seed.sh"),
            "--key-file", str(guest_root / "libNacPclSeed.so"),
            "--key-file", str(guest_root / "libNacAfwInit.so"),
            "--key-file", str(guest_root / "libNacX11Grab.so"),
            "--key-file", str(guest_root / "libEmpty.so"),
            "--key-file-optional",
            str(assets / "emulator-rt/guest/mesa/dri/swrast_dri.so"),
            "--key-file-optional",
            str(ROOT / "emulator-rt/guest/mesa/dri/swrast_dri.so"),
            "--key-file-optional",
            str(assets / "emulator-rt/guest/assets/pixel-whd/"
                "FOND_trame_whd.png"),
            "--key-file-optional",
            str(assets / "emulator-rt/guest/assets/"
                "ui-app-data-resource.tar.gz"),
            "--", "python3", "tools/build_mesa_display_overlay.py",
            "--assets", str(assets), "--guest-root", str(guest_root),
        ])
    finally:
        if old_assets is None:
            os.environ.pop("NAC_ASSETS", None)
        else:
            os.environ["NAC_ASSETS"] = old_assets


if __name__ == "__main__":
    raise SystemExit(main())
