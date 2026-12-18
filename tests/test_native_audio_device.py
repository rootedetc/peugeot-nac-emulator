"""Offline tests for the genuine USB-audio lane (no QEMU, no guest).

The stock 3.10.53 rootfs ships `kernel/sound/usb/snd-usb-audio.ko` and
`modules.alias` carries `usb:v*p*d*dc*dsc*dp*ic01isc01ip*in* snd_usb_audio`, so
QEMU's `usb-audio` device on the emulated ChipIdea bus is a real hardware path
(real-time) instead of the 115200-baud ttymxc1 witness bridge. These tests pin
the argv contract, the host-backend resolution, and the guest card-selection
logic against a fixture /proc/asound tree.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import native_audio_device as device  # noqa: E402

LAUNCHER = ROOT / "run-native-qemu.sh"
GUEST_HELPER = (ROOT / "emulator-rt/guest/stock-overlay/native-audio/"
                       "nac-native-audio.sh")


class BackendResolution(unittest.TestCase):
    def test_headless_never_opens_a_host_device(self):
        self.assertEqual(device.resolve_backend(True, True, None, None), "none")
        self.assertEqual(device.resolve_backend(True, True, None, None, "Darwin"),
                         "none")

    def test_live_defaults_per_platform(self):
        self.assertEqual(device.resolve_backend(True, False, None, None, "Darwin"),
                         "coreaudio")
        self.assertEqual(device.resolve_backend(True, False, None, None, "Linux"),
                         "pa")

    def test_not_live_is_none(self):
        self.assertEqual(device.resolve_backend(False, False, None, None, "Linux"),
                         "none")

    def test_wav_tee_wins_over_a_missing_host_sink(self):
        self.assertEqual(
            device.resolve_backend(True, True, None, "/tmp/out.wav"),
            "wav,path=/tmp/out.wav")

    def test_explicit_backend_wins(self):
        self.assertEqual(
            device.resolve_backend(True, True, "pipewire", None), "pipewire")
        self.assertEqual(
            device.resolve_backend(True, True, "wav", "/tmp/x.wav"),
            "wav,path=/tmp/x.wav")

    def test_unknown_backend_and_ambiguous_tee_are_rejected(self):
        with self.assertRaises(ValueError):
            device.resolve_backend(True, True, "alsa-bogus", None)
        with self.assertRaises(ValueError):
            device.resolve_backend(True, True, "pa", "/tmp/x.wav")
        with self.assertRaises(ValueError):
            device.resolve_backend(True, True, "wav", None)

    def test_whitespace_path_is_rejected(self):
        with self.assertRaises(ValueError):
            device.audio_argv("wav,path=/tmp/a b.wav")


class UsbAudioArgv(unittest.TestCase):
    def test_argv_shape(self):
        argv = device.audio_argv("none")
        self.assertEqual(
            argv,
            ["-audiodev", "none,id=nacaudio",
             "-device", "usb-audio,audiodev=nacaudio,bus=usb-bus.3,"
                        "id=nac-usb-audio"])
        # The verified usb-tablet bus must be the one the card attaches to.
        self.assertIn("usb-bus.3", argv[-1])

    def test_cli_prints_one_line(self):
        out = subprocess.run(
            [sys.executable, str(ROOT / "tools/native_audio_device.py"),
             "--live", "--headless"],
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip().split(),
                         ["-audiodev", "none,id=nacaudio", "-device",
                          "usb-audio,audiodev=nacaudio,bus=usb-bus.3,"
                          "id=nac-usb-audio"])

    def test_cli_prints_resolved_backend(self):
        out = subprocess.run(
            [sys.executable, str(ROOT / "tools/native_audio_device.py"),
             "--live", "--headless", "--wav-tee", "/tmp/nac.wav",
             "--print-backend"],
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "wav,path=/tmp/nac.wav")

    def test_cli_rejects_bad_backend(self):
        out = subprocess.run(
            [sys.executable, str(ROOT / "tools/native_audio_device.py"),
             "--live", "--backend", "nope"],
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 2)
        self.assertIn("unknown audio backend", out.stderr)


class LauncherLane(unittest.TestCase):
    def config(self, *args, **env):
        clean = {k: v for k, v in os.environ.items()
                 if not k.startswith(("NAC_AUDIO_", "NAC_NATIVE_"))}
        clean.update(env)
        return subprocess.run(["sh", str(LAUNCHER), "--print-config", *args],
                              capture_output=True, text=True, env=clean)

    def test_audio_live_is_the_genuine_usb_lane(self):
        out = self.config("--stock-os", "--headless", "--audio-live")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("audio_live=1", out.stdout)
        self.assertIn("audio_device=usb", out.stdout)

    def test_audio_serial_is_opt_in(self):
        out = self.config("--stock-os", "--headless", "--audio-live",
                          "--audio-serial")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("audio_device=serial", out.stdout)
        out = self.config("--stock-os", "--headless", "--audio-live",
                          NAC_AUDIO_SERIAL="1")
        self.assertIn("audio_device=serial", out.stdout)

    def test_no_audio_flags_is_byte_identical_lane(self):
        out = self.config("--stock-os", "--headless")
        self.assertIn("audio_live=0 audio_device=none", out.stdout)

    def test_invalid_serial_value_is_rejected(self):
        out = self.config("--stock-os", "--audio-live", NAC_AUDIO_SERIAL="2")
        self.assertEqual(out.returncode, 2)
        self.assertIn("NAC_AUDIO_SERIAL", out.stderr)

    def test_launcher_keeps_the_witness_fallback_wired(self):
        text = LAUNCHER.read_text()
        self.assertIn("--audio-serial", text)
        # the UART socket is created only under the serial device mode
        self.assertIn('if [ "$audio_device" = serial ] || '
                      '[ -n "${NAC_AUDIO_SOCK:-}" ]; then', text)
        argv_block = text.split("# Genuine hardware audio:", 1)[1]
        argv_block = argv_block.split("# Lane 3 VUC/persist argv", 1)[0]
        self.assertIn("usb-audio,audiodev={AUDIODEV_ID}",
                      (ROOT / "tools/native_audio_device.py").read_text())
        self.assertNotIn("nac-audio.sock", argv_block)
        self.assertIn('if [ "$audio_device" = usb ]; then', text)

    def test_probe_falls_back_instead_of_failing(self):
        text = LAUNCHER.read_text()
        self.assertIn("NAC_NATIVE_AUDIO_FALLBACK reason=qemu-usb-fs-unsupported",
                      text)
        self.assertIn("NAC_AUDIO_USB_PROBE", text)
        # The probe runs the pinned binary paused and must be killable.
        self.assertIn("-S", text)
        self.assertIn("kill -0 \"$probe_pid\"", text)


class GuestCardSelection(unittest.TestCase):
    """prepare/audit pick a real playback card, not "[imxesai"."""

    def fixture(self, root, cards):
        os.makedirs(root, exist_ok=True)
        lines = []
        for index, (card_id, pcm) in cards.items():
            card = os.path.join(root, f"card{index}")
            os.makedirs(card, exist_ok=True)
            with open(os.path.join(card, "id"), "w") as fh:
                fh.write(card_id + "\n")
            if pcm:
                os.makedirs(os.path.join(card, "pcm0p"), exist_ok=True)
            lines.append(f" {index} [{card_id:16s}]: USB-Audio - {card_id}")
        with open(os.path.join(root, "cards"), "w") as fh:
            fh.write("\n".join(lines) + "\n")

    def prepare(self, root):
        out = Path(tempfile.mkdtemp()) / "pulse.pa"
        res = subprocess.run(
            ["sh", str(GUEST_HELPER), "prepare", "/etc/pulse/default.pa",
             str(out)],
            capture_output=True, text=True,
            env=dict(os.environ, NAC_NATIVE_ASOUND_ROOT=str(root)))
        return res, (out.read_text() if out.exists() else "")

    def test_usb_card_with_pcm_is_selected_by_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.fixture(tmp, {0: ("imxesai", False), 1: ("Device", True)})
            res, conf = self.prepare(tmp)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("device=hw:1,0", conf)
            self.assertIn("sink_name=nac_native_alsa", conf)
            self.assertIn("sink=module-alsa-sink", res.stdout)

    def test_no_card_falls_back_to_the_pipe_sink(self):
        with tempfile.TemporaryDirectory() as tmp:
            res, conf = self.prepare(tmp)  # empty tree: no card dirs at all
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("module-pipe-sink", conf)
            self.assertNotIn("hw:[", conf)

    def test_card_without_playback_pcm_is_never_a_sink(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.fixture(tmp, {0: ("imxesai", False)})
            res, conf = self.prepare(tmp)
            self.assertNotIn("module-alsa-sink", conf)
            self.assertIn("module-pipe-sink", conf)

    def test_forced_card_index_is_honoured(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.fixture(tmp, {0: ("imxesai", False), 1: ("Device", True)})
            out = Path(tempfile.mkdtemp()) / "pulse.pa"
            subprocess.run(
                ["sh", str(GUEST_HELPER), "prepare", "/etc/pulse/default.pa",
                 str(out)],
                check=False, capture_output=True,
                env=dict(os.environ, NAC_NATIVE_ASOUND_ROOT=tmp,
                         NAC_NATIVE_AUDIO_CARD="1"))
            self.assertIn("device=hw:1,0", out.read_text())


if __name__ == "__main__":
    unittest.main()
