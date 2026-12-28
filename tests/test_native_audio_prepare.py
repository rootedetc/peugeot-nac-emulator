"""Offline contract tests for the native-audio `prepare` PulseAudio generator.

The generated config picks `module-alsa-sink` only when a real ALSA card with a
playback PCM exists; otherwise it must keep the proven
`module-pipe-sink`/ttymxc1 fallback. These tests drive the shipped script with
realistic procfs trees (real `/proc/asound/cards` textbook formats), so a
regression such as parsing the bracketed card ID ("[imxesai") instead of the
card number fails here without a boot.
"""

import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "emulator-rt/guest/stock-overlay/native-audio/nac-native-audio.sh"

PIPE_LINE = ("load-module module-pipe-sink file=/tmp/nac-native-audio.pcm "
             "sink_name=alsa_output.hw_imxesai_0 format=s16le rate=44100 channels=2")
ALSASINK = "load-module module-alsa-sink sink_name=alsa_output.hw_imxesai_0 device=hw:%s ignore_dB=1 tsched=0"
NATIVE_UNIX = "load-module module-native-protocol-unix"
PIPE_MARKER = ("NAC_NATIVE_AUDIO_PREPARE card=none sink=module-pipe-sink "
               "pcm=/tmp/nac-native-audio.pcm")

# Textbook /proc/asound/cards bodies. Field 1 is the card number, field 2 the
# bracketed card ID; the second physical line belongs to the same card.
HDA_FIRST_CARD = """\
 0 [PCH            ]: HDA-Intel - HDA Intel PCH
                      HDA Intel PCH at 0xf7f10000 irq 33
 1 [HDMI           ]: HDA-Intel - HDA Intel HDMI
                      HDA Intel HDMI at 0xf7f0c000 irq 34
"""

IMX_SINGLE_CARD = """\
 0 [imxesai        ]: imx-audio - imx-audio-esai
                      imx-audio-esai
"""

# Some kernel/ALSA setups print the id unpadded (no trailing spaces before "]"),
# so the bracket-stripping must not depend on column alignment.
IMX_SINGLE_CARD_COMPACT = " 0 [imxesai]: imx-audio - imx-audio-esai\n"

IMX_SPDIF_CAPTURE_ONLY = """\
 0 [imxspdif       ]: imx-spdif - imx-spdif
                      imx-spdif
"""

TWO_IMX_CARDS = """\
 0 [imxspdif       ]: imx-spdif - imx-spdif
                      imx-spdif
 1 [imxaudioxc     ]: imx-audio-xc - imx-audio-xc
                      imx-audio-xc
"""


class NativeAudioPrepareTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.asound = self.work / "asound"
        self.asound.mkdir()
        # Isolate the /dev/snd evidence from the host's own sound devices:
        # without this seam a Linux test host's pcmC0D0p would leak into
        # card_playback_pcm() and flip capture-only fixtures to ALSA.
        self.snd = self.work / "snd"
        self.snd.mkdir()
        self.out = self.work / "pulse-native.pa"

    def write_cards(self, text):
        (self.asound / "cards").write_text(text)

    def add_card(self, number, playbacks=(), captures=(0,)):
        card = self.asound / f"card{number}"
        card.mkdir(exist_ok=True)
        (card / "id").write_text(f"card{number}\n")
        for index in playbacks:
            (card / f"pcm{index}p").mkdir(exist_ok=True)
        for index in captures:
            (card / f"pcm{index}c").mkdir(exist_ok=True)

    def prepare(self, env=None):
        run_env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C",
                   "NAC_ASOUND_ROOT": str(self.asound),
                   "NAC_NATIVE_SND_ROOT": str(self.snd),
                   # The guest prepare waits up to 120 s for a late-appearing
                   # USB card; fixture tests pin that off except the one
                   # delayed-appearance test that overrides it.
                   "NAC_NATIVE_AUDIO_CARD_WAIT": "0"}
        if env:
            run_env.update(env)
        result = subprocess.run(
            ["sh", str(SCRIPT), "prepare", "/etc/pulse/default.pa", str(self.out)],
            capture_output=True, text=True, timeout=20, env=run_env)
        return result

    def prepared_lines(self):
        return self.out.read_text().splitlines()

    def test_usb_card_wins_over_an_earlier_generic_card(self):
        # Only a USB-Audio driver card is a genuine sink in this guest: the
        # imxesai/stub cards expose playback PCMs but have no usable DMA
        # path in the emulator, so an earlier generic card must not win.
        self.write_cards(
            " 0 [PCH            ]: HDA-Intel - HDA Intel PCH\n"
            " 1 [Audio          ]: USB-Audio - QEMU USB Audio\n")
        self.add_card(0, playbacks=(0,), captures=(0,))
        self.add_card(1, playbacks=(3,), captures=(3,))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines(), [
            ".fail",
            ALSASINK % "1,3",
            "set-default-sink alsa_output.hw_imxesai_0",
            NATIVE_UNIX,
        ])
        self.assertEqual(
            result.stdout.strip(),
            "NAC_NATIVE_AUDIO_PREPARE card=1 pcm=3 sink=module-alsa-sink")

    def test_imxesai_playback_alone_keeps_the_pipe_sink(self):
        """Regression: awk $2 produced '[imxesai', so hw:[imxesai,0 was emitted.

        And gated evidence shows imxesai playback evidence alone must NOT
        become the ALSA sink (no usable ESAI DMA in the emulator).
        """
        self.write_cards(IMX_SINGLE_CARD)
        self.add_card(0, playbacks=(0,), captures=(0,))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        config = self.out.read_text()
        self.assertIn(PIPE_LINE, config)
        self.assertNotIn("module-alsa-sink", config)
        for bogus in ("[imxesai", "hw:imxesai", "hw:[", "card=[", "pcm= "):
            with self.subTest(bogus=bogus):
                self.assertNotIn(bogus, config)
                self.assertNotIn(bogus, result.stdout)

    def test_plain_unindented_card_line_still_matches(self):
        self.write_cards("0 [Loopback ]: USB-Audio - Loopback\n"
                         "                      Loopback 1\n")
        self.add_card(0, playbacks=(0,), captures=(0,))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "0,0")

    def test_compact_card_line_without_padding_matches(self):
        """Kernel pads ids to 16 columns, but `0 [Audio]:` must also parse."""
        self.write_cards(" 0 [Audio]: USB-Audio - QEMU USB Audio\n")
        self.add_card(0, playbacks=(0,), captures=(0,))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "0,0")
        self.assertIn("card=0 pcm=0", result.stdout)

    def test_padded_and_full_width_card_ids_both_parse(self):
        for body in (" 0 [Audio           ]: USB-Audio - QEMU USB Audio\n",
                     " 0 [0123456789abcdef]: USB-Audio - device\n"):
            with self.subTest(body=body):
                self.write_cards(body)
                self.add_card(0, playbacks=(0,), captures=(0,))
                result = self.prepare()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.prepared_lines()[1], ALSASINK % "0,0")

    def test_two_digit_card_number_is_kept_whole(self):
        self.write_cards("12 [Audio          ]: USB-Audio - QEMU USB Audio\n")
        self.add_card(12, playbacks=(0,), captures=(0,))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "12,0")
        self.assertIn("card=12 pcm=0", result.stdout)

    def test_no_soundcards_placeholder_body_falls_back(self):
        self.write_cards("--- no soundcards ---\n")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], PIPE_LINE)
        self.assertEqual(result.stdout.strip(), PIPE_MARKER)

    def test_playback_pcm_index_is_carried_into_the_device_string(self):
        self.write_cards(" 0 [Audio          ]: USB-Audio - QEMU USB Audio\n")
        self.add_card(0, playbacks=(2,), captures=(0,))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "0,2")
        self.assertIn("card=0 pcm=2", result.stdout)

    def test_capture_only_card_keeps_the_pipe_sink(self):
        self.write_cards(IMX_SPDIF_CAPTURE_ONLY)
        self.add_card(0, playbacks=(), captures=(0, 1))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines(), [
            ".fail", PIPE_LINE, "set-default-sink alsa_output.hw_imxesai_0", NATIVE_UNIX])
        self.assertEqual(result.stdout.strip(), PIPE_MARKER)

    def test_first_capture_only_card_does_not_hide_the_usb_card(self):
        self.write_cards(
            " 0 [imxspdif       ]: imx-spdif - imx-spdif\n"
            " 1 [Audio          ]: USB-Audio - QEMU USB Audio\n")
        self.add_card(0, playbacks=(), captures=(0,))
        self.add_card(1, playbacks=(0,), captures=(0,))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "1,0")
        self.assertIn("card=1 pcm=0", result.stdout)

    def test_card_without_a_proc_directory_falls_back(self):
        self.write_cards(IMX_SINGLE_CARD)
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], PIPE_LINE)
        self.assertEqual(result.stdout.strip(), PIPE_MARKER)

    def test_no_proc_entry_and_empty_cards_file_fall_back(self):
        missing = self.prepare()
        self.assertEqual(missing.returncode, 0, missing.stderr)
        self.assertEqual(missing.stdout.strip(), PIPE_MARKER)
        self.assertEqual(self.out.read_text(),
                         "\n".join([".fail", PIPE_LINE,
                                    "set-default-sink alsa_output.hw_imxesai_0",
                                    NATIVE_UNIX]) + "\n")
        (self.asound / "cards").write_text("")
        empty = self.prepare()
        self.assertEqual(empty.returncode, 0, empty.stderr)
        self.assertEqual(empty.stdout.strip(), PIPE_MARKER)
        self.assertIn(PIPE_LINE, self.out.read_text())

    def test_only_numeric_playback_pcm_nodes_are_accepted(self):
        self.write_cards(IMX_SINGLE_CARD)
        card = self.asound / "card0"
        card.mkdir()
        (card / "id").write_text("imxesai\n")
        (card / "pcm0p-malformed").mkdir()
        (card / "pcm_dummy").mkdir()
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], PIPE_LINE)
        self.assertEqual(result.stdout.strip(), PIPE_MARKER)

    def test_forced_capture_only_card_keeps_the_pipe_sink(self):
        # A forced card with no playback node must not emit hw:N,0: the
        # generated config starts with .fail, so a bogus ALSA sink aborts
        # PulseAudio instead of falling back to the pipe sink.
        self.write_cards(TWO_IMX_CARDS)
        self.add_card(0, playbacks=(), captures=(0,))
        self.add_card(1, playbacks=(), captures=(0,))
        result = self.prepare(env={"NAC_NATIVE_AUDIO_CARD": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], PIPE_LINE)
        self.assertEqual(result.stdout.strip(), PIPE_MARKER)

    def test_forced_card_uses_its_first_playback_pcm_index(self):
        self.write_cards(TWO_IMX_CARDS)
        self.add_card(0, playbacks=(), captures=(0,))
        self.add_card(1, playbacks=(2,), captures=(0,))
        result = self.prepare(env={"NAC_NATIVE_AUDIO_CARD": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "1,2")

    def test_usb_card_seen_only_via_snd_device_node_drives_the_sink(self):
        # Gated Slot-3 evidence (9-patch QEMU): the stock 3.10 guest registers
        # the USB card (5 [Audio]: USB-Audio) with NO cardN/pcm*p proc node
        # for any card, so a proc-dir-only probe always chose the pipe sink.
        # The /dev/snd playback node PulseAudio opens must count as evidence.
        self.write_cards(IMX_SINGLE_CARD +
                         " 5 [Audio           ]: USB-Audio - QEMU USB Audio\n")
        self.add_card(0, playbacks=(), captures=(0,))
        self.add_card(5, playbacks=(), captures=())
        (self.snd / "pcmC5D0p").touch()
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "5,0")
        self.assertIn("card=5 pcm=0 sink=module-alsa-sink", result.stdout)

    def test_usb_card_seen_only_in_asound_pcm_file_drives_the_sink(self):
        self.write_cards(IMX_SINGLE_CARD +
                         " 5 [Audio           ]: USB-Audio - QEMU USB Audio\n")
        self.add_card(0, playbacks=(), captures=(0,))
        self.add_card(5, playbacks=(), captures=())
        (self.asound / "pcm").write_text(
            "00-00: imxesai : imxesai : playback 0 : capture 0\n"
            "05-00: QEMU USB Audio : QEMU USB Audio : playback 1 : capture 0\n")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "5,0")

    def test_capture_only_asound_pcm_line_keeps_the_pipe_sink(self):
        self.write_cards(IMX_SINGLE_CARD)
        self.add_card(0, playbacks=(), captures=(0,))
        (self.asound / "pcm").write_text(
            "00-00: imxesai : imxesai : playback 0 : capture 1\n")
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], PIPE_LINE)

    def test_late_appearing_usb_card_is_picked_up_by_the_wait(self):
        # PulseAudio can start before udev coldplug probes snd-usb-audio;
        # prepare waits (bounded) for the USB playback evidence instead of
        # deciding the sink from that early snapshot.
        import threading
        self.write_cards(IMX_SINGLE_CARD +
                         " 5 [Audio           ]: USB-Audio - QEMU USB Audio\n")
        self.add_card(0, playbacks=(0,), captures=(0,))
        self.add_card(5, playbacks=(), captures=())
        threading.Timer(2.0, lambda: (self.snd / "pcmC5D0p").touch()).start()
        result = self.prepare(env={"NAC_NATIVE_AUDIO_CARD_WAIT": "10"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.prepared_lines()[1], ALSASINK % "5,0")
        self.assertIn("NAC_NATIVE_AUDIO_CARD_WAIT waited=", result.stdout)
        self.assertIn("found=1 picked=5:0", result.stdout)

    def test_generated_config_is_atomic(self):
        self.write_cards(IMX_SINGLE_CARD)
        self.add_card(0, playbacks=(0,), captures=(0,))
        self.assertEqual(self.prepare().returncode, 0)
        self.assertTrue(self.out.is_file())
        leftovers = [p for p in self.work.iterdir() if p.name.startswith("pulse-native.pa.")]
        self.assertEqual(leftovers, [])

    def test_prepare_requires_both_arguments(self):
        for args in ([], ["/etc/pulse/default.pa"]):
            with self.subTest(args=args):
                result = subprocess.run(
                    ["sh", str(SCRIPT), "prepare", *args],
                    capture_output=True, text=True, timeout=20)
                self.assertNotEqual(result.returncode, 0)

    def test_shipped_script_has_no_dollar_two_procfs_parse(self):
        source = SCRIPT.read_text()
        self.assertNotIn("{print $2; exit}", source)
        self.assertIn("{print $1}", source)


if __name__ == "__main__":
    unittest.main()
