#!/usr/bin/env python3
"""Per-slot port discipline for the multi-slot QEMU gate (no QEMU needed)."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import uicontrols_ports as up  # noqa: E402
import home_bar_witness as hbw  # noqa: E402


class SlotTest(unittest.TestCase):
    def test_slots_shift_every_55xx_port_by_100(self):
        self.assertEqual(up.port_base(1), 5555)
        self.assertEqual(up.port_base(2), 5655)
        self.assertEqual(up.port_base(3), 5755)
        self.assertEqual(up.port_range(1), "5555-5561")
        self.assertEqual(up.port_range(2), "5655-5661")
        self.assertEqual(up.port_range(3), "5755-5761")

    def test_stream_maps_match_the_fleet_brief(self):
        s2 = up.stream_ports(2)
        self.assertEqual(s2["hmi"], 5655)
        self.assertEqual(s2["media"], 5656)
        self.assertEqual(s2["apps"], 5660)
        self.assertEqual(s2["drive"], 5661)
        self.assertEqual(up.guest_stream(2), "10.0.2.2:5656")
        self.assertEqual(up.guest_stream(3, "apps"), "10.0.2.2:5760")
        self.assertTrue(up.stream_names(1).startswith("5555=hmi"))
        self.assertTrue(up.stream_names(3).startswith("5755=hmi"))

    def test_bad_slots_fall_back_to_slot_1(self):
        self.assertEqual(up.slot_from_env({}), 1)
        self.assertEqual(up.slot_from_env({"NAC_QEMU_SLOT": "x"}), 1)
        self.assertEqual(up.slot_from_env({"NAC_QEMU_SLOT": "9"}), 1)
        self.assertEqual(up.slot_from_env({"NAC_QEMU_SLOT": "3"}), 3)
        with self.assertRaises(ValueError):
            up.port_base(0)

    def test_lane_env_pins_the_guest_and_the_tile_launcher(self):
        env = up.lane_env(2, smp=1)
        self.assertEqual(env["NAC_RT_HMI_PORT"], "5655")
        self.assertEqual(env["NAC_RT_APP_PORT_BASE"], "5656")
        self.assertEqual(env["NAC_TILE_PORT_BASE"], "5655")
        self.assertEqual(env["NAC_RT_SMP"], "1")
        for line in up.export_lines(env):
            self.assertLessEqual(len(line), 900)

    def test_witness_argv_follows_the_slot(self):
        with tempfile.TemporaryDirectory() as td:
            class Args:
                scale = 2

            class W:
                run_dir = Path(td)

            argv2 = hbw.build_argv(W(), Args(), slot=2)
            self.assertEqual(argv2[argv2.index("--ports") + 1], "5655-5661")
            self.assertIn("5655=hmi", argv2[argv2.index("--stream-names") + 1])
            argv1 = hbw.build_argv(W(), Args(), slot=1)
            self.assertEqual(argv1[argv1.index("--ports") + 1], "5555-5561")


class GuestLauncherTest(unittest.TestCase):
    """nac-tile-apps.sh really prints the slot's ports (POSIX sh, no QEMU)."""

    def ports(self, base):
        script = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
        text = script.read_text()
        block = text.split("# tile port binary", 1)[1].split("field() {", 1)[0]
        with tempfile.TemporaryDirectory() as td:
            snippet = Path(td) / "ports.sh"
            snippet.write_text("#!/bin/sh\n" + block +
                               '\nprintf "%s\\n" "$PORTS"\n')
            env = {"PATH": "/usr/bin:/bin"}
            if base is not None:
                env["NAC_TILE_PORT_BASE"] = base
            out = subprocess.run(["sh", str(snippet)], capture_output=True,
                                 text=True, env=env, check=True).stdout
        rows = {}
        for line in out.splitlines():
            parts = line.split()
            if parts:
                rows[parts[0]] = parts[1]
        return rows

    def test_slot_1_keeps_the_historic_ports(self):
        self.assertEqual(self.ports(None)["media"], "5556")
        self.assertEqual(self.ports(None)["drive"], "5561")
        self.assertEqual(self.ports(None)["climate"], "5562")

    def test_slot_2_and_3_shift_by_100(self):
        slot2 = self.ports("5655")
        self.assertEqual(slot2["media"], "5656")
        self.assertEqual(slot2["apps"], "5660")
        self.assertEqual(slot2["climate"], "5662")
        slot3 = self.ports("5755")
        self.assertEqual(slot3["media"], "5756")
        self.assertEqual(slot3["drive"], "5761")

    def test_rt_start_publishes_the_base_to_the_diag_env(self):
        text = (ROOT / "emulator-rt/guest/rt-start.sh").read_text()
        self.assertIn("NAC_TILE_PORT_BASE=${NAC_TILE_PORT_BASE:-$nac_hmi_port}", text)
        self.assertIn("export NAC_TILE_PORT_BASE", text)
        self.assertIn("/tmp/nac-tile-diag.env", text)


if __name__ == "__main__":
    unittest.main()
