#!/usr/bin/env python3
"""Offline USB MSC / AudioApi usb1 tracer for Wave 4 44.07.33.32.

Read-only against the firmware tree. Classifies ListDevices replies and
mount tables, pins artifact SHA-256s, and optionally cross-builds the guest
observer with the pinned Zig toolchain. Does not start QEMU.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FW_REL = Path("firmware/w4-44.07.33.32")
ROOTFS_REL = FW_REL / "unpacked/rootfs-nand/ubifs-root"
UI_REL = FW_REL / "unpacked/ui/media/datastore/ui/HMIApplications"

DEVTYPE_INTERNAL = 0x201  # 513, live jukebox ListDevices type
DEVTYPE_MSC = 0x402       # 1026, USB mass-storage
HMI_SRC_USB_1 = 4
HMI_SRC_USB_2 = 5

PINNED = {
    "AUDIO_0009SkinLogic.qml":
        "50d2a94e95db0dd43f4b8074bb2edbf2c57c0c04056bf6ab8b90baa64c69fbfb",
    "MEDIA_0001SkinLogic.qml":
        "b913dd555399a10f8bc1905328b888e22831554d5731fba1d9099577865dab60",
    "AudioButton.qml":
        "5b558d25e5087785213364b7b4d44335b49e8c54a3c297562d65d12e181886f8",
    "libAudioServicesPlugin.so":
        "bb1a1d50a5d7709b230a637239bda890335fa30004f454ce50e7bd6e76e356a6",
    "AudioApp":
        "8e6b174def90eb274aea2515723c08fb55c0e9a98016de1998b756bff073d2f1",
    "AudioSystemAdapter":
        "fe639735617607fe708d364317703389d32b11486e00d566d2e73bef766eb683",
    "AudioManager":
        "93b4915e4f134a3050d4cbfa23bed1d720813072983274c57c22e89f0ec74306",
    "libAudioHMILib.so.1.0.0":
        "8c508e41996392254fcc8796a7869156f536fafde2ea79005be1c9cdec0c1748",
    "libAudioAppLogic.so.1.0.0":
        "330103074c1f71de9ea48065cfedefa817d14356e146846f346a9a06bbd41d14",
    "libaudioapi.so.1.0.0":
        "b808bd135cfdff15e7dea797315620da52af93445ab6b641856ca41b780394c7",
    "libMediaAppLogic.so.1.0.0":
        "6a6a19095602a1960e8f9acdda37f3da408d01acd531e0a87a879a40483019d2",
    "MediaApp":
        "3d08586365342a369bf098aaaa15ad74374bae77e43280906c539accb70e98a5",
    "mms":
        "6fc6c39f1369058c36814db4620cd31bc3bbc490ad2610de0ce407e953f54a76",
    "mms-device-monitor":
        "1e6cc299f5146cb4968e2090427fa9ae3012c1b4a2e4958ea20d1e85d288570f",
    "media-player":
        "ef4780ed634e92e7f82d0656a9e0d89b4e0c997ec4d274ec141a1acd7183bc30",
    "50-mount-usb.rules":
        "fc5e33e6917edf3413efac2b636fd96cc0a66714aaef0e9783db064c803e4085",
    "mms.conf":
        "45de17faa7b9064dfec6e5b2900b0d586bb3683171a096532998f52026d718dc",
}

STRING_RE = re.compile(r'^\s*string\s+"(.*)"\s*$')
INT_RE = re.compile(r'^\s*int32\s+(-?\d+)\s*$')


def asset_roots() -> list[Path]:
    roots: list[Path] = []
    env = os.environ.get("NAC_ASSETS")
    if env:
        roots.append(Path(env))
    roots.append(ROOT)
    return roots


def find_asset(rel: Path) -> Path | None:
    for root in asset_roots():
        cand = root / rel
        if cand.exists():
            return cand
    return None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def firmware_paths() -> dict[str, Path] | None:
    rootfs = find_asset(ROOTFS_REL)
    ui = find_asset(UI_REL)
    if rootfs is None or ui is None:
        return None
    return {
        "AUDIO_0009SkinLogic.qml": ui / "Audio/qml/AudioHMILib/AUDIO_0009SkinLogic.qml",
        "MEDIA_0001SkinLogic.qml": ui / "Media/qml/MediaHMILib/MEDIA_0001SkinLogic.qml",
        "AudioButton.qml": ui / "Audio/qml/AudioHMILib/AudioButton.qml",
        "libAudioServicesPlugin.so":
            rootfs / "usr/lib/ovip/AppFwk/Domains/libAudioServicesPlugin.so",
        "AudioApp": rootfs / "usr/bin/ovip/Audio/AudioApp",
        "AudioSystemAdapter": rootfs / "usr/bin/ovip/Audio/AudioSystemAdapter",
        "AudioManager": rootfs / "usr/bin/AudioManager",
        "libAudioHMILib.so.1.0.0":
            rootfs / "usr/lib/ovip/Audio/libAudioHMILib.so.1.0.0",
        "libAudioAppLogic.so.1.0.0":
            rootfs / "usr/lib/ovip/Audio/libAudioAppLogic.so.1.0.0",
        "libaudioapi.so.1.0.0": rootfs / "usr/lib/libaudioapi.so.1.0.0",
        "libMediaAppLogic.so.1.0.0":
            rootfs / "usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0",
        "MediaApp": rootfs / "usr/bin/ovip/Media/MediaApp",
        "mms": rootfs / "usr/bin/mms",
        "mms-device-monitor": rootfs / "usr/bin/mms-device-monitor",
        "media-player": rootfs / "usr/bin/media-player",
        "50-mount-usb.rules": rootfs / "etc/udev/rules.d/50-mount-usb.rules",
        "mms.conf": rootfs / "etc/mms.conf",
        "msc-player": rootfs / "usr/bin/msc-player",
        "mms-device-monitor.service":
            rootfs / "etc/systemd/system/mms-device-monitor.service",
        "mms.service": rootfs / "etc/systemd/system/mms.service",
    }


def parse_listdevices(text: str) -> list[dict[str, object]]:
    devices: list[dict[str, object]] = []
    strings: list[str] = []
    type_id: int | None = None
    in_struct = False
    if "NoDevicesConnected" in text:
        return devices
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("struct"):
            in_struct = True
            strings = []
            type_id = None
            continue
        if not in_struct:
            continue
        match = STRING_RE.match(raw)
        if match:
            strings.append(match.group(1))
            continue
        match = INT_RE.match(raw)
        if match and type_id is None:
            type_id = int(match.group(1))
            continue
        if line.startswith("}"):
            uuid = strings[1] if len(strings) > 1 else (strings[0] if strings else "")
            devices.append({
                "uuid": uuid,
                "strings": strings,
                "type_id": type_id,
                "type_hex": None if type_id is None else f"0x{type_id:x}",
                "is_msc": type_id == DEVTYPE_MSC,
                "is_jukebox": type_id == DEVTYPE_INTERNAL or uuid == "jukebox",
            })
            in_struct = False
    return devices


def classify_mounts(text: str) -> list[dict[str, str]]:
    rows = []
    for raw in text.splitlines():
        parts = raw.split()
        if len(parts) < 3:
            continue
        dev, mount, fs = parts[0], parts[1], parts[2]
        kind = "other"
        if fs == "vfat" and mount.startswith("/media/") and mount.count("/") == 2:
            if mount in ("/media/jukebox", "/media/nac-jukebox"):
                kind = "jukebox-alias"
            else:
                kind = "stock-usb"
        elif mount == "/media/datastore_rw/jukebox":
            kind = "jukebox-alias"
        rows.append({"device": dev, "mount": mount, "fs": fs, "kind": kind})
    return rows


def msc_uuid_from_mount(mount_uuid: str) -> str:
    """Stock msc-player unique ID: MSC_<FS UUID with hyphens rewritten>."""
    return "MSC_" + str(mount_uuid).replace("-", "_")


def msc_db_candidates(msc_uuid: str, mount_uuid: str | None = None,
                      var_lib: str = "/var/lib", tmp_dir: str = "/tmp") -> list[str]:
    """Persistent and working MMS DB paths for a listed MSC device."""
    paths = [
        f"{var_lib}/mms/{msc_uuid}.db",
        f"{tmp_dir}/mms/{msc_uuid}/{msc_uuid}.db",
    ]
    if mount_uuid:
        paths.append(f"{var_lib}/mms/{mount_uuid}.db")
    return paths


def usb1_ready(mounts: list[dict[str, str]], devices: list[dict[str, object]]) -> dict[str, object]:
    stock = [row for row in mounts if row["kind"] == "stock-usb"]
    msc = [dev for dev in devices if dev.get("is_msc")]
    jukebox = [dev for dev in devices if dev.get("is_jukebox")]
    ready = bool(stock) and bool(msc)
    reason = "msc-listed" if ready else (
        "no-stock-usb-mount" if not stock else "no-msc-device"
    )
    return {
        "usb1": ready,
        "reason": reason,
        "stock_mounts": stock,
        "msc_devices": msc,
        "jukebox_devices": jukebox,
        "hmi_src_usb1": HMI_SRC_USB_1,
        "note": (
            "usb1.available is set true in AudioApiLowerLayerOvip::"
            "buildListOfSources; usb1.enabled follows HMI source index 4, "
            "which Media raises only for a ListDevices MSC (0x402) device. "
            "The MMS index DB is named from the ListDevices UUID "
            "(MSC_<FS_UUID with '-' rewritten to '_'>), not the udev mount "
            "name, and is not required to mark usb_audio available."
        ),
    }


def verify_pins() -> list[str]:
    paths = firmware_paths()
    errors: list[str] = []
    if paths is None:
        return ["firmware tree missing (set NAC_ASSETS)"]
    for name, expected in PINNED.items():
        path = paths[name]
        if not path.is_file():
            errors.append(f"missing {name}: {path}")
            continue
        got = sha256_file(path)
        if got != expected:
            errors.append(f"sha mismatch {name}: {got} != {expected}")
    msc = paths["msc-player"]
    if not msc.is_symlink() or os.readlink(msc) != "media-player":
        errors.append(f"msc-player is not media-player symlink: {msc}")
    return errors


def zig_toolchain() -> str | None:
    for candidate in (
        os.environ.get("NAC_USB_MEDIA_ZIG"),
        os.environ.get("NAC_ASSETS") and
        str(Path(os.environ["NAC_ASSETS"]) / "tools/zig/zig"),
        str(ROOT / "tools/zig/zig"),
    ):
        if candidate and os.access(candidate, os.X_OK):
            return candidate
    return None


def guest_rootfs() -> Path | None:
    return find_asset(ROOTFS_REL)


def build_guest_observe(out: Path) -> None:
    zig = zig_toolchain()
    rootfs = guest_rootfs()
    src = ROOT / "emulator-rt/guest-src/nac_usb_media_observe.c"
    if not zig:
        raise SystemExit("no Zig toolchain (set NAC_ASSETS or NAC_USB_MEDIA_ZIG)")
    if rootfs is None or not (rootfs / "lib/libc.so.6").is_file():
        raise SystemExit("guest libc.so.6 missing (set NAC_ASSETS)")
    out.parent.mkdir(parents=True, exist_ok=True)
    obj = out.with_suffix(".o")
    env = os.environ.copy()
    env.setdefault("ZIG_CACHE_DIR", "/tmp/zig-cache")
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", "/tmp/zig-global-cache")
    subprocess.check_call([
        zig, "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
        "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-fno-builtin",
        "-nostdlib", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fPIC", "-c", "-o", str(obj), str(src),
    ], env=env)
    subprocess.check_call([
        zig, "ld.lld", "-m", "armelf_linux_eabi",
        "--dynamic-linker", "/lib/ld-linux-armhf.so.3",
        "--hash-style=both", "--allow-shlib-undefined",
        "--image-base", "0x10000", "-e", "_start",
        "-o", str(out), str(obj),
        str(rootfs / "lib/libc.so.6"),
    ], env=env)
    obj.unlink(missing_ok=True)
    out.chmod(0o755)
    print(f"NAC_USB_MEDIA_OBSERVE_BUILD out={out} bytes={out.stat().st_size}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pins", action="store_true")
    parser.add_argument("--mounts")
    parser.add_argument("--listdevices")
    parser.add_argument("--build-observe")
    args = parser.parse_args(argv)

    if args.pins:
        errors = verify_pins()
        if errors:
            for item in errors:
                print(f"NAC_USB_MEDIA_PIN fail {item}")
            return 1
        print(f"NAC_USB_MEDIA_PIN ok count={len(PINNED)}")
        return 0
    if args.build_observe:
        build_guest_observe(Path(args.build_observe))
        return 0
    mounts = classify_mounts(Path(args.mounts).read_text() if args.mounts else "")
    devices = parse_listdevices(
        Path(args.listdevices).read_text() if args.listdevices else "")
    verdict = usb1_ready(mounts, devices)
    print(
        "NAC_USB_MEDIA_READY usb1={usb1} reason={reason} "
        "msc={msc} jukebox={jukebox} stock_mounts={mounts}".format(
            usb1=int(bool(verdict["usb1"])),
            reason=verdict["reason"],
            msc=len(verdict["msc_devices"]),
            jukebox=len(verdict["jukebox_devices"]),
            mounts=len(verdict["stock_mounts"]),
        )
    )
    return 0 if verdict["usb1"] else 1


if __name__ == "__main__":
    sys.exit(main())
