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


SAMPLE_RATE = 44100


def generate_tone_pcm(seconds: float = 3.0, frequency: float = 440.0) -> bytes:
    """Raw s16le stereo PCM of a steady tone (the native-audio wire format)."""
    frames = int(SAMPLE_RATE * seconds)
    pcm = bytearray()
    for i in range(frames):
        sample = int(0.35 * 32767 * math.sin(2 * math.pi * frequency * i / SAMPLE_RATE))
        pcm += struct.pack("<hh", sample, sample)
    return bytes(pcm)


def encoder_chain() -> list:
    """Host MP3 encoders usable by this interpreter, best first.

    lameenc is the historic path (macOS venv); ffmpeg+libmp3lame is the
    portable fallback so the Linux host does not need that venv.
    """
    chain = []
    try:
        import lameenc  # noqa: F401
        chain.append("lameenc")
    except ImportError:
        pass
    if shutil.which("ffmpeg"):
        chain.append("ffmpeg+libmp3lame")
    return chain


def encode_mp3(pcm: bytes, path: Path) -> dict:
    """Encode s16le stereo PCM to MP3, reporting which host encoder was used."""
    try:
        import lameenc
    except ImportError:
        lameenc = None
    if lameenc is not None:
        encoder = lameenc.Encoder()
        encoder.set_bit_rate(128)
        encoder.set_in_sample_rate(SAMPLE_RATE)
        encoder.set_channels(2)
        encoder.set_quality(2)
        data = encoder.encode(pcm) + encoder.flush()
        path.write_bytes(data)
        return {"encoder": "lameenc", "bytes": len(data)}
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "tone.wav"
            with wave.open(str(wav), "wb") as dst:
                dst.setnchannels(2)
                dst.setsampwidth(2)
                dst.setframerate(SAMPLE_RATE)
                dst.writeframes(pcm)
            subprocess.run(
                [ffmpeg, "-v", "error", "-y", "-i", str(wav), "-codec:a",
                 "libmp3lame", "-b:a", "128k", "-map_metadata", "-1",
                 "-id3v2_version", "0", "-write_id3v2", "0", "-f", "mp3",
                 str(path)], check=True)
        data = path.read_bytes()
        if not data:
            raise RuntimeError("ffmpeg produced an empty MP3")
        return {"encoder": "ffmpeg+libmp3lame", "bytes": len(data)}
    raise RuntimeError(
        "no MP3 encoder on the host: install lameenc (pip install lameenc) "
        "or ffmpeg with libmp3lame")


