#!/usr/bin/env python3
"""Generate and verify a native-audio MP3/QEMU guest probe."""

from __future__ import annotations

import argparse
import hashlib
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
import os
import shlex


ROOT = Path(__file__).resolve().parents[1]
ROOTFS = ROOT / "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
ROOTFS_SHA256 = "6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d"


def generate_tone_mp3(path: Path, seconds: float = 3.0, frequency: float = 440.0) -> dict:
    enc = shutil.which("lameenc")
    python = shutil.which("python3")
    if enc:
        pass
    try:
        import lameenc
    except ImportError as exc:
        raise RuntimeError("lameenc is required: create /tmp/w93-5e-venv or install lameenc") from exc

    rate = 44100
    frames = int(rate * seconds)
    pcm = bytearray()
    for i in range(frames):
        sample = int(0.35 * 32767 * math.sin(2 * math.pi * frequency * i / rate))
        pcm += struct.pack("<hh", sample, sample)
    encoder = lameenc.Encoder()
    encoder.set_bit_rate(128)
    encoder.set_in_sample_rate(rate)
    encoder.set_channels(2)
    encoder.set_quality(2)
    mp3 = encoder.encode(bytes(pcm))
    mp3 += encoder.flush()
    path.write_bytes(mp3)
    return {
        "path": str(path),
        "bytes": len(mp3),
        "sha256": hashlib.sha256(mp3).hexdigest(),
        "frequency_hz": frequency,
        "duration_s": seconds,
        "mpeg_sync_frames": count_mpeg_sync_frames(mp3),
    }


def count_mpeg_sync_frames(data: bytes) -> int:
    count = 0
    i = 0
    while i + 3 < len(data):
        if data[i] == 0xff and data[i + 1] & 0xe0 == 0xe0:
            count += 1
            i += 4
        else:
            i += 1
    return count


def _make_83_name(path: Path, index: int) -> bytes:
    stem = "".join(ch for ch in path.stem.upper() if ch.isalnum() or ch in "_-")
    if not stem:
        stem = f"TRACK{index:02d}"
    stem = stem[:8].ljust(8)
    ext = (path.suffix.lstrip(".").upper() or "MP3")[:3].ljust(3)
    return (stem + ext).encode("ascii")


