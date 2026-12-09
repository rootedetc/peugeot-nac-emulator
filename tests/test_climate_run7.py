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
    """Ports come from tools/qemu_slots.py (main 09f378e); the witness follows
    whatever window the gate assigned, and never hardcodes 5655/5662."""

    def _mod(self):
        sys.path.insert(0, str(REPO / 'tools'))
        import qemu_slots  # noqa: PLC0415
        return qemu_slots

    def test_slot_windows_match_the_brief(self):
        q = self._mod()
        self.assertEqual(q.port_for('hmi', 1), 5555)
        self.assertEqual(q.port_for('hmi', 2), 5655)
        self.assertEqual(q.port_for('hmi', 3), 5755)
        for slot in (1, 2, 3):
            self.assertGreater(q.port_for('climate', slot),
                               q.port_for('hmi', slot))

    def test_witness_takes_its_ports_from_qemu_slots(self):
        s = (REPO / 'tools' / 'climate_witness.py').read_text()
        self.assertIn('import qemu_slots', s)
        self.assertIn("qemu_slots.port_for('hmi', CLIMATE_SLOT)", s)
        self.assertIn("qemu_slots.port_for('climate', CLIMATE_SLOT)", s)
        # The historic hardcoded pair must not come back: it was literally the
        # slot-2 window and collided with the lane that owned that slot.
        self.assertNotIn('HMI_PORT = 5655', s)

    def test_lane_is_not_an_instant_boot_lane(self):
        # Fleet rule 09f378e: non-instant lanes must not arm the parked-capture
        # machinery (its hostfwd collided; run7 died in a 3-guest + build
        # window). The witness states it explicitly.
        s = (REPO / 'tools' / 'climate_witness.py').read_text()
        self.assertIn("'NAC_RT_STREAM_PARK': '0'", s)

    def test_guest_env_uses_the_resolved_climate_port(self):
        s = (REPO / 'tools' / 'climate_witness.py').read_text()
        # The BARE name is what nac-tile-apps.sh reads (NAC_RT_TILE_* has no
        # guest reader; B21, 2026-12-09) and qemu_rt3 forwards it verbatim.
        self.assertIn("'NAC_TILE_CLIMATE_PORT': str(CLIMATE_PORT)", s)
        self.assertIn("'NAC_TILE_PORT_BASE': str(TILE_PORT_BASE)", s)
        self.assertIn("f'{HMI_PORT}=hmi,{CLIMATE_PORT}=climate'", s)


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

    def test_report_prints_both_service_names_and_owner_answers(self):
        # The ownership note's next observation: probe the registered name and
        # the interface/activation alias side by side, from the real bus. A
        # single-name probe cannot distinguish "wrong contract" from "app never
        # registered".
        report = self.sh.split('climate_report() {', 1)[1].split(
            'NAC_TILE_CLIMATE_REPORT end', 1)[0]
        self.assertIn('NAC_TILE_CLIMATE_BUS expected=$CLIMATE_SERVICE', report)
        self.assertIn('NAC_TILE_CLIMATE_OWNER name=$CLIMATE_SERVICE', report)
        self.assertIn('NAC_TILE_CLIMATE_OWNER name=$CLIMATE_ALIAS', report)
        self.assertIn('Introspectable.Introspect', report)
        self.assertIn('NAC_TILE_CLIMATE_OWNER_PID', report)
        # The app's own ownership-step log lines are captured, not guessed.
        self.assertIn('invoking method createAdaptor', report)
        self.assertIn('DBus service config OK', report)

    def test_climate_branch_reports_on_miss_and_hit(self):
        branch = self.sh.split('    climate)\n', 1)[1].split('\n    nav)', 1)[0]
        self.assertGreaterEqual(branch.count('climate_report'), 3)
        # The last owner_or_fail before the retry wait IS the miss path.
        miss = branch.rsplit('owner_or_fail climate "$CLIMATE_SERVICE"; then', 1)[1]
        miss = miss.split('show_domain', 1)[0]
        self.assertIn('climate_report', miss)
        self.assertLess(miss.index('climate_report'), miss.index('return 1'))

    def test_launcher_never_waits_on_the_interface_alias(self):
        self.assertNotIn('owner_or_fail climate com.ovip.hmi.ClimateHMIService',
                         self.sh)
        self.assertNotIn('--dest=com.ovip.hmi.ClimateHMIService', self.sh)

    def test_one_qemu_gate_is_unchanged(self):
        gate = (REPO / 'tools' / 'qemu_gate.sh').read_text()
        self.assertIn('qemu', gate.lower())
        self.assertIn('lock', gate.lower())


if __name__ == '__main__':
    unittest.main()
