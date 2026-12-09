#!/usr/bin/env python3
"""B15: a lane filter must never silently drop an accepted bare env knob.

The SWL lane (tools/swl_validate_session2.py, ``build_lane_assignments``) used
to keep only ``NAC_RT_*``/``NAC_TILE_*``/``NAC_MOCK_*`` names.  The 2026-12-09
L1 run set ``NAC_PROFILE_DET=1`` on the host and the guest still booted
``NAC_RT_PROFILE_MOCK_DET det=0 stock=1``: the filter had dropped the bare
name.  ``NAC_PROFILE_DET``/``NAC_HOME_*`` are read by the guest as BARE names,
so the keep predicate needs them explicitly -- but it must stay specific:
adding a prefix such as ``NAC_HOME_`` wholesale, or passing every host
variable, would leak unrelated host state into the guest entry line.

These tests pin:
  * every accepted bare name survives the SWL lane filter with its value;
  * each guest-read name is also classified ``forwarded:verbatim`` by
    tools/env_forwarding_audit.py against qemu_rt3's real forwarding tuples
    (so this list cannot drift from the one source of forwarding truth);
  * ``NAC_HOME_CMD_RETRIES`` is host/witness-only in qemu_rt3 and documented
    as such -- kept by the lane filter anyway (B15 bug class), never claimed
    as a guest-read knob;
  * the filter is NOT widened (unrelated host names still dropped) and the
    default lane's entry is unchanged;
  * the whole accepted set still fits the 1015-byte serial budget.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import env_forwarding_audit as A  # noqa: E402
import swl_validate_session2 as S  # noqa: E402

SSW = '1,0x24,5'


def _values():
    """One realistic value per accepted bare name."""
    values = {name: '1' for name in S.BARE_GUEST_ENV + S.BARE_HOST_ENV}
    values['NAC_HOME_SSW'] = SSW
    values['NAC_PROFILE_MOCK_OP1_TICKS'] = '15'
    values['NAC_PROFILE_MOCK_OP2_TICKS'] = '45'
    return values


class SwlLaneFilter(unittest.TestCase):
    def test_bare_guest_knobs_survive_the_lane_filter(self):
        values = _values()
        got = S.build_lane_assignments(values)
        missing = [name for name in S.BARE_GUEST_ENV if name not in got]
        self.assertEqual(missing, [], "bare guest names dropped by "
                         "build_lane_assignments: " + ", ".join(missing))
        for name in S.BARE_GUEST_ENV:
            self.assertEqual(got[name], values[name],
                             "value changed for " + name)

    def test_host_side_retries_knob_survives_the_lane_filter(self):
        # No guest reader exists (six_tile_witness.py reads it on the host),
        # but an accepted lane knob must not be dropped silently.
        got = S.build_lane_assignments({'NAC_HOME_CMD_RETRIES': '0'})
        self.assertEqual(got.get('NAC_HOME_CMD_RETRIES'), '0')

    def test_every_guest_knob_is_forwarded_verbatim_by_qemu_rt3(self):
        prefixed, verbatim = A.forward_lists()
        for name in S.BARE_GUEST_ENV:
            self.assertEqual(A.classify(name, prefixed, verbatim),
                             A.FORWARDED_VERBATIM,
                             name + " is not in qemu_rt3's verbatim tuple")
            self.assertNotIn(name, prefixed,
                             name + " must not be mistaken for a prefixed name")

    def test_retries_is_documented_host_only(self):
        prefixed, verbatim = A.forward_lists()
        self.assertEqual(A.classify('NAC_HOME_CMD_RETRIES', prefixed, verbatim),
                         A.HOST_ONLY,
                         'NAC_HOME_CMD_RETRIES gained a qemu_rt3 forward: '
                         'update the host-only note and this test')
        self.assertIn('NAC_HOME_CMD_RETRIES', S.BARE_HOST_ENV)

    def test_filter_is_not_widened(self):
        env = {
            'PATH': '/bin',
            'HOME': '/root',
            'NAC_UNRELATED_KNOB': '1',      # bare, not accepted
            'NAC_HOME_UNKNOWN': '1',        # NAC_HOME_ is not a blanket prefix
            'NAC_QEMU_SLOT': '9',           # gate plumbing, host-side
            'NAC_RT_EXTRA_SD': '/tmp/x',    # host-only qemu_argv knob
            'NAC_PROFILE_DET': '1',        # accepted
        }
        got = S.build_lane_assignments(env)
        for leaked in ('PATH', 'HOME', 'NAC_UNRELATED_KNOB', 'NAC_HOME_UNKNOWN',
                       'NAC_QEMU_SLOT', 'NAC_RT_EXTRA_SD'):
            self.assertNotIn(leaked, got)
        self.assertEqual(got['NAC_PROFILE_DET'], '1')

    def test_default_lane_entry_is_unchanged(self):
        # Nothing accepted is set: only LANE_ENV's own keys reach the entry.
        got = S.build_lane_assignments({})
        self.assertEqual(set(got), set(S.LANE_ENV))

    def test_full_accepted_set_fits_the_serial_budget(self):
        ok, detail = S.entry_is_sane(S.build_lane_assignments(_values(), 9))
        self.assertTrue(ok, detail)


if __name__ == '__main__':
    unittest.main()