def generate_fat32_image(image: Path, mp3: Path, size_mb: int = 32) -> dict:
    if mp3.is_dir():
        mp3_files = sorted(
            p for p in mp3.iterdir() if p.is_file() and p.suffix.lower() == ".mp3"
        )
        if not mp3_files:
            raise RuntimeError(f"no .mp3 files found in directory: {mp3}")
    else:
        if not mp3.is_file():
            raise RuntimeError(f"MP3 path not found: {mp3}")
        mp3_files = [mp3]

    total_payload = sum(p.stat().st_size for p in mp3_files)
    needed_mb = max(size_mb, (total_payload // (1024 * 1024)) + 8)
    size = needed_mb * 1024 * 1024
    sector_size = 512
    sectors = size // sector_size
    reserved = 32
    fat_count = 2
    sectors_per_cluster = 1 if needed_mb <= 32 else 8
    fat_sectors = max(128, ((sectors // sectors_per_cluster) * 4 + sector_size - 1) // sector_size)
    root_cluster = 2
    data_start_sector = reserved + fat_count * fat_sectors
    clusters = (sectors - data_start_sector) // sectors_per_cluster

    image_data = bytearray(size)
    image_data[0:3] = b"\xeb\x58\x90"
    image_data[3:11] = b"NACQEMU "
    struct.pack_into("<H", image_data, 11, sector_size)
    image_data[13] = sectors_per_cluster
    struct.pack_into("<H", image_data, 14, reserved)
    image_data[16] = fat_count
    struct.pack_into("<H", image_data, 17, 0)
    struct.pack_into("<H", image_data, 19, 0)
    image_data[21] = 0xf8
    struct.pack_into("<H", image_data, 22, 0)
    struct.pack_into("<H", image_data, 24, 0)
    struct.pack_into("<I", image_data, 32, sectors)
    struct.pack_into("<I", image_data, 36, fat_sectors)
    struct.pack_into("<H", image_data, 40, 0)
    struct.pack_into("<H", image_data, 42, 0)
    struct.pack_into("<I", image_data, 44, root_cluster)
    struct.pack_into("<H", image_data, 48, 1)
    struct.pack_into("<H", image_data, 50, 6)
    struct.pack_into("<I", image_data, 64, 0)
    image_data[66] = 0
    image_data[67] = 0
    image_data[71] = 0
    image_data[82:90] = b"FAT32   "
    image_data[510:512] = b"\x55\xaa"

    fat_offset = reserved * sector_size
    fat = memoryview(image_data)[fat_offset:fat_offset + fat_sectors * sector_size]
    struct.pack_into("<I", fat, 0, 0x0ffffff8)
    struct.pack_into("<I", fat, 4, 0xffffffff)
    struct.pack_into("<I", fat, 8, 0x0ffffff8)

    cluster_bytes = sector_size * sectors_per_cluster
    root_offset = (data_start_sector + (root_cluster - 2) * sectors_per_cluster) * sector_size
    next_cluster = 3
    names: list[str] = []
    used_names: set[bytes] = set()
    max_root_entries = cluster_bytes // 32
    for idx, src_mp3 in enumerate(mp3_files[:max_root_entries], start=1):
        mp3_bytes = src_mp3.read_bytes()
        needed_clusters = max(1, (len(mp3_bytes) + cluster_bytes - 1) // cluster_bytes)
        if next_cluster + needed_clusters >= clusters:
            raise RuntimeError("MP3 set is too large for virtual FAT32 image")
        first_cluster = next_cluster
        for i in range(needed_clusters):
            value = 0x0fffffff if i == needed_clusters - 1 else first_cluster + i + 1
            struct.pack_into("<I", fat, (first_cluster + i) * 4, value)
        next_cluster += needed_clusters

        name83 = b"NACTONE MP3" if len(mp3_files) == 1 and src_mp3.name == "nac-tone-440.mp3" else _make_83_name(src_mp3, idx)
        if name83 in used_names:
            name83 = f"TRACK{idx:03d}MP3".encode("ascii")
        used_names.add(name83)
        names.append(f"{name83[:8].decode().strip()}.{name83[8:11].decode().strip()}")

        entry = bytearray(32)
        entry[0:11] = name83
        entry[11] = 0x20
        struct.pack_into("<H", entry, 20, (first_cluster >> 16) & 0xffff)
        struct.pack_into("<H", entry, 26, first_cluster & 0xffff)
        struct.pack_into("<I", entry, 28, len(mp3_bytes))
        entry_off = root_offset + (idx - 1) * 32
        image_data[entry_off:entry_off + 32] = entry

        data_offset = (data_start_sector + (first_cluster - 2) * sectors_per_cluster) * sector_size
        image_data[data_offset:data_offset + len(mp3_bytes)] = mp3_bytes

    # Copy the FAT to both FAT copies.
    second_fat = (reserved + fat_sectors) * sector_size
    image_data[second_fat:second_fat + fat_sectors * sector_size] = fat

    image.parent.mkdir(parents=True, exist_ok=True)
    image.write_bytes(image_data)
    return {
        "path": str(image),
        "bytes": len(image_data),
        "sha256": hashlib.sha256(image_data).hexdigest(),
        "file": names[0],
        "files": names,
        "partitions": "fat32",
    }


def analyze_wav(path: Path) -> dict:
    with wave.open(str(path), "rb") as src:
        channels = src.getnchannels()
        sample_width = src.getsampwidth()
        rate = src.getframerate()
        frames = src.readframes(src.getnframes())
    if sample_width != 2:
        raise RuntimeError(f"unexpected WAV sample width: {sample_width}")
    values = struct.unpack("<" + "h" * (len(frames) // 2), frames)
    if channels == 2:
        values = values[0::2]
    peak = max((abs(v) for v in values), default=0)
    rms = math.sqrt(sum(v * v for v in values) / max(1, len(values))) if values else 0.0
    # Goertzel tone check around 440 Hz.
    k = int(0.5 + 440.0 * len(values) / rate)
    omega = 2 * math.pi * k / len(values)
    coeff = 2 * math.cos(omega)
    s0 = s1 = s2 = 0.0
    for v in values:
        s0 = v + coeff * s1 - s2
        s2, s1 = s1, s0
    energy = s1 * s1 + s2 * s2 - coeff * s1 * s2
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "channels": channels,
        "sample_width": sample_width,
        "sample_rate": rate,
        "frames": len(values),
        "rms": round(rms, 3),
        "peak": peak,
        "normalized_rms": round(rms / 32768.0, 6),
        "tone440_energy": round(energy, 3),
        "non_silent": rms > 100.0 and peak > 1000,
    }


def wrap_raw_pcm_to_wav(pcm_path: Path, wav_path: Path, channels: int = 2, rate: int = 44100) -> dict:
    raw = pcm_path.read_bytes() if pcm_path.is_file() else b""
    frame_bytes = channels * 2
    aligned = raw[: (len(raw) // frame_bytes) * frame_bytes]
    with wave.open(str(wav_path), "wb") as dst:
        dst.setnchannels(channels)
        dst.setsampwidth(2)
        dst.setframerate(rate)
        dst.writeframes(aligned)
    return analyze_wav(wav_path)


def rootfs_sha_matches() -> bool:
    env_override = Path(os.environ.get("NAC_ASSETS", "/Users/marko/Documents/peugeot")) / "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
    candidates = [ROOTFS, env_override]
    for candidate in candidates:
        if candidate.is_file():
            return hashlib.sha256(candidate.read_bytes()).hexdigest() == ROOTFS_SHA256
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="/tmp/w93-5e")
    parser.add_argument("--audio", choices=("wav", "coreaudio"), default="wav")
    parser.add_argument("--prepare-live", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--analyze-wav")
    parser.add_argument("--build-fat32", help="Build a disposable FAT32 USB image from an MP3 file or directory")
    parser.add_argument("--image-out", help="Output path for --build-fat32")
    args = parser.parse_args()

    if args.build_fat32:
        if not args.image_out:
            raise SystemExit("--build-fat32 requires --image-out")
        info = generate_fat32_image(Path(args.image_out), Path(args.build_fat32))
        print(__import__("json").dumps(info))
        return 0

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    if args.analyze_wav:
        print(analyze_wav(Path(args.analyze_wav)))
        return 0

    mp3 = out / "nac-tone-440.mp3"
    image = out / "nac-jukebox-fat32.img"
    pcm = out / "nac-qemu-capture.pcm"
    wav = out / "nac-qemu-capture.wav"
    mp3_info = generate_tone_mp3(mp3)
    fat_info = generate_fat32_image(image, mp3)
    sha_before = rootfs_sha_matches()
    summary = {
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
        "rootfs_sha_before": ROOTFS_SHA256 if sha_before else "mismatch",
        "rootfs_sha_match": sha_before,
        "audio_backend": args.audio,
        "mp3": mp3_info,
        "fat32": fat_info,
        "host_pcm": str(pcm),
        "host_wav": str(wav),
        "coreaudio_flag": "-audiodev coreaudio,id=snd0",
        "usb_audio_flag": "-device usb-audio,audiodev=snd0,bus=usb-bus.0 (note: sabrelite EHCI is high-speed-only; PulseAudio pipe-sink -> ttymxc1 -> host PCM/CoreAudio used instead)",
        "usb_storage_flags": "-drive file=%s,if=none,id=nacjukebox,format=raw,snapshot=on -device usb-storage,drive=nacjukebox,bus=usb-bus.0" % image,
    }
    (out / "audio-mp3-summary.json").write_text(__import__("json").dumps(summary, indent=2) + "\n")
    if args.live or args.prepare_live:
        native_dir = out / "overlay/nac-full"
        units = native_dir / "run/systemd/system"
        mkdir_units = units / "pulseaudio.service.d"
        mkdir_units.mkdir(parents=True, exist_ok=True)
        (units / "nac-full-os.target.d").mkdir(parents=True, exist_ok=True)
        (native_dir / "scripts").mkdir(parents=True, exist_ok=True)
        source = ROOT / "emulator-rt/guest/stock-overlay/native-audio"
        for name in (
            "nac-native-audio.sh",
        ):
            shutil.copy2(source / name, native_dir / "scripts" / name)
        decoder = out / "nac-mp3-decode"
        if decoder.is_file():
            shutil.copy2(decoder, native_dir / "scripts" / "nac-mp3-decode")
            (native_dir / "scripts" / "nac-mp3-decode").chmod(0o755)
        shutil.copy2(source / "pulseaudio.conf", units / "pulseaudio.service.d/zz-nac-native.conf")
        shutil.copy2(source / "nac-full-os.conf", units / "nac-full-os.target.d/zz-nac-native.conf")
        shutil.copy2(source / "nac-native-audio.service", units / "nac-native-audio.service")
        shutil.copy2(source / "nac-native-jukebox.service", units / "nac-native-jukebox.service")
        cpio = out / "nac-native-audio.cpio"
        cpio_gz = out / "nac-native-audio.cpio.gz"
        with cpio.open("wb") as cpio_output:
            subprocess.run(["sh", "-c", "find nac-full -print | cpio -o -H newc"],
                           cwd=out / "overlay", stdout=cpio_output, check=True)
        subprocess.run(["gzip", "-c", str(cpio)], stdout=cpio_gz.open("wb"), check=True)
        hook = out / "nac-native-audio-hook.sh"
        hook.write_text(
            "#!/bin/sh\n"
            "vuc_cpio=%s\n"
            "vuc_qemu_args=%s\n" % (
                shlex.quote(str(cpio_gz)),
                shlex.quote("-serial file:%s "
                            "-drive file=%s,if=none,id=nacjukebox,format=raw,snapshot=on "
                            "-device usb-storage,drive=nacjukebox,bus=usb-bus.0" % (pcm, image)),
            )
        )
        hook.chmod(0o755)
        summary["live_hook"] = str(hook)
        (out / "audio-mp3-summary.json").write_text(__import__("json").dumps(summary, indent=2) + "\n")
        if args.live:
            if pcm.exists():
                pcm.unlink()
            assets = os.environ.get("NAC_ASSETS", "/Users/marko/Documents/peugeot")
            qemu = "/tmp/w91-qemu-vuc-key/bin/qemu-system-arm"
            if not Path(qemu).is_file():
                qemu = str(Path.home() / "nac-qemu-native/qemu-system-arm")
            env = dict(os.environ)
            env.update({
                "NAC_ASSETS": assets,
                "NAC_QEMU": qemu,
                "NAC_QEMU_SLOT": "6",
                "NAC_QEMU_SLOT_PREF": "6",
                "NAC_QEMU_SLOTS": "10",
                "NAC_STOCK_VUC_PERSIST": "1",
                "NAC_STOCK_VUC_HOOK": str(hook),
                "NAC_STOCK_MMS_SERVICE": "1",
                "NAC_NATIVE_DISPLAY": "none",
                "NAC_RT_SMP": "1",
                "NAC_RT_MEM": "1G",
            })
            console = out / "slot6-console.log"
            command = ["timeout", "-k", "5", "45", "sh", "tools/qemu_gate.sh",
                       "./run-native-qemu.sh", "--stock-os", "--headless"]
            with console.open("wb") as stream:
                result = subprocess.run(command, cwd=ROOT, env=env,
                                        stdout=stream, stderr=subprocess.STDOUT)
            summary["live_rc"] = result.returncode
            summary["live_console"] = str(console)
            sha_after = rootfs_sha_matches()
            summary["rootfs_sha_after"] = ROOTFS_SHA256 if sha_after else "mismatch"
            summary["rootfs_sha_match"] = sha_before and sha_after
            if pcm.is_file() and pcm.stat().st_size > 0:
                summary["wav_analysis"] = wrap_raw_pcm_to_wav(pcm, wav)
            (out / "audio-mp3-summary.json").write_text(__import__("json").dumps(summary, indent=2) + "\n")
            print(console.read_text(errors="replace")[-5000:])
    print(__import__("json").dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
