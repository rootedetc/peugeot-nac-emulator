#!/usr/bin/env python3
"""The climate witness's guest entry line must fit the serial shell buffer.

The initramfs shell reads the entry line from the serial console and its input
buffer is ~1024 bytes; qemu_rt3.ENTRY_LINE_LIMIT is the enforced cap (1015) and
a longer line loses its tail, which reads as "serial echo stalled" and costs a
whole boot (climate run5 aborted at 1108). NAC_TILE_* diagnostics ride a
separate `export` preamble, so only the inline keys count against the cap.

Offline: no QEMU, no guest. The env below is the one tools/climate_witness.py
sets, so the test fails if a later edit pushes the line past the cap.
"""
import os
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import qemu_rt3  # noqa: E402

# Verbatim from tools/climate_witness.py os.environ.update({...}).
WITNESS_ENV = {
    'NAC_RT_MODE': 'combined',
    'NAC_RT_W': '1920', 'NAC_RT_H': '720',
    'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
    'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
    'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
    'NAC_RT_TRACE_HMI': '1',
    'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
    'NAC_RT_HMI_TAIL': '0', 'NAC_RT_SKIP_BUILD': '1',
    'NAC_RT_SMP': '1', 'NAC_RT_TCG_THREAD': 'multi',
    'NAC_RT_SYSTEMD_SHIM': '1', 'NAC_RT_SEED_LUC': '1',
    'NAC_RT_LUC_SESSION': '1', 'NAC_RT_FAKE_UNITS': '1',
    'NAC_RT_SEED_HMI_LUC': '1',
    'NAC_RT_SEED_HMI_LUC_UNIT': 'ovip-sys-veh-climate',
    'NAC_RT_SEED_RCT': '1', 'NAC_RT_SEED_RCT_FACTORY': '1',
    'NAC_RT_PCL_FIXTURE': '1',
    'NAC_TILE_CLIMATE_WAIT_SECS': '150',
    'NAC_TILE_FAIL_FAST_SECS': '60',
    'NAC_RT_APP_SERVICES': '1',
    'NAC_W1_BROKER_HOOK': '1', 'NAC_W1_ONCE': '1',
    'NAC_RT_TILE_LUC_SET_APP': '1',
    'NAC_RT_DLT': '1', 'NAC_RT_DBUS_TRACE': '1',
    'NAC_MOCK_VEHICLE_TAGIDS': '1',
    'NAC_MOCK_VEHICLE_VERBOSE': '0',
    'NAC_MOCK_VEHICLE_DEFAULT': '1',
    'NAC_TILE_CLIMATE_PORT': '5562',
    'NAC_TILE_PORT_BASE': '5555',
    'NAC_RT_HMI_PORT': '5555',
    'NAC_RT_STREAM_PARK': '0',
}


class EntryLineBudget(unittest.TestCase):
    def test_the_witness_env_fits_the_enforced_cap(self):
        _, inline = qemu_rt3.split_diag_env(WITNESS_ENV)
        line = qemu_rt3.guest_entry_command(inline)
        self.assertLessEqual(len(line), qemu_rt3.ENTRY_LINE_LIMIT,
                             f'entry line {len(line)} B > cap '
                             f'{qemu_rt3.ENTRY_LINE_LIMIT} B: '
                             f'{len(line)} B')

    def test_cap_is_the_documented_1015(self):
        self.assertEqual(qemu_rt3.ENTRY_LINE_LIMIT, 1015)

    def test_r3_switch_reaches_the_guest_via_the_preamble(self):
        # NAC_MOCK_VEHICLE_TAGIDS is what makes the id->signal map measurable;
        # it must reach the guest. Since drive run3 (2026-12-09) the whole
        # NAC_MOCK_VEHICLE_* family rides the short export preamble: the
        # signals fixture alone is ~140 bytes and the drive card entry line
        # hit 1244 bytes against the 1015-byte cap. The preamble is typed
        # before the entry line into the same shell, so the mock sees it.
        pre, inline = qemu_rt3.split_diag_env(WITNESS_ENV)
        self.assertEqual(pre.get('NAC_MOCK_VEHICLE_TAGIDS'), '1')
        self.assertNotIn('NAC_MOCK_VEHICLE_TAGIDS', inline)

    def test_slot_ports_stay_inside_the_cap(self):
        # Slot 10 shifts every port by 900; the longest window must still fit.
        env = dict(WITNESS_ENV)
        env.update({'NAC_RT_HMI_PORT': '6455', 'NAC_TILE_PORT_BASE': '6455',
                    'NAC_TILE_CLIMATE_PORT': '6462'})
        _, inline = qemu_rt3.split_diag_env(env)
        self.assertLessEqual(len(qemu_rt3.guest_entry_command(inline)),
                             qemu_rt3.ENTRY_LINE_LIMIT)

    def test_witness_env_matches_the_source(self):
        """The dict above must not drift from tools/climate_witness.py."""
        src = (REPO / 'tools' / 'climate_witness.py').read_text()
        block = src.split('os.environ.update({', 1)[1].split('})', 1)[0]
        # Keys whose value is computed at run time, not a literal in the block.
        computed = {
            'NAC_RT_SEED_HMI_LUC_UNIT': 'a.luc_unit',
            'NAC_TILE_CLIMATE_PORT': 'str(CLIMATE_PORT)',
            'NAC_TILE_PORT_BASE': 'str(TILE_PORT_BASE)',
            'NAC_RT_HMI_PORT': 'str(HMI_PORT)',
        }
        for key, value in WITNESS_ENV.items():
            if key in computed:
                self.assertIn(f"'{key}': {computed[key]}", block,
                              f'{key} is no longer set from {computed[key]}')
                continue
            self.assertIn(f"'{key}': '{value}'", block,
                          f'{key}={value} is not what the witness sets')


if __name__ == '__main__':
    unittest.main()
