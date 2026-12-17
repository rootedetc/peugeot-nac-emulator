#!/usr/bin/env python3
"""Offline checks for tools/climate_run.sh (the f3 climate lane runner).

No QEMU, no guest, no gate: these pin the read-only launch guard the runner
applies before it asks for a slot.

The card guard must stat the SAME rootfs-sd.img that tools/qemu_rt3.py opens.
It used to check emulator-rt/images/rootfs-sd.img -- a path QEMU never reads --
so the lane blocked on a missing file while the real firmware card was fine.
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))
import firmware_assets  # noqa: E402
import qemu_rt3  # noqa: E402

RUNNER = (REPO / 'tools' / 'climate_run.sh').read_text()
CARD_REL = 'firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img'


def qemu_rt3_rootfs_sd():
    """The rootfs-sd.img qemu_rt3.py opens, relative to the firmware root it
    resolved (NAC_ASSETS first, then the worktree — tools/firmware_assets.py).

    Derived from the module constants, not by parsing the source: the guard
    must stat the same card QEMU would open whichever checkout holds it.
    """
    return str(qemu_rt3.ROOTFS_SD.relative_to(firmware_assets.fw_root()))


class TestCardGuard(unittest.TestCase):
    def test_guard_checks_the_card_qemu_rt3_opens(self):
        expected = qemu_rt3_rootfs_sd()
        self.assertEqual(expected, CARD_REL)
        m = re.search(r'^SD=(\S+)$', RUNNER, re.MULTILINE)
        self.assertIsNotNone(m)
        # The runner resolves the card the same way qemu_rt3 does:
        # $NAC_ASSETS when set, the worktree (cwd) otherwise.
        self.assertEqual(m.group(1), '${NAC_ASSETS:-.}/' + CARD_REL)

    def test_guard_no_longer_checks_the_unused_emulator_rt_path(self):
        self.assertNotIn('emulator-rt/images/rootfs-sd.img', RUNNER)

    def test_guard_is_read_only_and_blocks_before_boot(self):
        guard = RUNNER.split('\nattempt=1\n', 1)[0]
        code = '\n'.join(line for line in guard.splitlines()
                         if not line.lstrip().startswith('#'))
        self.assertIn('[ -f "$SD" ] ||', code)
        self.assertIn('exit 2', code)
        # Nothing that could touch the card or start a guest before the guard.
        for forbidden in ('qemu-system', 'qemu_gate.sh', 'qemu-img',
                          'truncate', 'mkfs', 'dd '):
            self.assertNotIn(forbidden, code)

    def test_runner_parses(self):
        r = subprocess.run(['sh', '-n', str(REPO / 'tools' / 'climate_run.sh')],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == '__main__':
    unittest.main()
