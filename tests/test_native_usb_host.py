# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline USB passthrough argument checks. Never start the VM."""
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class UsbHostTests(unittest.TestCase):
    def config(self, *args):
        return subprocess.run(
            ["sh", "run-native-qemu.sh", "--print-config", *args],
            cwd=ROOT, capture_output=True, text=True,
            env={k: v for k, v in os.environ.items() if not k.startswith("NAC_")},
        )

    def test_opt_in(self):
        default = self.config()
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertNotIn("usb_host=", default.stdout)
        for args in (["--usb-host", "18D1:2d00"], ["--usb-host=18D1:2d00"]):
            result = self.config(*args, "--no-net")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("usb_host=usb-host,bus=usb-bus.0,vendorid=0x18D1,productid=0x2d00", result.stdout)
            self.assertIn(" net=0 ", result.stdout)

    def test_invalid_filters(self):
        for value in ([], [""], ["0000:1234"], ["1234:0000"], ["123:1234"],
                      ["1234:12x4"], ["1234:1234,id=x"], ["1234:12:4"],
                      ["1234:5678", "--usb-host=1111:2222"]):
            with self.subTest(value=value):
                result = self.config("--usb-host", *value)
                self.assertEqual(result.returncode, 2)
                self.assertIn("--usb-host", result.stderr)

    def test_conflicts(self):
        for option in ("--savevm", "--loadvm", "--usb-mp3", "--nav-map", "--audio-live"):
            with self.subTest(option=option):
                args = [] if option == "--audio-live" else ["fixture"]
                result = self.config("--usb-host=1234:5678", option, *args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("--usb-host", result.stderr)
