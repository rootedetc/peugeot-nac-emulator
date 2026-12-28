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
             "-device", "usb-audio,audiodev=nacaudio,bus=usb-bus.0,"
                        "id=nac-usb-audio"])
        # One device per ChipIdea root port: the card takes the free one.
        self.assertIn("usb-bus.0", argv[-1])

    def test_cli_prints_one_line(self):
        out = subprocess.run(
            [sys.executable, str(ROOT / "tools/native_audio_device.py"),
             "--live", "--headless"],
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip().split(),
                         ["-audiodev", "none,id=nacaudio", "-device",
                          "usb-audio,audiodev=nacaudio,bus=usb-bus.0,"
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
            env=dict(os.environ, NAC_NATIVE_ASOUND_ROOT=str(root),
                     NAC_NATIVE_SND_ROOT=str(Path(root) / "snd-empty"),
                     NAC_NATIVE_AUDIO_CARD_WAIT="0"))
        return res, (out.read_text() if out.exists() else "")

    def test_usb_card_with_pcm_is_selected_by_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.fixture(tmp, {0: ("imxesai", False), 1: ("Device", True)})
            res, conf = self.prepare(tmp)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("device=hw:1,0", conf)
            self.assertIn("sink_name=alsa_output.hw_imxesai_0", conf)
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

class ChipideaPortDisjointness(unittest.TestCase):
    """Every lane must claim its own ChipIdea root port.

    sabrelite registers four single-port EHCI buses (usb-bus.0 .. usb-bus.3)
    and the guest-facing lanes pin one device each:

    * usb-bus.0 -- guest usb 1-1 (ci_hdrc.0): free, or USB storage
      (``--usb-mp3`` / ``--nav-map`` / combined usb-bot LUNs)
    * usb-bus.1 -- guest usb 2-1 (ci_hdrc.1): solo ``/dev/persist``, or
      usb-audio when usb-bus.0 holds storage
    * usb-bus.2 -- *not in the shipped board.dtb*: QEMU realizes a device here
      and the guest never sees it (no snd-usb-audio, silent pipe-sink fallback)
    * usb-bus.3 -- guest usb 3-1 (ci_hdrc.2): the usb-tablet the input lane has
      always used

    Two devices on one bus is not a speed problem but a port problem: QEMU's
    realize fails with "tried to attach usb device ... to a bus with no free
    ports" and the whole boot dies before the guest starts. The card used to
    sit on usb-bus.3 next to the tablet, so `--audio-live` could not boot at
    all once the genuine usb-audio lane was armed.
    """

    def test_module_bus_is_the_free_port(self):
        self.assertEqual(device.BUS, "usb-bus.0")

    def test_bus_two_is_never_a_target(self):
        # QEMU builds four ChipIdea controllers, the shipped board.dtb wires
        # three of them (buses .0/.1/.3). A card on .2 is realized and then
        # never enumerated, which is exactly the silent no-sound failure the
        # gated boot showed, so no lane may name it.
        text = LAUNCHER.read_text()
        self.assertNotIn('bus=usb-bus.2', text)
        self.assertNotIn('usb-bus.2', device.BUS)

    def test_launcher_defaults_match_the_module(self):
        text = LAUNCHER.read_text()
        self.assertIn('audio_usb_bus=${NAC_AUDIO_USB_BUS:-usb-bus.0}', text)
        # The card's bus is passed to the tool and reported in every marker.
        self.assertIn('native_audio_device.py --live --bus "$audio_usb_bus"', text)
        self.assertEqual(
            text.count('device=usb-audio bus=$audio_usb_bus'), 3,
            'the unprobed/supported probe verdict and the device marker must '
            'all report the real bus')
        # The probe device takes the same resolved bus, never a literal one.
        self.assertIn('usb-audio,audiodev=nacprobe,bus=$audio_usb_bus', text)
        self.assertNotIn('usb-audio,audiodev=nacprobe,bus=usb-bus', text)

    def test_no_two_lanes_share_a_bus(self):
        launcher = LAUNCHER.read_text()
        # Tablet: the unconditional tail of the QEMU command line.
        self.assertIn('-device usb-tablet,bus=usb-bus.3', launcher)
        # persist medium: the VUC hook is the only writer of that argv word.
        hook = (ROOT / 'tools/native_vuc_persist_hook.sh').read_text()
        self.assertIn('usb-storage,drive=nacvucpersist,bus=usb-bus.1', hook)
        # mp3 medium: solo jukebox stays on bus 0; combined media share a
        # usb-bot on that same port.
        self.assertIn('bus=usb-bus.0', launcher)
        self.assertIn('usb-bot,id=nacusbstorage,bus=usb-bus.0', launcher)
        buses = {'audio': device.BUS, 'tablet': 'usb-bus.3',
                 'persist': 'usb-bus.1'}
        self.assertEqual(sorted(buses.values()), sorted(set(buses.values())),
                         'two lanes claim one single-port bus: %r' % buses)
        self.assertIn('reason=usb-bus.0-holds-storage', launcher)

    def test_override_keeps_the_contract(self):
        argv = device.audio_argv("none", "usb-bus.1")
        self.assertIn("bus=usb-bus.1", argv[-1])
        with self.assertRaises(ValueError):
            device.audio_argv("none", "usb bus 3")

    def test_unusable_buses_are_rejected_before_boot(self):
        # usb-bus.2 realizes in QEMU but is absent from the shipped DTB, so
        # the guest never enumerates the card (silent pipe-sink fallback);
        # usb-bus.3 is the tablet's single port, so the probe alone passing
        # proves nothing about the real command line. Malformed strings
        # must not reach QEMU device-property parsing either.
        for bus in ("usb-bus.2", "usb-bus.3", "usb-bus.99",
                    "usb-bus.0,id=evil", "usb-bus.0 ", ""):
            with self.subTest(bus=bus):
                with self.assertRaises(ValueError):
                    device.audio_argv("none", bus or "usb-bus.2")
        # The launcher validates NAC_AUDIO_USB_BUS the same way, before its
        # probe can print a "supported" verdict for an unusable bus.
        self.assertIn("NAC_AUDIO_USB_BUS must be usb-bus.0 or usb-bus.1",
                      LAUNCHER.read_text())



if __name__ == "__main__":
    unittest.main()
