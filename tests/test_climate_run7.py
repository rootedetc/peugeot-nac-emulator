#!/usr/bin/env python3
"""Offline unit checks for the climate run7 harness changes.

No QEMU, no guest: these pin the two things run7 depends on and that earlier
runs got wrong.

  * tools/climate_witness.py --probe-mode none must install no guest probes
    (the serial mailbox is starved whenever the console is busy; the guest
    prints its own NAC_TILE_CLIMATE_REPORT instead).
  * emulator-rt/guest/nac-tile-apps.sh must keep the guest-side report wired to
    BOTH climate outcomes (miss -> report before return 1, hit -> report before
    and after the stock sltShowClimateScreen call).
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))


class SlotPorts(unittest.TestCase):
    """Fleet brief 2026-11-29: concurrent QEMUs, ports shift 100*(slot-1)."""

    def _mod(self):
        sys.path.insert(0, str(REPO / 'tools'))
        import climate_witness  # noqa: PLC0415
        return climate_witness

    def test_slot_ports_match_the_brief(self):
        c = self._mod()
        self.assertEqual(c.slot_ports(1), (5555, 5662))
        self.assertEqual(c.slot_ports(2), (5655, 5762))
        self.assertEqual(c.slot_ports(3), (5755, 5862))
        # Every slot keeps the guest's app_base = hmi+1 rule satisfiable
        # because the climate port is far above the HMI port.
        for slot in (1, 2, 3):
            hmi, climate = c.slot_ports(slot)
            self.assertGreater(climate, hmi + 1)

    def test_ports_follow_the_gate_slot(self):
        c = self._mod()
        old = os.environ.get('NAC_QEMU_SLOT')
        try:
            os.environ['NAC_QEMU_SLOT'] = '2'
            self.assertEqual(c.resolve_ports(True), (5655, 5762))
            os.environ.pop('NAC_QEMU_SLOT')
            self.assertEqual(c.resolve_ports(True), (5655, 5662))
        finally:
            if old is None:
                os.environ.pop('NAC_QEMU_SLOT', None)
            else:
                os.environ['NAC_QEMU_SLOT'] = old

    def test_guest_env_uses_the_resolved_climate_port(self):
        s = (REPO / 'tools' / 'climate_witness.py').read_text()
        self.assertIn("'NAC_RT_TILE_CLIMATE_PORT': str(climate_port)", s)
        self.assertIn("f'{hmi_port}=hmi,{climate_port}=climate'", s)


class WitnessProbeMode(unittest.TestCase):
    def _run(self, mode):
        # --help exits 0 before any QEMU starts; argument validation happens
        # in argparse, so an unknown mode must be rejected outright.
        cmd = [sys.executable, str(REPO / 'tools/climate_witness.py'),
               '--out', '/tmp/nac-unused', '--probe-mode', mode, '--help']
        return subprocess.run(cmd, capture_output=True, text=True,
                              env=dict(os.environ, PYTHONPATH=str(REPO / 'tools')))

    def test_probe_mode_is_declared(self):
        s = (REPO / 'tools/climate_witness.py').read_text()
        self.assertIn("'--probe-mode'", s)
        self.assertIn("'none'", s)
        self.assertIn("'serial'", s)
        # none must be the default: the guest report is the only channel that
        # survived runs 5 and 6.
        self.assertIn("default='none'", s)

    def test_invalid_probe_mode_rejected(self):
        r = self._run('bogus')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('probe-mode', r.stderr)

    def test_report_markers_are_read_from_the_console(self):
        s = (REPO / 'tools/climate_witness.py').read_text()
        # The witness must surface the guest report as separate evidence.
        self.assertIn('NAC_TILE_CLIMATE_REPORT begin', s)
        self.assertIn('climate-report', s)

    def test_mirror_and_hmi_comparison_stay_explicit(self):
        s = (REPO / 'tools/climate_witness.py').read_text()
        self.assertIn("'00-before-show'", s)
        self.assertIn('same_as_hmi', s)


class GuestClimateReport(unittest.TestCase):
    def setUp(self):
        self.sh = (REPO / 'emulator-rt' / 'guest' / 'nac-tile-apps.sh').read_text()

    def test_report_function_exists(self):
        self.assertIn('climate_report() {', self.sh)

    def test_climate_branch_reports_on_miss_and_hit(self):
        branch = self.sh.split('    climate)\n', 1)[1].split('\n    nav)', 1)[0]
        self.assertGreaterEqual(branch.count('climate_report'), 3)
        # The last owner_or_fail before the retry wait IS the miss path.
        miss = branch.rsplit('owner_or_fail climate com.ovip.hmi.ClimateHMIService; then', 1)[1]
        miss = miss.split('show_domain', 1)[0]
        self.assertIn('climate_report', miss)
        self.assertLess(miss.index('climate_report'), miss.index('return 1'))

    def test_one_qemu_gate_is_unchanged(self):
        gate = (REPO / 'tools' / 'qemu_gate.sh').read_text()
        self.assertIn('qemu', gate.lower())
        self.assertIn('lock', gate.lower())


if __name__ == '__main__':
    unittest.main()
