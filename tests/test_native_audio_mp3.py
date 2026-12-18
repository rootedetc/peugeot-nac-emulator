import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tools/native_audio_mp3_probe.py"
SCRIPT = ROOT / "emulator-rt/guest/stock-overlay/native-audio/nac-native-audio.sh"


class NativeAudioMp3Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name)

    def test_probe_generates_real_mp3_fat32_and_summary(self):
        if not shutil.which("python3"):
            self.skipTest("python3 unavailable")
        venv = Path("/tmp/w93-5e-venv/bin/python3")
        runner = venv if venv.is_file() else Path(shutil.which("python3"))
        result = subprocess.run(
            [str(runner), str(PROBE), "--out", str(self.out), "--audio", "wav"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads((self.out / "audio-mp3-summary.json").read_text())
        self.assertFalse(summary["vehicle_tested"])
        self.assertFalse(summary["installable"])
        self.assertFalse(summary["installability_verified"])
        mp3 = Path(summary["mp3"]["path"])
        data = mp3.read_bytes()
        self.assertTrue(data.startswith(b"\xff"))
        self.assertGreater(summary["mp3"]["mpeg_sync_frames"], 100)
        image = Path(summary["fat32"]["path"])
        image_data = image.read_bytes()
        self.assertEqual(image_data[510:512], b"\x55\xaa")
        self.assertEqual(image_data[82:90], b"FAT32   ")
        self.assertIn(b"NACTONE MP3", image_data)

    def test_guest_audio_script_rejects_bad_action_and_reports_audit_markers(self):
        bad = subprocess.run(["sh", str(SCRIPT), "bad"], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        audit = subprocess.run(["sh", str(SCRIPT), "audit"], capture_output=True, text=True)
        self.assertEqual(audit.returncode, 0)
        self.assertIn("NAC_NATIVE_AUDIO_AUDIT", audit.stdout)
        self.assertIn("NAC_NATIVE_STORAGE_AUDIT", audit.stdout)
        self.assertIn("NAC_NATIVE_VFAT_AUDIT", audit.stdout)

    def test_probe_reports_coreaudio_and_usb_device_flags(self):
        venv = Path("/tmp/w93-5e-venv/bin/python3")
        runner = venv if venv.is_file() else Path(shutil.which("python3"))
        result = subprocess.run(
            [str(runner), str(PROBE), "--out", str(self.out), "--audio", "coreaudio"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads((self.out / "audio-mp3-summary.json").read_text())
        self.assertEqual(summary["coreaudio_flag"], "-audiodev coreaudio,id=snd0")
        self.assertIn("usb-audio,audiodev=snd0", summary["usb_audio_flag"])
        self.assertIn("usb-storage", summary["usb_storage_flags"])

    def test_no_silence_audio_analyzer_rejects_zero_wav(self):
        import struct
        import wave
        wav = self.out / "silence.wav"
        with wave.open(str(wav), "wb") as dst:
            dst.setnchannels(1)
            dst.setsampwidth(2)
            dst.setframerate(44100)
            dst.writeframes(struct.pack("<" + "h" * 44100, *([0] * 44100)))
        run = subprocess.run(
            [str(Path("/tmp/w93-5e-venv/bin/python3") if Path("/tmp/w93-5e-venv/bin/python3").is_file()
              else shutil.which("python3")),
             str(PROBE), "--analyze-wav", str(wav)],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("'non_silent': False", run.stdout)
