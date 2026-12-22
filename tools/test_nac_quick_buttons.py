import tempfile
import unittest
from pathlib import Path

from nac_quick_buttons import (BUTTON_COMMANDS, UNKNOWN_MAPPING, send_button,
                               tip_for)
from native_vuc_rtp import (VUC_FMUX_KEYS, encode_command, fmux_key_frame,
                            home_key_frame, queue_text)


class QuickButtonsTest(unittest.TestCase):
    def test_home_dry_run_and_queue(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            frame = home_key_frame(0)
            self.assertEqual(send_button(path, "HOME", dry_run=True), frame)
            self.assertFalse(path.exists())
            self.assertEqual(send_button(path, "HOME"), frame)
            self.assertEqual(path.read_text(), queue_text([frame]))

    def test_home_counter_takes_precedence(self):
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            queue = Path(directory) / "nac-vuc-inject.hex"
            counter.write_text("3\n")
            self.assertEqual(send_button(queue, "HOME", home_counter=counter), 4)
            self.assertEqual(counter.read_text(), "4\n")
            self.assertFalse(queue.exists())

    def test_disabled_controls_never_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            disabled = [label for label, cmd in BUTTON_COMMANDS.items()
                        if cmd is None]
            self.assertIn("Recirculation", disabled)
            self.assertIn("Back", disabled)
            for label, command in BUTTON_COMMANDS.items():
                if command is None:
                    with self.subTest(label=label), self.assertRaises(ValueError):
                        send_button(path, label)
            self.assertFalse(path.exists())

    def test_verified_fmux_buttons_queue_their_frames(self):
        expected = {
            "Media": "media",
            "Climate": "climate",
            "Navigation": "nav",
            "Driving functions": "drive",
            "Phone": "phone",
            "Applications": "web",
            "Settings": "config",
            "Volume up": "volume_up",
            "Volume down": "volume_down",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            for index, (label, key) in enumerate(expected.items()):
                with self.subTest(label=label):
                    frame = send_button(path, label)
                    self.assertEqual(frame,
                                     fmux_key_frame(0, VUC_FMUX_KEYS[key]))
                    self.assertEqual(frame[4:9],
                                     b"\x05\x01" + bytes([VUC_FMUX_KEYS[key]])
                                     + b"\x05\x01")
            lines = path.read_text().splitlines()
            self.assertEqual(len(lines), len(expected))
            self.assertEqual(lines[0], encode_command("fmux media").hex())

    def test_non_home_requires_a_queue_path(self):
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            with self.assertRaises(ValueError) as ctx:
                send_button(None, "Media", home_counter=counter)
            self.assertIn("queue path", str(ctx.exception))
            self.assertEqual(counter.read_text(), "0\n")

    def test_tooltips_are_accurate(self):
        self.assertEqual(tip_for("Back"), UNKNOWN_MAPPING)
        self.assertIn("05 01 03 05 01", tip_for("Media"))
        self.assertIn("0x03", tip_for("Media"))
        self.assertIn("05 01 24 05 01", tip_for("HOME"))

    def test_missing_run_directory_is_not_recreated(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ended-run" / "nac-vuc-inject.hex"
            with self.assertRaises(ValueError):
                send_button(path, "HOME")
            self.assertFalse(path.parent.exists())
