"""Offline checks for the documented Wave 4 ALSA topology and card selection."""

import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "emulator-rt/guest/stock-overlay/native-audio/"
                 "nac-native-audio.sh")

WAVE4_CARDS = """\
 0 [imxesai        ]: imx-audio - imx-audio-esai
                      imx-audio-esai
 1 [soundbluetooth ]: imx-audio - bluetooth audio
                      bluetooth audio
 2 [soundtexttospee]: imx-audio - text to speech
                      text to speech
 3 [soundsoundgener]: imx-audio - sound generator
                      sound generator
 4 [imxspdif       ]: imx-spdif - imx-spdif
                      imx-spdif
 5 [Audio          ]: USB-Audio - QEMU USB Audio
                      QEMU USB Audio at usb-ci_hdrc.0-1, high speed
"""


class AlsaTopologyDocumentationTests(unittest.TestCase):
    def test_topology_is_documented_in_script(self):
        source = SCRIPT.read_text()
        for token in (
            "imxesai", "0-3",
            "soundbluetooth", "soundtexttospee", "soundsoundgener",
            "imxspdif",
            "primary", "cpmedia", "waveformrec", "debug",
            "synchroloop-0/1",
            "alsa_output.hw_imxesai_0",
        ):
            with self.subTest(token=token):
                self.assertIn(token, source)

    def test_script_remains_valid_posix_shell(self):
        check = subprocess.run(["sh", "-n", str(SCRIPT)],
                               capture_output=True, text=True, timeout=20)
        self.assertEqual(check.returncode, 0, check.stderr)


class Wave4CardSelectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.asound = self.work / "asound"
        self.asound.mkdir()
        self.snd = self.work / "snd"
        self.snd.mkdir()
        self.out = self.work / "pulse-native.pa"
        (self.asound / "cards").write_text(WAVE4_CARDS)
        for number, playbacks in ((0, (0, 1, 2, 3)), (1, (0,)),
                                  (2, (0,)), (3, (0,)), (5, (0,))):
            card = self.asound / f"card{number}"
            card.mkdir()
            (card / "id").write_text(f"card{number}\n")
            for index in playbacks:
                (card / f"pcm{index}p").mkdir()
        card4 = self.asound / "card4"
        card4.mkdir()
        (card4 / "id").write_text("imxspdif\n")
        (card4 / "pcm0c").mkdir()

    def prepare(self, env=None):
        run_env = {
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C",
            "NAC_NATIVE_ASOUND_ROOT": str(self.asound),
            "NAC_NATIVE_SND_ROOT": str(self.snd),
            "NAC_NATIVE_AUDIO_CARD_WAIT": "0",
        }
        if env:
            run_env.update(env)
        return subprocess.run(
            ["sh", str(SCRIPT), "prepare", "/etc/pulse/default.pa",
             str(self.out)],
            capture_output=True, text=True, timeout=20, env=run_env)

    def test_usb_card_is_selected_over_wave4_internal_cards(self):
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = self.out.read_text().splitlines()
        self.assertEqual(
            lines[1],
            "load-module module-alsa-sink sink_name=alsa_output.hw_imxesai_0 "
            "device=hw:5,0 ignore_dB=1 tsched=0")
        self.assertIn("card=5 pcm=0 sink=module-alsa-sink", result.stdout)

    def test_imxesai_devices_zero_to_three_never_become_the_sink(self):
        (self.asound / "cards").write_text(
            " 0 [imxesai        ]: imx-audio - imx-audio-esai\n")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.out.read_text().splitlines()[1],
            "load-module module-pipe-sink file=/tmp/nac-native-audio.pcm "
            "sink_name=alsa_output.hw_imxesai_0 format=s16le rate=44100 "
            "channels=2")


if __name__ == "__main__":
    unittest.main()
