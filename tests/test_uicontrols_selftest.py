#!/usr/bin/env python3
"""No-QEMU check of the two acceptance rules (see tools/uicontrols_selftest.py)."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/uicontrols_selftest.py"


class UIControlsSelftestTest(unittest.TestCase):
    def test_acceptance_rules_are_fail_closed(self):
        proc = subprocess.run([sys.executable, str(TOOL)], cwd=ROOT,
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("fail-closed", proc.stdout)

    def test_no_qemu_and_no_host_ui(self):
        text = TOOL.read_text()
        for forbidden in ("qemu-system", "subprocess.Popen", "tkinter",
                          "queue_input", "set_focus"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
