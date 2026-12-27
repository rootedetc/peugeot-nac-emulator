import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tools/native_audio_mp3_probe.py"
SCRIPT = ROOT / "emulator-rt/guest/stock-overlay/native-audio/nac-native-audio.sh"
LAUNCHER = ROOT / "run-native-qemu.sh"
DECODER_SRC = ROOT / "emulator-rt/guest-src/nac_mp3_decode.c"
DECODER_BUILD = ROOT / "emulator-rt/guest-src/build_mp3_decode.sh"
MINIMP3_DIR = ROOT / "emulator-rt/guest-src/third_party/minimp3"
MINIMP3_H = MINIMP3_DIR / "minimp3.h"
MINIMP3_SHA256 = "4cad6217a2aacbe0a0b3daef92832dc8b3c9157fead653b22d8e725708fb49a1"
sys.path.insert(0, str(ROOT / "tools"))

import native_audio_mp3_probe as probe  # noqa: E402


def runner():
    """The interpreter running these tests (no macOS temp venv dependency)."""
    return sys.executable


def have_encoder():
    return bool(probe.encoder_chain())


def zig_toolchain():
    candidates = [os.environ.get("NAC_MP3_ZIG")]
    if os.environ.get("NAC_ASSETS"):
        candidates.append(str(Path(os.environ["NAC_ASSETS"]) / "tools/zig/zig"))
    candidates.append(str(ROOT / "tools/zig/zig"))
    for candidate in candidates:
        if candidate and os.access(candidate, os.X_OK):
            return candidate
    return None


def host_cc():
    return shutil.which("cc") or shutil.which("gcc")


def elf_machine(path: Path):
    data = path.read_bytes()
    if data[:4] != b"\x7fELF":
        return None
    if data[4] != 1:  # 32-bit
        return None
    return struct.unpack_from("<H", data, 18)[0]


def elf_is_static(path: Path) -> bool:
    """True when the executable has no PT_INTERP (no dynamic loader)."""
    data = path.read_bytes()
    phoff = struct.unpack_from("<I", data, 28)[0]
    phentsize = struct.unpack_from("<H", data, 42)[0]
    phnum = struct.unpack_from("<H", data, 44)[0]
    for index in range(phnum):
        offset = phoff + index * phentsize
        if struct.unpack_from("<I", data, offset)[0] == 3:  # PT_INTERP
            return False
    return True


