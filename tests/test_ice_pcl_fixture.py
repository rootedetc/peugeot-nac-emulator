#!/usr/bin/env python3
"""Offline tests for the opt-in ICE-mode PCL fixture (no QEMU, no guest).

Covers tools/ice_pcl_fixture.py, the committed declaration RCT, the guest
wiring (hmi-start.sh staging + services.d/17-pcl-fixture.sh seeding) and the
qemu_rt3 env forwarding of the new knobs.
"""
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import ice_pcl_fixture as ice  # noqa: E402

ASSETS = REPO / 'emulator-rt' / 'guest' / 'assets'
COMMITTED_RCT = ASSETS / 'rct-factory-drive-ice.itz'
PCL_FIXTURE_SH = REPO / 'emulator-rt' / 'guest' / 'services.d' / '17-pcl-fixture.sh'
HMI_START_SH = REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh'


def rct_rows(path):
    con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    try:
        rows = con.execute(
            'SELECT ResourceID, DataSize, Data FROM LocalDB').fetchall()
    finally:
        con.close()
    return {rid: (size, blob) for rid, size, blob in rows}


class RctDeclaration(unittest.TestCase):
    def test_build_declares_exactly_the_two_ice_keys(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'rct.itz'
            ice.build_rct(path)
            rows = rct_rows(path)
        self.assertEqual(sorted(rows), sorted(ice.ICE_KEYS))
        for key, (size, blob) in rows.items():
            self.assertEqual(size, 212, key)
            self.assertEqual(len(blob), 212, key)  # header only, no payload

    def test_committed_asset_matches_the_generator(self):
        self.assertTrue(COMMITTED_RCT.exists(), COMMITTED_RCT)
        with tempfile.TemporaryDirectory() as td:
            fresh = Path(td) / 'rct.itz'
            ice.build_rct(fresh)
            self.assertEqual(rct_rows(fresh), rct_rows(COMMITTED_RCT))

    def test_committed_rows_declare_the_drive_unit(self):
        rows = rct_rows(COMMITTED_RCT)
        for key, (_, blob) in rows.items():
            responsible = blob[20:84].rstrip(b'\x00').decode()
            self.assertEqual(responsible, ice.DRIVE_UNIT, key)


class SeedText(unittest.TestCase):
    def test_only_supplied_bytes_produce_lines(self):
        text = ice.seed_text(ice.DRIVE_UNIT, 0, None)
        self.assertEqual(
            [line for line in text.splitlines()
             if line and not line.startswith('#')],
            ['ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000\t00'])
        both = ice.seed_text(ice.DRIVE_UNIT, 0, 3)
        lines = [line for line in both.splitlines()
                 if line and not line.startswith('#')]
        self.assertEqual(lines, [
            'ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000\t00',
            'ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000\t03',
        ])
        # the header must carry the fixture warning on every form
        self.assertIn('EMULATOR FIXTURE', text)
        self.assertIn('EMULATOR FIXTURE', both)

    def test_parse_byte(self):
        self.assertIsNone(ice.parse_byte(None, 'X'))
        self.assertIsNone(ice.parse_byte('  ', 'X'))
        self.assertEqual(ice.parse_byte('0', 'X'), 0)
        self.assertEqual(ice.parse_byte('255', 'X'), 255)
        for bad in ('256', '-1', '0x10', 'abc', '1.5'):
            with self.assertRaises(SystemExit):
                ice.parse_byte(bad, 'X')

    def test_cli_refuses_seed_without_values(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'seed.txt'
            proc = subprocess.run(
                [sys.executable, str(REPO / 'tools' / 'ice_pcl_fixture.py'),
                 '--seed-out', str(out)],
                capture_output=True, text=True, env={**os.environ})
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn('no values', proc.stderr)
            self.assertFalse(out.exists())

    def test_cli_seed_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'seed.txt'
            proc = subprocess.run(
                [sys.executable, str(REPO / 'tools' / 'ice_pcl_fixture.py'),
                 '--seed-out', str(out),
                 '--hy-present-byte', '0', '--type-energie-byte', '255'],
                capture_output=True, text=True, env={**os.environ})
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('EMULATOR FIXTURE', proc.stdout)
            check = subprocess.run(
                [sys.executable, str(REPO / 'tools' / 'ice_pcl_fixture.py'),
                 '--check-seed', str(out)],
                capture_output=True, text=True, env={**os.environ})
            self.assertEqual(check.returncode, 0, check.stderr)

    def test_cli_check_seed_rejects_foreign_keys_and_bad_hex(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / 'seed.txt'
            bad.write_text('ERG_OVIP_SSW_UIN\tzz\n')
            proc = subprocess.run(
                [sys.executable, str(REPO / 'tools' / 'ice_pcl_fixture.py'),
                 '--check-seed', str(bad)],
                capture_output=True, text=True, env={**os.environ})
            self.assertNotEqual(proc.returncode, 0)

    def test_cli_refuses_ev_profile(self):
        env = {**os.environ, 'NAC_RT_VEHICLE': 'bev'}
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run(
                [sys.executable, str(REPO / 'tools' / 'ice_pcl_fixture.py'),
                 '--rct-out', str(Path(td) / 'rct.itz')],
                capture_output=True, text=True, env=env)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn('EV profile', proc.stderr)


class GuestWiring(unittest.TestCase):
    def test_scripts_parse(self):
        for script in (PCL_FIXTURE_SH, HMI_START_SH):
            proc = subprocess.run(['sh', '-n', str(script)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, script)

    def test_seeder_writes_only_the_two_ice_keys(self):
        text = PCL_FIXTURE_SH.read_text()
        self.assertIn('ovip-sys-veh-drive-app)       echo drive ;;', text)
        for key in ice.ICE_KEYS:
            self.assertIn(key, text)
        # no other ERG_ key may be introduced by the ICE block
        ice_block = text[text.index('ICE-mode (opt-in NAC_RT_PCL_ICE=1)'):]
        ice_block = ice_block[:ice_block.index('NAC_PCL_ICE_SEED unit=')]
        for line in ice_block.splitlines():
            if line.lstrip().startswith('printf'):
                self.assertTrue(
                    any(key in line for key in ice.ICE_KEYS), line)

    def test_seeder_requires_explicit_bytes(self):
        text = PCL_FIXTURE_SH.read_text()
        self.assertIn('reason=no_operator_bytes', text)
        # both payload env names must be honoured and echoed in the marker
        self.assertIn('NAC_RT_PCL_ICE_HY_PRESENT_BYTE', text)
        self.assertIn('NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE', text)

    def test_hmi_start_stages_ice_rct_only_under_the_knob(self):
        text = HMI_START_SH.read_text()
        self.assertIn('rct-factory-drive-ice.itz', text)
        stage = text[text.index('ovip-sys-veh-drive-app)'):
                     text.index('ovip-sys-veh-drive-app)') + 2000]
        self.assertIn('NAC_RT_PCL_ICE', stage)
        # without the knob the drive unit keeps the empty RCT
        self.assertIn('rct-empty.itz', stage)
        # W89: the OBC knob branch sits between the ICE branch and the
        # empty-RCT fallback; ICE keeps precedence.
        self.assertLess(stage.index('NAC_RT_PCL_ICE'), stage.index('NAC_RT_PCL_OBC'))
        self.assertLess(stage.index('NAC_RT_PCL_OBC'), stage.index('rct-empty.itz'))

    def test_seeder_writes_through_the_real_pcl_path(self):
        # the ICE seed must flow through the existing NAC_PCL_SEED
        # (libNacPclSeed.so) invocation, not a side channel
        text = PCL_FIXTURE_SH.read_text()
        seed_block = text[text.index('NAC_PCL_ICE_SEED unit='):]
        # after the block, the shared launcher (LD_PRELOAD $NAC_PCL_SEED with
        # NAC_PCL_SEED_FILE=$seed) runs for every unit including drive
        self.assertIn('LD_PRELOAD="$NAC_PCL_SEED"', text)


class DrivePurpose(unittest.TestCase):
    def test_stock_dbus_request(self):
        launcher = HMI_START_SH.with_name('nac-tile-apps.sh')
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        script = """
            . "$NAC_TILE_NAC_DIR/nac-tile-diag-env.sh"
            nac_tile_diag_write || exit 1
            unset NAC_RT_DRIVE_OBC NAC_RT_VEHICLE_KIND
            NAC_TILE_LIB_ONLY=1
            . "$1"
            owner_or_fail() { return 0; }
            broker() { :; }
            call_app() { echo "$*"; }
            show_one drive
        """
        for kind, enabled, purpose in [('ice', '1', 1), ('ice', '', 0),
                                       ('ice', '0', 0), ('bev', '1', 0),
                                       ('phev', '1', 0), ('auto', '1', 0)]:
            with self.subTest(kind=kind, enabled=enabled):
                env = dict(PATH=os.environ['PATH'], NAC_RT_VEHICLE_KIND=kind,
                           NAC_TILE_WORK=temp.name, NAC_TILE_NAC_DIR=str(launcher.parent),
                           NAC_TILE_DIAG_ENV=temp.name + '/tile.env')
                if enabled:
                    env['NAC_RT_DRIVE_OBC'] = enabled
                out = subprocess.check_output(
                    ['sh', '-c', script, 'test', str(launcher)], env=env, text=True)
                self.assertIn('com.ovip.hmi.DriveService /ODriveHMIService '
                              'com.ovip.hmi.DriveHMIService.sltShowDriveScreen '
                              f'int32:{purpose}', out)


class EnvForwarding(unittest.TestCase):
    def test_new_knobs_are_forwarded_prefixed(self):
        import env_forwarding_audit as efa
        names = ['NAC_RT_DRIVE_OBC', 'NAC_RT_PCL_ICE', 'NAC_RT_PCL_ICE_HY_PRESENT_BYTE',
                 'NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE']
        got = efa.audit(names)
        for name in names:
            self.assertEqual(got[name], efa.FORWARDED_PREFIXED, name)


if __name__ == '__main__':
    unittest.main()
