#!/usr/bin/env python3
"""Offline tests for the vehicle profile gate (no QEMU, no guest).

Covers tools/vehicle_profile.py and the guest hook loader
emulator-rt/guest/service-hooks.sh with synthetic hook files.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import vehicle_profile as vp  # noqa: E402

HOOK_LOADER = ROOT / 'emulator-rt/guest/service-hooks.sh'


class ResolveTest(unittest.TestCase):
    def test_default_keeps_historical_behaviour(self):
        profile = vp.resolve(None, None)
        self.assertEqual(profile.kind, 'auto')
        self.assertTrue(profile.ev_enabled)
        self.assertEqual(profile.source, 'default')
        self.assertEqual(profile.env()['NAC_RT_EV_ENABLED'], '1')
        self.assertEqual(profile.env()['NAC_MOCK_VEHICLE_POWERTRAIN'], 'auto')

    def test_ice_knob(self):
        for vehicle in ('ice', ' ICE ', 'thermal', 'diesel', 'petrol'):
            profile = vp.resolve(vehicle, None)
            self.assertEqual(profile.kind, 'ice', vehicle)
            self.assertFalse(profile.ev_enabled)
            self.assertEqual(profile.env()['NAC_RT_EV_ENABLED'], '0')
            self.assertIn('ev=0', profile.marker())
            self.assertEqual(profile.source, 'env')

    def test_no_ev_shorthand(self):
        for value in ('1', 'true', 'yes', 'on'):
            profile = vp.resolve(None, value)
            self.assertEqual(profile.kind, 'ice')
            self.assertEqual(profile.source, 'no_ev')
        for value in ('0', 'false', 'no', 'off'):
            profile = vp.resolve(None, value)
            self.assertEqual(profile.kind, 'auto')
            self.assertTrue(profile.ev_enabled)

    def test_ev_kinds_stay_ev(self):
        for vehicle, kind in (('bev', 'bev'), ('ev', 'bev'), ('phev', 'phev'),
                              ('hev', 'hev'), ('hybrid', 'hev')):
            profile = vp.resolve(vehicle, None)
            self.assertEqual(profile.kind, kind)
            self.assertTrue(profile.ev_enabled)
            self.assertIn('ev=1', profile.marker())

    def test_conflict_is_refused(self):
        with self.assertRaises(vp.VehicleProfileError):
            vp.resolve('bev', '1')
        with self.assertRaises(vp.VehicleProfileError):
            vp.resolve('phev', '1')

    def test_invalid_values_are_refused(self):
        with self.assertRaises(vp.VehicleProfileError):
            vp.resolve('steam', None)
        with self.assertRaises(vp.VehicleProfileError):
            vp.resolve(None, 'maybe')

    def test_profile_from_env(self):
        profile = vp.profile_from_env({'NAC_RT_NO_EV': '1'})
        self.assertEqual(profile.kind, 'ice')
        profile = vp.profile_from_env({})
        self.assertEqual(profile.kind, 'auto')


class HookScopeTest(unittest.TestCase):
    def test_scope_parsing(self):
        self.assertEqual(vp.hook_scope('# NAC_RT_HOOK_VEHICLE=ev\n'), 'ev')
        self.assertEqual(vp.hook_scope('#!/bin/sh\n# NAC_RT_HOOK_VEHICLE=ice\n'), 'ice')
        self.assertEqual(vp.hook_scope('#!/bin/sh\necho hi\n'), 'any')
        self.assertEqual(vp.hook_scope('# NAC_RT_HOOK_VEHICLE=bogus\n'), 'any')
        # Only the header is authoritative.
        body = '\n'.join(['#'] * 60 + ['# NAC_RT_HOOK_VEHICLE=ev'])
        self.assertEqual(vp.hook_scope(body), 'any')

    def test_skip_matrix(self):
        self.assertTrue(vp.should_skip_hook('# NAC_RT_HOOK_VEHICLE=ev', False))
        self.assertFalse(vp.should_skip_hook('# NAC_RT_HOOK_VEHICLE=ev', True))
        self.assertTrue(vp.should_skip_hook('# NAC_RT_HOOK_VEHICLE=ice', True))
        self.assertFalse(vp.should_skip_hook('# NAC_RT_HOOK_VEHICLE=ice', False))
        self.assertFalse(vp.should_skip_hook('#!/bin/sh', False))
        self.assertFalse(vp.should_skip_hook('#!/bin/sh', True))


class HookLoaderTest(unittest.TestCase):
    """Run the real guest loader under host sh with synthetic hooks."""

    def _run(self, ev_enabled: int):
        with tempfile.TemporaryDirectory() as tmp:
            hooks = Path(tmp) / 'services.d'
            hooks.mkdir()
            for name, scope in (('10-ev.sh', 'ev'), ('20-ice.sh', 'ice'),
                                ('30-any.sh', 'any')):
                (hooks / name).write_text(
                    f'#!/bin/sh\n# NAC_RT_HOOK_VEHICLE={scope}\n'
                    f'echo "HOOK_RAN {name}"\n')
            env = dict(os.environ, NAC_RT_SERVICES_D=str(hooks),
                       NAC_RT_EV_ENABLED=str(ev_enabled))
            proc = subprocess.run(['/bin/sh', str(HOOK_LOADER)], env=env,
                                  capture_output=True, text=True, timeout=20)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return proc.stdout

    def test_ice_skips_ev_hook(self):
        out = self._run(0)
        self.assertNotIn('HOOK_RAN 10-ev.sh', out)
        self.assertIn('HOOK_RAN 20-ice.sh', out)
        self.assertIn('HOOK_RAN 30-any.sh', out)
        self.assertIn('NAC_RT_SERVICE_HOOK_SKIPPED_VEHICLE hook=10-ev.sh', out)
        self.assertIn('scope=ev ev_enabled=0', out)

    def test_ev_skips_ice_hook(self):
        out = self._run(1)
        self.assertIn('HOOK_RAN 10-ev.sh', out)
        self.assertNotIn('HOOK_RAN 20-ice.sh', out)
        self.assertIn('HOOK_RAN 30-any.sh', out)
        self.assertIn('NAC_RT_SERVICE_HOOK_SKIPPED_VEHICLE hook=20-ice.sh', out)

    def test_every_hook_runs_without_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            hooks = Path(tmp) / 'services.d'
            hooks.mkdir()
            (hooks / '40-plain.sh').write_text('#!/bin/sh\necho HOOK_RAN plain\n')
            env = dict(os.environ, NAC_RT_SERVICES_D=str(hooks),
                       NAC_RT_EV_ENABLED='0')
            proc = subprocess.run(['/bin/sh', str(HOOK_LOADER)], env=env,
                                  capture_output=True, text=True, timeout=20)
            self.assertIn('HOOK_RAN plain', proc.stdout)


class CliTest(unittest.TestCase):
    def _cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / 'tools/vehicle_profile.py'), *args],
                              capture_output=True, text=True, timeout=20)

    def test_sh_export(self):
        proc = self._cli('--vehicle', 'ice', '--sh')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("export NAC_RT_VEHICLE_KIND=ice", proc.stdout)
        self.assertIn("export NAC_RT_EV_ENABLED=0", proc.stdout)
        self.assertIn("export NAC_MOCK_VEHICLE_POWERTRAIN=ice", proc.stdout)

    def test_conflict_exit_code(self):
        proc = self._cli('--vehicle', 'hev', '--no-ev', '1')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('contradicts', proc.stderr)

    def test_check_hook(self):
        with tempfile.NamedTemporaryFile('w', suffix='.sh', delete=False) as handle:
            handle.write('#!/bin/sh\n# NAC_RT_HOOK_VEHICLE=ev\n')
            path = handle.name
        try:
            proc = self._cli('--vehicle', 'ice', '--check-hook', path)
            self.assertEqual(proc.stdout.strip(), 'scope=ev skip=1')
            proc = self._cli('--vehicle', 'bev', '--check-hook', path)
            self.assertEqual(proc.stdout.strip(), 'scope=ev skip=0')
        finally:
            os.unlink(path)


if __name__ == '__main__':
    unittest.main()


class VehicleMockRegisterLogTest(unittest.TestCase):
    """The sensor ids a client registers are diagnostic evidence (no values)."""

    def test_register_log_is_bounded_and_present(self):
        src = (ROOT / 'emulator-rt/guest-src/nac_mock_vehicle.c').read_text()
        self.assertIn('NAC_MOCK_VEHICLE_REGISTER n=%d ids=', src)
        self.assertIn('int lim = n < 32 ? n : 32;', src)
        # registered ids must not be turned into values by this log
        start = src.index('static void register_ids')
        body = src[start:start + 1200]
        self.assertNotIn('signal_value', body)