class NativeAudioMp3Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name)

    def build_tone(self, name="nac-tone-440.mp3"):
        if not have_encoder():
            self.skipTest("no host MP3 encoder (lameenc or ffmpeg+libmp3lame)")
        return probe.generate_tone_mp3(self.out / name)

    def test_probe_generates_real_mp3_fat32_and_summary(self):
        if not have_encoder():
            self.skipTest("no host MP3 encoder (lameenc or ffmpeg+libmp3lame)")
        result = subprocess.run(
            [runner(), str(PROBE), "--out", str(self.out), "--audio", "wav"],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads((self.out / "audio-mp3-summary.json").read_text())
        self.assertFalse(summary["vehicle_tested"])
        self.assertFalse(summary["installable"])
        self.assertFalse(summary["installability_verified"])
        self.assertTrue(summary["host_encoder_chain"])
        self.assertIn(summary["mp3"]["encoder"], summary["host_encoder_chain"])
        mp3 = Path(summary["mp3"]["path"])
        data = mp3.read_bytes()
        self.assertTrue(data.startswith(b"\xff"))
        self.assertGreater(summary["mp3"]["mpeg_sync_frames"], 100)
        image = Path(summary["fat32"]["path"])
        image_data = image.read_bytes()
        self.assertEqual(image_data[510:512], b"\x55\xaa")
        self.assertEqual(image_data[82:90], b"FAT32   ")
        self.assertIn(b"NACTONE MP3", image_data)
        # dosfstools is the independent judge when the host has it.
        fsck = summary["fat32"]["fsck"]
        if fsck["checked"]:
            self.assertTrue(fsck["clean"], fsck["defects"])

    def test_fat32_image_is_spec_valid(self):
        info = self.build_tone()
        image = self.out / "stick.img"
        fat = probe.generate_fat32_image(image, Path(info["path"]))
        data = image.read_bytes()
        geo = fat["geometry"]
        self.assertGreaterEqual(geo["clusters"], 65526,
                                "FAT32 needs more than 65525 clusters")
        self.assertEqual(geo["size_mb"] * 1024 * 1024, len(data))
        self.assertEqual(struct.unpack_from("<H", data, 11)[0], 512)
        self.assertEqual(struct.unpack_from("<I", data, 32)[0], geo["sectors"])
        self.assertEqual(struct.unpack_from("<I", data, 36)[0], geo["fat_sectors"])
        self.assertEqual(struct.unpack_from("<I", data, 44)[0], 2)
        self.assertEqual(struct.unpack_from("<H", data, 48)[0], 1)  # FSINFO
        self.assertEqual(struct.unpack_from("<H", data, 50)[0], 6)  # backup boot
        self.assertEqual(data[66], 0x29, "extended boot signature keeps the label valid")
        self.assertEqual(data[71:82], b"NACJUKEBOX ")
        # FSINFO signatures (all-zero FSINFO makes dosfstools auto-correct).
        self.assertEqual(struct.unpack_from("<I", data, 512)[0], 0x41615252)
        self.assertEqual(struct.unpack_from("<I", data, 512 + 484)[0], 0x61417272)
        self.assertEqual(struct.unpack_from("<I", data, 512 + 508)[0], 0xAA550000)
        # Backup boot sector must mirror the primary one.
        self.assertEqual(data[6 * 512:7 * 512], data[0:512])
        # Both FAT copies must be identical and carry EOC for clusters 0..2.
        fat_bytes = geo["fat_sectors"] * 512
        first = data[32 * 512:32 * 512 + fat_bytes]
        second = data[(32 + geo["fat_sectors"]) * 512:
                      (32 + geo["fat_sectors"]) * 512 + fat_bytes]
        self.assertEqual(first, second)
        self.assertEqual(struct.unpack_from("<I", first, 0)[0] & 0x0fffffff, 0x0ffffff8)
        self.assertEqual(struct.unpack_from("<I", first, 8)[0] & 0x0fffffff, 0x0fffffff)
        # Volume label entry + one archive file entry in the root directory.
        root = (geo["data_start"]) * 512
        self.assertEqual(data[root + 0:root + 11], b"NACJUKEBOX ")
        self.assertEqual(data[root + 11], 0x08)
        entry = data[root + 32:root + 64]
        self.assertEqual(entry[0:11], b"NACTONE MP3")
        self.assertEqual(entry[11], 0x20)
        size = struct.unpack_from("<I", entry, 28)[0]
        self.assertEqual(size, Path(info["path"]).stat().st_size)
        high = struct.unpack_from("<H", entry, 20)[0]
        low = struct.unpack_from("<H", entry, 26)[0]
        cluster = (high << 16) | low
        self.assertEqual(cluster, 3)
        offset = (geo["data_start"] + (cluster - 2) * geo["sectors_per_cluster"]) * 512
        self.assertEqual(data[offset:offset + size],
                         Path(info["path"]).read_bytes())
        self.assertEqual(hashlib.sha256(data).hexdigest(), fat["sha256"])

    def test_fat32_image_passes_dosfstools(self):
        if not (shutil.which("fsck.fat") or shutil.which("dosfsck")):
            self.skipTest("dosfstools not installed")
        info = self.build_tone()
        fat = probe.generate_fat32_image(self.out / "stick.img", Path(info["path"]))
        self.assertTrue(fat["fsck"]["checked"])
        self.assertEqual(fat["fsck"]["rc"], 0, fat["fsck"]["output_tail"])
        self.assertTrue(fat["fsck"]["clean"], fat["fsck"]["defects"])

    def test_fat32_image_grows_for_multiple_tracks(self):
        if not have_encoder():
            self.skipTest("no host MP3 encoder (lameenc or ffmpeg+libmp3lame)")
        tracks = self.out / "tracks"
        tracks.mkdir()
        tone = Path(probe.generate_tone_mp3(self.out / "one.mp3")["path"]).read_bytes()
        (tracks / "a-tone.mp3").write_bytes(tone)
        (tracks / "b-tone.mp3").write_bytes(tone)
        (tracks / "c-big.mp3").write_bytes(b"\x00" * (40 * 1024 * 1024))
        fat = probe.generate_fat32_image(self.out / "stick.img", tracks)
        self.assertEqual(fat["files"], ["A-TONE.MP3", "B-TONE.MP3", "C-BIG.MP3"])
        self.assertGreaterEqual(fat["geometry"]["clusters"], 65526)
        self.assertGreater(fat["geometry"]["size_mb"], 40)
        if fat["fsck"]["checked"]:
            self.assertTrue(fat["fsck"]["clean"], fat["fsck"]["defects"])

    def test_guest_audio_script_rejects_bad_action_and_reports_audit_markers(self):
        bad = subprocess.run(["sh", str(SCRIPT), "bad"], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        audit = subprocess.run(["sh", str(SCRIPT), "audit"], capture_output=True, text=True)
        self.assertEqual(audit.returncode, 0)
        self.assertIn("NAC_NATIVE_AUDIO_AUDIT", audit.stdout)
        self.assertIn("NAC_NATIVE_STORAGE_AUDIT", audit.stdout)
        self.assertIn("NAC_NATIVE_VFAT_AUDIT", audit.stdout)

    def test_probe_reports_coreaudio_and_usb_device_flags(self):
        if not have_encoder():
            self.skipTest("no host MP3 encoder (lameenc or ffmpeg+libmp3lame)")
        result = subprocess.run(
            [runner(), str(PROBE), "--out", str(self.out), "--audio", "coreaudio"],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads((self.out / "audio-mp3-summary.json").read_text())
        self.assertEqual(summary["coreaudio_flag"], "-audiodev coreaudio,id=nacaudio")
        self.assertIn("usb-audio,audiodev=nacaudio", summary["usb_audio_flag"])
        self.assertIn("usb-storage", summary["usb_storage_flags"])
        self.assertTrue(summary["alsa_usb_card"]["ok"])
        self.assertEqual(summary["alsa_usb_card"]["device"], "hw:5,0")

    def test_offline_pipeline_check_covers_macos_linux_and_alsa_5_0(self):
        result = subprocess.run(
            [runner(), str(PROBE), "--check-pipeline"],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertFalse(report["qemu_started"])
        self.assertFalse(report["vehicle_tested"])
        pipeline = report["pipeline"]
        self.assertEqual(pipeline["headless_backend"], "none")
        self.assertEqual(pipeline["alsa_device"], "hw:5,0")
        self.assertIn("nacaudio", pipeline["usb_audio_flag"])
        self.assertIn("usb-bus.1", pipeline["usb_audio_flag_with_storage"])
        self.assertEqual(
            probe.host_audio_pipeline("Darwin")["live_backend"], "coreaudio")
        self.assertEqual(
            probe.host_audio_pipeline("Linux")["live_backend"], "pa")
        self.assertTrue(report["alsa"]["ok"], report["alsa"])
        self.assertIn("card=5 pcm=0 sink=module-alsa-sink",
                      report["alsa"]["stdout"])

    def test_build_fat32_cli_rejects_missing_mp3(self):
        result = subprocess.run(
            [runner(), str(PROBE), "--build-fat32", str(self.out / "missing.mp3"),
             "--image-out", str(self.out / "stick.img")],
            capture_output=True, text=True, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("MP3 path not found", result.stderr)

    def test_no_silence_audio_analyzer_rejects_zero_wav(self):
        wav = self.out / "silence.wav"
        with __import__("wave").open(str(wav), "wb") as dst:
            dst.setnchannels(1)
            dst.setsampwidth(2)
            dst.setframerate(44100)
            dst.writeframes(struct.pack("<" + "h" * 44100, *([0] * 44100)))
        run = subprocess.run(
            [runner(), str(PROBE), "--analyze-wav", str(wav)],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("'non_silent': False", run.stdout)

    def test_tone_pcm_analyzer_accepts_real_tone(self):
        pcm = probe.generate_tone_pcm(seconds=0.5)
        path = self.out / "tone.pcm"
        path.write_bytes(pcm)
        analysis = probe.wrap_raw_pcm_to_wav(path, self.out / "tone.wav")
        self.assertTrue(analysis["non_silent"])
        self.assertEqual(analysis["channels"], 2)
        self.assertGreater(analysis["tone440_energy"], 1e6)

    def test_vendored_minimp3_is_pinned_upstream_bytes(self):
        self.assertTrue(MINIMP3_H.is_file())
        self.assertEqual(hashlib.sha256(MINIMP3_H.read_bytes()).hexdigest(),
                         MINIMP3_SHA256)
        self.assertIn("CC0", (MINIMP3_DIR / "LICENSE").read_text())
        readme = (MINIMP3_DIR / "README.md").read_text()
        self.assertIn("1e6bba12c4e0a9dbe6f6df3f2b63948afd408a13", readme)
        self.assertIn("public domain", readme.lower())

    def test_guest_decoder_builds_static_arm_elf(self):
        if not zig_toolchain():
            self.skipTest("no pinned Zig toolchain (NAC_ASSETS/tools/zig/zig)")
        out = self.out / "nac-mp3-decode-arm"
        result = subprocess.run(
            ["sh", str(DECODER_BUILD), str(out)],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(os.access(out, os.X_OK))
        self.assertEqual(elf_machine(out), 40, "EM_ARM")
        self.assertTrue(elf_is_static(out), "guest decoder must not need a loader")

    def test_host_decoder_decodes_generated_tone(self):
        cc = host_cc()
        if not cc:
            self.skipTest("no host C compiler")
        if not have_encoder():
            self.skipTest("no host MP3 encoder (lameenc or ffmpeg+libmp3lame)")
        binary = self.out / "nac-mp3-decode-host"
        subprocess.run(
            [cc, "-O2", "-I", str(MINIMP3_DIR), "-o", str(binary),
             str(DECODER_SRC), "-lm"],
            check=True, capture_output=True, text=True, timeout=120)
        mp3 = self.out / "tone.mp3"
        probe.generate_tone_mp3(mp3)

        probed = subprocess.run([str(binary), "--probe", str(mp3)],
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(probed.returncode, 0, probed.stderr)
        self.assertEqual(probed.stdout.strip(),
                         "format=s16le rate=44100 channels=2 bitrate_kbps=128")

        pcm = self.out / "tone.pcm"
        with pcm.open("wb") as stream:
            decoded = subprocess.run([str(binary), str(mp3)], stdout=stream,
                                     stderr=subprocess.PIPE, text=True, timeout=120)
        self.assertEqual(decoded.returncode, 0, decoded.stderr)
        self.assertIn("NAC_MP3_DECODE frames=", decoded.stderr)
        analysis = probe.wrap_raw_pcm_to_wav(pcm, self.out / "tone.wav")
        self.assertTrue(analysis["non_silent"])
        self.assertEqual(analysis["channels"], 2)
        self.assertEqual(analysis["sample_rate"], 44100)
        self.assertTrue(2.5 <= analysis["frames"] / 44100.0 <= 3.5,
                        "decoded duration should track the 3 s tone")
        self.assertGreater(analysis["tone440_energy"], 1e6)

    def test_host_decoder_rejects_non_mp3_and_missing_file(self):
        cc = host_cc()
        if not cc:
            self.skipTest("no host C compiler")
        binary = self.out / "nac-mp3-decode-host"
        subprocess.run(
            [cc, "-O2", "-I", str(MINIMP3_DIR), "-o", str(binary),
             str(DECODER_SRC), "-lm"],
            check=True, capture_output=True, text=True, timeout=120)
        junk = self.out / "not-audio.bin"
        junk.write_bytes(b"\x00\x01\x02\x03" * 4096)
        rejected = subprocess.run([str(binary), "--probe", str(junk)],
                                  capture_output=True, text=True, timeout=60)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertEqual(rejected.stdout, "")
        missing = subprocess.run([str(binary), str(self.out / "missing.mp3")],
                                 capture_output=True, text=True, timeout=60)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("cannot open", missing.stderr)

    def test_guest_script_uses_probe_format_for_pacat(self):
        script = SCRIPT.read_text()
        self.assertIn('nac-mp3-decode --probe "$mp3"', script)
        self.assertIn("NAC_NATIVE_MP3_FORMAT", script)
        self.assertIn('--rate="$rate"', script)
        self.assertIn('--channels="$channels"', script)
        self.assertNotIn("--rate=44100 --channels=2", script,
                         "pacat must follow the decoder's native format")

    def test_launcher_builds_decoder_and_has_no_stale_staging_path(self):
        launcher = LAUNCHER.read_text()
        self.assertNotIn("/tmp/w93-5e", launcher)
        self.assertIn("emulator-rt/guest-src/build_mp3_decode.sh", launcher)
        self.assertIn("NAC_MP3_DECODER", launcher)
        self.assertIn("NAC_NATIVE_MP3_DECODER", launcher)

    def test_probe_has_no_stale_macos_paths(self):
        source = PROBE.read_text()
        for stale in ("/tmp/w93-5e", "/Users/" + "marko", "/tmp/w91"):
            self.assertNotIn(stale, source)

    def test_probe_defaults_to_a_fresh_temp_directory(self):
        if not have_encoder():
            self.skipTest("no host MP3 encoder (lameenc or ffmpeg+libmp3lame)")
        result = subprocess.run([runner(), str(PROBE)],
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        out = Path(summary["out"])
        self.addCleanup(shutil.rmtree, out, True)
        self.assertTrue(out.is_dir())
        self.assertNotEqual(out, Path("/tmp/w93-5e"))
        self.assertTrue((out / "audio-mp3-summary.json").is_file())

    def test_probe_prepare_live_stages_built_decoder(self):
        if not have_encoder():
            self.skipTest("no host MP3 encoder (lameenc or ffmpeg+libmp3lame)")
        for tool in ("cpio", "gzip"):
            if not shutil.which(tool):
                self.skipTest(f"{tool} not installed")
        if not zig_toolchain():
            self.skipTest("no pinned Zig toolchain (NAC_ASSETS/tools/zig/zig)")
        result = subprocess.run(
            [runner(), str(PROBE), "--out", str(self.out), "--prepare-live"],
            capture_output=True, text=True, timeout=180)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads((self.out / "audio-mp3-summary.json").read_text())
        self.assertTrue(summary["mp3_decoder"]["built"])
        with (self.out / "nac-native-audio.cpio").open("rb") as stream:
            listing = subprocess.run(["cpio", "-it"], stdin=stream,
                                     capture_output=True, text=True, timeout=60)
        self.assertIn("nac-full/scripts/nac-mp3-decode", listing.stdout)

    def test_generate_fat32_image_accepts_directory_of_wav_tracks(self):
        wav_dir = self.out / "tracks"
        wav_dir.mkdir()
        for name in ("01-one.wav", "02-two.wav", "03-three.wav"):
            (wav_dir / name).write_bytes(b"RIFF" + b"\x00" * 64)
        img = self.out / "jukebox.img"
        meta = probe.generate_fat32_image(img, wav_dir)
        self.assertEqual(meta["files"], ["01-ONE.WAV", "02-TWO.WAV", "03-THREE.WAV"])
        self.assertTrue(img.is_file())

    def _fat_dir_entries(self, image: bytes, geo: dict, cluster: int) -> list:
        """Return (name83, attr, first_cluster, size) for one directory chain."""
        entries = []
        seen = set()
        while cluster >= 2 and cluster < 0x0ffffff8 and cluster not in seen:
            seen.add(cluster)
            offset = (geo["data_start"] + (cluster - 2) * geo["sectors_per_cluster"]) * 512
            blob = image[offset:offset + geo["cluster_bytes"]]
            for i in range(0, len(blob), 32):
                raw = blob[i:i + 32]
                if not raw or raw[0] == 0x00:
                    return entries
                if raw[0] == 0xe5:
                    continue
                attr = raw[11]
                if attr == 0x0f:
                    continue
                first = (struct.unpack_from("<H", raw, 20)[0] << 16) | struct.unpack_from("<H", raw, 26)[0]
                size = struct.unpack_from("<I", raw, 28)[0]
                entries.append((raw[0:11], attr, first, size))
            fat_off = 32 * 512 + cluster * 4
            cluster = struct.unpack_from("<I", image, fat_off)[0] & 0x0fffffff
        return entries

    def test_nested_artist_album_tree_is_preserved_on_fat32(self):
        tree = self.out / "media-jukebox"
        artist_a = tree / "01-fixture-artist"
        artist_b = tree / "02-fixture-artist"
        artist_a.mkdir(parents=True)
        artist_b.mkdir()
        (artist_a / "01-fixture-track-one.wav").write_bytes(b"RIFF" + b"\x01" * 64)
        (artist_a / "02-fixture-track-two.wav").write_bytes(b"RIFF" + b"\x02" * 64)
        (artist_b / "03-fixture-track-three.wav").write_bytes(b"RIFF" + b"\x03" * 64)
        img = self.out / "nested.img"
        meta = probe.generate_fat32_image(img, tree)
        self.assertEqual(meta["layout"], "nested")
        self.assertEqual(
            meta["files"],
            [
                "01-FIXTU/01-FIXTU.WAV",
                "01-FIXTU/02-FIXTU.WAV",
                "02-FIXTU/03-FIXTU.WAV",
            ],
        )
        data = img.read_bytes()
        geo = meta["geometry"]
        root = self._fat_dir_entries(data, geo, 2)
        names = {entry[0]: entry for entry in root}
        self.assertIn(b"01-FIXTU   ", names)
        self.assertIn(b"02-FIXTU   ", names)
        self.assertEqual(names[b"01-FIXTU   "][1] & 0x10, 0x10)
        artist = self._fat_dir_entries(data, geo, names[b"01-FIXTU   "][2])
        artist_names = [entry[0] for entry in artist]
        self.assertEqual(artist_names[0], b".          ")
        self.assertEqual(artist_names[1], b"..         ")
        self.assertIn(b"01-FIXTUWAV", artist_names)
        self.assertIn(b"02-FIXTUWAV", artist_names)
        if meta["fsck"]["checked"]:
            self.assertTrue(meta["fsck"]["clean"], meta["fsck"]["defects"])

    def test_nested_media_jukebox_fixture_tree_builds(self):
        fixture = ROOT / "emulator-rt/guest/assets/media-jukebox"
        if not fixture.is_dir():
            self.skipTest("media-jukebox fixture tree absent")
        img = self.out / "fixture.img"
        meta = probe.generate_fat32_image(img, fixture)
        self.assertEqual(len(meta["files"]), 3)
        self.assertTrue(all("/" in name for name in meta["files"]))
        self.assertEqual(meta["layout"], "nested")
        if meta["fsck"]["checked"]:
            self.assertTrue(meta["fsck"]["clean"], meta["fsck"]["defects"])

    def test_flat_83_collisions_get_deterministic_tilde_suffix(self):
        tracks = self.out / "collide"
        tracks.mkdir()
        (tracks / "same-name-one.wav").write_bytes(b"RIFF" + b"\x11" * 32)
        (tracks / "same-name-two.wav").write_bytes(b"RIFF" + b"\x22" * 32)
        meta = probe.generate_fat32_image(self.out / "collide.img", tracks)
        self.assertEqual(meta["files"], ["SAME-NAM.WAV", "SAME-N~1.WAV"])
        if meta["fsck"]["checked"]:
            self.assertTrue(meta["fsck"]["clean"], meta["fsck"]["defects"])

    def test_collect_audio_files_walks_nested_directories(self):
        tree = self.out / "walk"
        nested = tree / "artist" / "album"
        nested.mkdir(parents=True)
        (tree / "root.mp3").write_bytes(b"\xff\xfb" + b"\x00" * 8)
        (nested / "deep.wav").write_bytes(b"RIFF" + b"\x00" * 8)
        (nested / "skip.txt").write_bytes(b"not audio")
        found = [p.relative_to(tree).as_posix() for p in probe.collect_audio_files(tree)]
        self.assertEqual(found, ["root.mp3", "artist/album/deep.wav"])


if __name__ == "__main__":
    unittest.main()
