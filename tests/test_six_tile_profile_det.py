#!/usr/bin/env python3
"""six_tile_witness must default NAC_PROFILE_DET=1 at its entry point.

The matched Linux nav run of 2026-12-16 proved the knob is load-bearing for
this lane: the same runtime invocation without it timed out before the
carousel rendered, while adding only ``NAC_PROFILE_DET=1`` owned the master in
8 s and rendered the real HMI carousel. ``run-real.sh`` already wires it as a
verified, caller-overridable default (``: "${NAC_PROFILE_DET:=1}"``), but the
witness has its own entry point and did not.

These tests call the real ``six_tile_witness.main()`` with the boot faked
(``run_visible_emu.main`` never starts QEMU) and read the environment the
witness itself hands on, so no QEMU, guest or firmware byte is involved.
An explicit caller value - notably ``NAC_PROFILE_DET=0``, the stock
ProfileManagement implementation - must always win, and the witness's other
defaults must be untouched by the new one.

vehicle_tested=false, installable=false.
"""
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
# Keep the import's evidence outside the repo without leaking environment.
_evidence = tempfile.TemporaryDirectory(prefix='six-det-ev-')
with mock.patch.dict(os.environ, SIX_EVIDENCE=_evidence.name):
    import six_tile_witness as SIX  # noqa: E402
import env_forwarding_audit as AUDIT  # noqa: E402
import qemu_slots  # noqa: E402


class ProfileDetDefault(unittest.TestCase):
    def run_main(self, env):
        """Run main() with the boot faked; return the env it forwarded.

        ``main`` assigns viewer hooks and ``subprocess.Popen`` on the real
        ``run_visible_emu`` module. Those assignments are patched here so the
        test cannot leak a fake boot into the rest of the suite.
        """
        seen = {}
        fake_subprocess = types.SimpleNamespace(Popen=SIX.REAL_POPEN)

        def fake_boot():
            seen.update(os.environ)
            return 0

        evidence = tempfile.TemporaryDirectory(prefix='six-det-run-')
        self.addCleanup(evidence.cleanup)
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(sys, 'argv', list(sys.argv)), \
                mock.patch.object(SIX, 'EV', Path(evidence.name)), \
                mock.patch.object(qemu_slots, 'resolve_slot', return_value=1), \
                mock.patch.object(SIX.run_visible_emu, 'main', fake_boot), \
                mock.patch.object(SIX.run_visible_emu, 'subprocess',
                                  fake_subprocess), \
                mock.patch.object(SIX.run_visible_emu, 'build_native_viewer',
                                  lambda *a, **k: 'test-viewer'), \
                mock.patch.object(SIX.run_visible_emu, 'run_native_viewer',
                                  SIX.witness), \
                mock.patch.object(SIX.run_visible_emu, 'run_headless_viewer',
                                  SIX.witness):
            rc = SIX.main()
        self.assertEqual(rc, 0)
        return seen

    def test_unset_defaults_to_the_deterministic_stub(self):
        seen = self.run_main({})
        self.assertEqual(seen.get('NAC_PROFILE_DET'), '1')

    def test_explicit_off_is_preserved(self):
        # 0 selects the stock implementation and must never be clobbered.
        seen = self.run_main({'NAC_PROFILE_DET': '0'})
        self.assertEqual(seen.get('NAC_PROFILE_DET'), '0')

    def test_any_caller_value_is_preserved(self):
        seen = self.run_main({'NAC_PROFILE_DET': 'caller-value'})
        self.assertEqual(seen.get('NAC_PROFILE_DET'), 'caller-value')

    def test_the_other_entry_point_defaults_still_apply(self):
        # The new default sits in the same entry point as the existing ones;
        # it must neither replace nor disable them, and caller overrides of
        # those names must still win.
        seen = self.run_main({'NAC_RT_SMP': '2'})
        self.assertEqual(seen.get('NAC_PROFILE_DET'), '1')
        self.assertEqual(seen.get('NAC_RT_SMP'), '2')
        self.assertEqual(seen.get('NAC_RT_COMPOSE'), '1')
        self.assertEqual(seen.get('NAC_RT_SEED_RCT'), '1')

    def test_the_default_is_forwarded_to_the_guest_by_name(self):
        # A default the guest never receives would be inert: qemu_rt3 reads
        # NAC_PROFILE_DET as a BARE name, so it must be in the verbatim tuple.
        _prefixed, verbatim = AUDIT.forward_lists(ROOT / 'tools' / 'qemu_rt3.py')
        self.assertIn('NAC_PROFILE_DET', verbatim)
        self.assertEqual(AUDIT.classify('NAC_PROFILE_DET', _prefixed, verbatim),
                         AUDIT.FORWARDED_VERBATIM)


if __name__ == '__main__':
    unittest.main(verbosity=2)