def generate_tone_mp3(path: Path, seconds: float = 3.0, frequency: float = 440.0) -> dict:
    pcm = generate_tone_pcm(seconds, frequency)
    encoded = encode_mp3(pcm, path)
    mp3 = path.read_bytes()
    return {
        "path": str(path),
        "bytes": len(mp3),
        "sha256": hashlib.sha256(mp3).hexdigest(),
        "frequency_hz": frequency,
        "duration_s": seconds,
        "encoder": encoded["encoder"],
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


SECTOR_SIZE = 512
RESERVED_SECTORS = 32
FAT_COUNT = 2
ROOT_CLUSTER = 2
FSINFO_SECTOR = 1
BACKUP_BOOT_SECTOR = 6
VOLUME_LABEL = b"NACJUKEBOX "  # exactly 11 bytes, space padded
# FAT32 requires more than 65525 clusters; below that the volume is FAT16 and
# Linux/dosfstools warn about (or refuse) the mismatched BPB.
FAT32_MIN_CLUSTERS = 65526


def fat32_geometry(size_mb: int, payload_bytes: int) -> dict:
    """Smallest spec-valid FAT32 geometry that holds the payload.

    The default 32 MiB seed cannot be FAT32 (64 480 clusters at one sector per
    cluster), so the image grows to the 33 MiB minimum instead of emitting a
    BPB the guest kernel only tolerates by luck.
    """
    mb = max(int(size_mb), 1)
    while mb <= 4096:
        sectors = (mb * 1024 * 1024) // SECTOR_SIZE
        for spc in (1, 2, 4, 8, 16, 32, 64, 128):
            fat_sectors = max(128, -(-(sectors // spc) * 4 // SECTOR_SIZE))
            data_start = RESERVED_SECTORS + FAT_COUNT * fat_sectors
            if data_start >= sectors:
                continue
            clusters = (sectors - data_start) // spc
            if clusters < FAT32_MIN_CLUSTERS:
                continue
            cluster_bytes = spc * SECTOR_SIZE
            # One cluster for the root directory, two clusters of slack.
            if payload_bytes > (clusters - 3) * cluster_bytes:
                continue
            return {
                "size_mb": mb,
                "sectors": sectors,
                "sectors_per_cluster": spc,
                "cluster_bytes": cluster_bytes,
                "fat_sectors": fat_sectors,
                "data_start": data_start,
                "clusters": clusters,
                "fat32_min_clusters": FAT32_MIN_CLUSTERS,
            }
        mb += 1
    raise RuntimeError("payload does not fit in a FAT32 volume up to 4096 MiB")


def _write_boot_sector(image: bytearray, geometry: dict) -> None:
    image[0:3] = b"\xeb\x58\x90"
    image[3:11] = b"NACQEMU "
    struct.pack_into("<H", image, 11, SECTOR_SIZE)
    image[13] = geometry["sectors_per_cluster"]
    struct.pack_into("<H", image, 14, RESERVED_SECTORS)
    image[16] = FAT_COUNT
    struct.pack_into("<H", image, 17, 0)   # root entries: 0 on FAT32
    struct.pack_into("<H", image, 19, 0)   # 16-bit sectors: 0 on FAT32
    image[21] = 0xf8                       # fixed media, matches FAT[0]
    struct.pack_into("<H", image, 22, 0)   # 16-bit FAT size: 0 on FAT32
    struct.pack_into("<I", image, 32, geometry["sectors"])
    struct.pack_into("<I", image, 36, geometry["fat_sectors"])
    struct.pack_into("<I", image, 44, ROOT_CLUSTER)
    struct.pack_into("<H", image, 48, FSINFO_SECTOR)
    struct.pack_into("<H", image, 50, BACKUP_BOOT_SECTOR)
    image[64] = 0x80                       # drive number (fixed disk)
    image[66] = 0x29                       # extended boot signature: label valid
    struct.pack_into("<I", image, 67, 0x4e41434a)  # volume id "NACJ"
    image[71:82] = VOLUME_LABEL
    image[82:90] = b"FAT32   "
    image[510:512] = b"\x55\xaa"


def _write_fsinfo(image: bytearray, sector: int, free_clusters: int,
                  next_free: int) -> None:
    offset = sector * SECTOR_SIZE
    struct.pack_into("<I", image, offset + 0, 0x41615252)     # lead signature
    struct.pack_into("<I", image, offset + 484, 0x61417272)   # struct signature
    struct.pack_into("<I", image, offset + 488, free_clusters)
    struct.pack_into("<I", image, offset + 492, next_free)
    struct.pack_into("<I", image, offset + 508, 0xAA550000)   # trail signature


def fsck_fat(image: Path) -> dict:
    """Read-only dosfstools validation of a built image (skipped if absent)."""
    tool = shutil.which("fsck.fat") or shutil.which("dosfsck")
    if not tool:
        return {"tool": None, "checked": False, "clean": None}
    result = subprocess.run([tool, "-n", "-v", str(image)],
                            capture_output=True, text=True)
    output = result.stdout + result.stderr
    markers = ("Warning", "There are differences", "Auto-correcting",
               "Auto-removing", "bad magic", "not valid", "bogus")
    bad = [line.strip() for line in output.splitlines()
           if any(marker in line for marker in markers)]
    return {
        "tool": tool,
        "checked": True,
        "rc": result.returncode,
        "clean": result.returncode == 0 and not bad,
        "defects": bad,
        "output_tail": output[-1200:],
    }


def generate_fat32_image(image: Path, mp3: Path, size_mb: int = 32) -> dict:
    if mp3.is_dir():
        mp3_files = sorted(
            p for p in mp3.iterdir()
            if p.is_file() and p.suffix.lower() in (".mp3", ".wav")
        )
        if not mp3_files:
            raise RuntimeError(f"no .mp3/.wav files found in directory: {mp3}")
    else:
        if not mp3.is_file():
            raise RuntimeError(f"MP3 path not found: {mp3}")
        mp3_files = [mp3]

    payloads = [(p, p.read_bytes()) for p in mp3_files]
    geometry = fat32_geometry(size_mb, sum(len(data) for _p, data in payloads))
    size = geometry["size_mb"] * 1024 * 1024
    sectors = geometry["sectors"]
    spc = geometry["sectors_per_cluster"]
    fat_sectors = geometry["fat_sectors"]
    data_start_sector = geometry["data_start"]
    clusters = geometry["clusters"]
    cluster_bytes = geometry["cluster_bytes"]

    image_data = bytearray(size)
    _write_boot_sector(image_data, geometry)

    fat = bytearray(fat_sectors * SECTOR_SIZE)
    struct.pack_into("<I", fat, 0, 0x0ffffff8)
    struct.pack_into("<I", fat, 4, 0x0fffffff)
    struct.pack_into("<I", fat, ROOT_CLUSTER * 4, 0x0fffffff)  # root dir: EOC

    root_offset = (data_start_sector + (ROOT_CLUSTER - 2) * spc) * SECTOR_SIZE
    next_cluster = ROOT_CLUSTER + 1
    names = []
    used_names = set()
    max_root_entries = spc * SECTOR_SIZE // 32
    # dosfstools requires a volume label in the root directory when the boot
    # sector carries one, so write both (label entry first, as mkfs.fat does).
    label_entry = bytearray(32)
    label_entry[0:11] = VOLUME_LABEL
    label_entry[11] = 0x08  # ATTR_VOLUME_ID
    image_data[root_offset:root_offset + 32] = label_entry
    for idx, (src_mp3, mp3_bytes) in enumerate(payloads[:max_root_entries - 1], start=1):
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
            ext = (src_mp3.suffix.lstrip(".").upper() or "MP3")[:3].ljust(3)
            name83 = f"TRACK{idx:03d}{ext}".encode("ascii")
        used_names.add(name83)
        names.append(f"{name83[:8].decode().strip()}.{name83[8:11].decode().strip()}")

        entry = bytearray(32)
        entry[0:11] = name83
        entry[11] = 0x20
        struct.pack_into("<H", entry, 20, (first_cluster >> 16) & 0xffff)
        struct.pack_into("<H", entry, 26, first_cluster & 0xffff)
        struct.pack_into("<I", entry, 28, len(mp3_bytes))
        entry_off = root_offset + idx * 32
        image_data[entry_off:entry_off + 32] = entry

        data_offset = (data_start_sector + (first_cluster - 2) * spc) * SECTOR_SIZE
        image_data[data_offset:data_offset + len(mp3_bytes)] = mp3_bytes

    # Mirror the FAT to every FAT copy, then finish the FSINFO/backup sectors.
    for copy in range(FAT_COUNT):
        start = (RESERVED_SECTORS + copy * fat_sectors) * SECTOR_SIZE
        image_data[start:start + fat_sectors * SECTOR_SIZE] = fat
    free_clusters = clusters - (next_cluster - ROOT_CLUSTER)
    _write_fsinfo(image_data, FSINFO_SECTOR, free_clusters, next_cluster)
    _write_fsinfo(image_data, BACKUP_BOOT_SECTOR + 1, free_clusters, next_cluster)
    image_data[BACKUP_BOOT_SECTOR * SECTOR_SIZE:
               BACKUP_BOOT_SECTOR * SECTOR_SIZE + SECTOR_SIZE] = image_data[0:SECTOR_SIZE]

    image.parent.mkdir(parents=True, exist_ok=True)
    image.write_bytes(image_data)
    info = {
        "path": str(image),
        "bytes": len(image_data),
        "sha256": hashlib.sha256(image_data).hexdigest(),
        "file": names[0],
        "files": names,
        "partitions": "fat32",
        "geometry": geometry,
    }
    info["fsck"] = fsck_fat(image)
    return info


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


def assets_root() -> Path:
    """Asset tree: NAC_ASSETS when set, else the repo (assets checked in place)."""
    return Path(os.environ.get("NAC_ASSETS") or ROOT)


def rootfs_sha_matches() -> bool:
    env_override = assets_root() / "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
    candidates = [ROOTFS, env_override]
    for candidate in candidates:
        if candidate.is_file():
            return hashlib.sha256(candidate.read_bytes()).hexdigest() == ROOTFS_SHA256
    return False


def build_guest_decoder(out: Path) -> dict:
    """Cross-build nac-mp3-decode for the guest (pinned Zig, vendored minimp3)."""
    if out.is_file() and os.access(out, os.X_OK):
        return {"path": str(out), "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
                "built": False}
    script = ROOT / "emulator-rt/guest-src/build_mp3_decode.sh"
    subprocess.run(["sh", str(script), str(out)], check=True)
    return {"path": str(out), "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
            "built": True}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", help="output directory (default: a fresh temp dir)")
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
        if info["fsck"].get("checked") and not info["fsck"].get("clean"):
            print("NAC_USB_MP3_FSCK_DEFECTS " + " | ".join(info["fsck"]["defects"]),
                  file=sys.stderr)
            return 1
        return 0

    out = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="nac-mp3-probe-"))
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
        "out": str(out),
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
        "rootfs_sha_before": ROOTFS_SHA256 if sha_before else "mismatch",
        "rootfs_sha_match": sha_before,
        "audio_backend": args.audio,
        "host_encoder_chain": encoder_chain(),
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
            "nac-jukebox-observe.sh",
        ):
            shutil.copy2(source / name, native_dir / "scripts" / name)
        (units / "mms.service.d").mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / "mms.conf", units / "mms.service.d/zz-nac-jukebox.conf")
        decoder = build_guest_decoder(out / "nac-mp3-decode")
        shutil.copy2(decoder["path"], native_dir / "scripts" / "nac-mp3-decode")
        (native_dir / "scripts" / "nac-mp3-decode").chmod(0o755)
        jukebox_count = out / "nac-jukebox-count"
        subprocess.run(
            ["sh", str(ROOT / "emulator-rt/guest-src/build_jukebox_count.sh"),
             str(jukebox_count)],
            check=True, env=dict(os.environ, NAC_ASSETS=str(assets_root())))
        shutil.copy2(jukebox_count, native_dir / "scripts" / "nac-jukebox-count")
        (native_dir / "scripts" / "nac-jukebox-count").chmod(0o755)
        summary["mp3_decoder"] = decoder
        shutil.copy2(source / "pulseaudio.conf", units / "pulseaudio.service.d/zz-nac-native.conf")
        shutil.copy2(source / "nac-full-os.conf", units / "nac-full-os.target.d/zz-nac-native.conf")
        shutil.copy2(source / "nac-native-audio.service", units / "nac-native-audio.service")
        shutil.copy2(source / "nac-native-jukebox.service", units / "nac-native-jukebox.service")
        shutil.copy2(source / "nac-jukebox-observe.service", units / "nac-jukebox-observe.service")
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
            assets = str(assets_root())
            qemu = os.environ.get(
                "NAC_QEMU", str(Path.home() / "nac-qemu-native/qemu-system-arm"))
            slot = os.environ.get("NAC_QEMU_SLOT_PREF", "6")
            env = dict(os.environ)
            env.update({
                "NAC_ASSETS": assets,
                "NAC_QEMU": qemu,
                "NAC_QEMU_SLOT": slot,
                "NAC_QEMU_SLOT_PREF": slot,
                "NAC_QEMU_SLOTS": "10",
                "NAC_STOCK_VUC_PERSIST": "1",
                "NAC_STOCK_VUC_HOOK": str(hook),
                "NAC_STOCK_MMS_SERVICE": "1",
                "NAC_NATIVE_DISPLAY": "none",
                "NAC_RT_SMP": "1",
                "NAC_RT_MEM": "1G",
            })
            console = out / ("slot%s-console.log" % slot)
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
