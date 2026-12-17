#!/usr/bin/env python3
"""Offline tests for the W89 Drive OBC PCL fixture (no QEMU).

W89 Wave 2C static RE (DriveApplication afe6c07b… + libDiagnosisService.so)
proved the shipped CObcLogic presence chain reads its config through
CDriveDiagnosisServer::getValue(EDriveDiagnosisParameter), and every parameter
is a PCL key read with readSimpleOneByteParameter:

  param 33 -> ERG_DUH_BTEL_OBC_000               (the presence gate: the
               CObcBusinessApp ctor check needs getValue(33) == 0.0/1.0; an
               absent key returns -1.0 and the ctor logs "Failed to initialize
               Obc logic parameters")
  param 34 -> ERG_DUI_BTEL_OBC_STT_000
  param 35 -> ERG_DUJ_BTEL_OBC_POPPAGE_000       (setHMIforObcPresence)
  param 36 -> ERG_DUK_BTEL_OBC_PUSH_000          (setHMIforObcPresence)
  param 37 -> ERG_DUD_BTEL_OBC_PERMANENTPAGE_000 (setHMIforObcPresence)

The fixture (tools/pcl_fixture_spec.py DRIVE_OBC_KEYS) declares those five
1-byte Telecoding_Fct_OBC keys in the Drive unit's RCT and seeds the three
the shipped factory telecoding document carries (01) through the real PCL
client; the two registry-only keys are declared with the shipped registry
default 00 and never seeded. Everything is opt-in under NAC_RT_PCL_OBC=1 so
no pre-W89 lane changes behaviour.

Run: python3 -m unittest tests.test_w89_obc_pcl_fixture -v
"""
import sqlite3
import struct
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import make_rct_fixture as rct  # noqa: E402
import pcl_fixture_spec as spec  # noqa: E402

ASSETS = REPO / 'emulator-rt' / 'guest' / 'assets'
COMMITTED_RCT = ASSETS / 'rct-factory-drive.itz'
COMMITTED_SEED = ASSETS / 'pcl-drive.txt'
PCL_FIXTURE_SH = REPO / 'emulator-rt' / 'guest' / 'services.d' / '17-pcl-fixture.sh'
HMI_START_SH = REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh'
FACTORY_DOC = spec.FACTORY_DOC

DRIVE_UNIT = 'ovip-sys-veh-drive-app'
OBC_KEYS = (
    'ERG_DUH_BTEL_OBC_000',
    'ERG_DUI_BTEL_OBC_STT_000',
    'ERG_DUJ_BTEL_OBC_POPPAGE_000',
    'ERG_DUK_BTEL_OBC_PUSH_000',
    'ERG_DUD_BTEL_OBC_PERMANENTPAGE_000',
)
FACTORY_SEEDED = (
    'ERG_DUH_BTEL_OBC_000',
    'ERG_DUI_BTEL_OBC_STT_000',
    'ERG_DUD_BTEL_OBC_PERMANENTPAGE_000',
)


def rct_rows(path):
    con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    try:
        return {rid: data for rid, _dsz, data in con.execute(
            'select ResourceID, DataSize, Data from LocalDB')}
    finally:
        con.close()


def decode_row(data):
    policy, storage, type_, perm, max_size = struct.unpack_from('<iiiii', data, 0)
    responsible = data[20:20 + 64].split(b'\x00')[0].decode()
    return dict(policy=policy, storage=storage, type=type_, perm=perm,
                max_size=max_size, responsible=responsible)


class FactoryValues(unittest.TestCase):
    """Every seeded value must come from the shipped factory document."""

    def test_factory_doc_carries_the_three_obc_keys(self):
        factory = rct.load_resource_document(str(FACTORY_DOC))
        for key in FACTORY_SEEDED:
            self.assertIn(key, factory, key)
            self.assertEqual(factory[key], b'\x01', key)

    def test_registry_only_keys_are_absent_from_the_factory_doc(self):
        factory = rct.load_resource_document(str(FACTORY_DOC))
        for key in ('ERG_DUJ_BTEL_OBC_POPPAGE_000', 'ERG_DUK_BTEL_OBC_PUSH_000'):
            self.assertNotIn(key, factory, key)

    def test_spec_seeds_exactly_the_factory_keys(self):
        factory = rct.load_resource_document(str(FACTORY_DOC))
        specs = spec.app_specs(factory)
        tag, declared, seeds = specs[DRIVE_UNIT]
        self.assertEqual(tag, 'drive')
        self.assertEqual(tuple(declared), OBC_KEYS)
        self.assertEqual(tuple(seeds), FACTORY_SEEDED)


