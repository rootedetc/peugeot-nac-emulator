#!/usr/bin/env python3
"""Build/cache the stock-lane VUC audio-offline RAM overlay cpio.gz.

Content-addressed via tools/overlay_cache.py: the output is keyed by the
exact source/asset/tool inputs and env knobs that affect it, so repeated boots
hardlink/copy the finished archive instead of recompiling the ARM shim and
repacking with cpio+gzip on every launch.  NAC_BUILD_CACHE=0 bypasses the
cache and rebuilds directly.  Offline only (host Python + zig + cpio/gzip).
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

import overlay_cache  # noqa: E402

OVERLAY = ROOT / "emulator-rt/guest/stock-overlay/vuc-audio"
SOURCE = ROOT / "emulator-rt/guest-src/nac_vuc_audio_offline.c"
FIXTURE = ROOT / "tools/make_rct_fixture.py"
DROPIN = """[Unit]
Wants=nac-audio-rct.service
After=nac-audio-rct.service
# nac-audio-rct.service is a *condition*-skipped unit when no persist medium is
# attached, so its Requires= no longer blocks this adapter. The adapter's only
# persistence input is the resource table that staging unit writes (the RCT
# rows FILE_OVIP_LUC_AUDIO_SRC / ERG_OVIP_ENT_AM_AUDIO_SOURCE), so it is not
# applicable without one either: carry the same condition instead of starting
# the shipped adapter half-configured. With a staged medium both units start.
ConditionPathIsMountPoint=/Data/mnt-wt
[Service]
StandardError=journal+console
Environment=LD_PRELOAD=/tmp/nac/libNacVucAudioOffline.so
"""


def build_into(work: Path, out: Path, assets: Path, zig: str) -> None:
    work.mkdir(parents=True, exist_ok=True)
    nac_full = work / "nac-full"
    adapter_dropin = nac_full / "run/systemd/system/" \
        "ovip-core-audio-system-adapter.service.d"
    (nac_full / "helpers").mkdir(parents=True, exist_ok=True)
    (nac_full / "scripts").mkdir(parents=True, exist_ok=True)
    (nac_full / "run/systemd/system").mkdir(parents=True, exist_ok=True)
    adapter_dropin.mkdir(parents=True, exist_ok=True)
    obj = work / "vuc-audio-offline.o"
    lib_root = assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
    subprocess.run(
        [zig, "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
         "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-fno-builtin",
         "-fPIC", "-c", "-o", str(obj), str(SOURCE)], check=True)
    subprocess.run(
        [zig, "ld.lld", "-m", "armelf_linux_eabi", "-shared",
         "--hash-style=both", "--allow-shlib-undefined",
         "-o", str(nac_full / "helpers/libNacVucAudioOffline.so"), str(obj),
         str(lib_root / "lib/libc.so.6"),
         str(lib_root / "lib/libdl.so.2")], check=True)
    subprocess.run(
        [sys.executable, str(FIXTURE), "--preset", "audio-adapter",
         "--out", str(nac_full / "helpers/audio-adapter.itz")], check=True)
    shutil.copyfile(OVERLAY / "stage-audio-rct.sh",
                    nac_full / "scripts/stage-audio-rct.sh")
    shutil.copyfile(OVERLAY / "nac-audio-rct.service",
                    nac_full / "run/systemd/system/nac-audio-rct.service")
    (adapter_dropin / "zz-nac-vuc-audio-offline.conf").write_text(DROPIN)
    out.parent.mkdir(parents=True, exist_ok=True)
    pipeline = ("find nac-full -print | sort | cpio -o -H newc | gzip -c > \"$1\"")
    subprocess.run(["sh", "-eu", "-c", pipeline, "sh", str(out)],
                   cwd=work, check=True)


def material_for(assets: Path, zig: str) -> list[str]:
    lib_root = assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
    material = [
        "code tool=" + overlay_cache.fingerprint_file(Path(__file__)),
        "code fixture=" + overlay_cache.fingerprint_file(FIXTURE),
        "code source=" + overlay_cache.fingerprint_file(SOURCE),
        "overlay_tree=" + overlay_cache.tree_fingerprint(OVERLAY),
        "libc=" + overlay_cache.fingerprint_file(
            lib_root / "lib/libc.so.6", required=False),
        "libdl=" + overlay_cache.fingerprint_file(
            lib_root / "lib/libdl.so.2", required=False),
        "zig=" + (overlay_cache.tool_fingerprint(Path(zig))
                  if Path(zig).is_file() else f"missing:{zig}"),
        "codec=cpio-newc+gzip",
    ]
    return material


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--assets", required=True, type=Path)
    parser.add_argument("--zig", required=True)
    args = parser.parse_args(argv)
    material = material_for(args.assets, args.zig)

    def producer(target: Path) -> None:
        with tempfile.TemporaryDirectory(prefix="nac-vuc-audio-work-") as tmp:
            build_into(Path(tmp), target, args.assets, args.zig)

    overlay_cache.cached_file(
        "vuc-audio-offline-overlay", material, args.out, producer,
        mode=0o644)
    print(f"NAC_STOCK_VUC_AUDIO_OFFLINE overlay={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
