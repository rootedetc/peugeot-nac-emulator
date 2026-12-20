import tempfile
import unittest
from pathlib import Path

from nac_quick_buttons import BUTTON_COMMANDS, send_button
from native_vuc_rtp import home_key_frame, queue_text


class QuickButtonsTest(unittest.TestCase):
    def test_home_dry_run_and_queue(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            frame = home_key_frame(0)
            self.assertEqual(send_button(path, "HOME", dry_run=True), frame)
            self.assertFalse(path.exists())
            self.assertEqual(send_button(path, "HOME"), frame)
            self.assertEqual(path.read_text(), queue_text([frame]))

    def test_disabled_controls_never_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            for label, command in BUTTON_COMMANDS.items():
                if command is None:
                    with self.subTest(label=label), self.assertRaises(ValueError):
                        send_button(path, label)
            self.assertFalse(path.exists())

    def test_missing_run_directory_is_not_recreated(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ended-run" / "nac-vuc-inject.hex"
            with self.assertRaises(ValueError):
                send_button(path, "HOME")
            self.assertFalse(path.parent.exists())
