import os
import tempfile
import unittest
from pathlib import Path

from nac_quick_buttons import (BUTTON_COMMANDS, FMUX_BUTTONS, QUEUE_REQUIRED,
                               UNKNOWN_MAPPING, WINDOW_BANNER, WINDOW_HINT,
                               WINDOW_TITLE, button_enabled, lane_feedback,
                               python_for_tk, quick_button_command,
                               send_button, session_hint, tip_for,
                               tk_unavailable_hint)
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

    def test_ten_verified_fmux_buttons_are_enabled_with_a_queue(self):
        self.assertEqual(len(FMUX_BUTTONS), 10)
        self.assertEqual(
            FMUX_BUTTONS,
            ("Media", "Climate", "Navigation", "Driving functions", "Phone",
             "Applications", "Settings", "HOME", "Volume up", "Volume down"))
        with tempfile.TemporaryDirectory() as directory:
            queue = Path(directory) / "nac-vuc-inject.hex"
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            for label in FMUX_BUTTONS:
                with self.subTest(label=label):
                    self.assertTrue(button_enabled(
                        label, path=queue, home_counter=counter))
            self.assertFalse(button_enabled("Back", path=queue,
                                            home_counter=counter))

    def test_home_only_session_disables_non_home_fmux(self):
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            self.assertTrue(button_enabled("HOME", home_counter=counter))
            self.assertFalse(button_enabled("Media", home_counter=counter))
            self.assertIn("queue path", QUEUE_REQUIRED)

    def test_live_counter_and_queue_feedback(self):
        with tempfile.TemporaryDirectory() as directory:
            queue = Path(directory) / "nac-vuc-inject.hex"
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("3\n")
            queue.write_text("aaaa\n")
            text = lane_feedback(queue, counter)
            self.assertIn("HOME counter 3", text)
            self.assertIn("queue 5 B", text)
            send_button(queue, "HOME", home_counter=counter)
            self.assertIn("HOME counter 4", lane_feedback(queue, counter))
            send_button(queue, "Media")
            self.assertGreater(queue.stat().st_size, 5)
            self.assertIn("queue ", lane_feedback(queue, counter))

    def test_tk_hint_covers_macos_and_linux(self):
        hint = tk_unavailable_hint()
        if os.uname().sysname == "Darwin":
            self.assertIn("/usr/bin/python3", hint)
        else:
            self.assertIn("python3-tk", hint)

    def test_window_copy_is_shared_across_platforms(self):
        self.assertEqual(WINDOW_TITLE, "NAC quick buttons")
        self.assertIn("VUC channel 5", WINDOW_BANNER)
        self.assertIn("HOME opens the carousel", WINDOW_HINT)
        self.assertIn("Grey buttons", WINDOW_HINT)
        command = quick_button_command("/tmp/home.count", "/tmp/inject.hex")
        self.assertIn("tools/nac_quick_buttons.py", command)
        self.assertIn("--home-counter /tmp/home.count", command)
        self.assertIn("--queue /tmp/inject.hex", command)
        if os.uname().sysname == "Darwin":
            self.assertEqual(python_for_tk(), "/usr/bin/python3")
            self.assertTrue(command.startswith("/usr/bin/python3 "))
        else:
            self.assertEqual(python_for_tk(), "python3")
            self.assertTrue(command.startswith("python3 "))

    def test_session_hint_names_missing_paths(self):
        self.assertIn("HOME and the 10 verified FMUX keys",
                      session_hint(path="/tmp/q", home_counter="/tmp/h"))
        self.assertIn("Pass --queue", session_hint(home_counter="/tmp/h"))
        self.assertIn("Pass --home-counter", session_hint(path="/tmp/q"))
        self.assertIn("--home-counter", session_hint())

    def test_headless_linux_refuses_before_importing_tk(self):
        from unittest.mock import patch
        import nac_quick_buttons as qb
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            env = {k: v for k, v in os.environ.items()
                   if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
            fake = os.uname_result(("Linux", "host", "0", "0", "x86_64"))
            with patch.object(qb.os, "uname", return_value=fake), \
                    patch.dict(os.environ, env, clear=True), \
                    patch("sys.stderr"):
                with self.assertRaises(SystemExit) as raised:
                    qb.main(["--home-counter", str(counter)])
            self.assertNotEqual(raised.exception.code, 0)
