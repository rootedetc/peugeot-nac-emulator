#!/usr/bin/env python3
"""The structural env-forwarding classifier (tools/env_forwarding_audit.py).

A plain substring grep cannot tell `'PROFILE_DET'` in qemu_rt3's
NAC_RT_-prefixed tuple (which emits NAC_RT_PROFILE_DET, read by nobody) from
the bare name in the verbatim tuple (the one the guest reads).  The audit
separates the tuples with ast; these tests pin that separation on names whose
history already produced an inert-knob run.
"""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools' / 'env_forwarding_audit.py'


def _load():
    spec = importlib.util.spec_from_file_location('env_forwarding_audit', TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = _load()


class ForwardingClassification(unittest.TestCase):
    def test_the_two_lists_are_found_structurally(self):
        prefixed, verbatim = A.forward_lists()
        self.assertIn('EXT_TEMP_AVAIL', prefixed)       # 485db123 regression
        self.assertIn('NAV_HOLDER_WD', prefixed)
        self.assertIn('NAC_PROFILE_DET', verbatim)      # bare guest name
        self.assertIn('NAC_MASTER_OWN_WAIT_SECS', verbatim)
        # the prefixed list carries suffixes, never the NAC_ spelling
        self.assertNotIn('NAC_PROFILE_DET', prefixed)

    def test_classification(self):
        got = A.audit([
            'NAC_RT_EXT_TEMP_AVAIL',       # prefixed
            'NAC_MOCK_EXT_TEMP_RAW',       # verbatim
            'NAC_PROFILE_DET',            # verbatim
            'NAC_MASTER_OWN_WAIT_SECS',    # verbatim
            'NAC_RT_MASTER_OWN_WAIT_SECS',  # the inert spelling
            'NAC_WIFI_MOCK',              # verbatim
            'NAC_QEMU_SLOT_PREF',          # host-only (the gate)
            'NAC_RT_EXTRA_SD',            # host-only (qemu_argv knob)
        ])
        self.assertEqual(got['NAC_RT_EXT_TEMP_AVAIL'], A.FORWARDED_PREFIXED)
        self.assertEqual(got['NAC_MOCK_EXT_TEMP_RAW'], A.FORWARDED_VERBATIM)
        self.assertEqual(got['NAC_PROFILE_DET'], A.FORWARDED_VERBATIM)
        self.assertEqual(got['NAC_MASTER_OWN_WAIT_SECS'], A.FORWARDED_VERBATIM)
        # Both spellings are forwarded, but hmi-start.sh reads only the bare
        # one -- the NAC_RT_ spelling is delivered and inert (the 2026-12-07
        # climate finding).  Forwarding is necessary, not sufficient.
        self.assertEqual(got['NAC_RT_MASTER_OWN_WAIT_SECS'], A.FORWARDED_PREFIXED)
        self.assertEqual(got['NAC_WIFI_MOCK'], A.FORWARDED_VERBATIM)
        self.assertEqual(got['NAC_QEMU_SLOT_PREF'], A.HOST_ONLY)
        self.assertEqual(got['NAC_RT_EXTRA_SD'], A.HOST_ONLY)

    def test_diag_prefixes_are_classification_only(self):
        prefixes = A.diag_prefixes()
        self.assertIn('NAC_TILE_', prefixes)
        self.assertIn('NAC_PHONE_MOCK_', prefixes)
        self.assertIn('NAC_RT_NAV_FDT', prefixes)
        # a prefix alone never forwards a name
        self.assertEqual(A.audit(['NAC_WIFI_MOCK'])['NAC_WIFI_MOCK'],
                         A.FORWARDED_VERBATIM)
        self.assertEqual(A.audit(['NAC_NOT_A_KNOB'])['NAC_NOT_A_KNOB'],
                         A.HOST_ONLY)

    def test_w89_wifi_reown_knobs_are_forwarded_verbatim(self):
        # W89 regression: the re-own discriminator is read by
        # services.d/41-wifi-mock.sh INSIDE the guest; an allowlist miss
        # would measure the knob as off (inert-knob run).
        got = A.audit([
            'NAC_WIFI_MOCK_REOWN', 'NAC_WIFI_MOCK_REOWN_WAIT',
            'NAC_WIFI_MOCK_REOWN_POLL', 'NAC_WIFI_MOCK_REOWN_SETTLE',
            'NAC_WIFI_MOCK_REOWN_APP_NAME',
        ])
        for name, verdict in got.items():
            self.assertEqual(verdict, A.FORWARDED_VERBATIM, name)


if __name__ == '__main__':
    unittest.main()
