#!/usr/bin/env python3
"""W90: bench_boot must forward AND record the bare B8 det knob.

``NAC_PROFILE_DET`` is read in the guest as a BARE name
(``hmi-start.sh`` compares ``${NAC_PROFILE_DET:-0}``; the profile stub
``getenv()``s the same spelling) and ``tools/qemu_rt3.py`` forwards it
verbatim by exact name (pinned by ``tests/test_b8_det_forwarding.py``).
Two silent-failure modes are pinned here:

* the bench launch env must carry an exported ``NAC_PROFILE_DET=1`` all the
  way to the ``run_visible_emu`` -> ``qemu_rt3`` child (an exported knob
  rides ``dict(os.environ)``; ``--env NAC_PROFILE_DET=1`` overrides
  explicitly; unset stays unset -- opt-in, guest default 0);
* the evidence JSON must RECORD the knob: ``env_snapshot`` used to keep only
  ``NAC_RT_*`` names, so a run claiming the deterministic profile stub could
  not show it from its own evidence. The bare keys are an explicit allowlist
  (``bench_boot.BARE_ENV_KEYS``) -- generic host environment still never
  leaks into the snapshot.

Offline only; no QEMU is started. vehicle_tested=false, installable=false.
"""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import bench_boot  # noqa: E402


class EnvSnapshot(unittest.TestCase):
    def test_records_bare_det_knob_when_set(self):
        snap = bench_boot.env_snapshot({'NAC_PROFILE_DET': '1',
                                        'NAC_RT_SMP': '4'})
        self.assertEqual(snap.get('NAC_PROFILE_DET'), '1')
        self.assertEqual(snap.get('NAC_RT_SMP'), '4')

    def test_omits_bare_det_knob_when_unset(self):
        snap = bench_boot.env_snapshot({'NAC_RT_SMP': '4'})
        self.assertNotIn('NAC_PROFILE_DET', snap)

    def test_records_the_whole_bare_allowlist(self):
        env = {k: '1' for k in bench_boot.BARE_ENV_KEYS}
        snap = bench_boot.env_snapshot(env)
        for k in bench_boot.BARE_ENV_KEYS:
            self.assertEqual(snap.get(k), '1', k)

    def test_never_leaks_generic_host_environment(self):
        snap = bench_boot.env_snapshot({
            'PATH': '/usr/bin', 'SECRET_TOKEN': 'x', 'NAC_UNRELATED': '1',
            'NAC_RT_SMP': '4', 'NAC_PROFILE_DET': '1'})
        self.assertEqual(sorted(snap), ['NAC_PROFILE_DET', 'NAC_RT_SMP'])


class BuildEnv(unittest.TestCase):
    def test_exported_det_knob_reaches_the_launch_env(self):
        with mock.patch.dict(os.environ, {'NAC_PROFILE_DET': '1'}, clear=True):
            env = bench_boot.build_env()
        self.assertEqual(env.get('NAC_PROFILE_DET'), '1')

    def test_explicit_override_sets_the_det_knob(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            env = bench_boot.build_env([('NAC_PROFILE_DET', '1')])
        self.assertEqual(env.get('NAC_PROFILE_DET'), '1')

    def test_explicit_override_beats_exported_value(self):
        with mock.patch.dict(os.environ, {'NAC_PROFILE_DET': '0'}, clear=True):
            env = bench_boot.build_env([('NAC_PROFILE_DET', '1')])
        self.assertEqual(env.get('NAC_PROFILE_DET'), '1')

    def test_unset_det_knob_stays_unset(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            env = bench_boot.build_env()
        self.assertNotIn('NAC_PROFILE_DET', env)

    def test_lane_defaults_fill_only_unset_slots(self):
        with mock.patch.dict(os.environ, {'NAC_RT_SMP': '2'}, clear=True):
            env = bench_boot.build_env()
        self.assertEqual(env['NAC_RT_SMP'], '2')
        self.assertEqual(env['NAC_RT_W'], '1920')
        self.assertEqual(env['NAC_RT_APPS'], '0')


if __name__ == '__main__':
    unittest.main()