class CommittedAssets(unittest.TestCase):
    """The committed drive RCT/seed match the generator and the factory doc."""

    def test_committed_rct_declares_exactly_the_obc_keys(self):
        rows = rct_rows(COMMITTED_RCT)
        self.assertEqual(sorted(rows), sorted(OBC_KEYS))

    def test_committed_rows_declare_the_drive_unit_one_byte_local(self):
        for rid, data in rct_rows(COMMITTED_RCT).items():
            row = decode_row(data)
            self.assertEqual(row['responsible'], DRIVE_UNIT, rid)
            self.assertEqual(row['max_size'], 1, rid)
            self.assertEqual(row['storage'], 0, rid)   # local, like the registry
            self.assertEqual(row['type'], 0, rid)

    def test_committed_rct_matches_the_generator(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            spec.build(str(out), str(FACTORY_DOC))
            gen = rct_rows(out / 'rct-factory-drive.itz')
            committed = rct_rows(COMMITTED_RCT)
            # sqlite files are not byte-deterministic across host versions;
            # compare the logical rows (id + decoded definition).
            self.assertEqual(sorted(gen), sorted(committed))
            for rid in gen:
                self.assertEqual(decode_row(gen[rid]), decode_row(committed[rid]), rid)

    def test_committed_seed_matches_factory_payloads(self):
        factory = rct.load_resource_document(str(FACTORY_DOC))
        lines = {}
        for line in COMMITTED_SEED.read_text().splitlines():
            if not line or line.startswith('#'):
                continue
            key, hexval = line.split('\t')
            lines[key] = hexval
        self.assertEqual(sorted(lines), sorted(FACTORY_SEEDED))
        for key, hexval in lines.items():
            self.assertEqual(bytes.fromhex(hexval), factory[key], key)

    def test_seed_file_has_no_invented_values(self):
        text = COMMITTED_SEED.read_text()
        for line in text.splitlines():
            if line and not line.startswith('#'):
                key, hexval = line.split('\t')
                self.assertEqual(len(bytes.fromhex(hexval)), 1, key)


class GuestWiring(unittest.TestCase):
    """The opt-in knob gates both the RCT staging and the seeding."""

    @classmethod
    def setUpClass(cls):
        cls.hmi = HMI_START_SH.read_text()
        cls.fixture = PCL_FIXTURE_SH.read_text()

    def test_scripts_parse(self):
        for path in (HMI_START_SH, PCL_FIXTURE_SH):
            r = subprocess.run(['sh', '-n', str(path)], capture_output=True)
            self.assertEqual(r.returncode, 0, path)

    def test_hmi_start_stages_drive_rct_only_under_the_obc_knob(self):
        i = self.hmi.index('NAC_PCL_OBC_RCT')
        window = self.hmi[max(0, i - 900):i]
        self.assertIn('NAC_RT_PCL_OBC:-0}', window)
        self.assertIn('rct-factory-drive.itz', window)
        # ICE keeps precedence over OBC for the drive unit
        self.assertLess(self.hmi.index('NAC_RT_PCL_ICE:-0}'), i)

    def test_hmi_start_adds_drive_unit_under_the_obc_knob(self):
        i = self.hmi.index('NAC_RT_PCL_OBC:-0}')
        window = self.hmi[i:i + 400]
        self.assertIn('ovip-sys-veh-drive-app', window)
        self.assertIn('nac_rct_units', window)

    def test_seeder_skips_drive_without_a_knob(self):
        self.assertIn('reason=drive_knob_unset', self.fixture)
        # extract the whole drive block: from the tag gate to the seed fallback
        start = self.fixture.index('if [ "$tag" = "drive" ]; then')
        end = self.fixture.index('if [ -z "$seed" ]; then')
        block = self.fixture[start:end]
        self.assertIn('NAC_RT_PCL_ICE:-0}', block)
        self.assertIn('NAC_RT_PCL_OBC:-0}', block)
        self.assertIn('reason=drive_knob_unset', block)
        # knob precedence: ICE branch, then OBC branch, then the skip
        self.assertLess(block.index('NAC_RT_PCL_ICE:-0}'),
                        block.index('NAC_RT_PCL_OBC:-0}'))
        self.assertLess(block.index('NAC_RT_PCL_OBC:-0}'),
                        block.index('reason=drive_knob_unset'))

    def test_seeder_obc_path_uses_the_generic_drive_seed_file(self):
        self.assertIn('NAC_PCL_OBC_SEED', self.fixture)
        self.assertIn('pcl-drive.txt', self.fixture)

    def test_seed_fallback_respects_knob_ram_copies(self):
        # W89: the old unconditional reassignment made knob RAM copies
        # (ICE drive bytes, settings privacy) unreachable.
        i = self.fixture.index('if [ -z "$seed" ]; then')
        window = self.fixture[i:i + 200]
        self.assertIn('seed="$NAC_PCL_DIR/pcl-$tag.txt"', window)

    def test_loop_resets_seed_per_unit(self):
        i = self.fixture.index('for unit in $apps; do')
        window = self.fixture[i:i + 120]
        self.assertIn('seed=', window)


class EnvForwarding(unittest.TestCase):
    def test_obc_knob_is_forwarded_prefixed(self):
        import env_forwarding_audit as efa
        got = efa.audit(['NAC_RT_PCL_OBC'])
        self.assertEqual(got['NAC_RT_PCL_OBC'], efa.FORWARDED_PREFIXED)


if __name__ == '__main__':
    unittest.main()
