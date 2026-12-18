import hashlib
import json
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
sys.path.insert(0, str(ROOT / "tools"))

import native_audio_mp3_probe as probe  # noqa: E402


def runner():
    """The interpreter running these tests (no macOS temp venv dependency)."""
    return sys.executable


def have_encoder():
    return bool(probe.encoder_chain())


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
        self.assertEqual(summary["coreaudio_flag"], "-audiodev coreaudio,id=snd0")
        self.assertIn("usb-audio,audiodev=snd0", summary["usb_audio_flag"])
        self.assertIn("usb-storage", summary["usb_storage_flags"])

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


if __name__ == "__main__":
    unittest.main()
