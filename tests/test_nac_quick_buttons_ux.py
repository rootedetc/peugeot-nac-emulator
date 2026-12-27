"""Offline quick-button UX for the native Cocoa/SDL2 launcher.

The Tk window itself is not opened. These tests pin the shared labels,
slot discovery CLI, and the launcher hint contract on macOS and Linux.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import nac_quick_buttons as qb  # noqa: E402


class QuickButtonUxTests(unittest.TestCase):
    def test_window_copy_and_slot_command_are_platform_specific(self):
        self.assertEqual(qb.WINDOW_TITLE, "NAC quick buttons")
        self.assertIn("HOME opens the carousel", qb.WINDOW_HINT)
        command = qb.quick_button_command(slot=3)
        self.assertIn("tools/nac_quick_buttons.py --slot 3", command)
        if os.uname().sysname == "Darwin":
            self.assertTrue(command.startswith("/usr/bin/python3 "))
        else:
            self.assertTrue(command.startswith("python3 "))

    def test_cli_help_documents_slot_and_honesty_invariants(self):
        run = subprocess.run(
            [sys.executable, str(REPO / "tools/nac_quick_buttons.py"), "--help"],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("--slot", run.stdout)
        self.assertIn("vehicle_tested=false", run.stdout)
        self.assertIn("installable=false", run.stdout)
        self.assertIn("installability_verified=false", run.stdout)

    def test_cli_requires_slot_or_paths(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("NAC_VUC_")}
        run = subprocess.run(
            [sys.executable, str(REPO / "tools/nac_quick_buttons.py")],
            env=env, capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("--slot", run.stderr)

    def test_idle_slot_fails_closed_before_tk(self):
        with tempfile.TemporaryDirectory() as directory:
            env = {k: v for k, v in os.environ.items()
                   if not k.startswith("NAC_VUC_")}
            env["NAC_QEMU_GATE"] = str(Path(directory) / "gate.lock")
            with patch.dict(os.environ, env, clear=True), patch("sys.stderr"):
                with self.assertRaises(SystemExit) as raised:
                    qb.main(["--slot", "1"])
            self.assertNotEqual(raised.exception.code, 0)

    def test_launcher_prints_slot_quick_button_hint_when_gated(self):
        text = (REPO / "run-native-qemu.sh").read_text()
        self.assertIn('tools/nac_quick_buttons.py --slot %s', text)
        self.assertIn("/usr/bin/python3 tools/nac_quick_buttons.py --slot", text)
        self.assertIn("python3 tools/nac_quick_buttons.py --slot", text)


if __name__ == "__main__":
    unittest.main()
