#!/usr/bin/env python3
"""Every NAC_RT_* knob a lane documents must reach the guest (host-side).

`tools/qemu_rt3.py` forwards guest env through an EXPLICIT allow-list of names
(it is not a prefix passthrough, on purpose: the entry line is ~1 kB). A new
knob that the guest reads but the list does not mention is therefore dropped
without a word - f3-run4 lost `NAC_RT_PCL_FIXTURE_PRE_MASTER` that way and the
boot looked as if the feature was off.

This test parses the allow-list out of the AST and requires every knob that
the guest scripts and the lane tools actually read to be on it.

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RT3 = ROOT / 'tools' / 'qemu_rt3.py'
GUEST = ROOT / 'emulator-rt' / 'guest'

# Knobs the guest takes from the *host* environment only (a knob read by the
# tile launcher is persisted through /tmp/nac-tile-diag.env instead, see the
# NAC_TILE_* block in hmi-start.sh; those are covered by the third test).
#
# EXEMPT: the allow-list was built over years and some existing knobs are
# deliberately host-default-guessed (their guest default is the behaviour that
# is tested on every boot); listing them here keeps this test a *regression*
# guard for NEW knobs without rewriting those lanes. Adding a name to this set
# is a claim that the knob's guest default is the intended one.
EXEMPT = {
    'NAC_RT_AEC_DEBUG', 'NAC_RT_CRASH_PRELOAD', 'NAC_RT_EPOCH',
    'NAC_RT_RUNUP_HOLD', 'NAC_RT_AFW_INIT', 'NAC_RT_AFW_NATIVE',
    'NAC_RT_APP_QML_TRACE', 'NAC_RT_APP_QT_DEBUG', 'NAC_RT_DATETIME_DAEMON',
    'NAC_RT_NSM_DRIVE_SECS', 'NAC_RT_HMI_REGISTER_PROBE', 'NAC_RT_RADIO_AUDIO_APPS',
    'NAC_RT_NAVCORE_SO', 'NAC_RT_PROFILE_PROVIDER_SO', 'NAC_RT_PROFILE_PROVIDER_WAIT',
    # set inside the guest by the pre-master order itself; PCL_HOLD_RCT is the
    # SAME knob the test's lane check requires above, so it is not exempt
    'NAC_RT_PCL_FIXTURE_RAN', 'NAC_RT_PCL_FIXTURE_WAIT',
}
GUEST_SCRIPTS = (
    GUEST / 'rt-start.sh',
    GUEST / 'hmi-start.sh',
    GUEST / 'service-hooks.sh',
    GUEST / 'software-display.sh',
    GUEST / 'nac-tile-apps.sh',
) + tuple(sorted((GUEST / 'services.d').glob('*.sh')))


def forwarded_names() -> set[str]:
    tree = ast.parse(RT3.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
            values = [e.value for e in node.iter.elts if isinstance(e, ast.Constant)]
            if 'SEED_RCT' in values and 'APP_SERVICES' in values:
                return {'NAC_RT_' + v for v in values}
    raise AssertionError('qemu_rt3.py: the guest env allow-list was not found')


def knobs_read(path: Path) -> set[str]:
    text = path.read_text()
    return set(re.findall(r'\$\{(NAC_RT_[A-Z0-9_]+)(?::-[^}]*)?\}', text)) | \
        set(re.findall(r'\$(NAC_RT_[A-Z0-9_]+)\b', text))


class EnvForwarding(unittest.TestCase):
    def test_guest_knobs_are_forwarded(self):
        allowed = forwarded_names()
        missing = {}
        for script in GUEST_SCRIPTS:
            gap = sorted(knobs_read(script) - allowed - EXEMPT)
            if gap:
                missing[script.name] = gap
        self.assertEqual(missing, {}, 'knobs read in the guest but not forwarded '
                                      'by qemu_rt3.py: ' + repr(missing))

    def test_lane_knobs_of_this_package_are_forwarded(self):
        allowed = forwarded_names()
        for knob in ('NAC_RT_PCL_FIXTURE_PRE_MASTER', 'NAC_RT_PCL_PROFILE_NAMES',
                     'NAC_RT_PCL_FIXTURE', 'NAC_RT_PCL_PROBE_KEYS',
                     'NAC_RT_SEED_RCT_FACTORY', 'NAC_RT_XVFB_WAIT', 'NAC_RT_PCL_HOLD_RCT',
                     'NAC_RT_PCL_FIXTURE_RESEED', 'NAC_RT_PERSIST_ORDER'):
            self.assertIn(knob, allowed)

    def test_tile_knobs_are_persisted_for_the_launcher(self):
        """NAC_TILE_* reaches the launcher via /tmp/nac-tile-diag.env."""
        hmi = (GUEST / 'hmi-start.sh').read_text()
        block = hmi.split("printf 'NAC_TILE_DBUS_TRACE", 1)[1].split(
            '> /tmp/nac-tile-diag.env', 1)[0]
        for knob in ('NAC_TILE_PCL_STACK', 'NAC_TILE_MMS_MODE'):
            self.assertIn(knob + '=%s', block)


if __name__ == '__main__':
    unittest.main()
