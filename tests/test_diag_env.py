#!/usr/bin/env python3
"""The tile/HOME diagnostic env must not ride on the 1015-byte entry line."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qemu_rt3  # noqa: E402

# Mirrors the m21b command's guest-relevant assignments (NAC_RT_*/W1/HOME).
SAMPLE = {
    'NAC_RT_SMP': '1', 'NAC_RT_TCG_THREAD': 'multi',
    'NAC_RT_SYSTEMD_SHIM': '1', 'NAC_RT_SEED_LUC': '1',
    'NAC_RT_LUC_SESSION': '1', 'NAC_RT_FAKE_UNITS': '1',
    'NAC_RT_SEED_HMI_LUC': '1', 'NAC_RT_SEED_RCT': '1',
    'NAC_RT_APP_SERVICES': '1', 'NAC_W1_BROKER_HOOK': '1',
    'NAC_W1_ONCE': '1', 'NAC_RT_TILE_LUC_SET_APP': '1',
    'NAC_RT_DBUS_WATCH': '1', 'NAC_RT_DBUS_WATCH_SECS': '3600',
    'NAC_RT_DLT': '1', 'NAC_RT_RUNUP_HOLD': '1',
    'NAC_RT_RUNUP_HOLD_SECS': '20', 'NAC_HOME_HKS': '1',
    'NAC_HOME_TRACE': '1',
    # B8 stall observers: the preload path list is longer than what is left on
    # the entry line after the rest of a diagnostic lane, so it must ride the
    # preamble like the tile/HOME keys.
    'NAC_MASTER_PRELOAD': '/tmp/nac/libNacMasterStallTiming.so:'
                           '/tmp/nac/libNacMasterStallDump.so',
    'NAC_MASTER_DUMP_ON_STALL': '1',
}


class DiagEnvTest(unittest.TestCase):
    def test_split_moves_diagnostics_out_of_the_entry_line(self):
        pre, inline = qemu_rt3.split_diag_env(SAMPLE)
        self.assertIn('NAC_RT_RUNUP_HOLD', pre)
        self.assertIn('NAC_HOME_HKS', pre)
        self.assertIn('NAC_RT_DBUS_WATCH', pre)
        self.assertIn('NAC_RT_DLT', pre)
        self.assertIn('NAC_RT_TILE_LUC_SET_APP', pre)
        self.assertIn('NAC_MASTER_PRELOAD', pre)
        self.assertIn('NAC_MASTER_DUMP_ON_STALL', pre)
        self.assertIn('NAC_RT_SEED_RCT', inline)
        self.assertIn('NAC_W1_BROKER_HOOK', inline)
        self.assertIn('NAC_RT_SMP', inline)

    def test_home_force_req_and_candidates_are_exported(self):
        """The m22 re-assert opt-in and the 0x24 fallback must reach the guest.

        Both live under NAC_HOME_, so the existing prefix already moves them to
        the preamble; this pins that they are not accidentally left inline.
        """
        pre, inline = qemu_rt3.split_diag_env({
            'NAC_HOME_FORCE_REQ': '1',
            'NAC_HOME_CMD_CANDIDATES': '36,32',
            'NAC_RT_SMP': '1'})
        self.assertEqual(pre.get('NAC_HOME_FORCE_REQ'), '1')
        self.assertEqual(pre.get('NAC_HOME_CMD_CANDIDATES'), '36,32')
        self.assertEqual(inline.get('NAC_RT_SMP'), '1')
        lines = qemu_rt3.diag_export_lines(pre)
        self.assertTrue(any('NAC_HOME_CMD_CANDIDATES=36,32' in l
                            for l in lines), lines)

    def test_entry_line_fits_after_the_split(self):
        pre, inline = qemu_rt3.split_diag_env(SAMPLE)
        self.assertLessEqual(len(qemu_rt3.guest_entry_command(inline)),
                             qemu_rt3.ENTRY_LINE_LIMIT)
        for line in qemu_rt3.diag_export_lines(pre):
            self.assertLessEqual(len(line), qemu_rt3.ENTRY_LINE_LIMIT)
            self.assertTrue(line.startswith('export '))

    def test_export_lines_are_bounded_and_complete(self):
        big = {f'NAC_TILE_X{i:02d}': 'v' * 60 for i in range(40)}
        lines = qemu_rt3.diag_export_lines(big, limit=300)
        self.assertGreater(len(lines), 1)
        self.assertTrue(all(len(line) <= 300 for line in lines))
        joined = ' '.join(lines)
        for key in big:
            self.assertIn(key + '=', joined)

    def test_send_guest_entry_types_the_preamble_first(self):
        text = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("for line in diag_export_lines(preamble):", text)
        self.assertIn("diag export echo", text)
        # the preamble is typed before the entry payload loop
        pre_at = text.index("for line in diag_export_lines(preamble):")
        entry_at = text.index("for start in range(0, total, ENTRY_CHUNK):")
        self.assertLess(pre_at, entry_at)


if __name__ == "__main__":
    unittest.main()
