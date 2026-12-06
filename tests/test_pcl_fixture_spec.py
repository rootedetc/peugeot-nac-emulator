"""Offline contract tests for the PCL data fixtures (data-services lane).

Every payload must come from the shipped factory telecoding document; the tests
also check the RCT row header (PersistenceConfigurationKey_s) that the runtime
PCL client requires, and that the deliberately-unseeded areas stay unseeded.
"""
import sqlite3
import struct
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import pcl_fixture_spec as spec  # noqa: E402

ASSETS = REPO / 'emulator-rt' / 'guest' / 'assets'

PERS_MAX = 64
CFG_SIZE = 20 + 3 * PERS_MAX   # PersistenceConfigurationKey_s = 212 bytes


def read_rct_rows(path):
    con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    try:
        rows = con.execute('SELECT ResourceID, DataSize, Data FROM LocalDB').fetchall()
    finally:
        con.close()
    return {rid: (size, blob) for rid, size, blob in rows}


class FactoryDocument(unittest.TestCase):
    def setUp(self):
        if not spec.FACTORY_DOC.exists():
            self.skipTest('firmware rootfs not staged')
        self.factory = spec.load_factory()

    def test_internet_keys_are_shipped_factory_resources(self):
        for key in spec.INTERNET_FACTORY_KEYS:
            self.assertIn(key, self.factory, key)

    def test_settings_keys_have_no_factory_value(self):
        # SettingsAppLogic reads these, but the shipped telecoding document does
        # not carry them; the fixture must not invent payloads.
        for key in spec.SETTINGS_PCL_KEYS:
            self.assertNotIn(key, self.factory, key)

    def test_no_factory_value_for_documented_gaps(self):
        # The privacy byte and the climate flags are not part of the shipped
        # telecoding document: the fixtures must not invent them.
        for key in (spec.PRIVACY_KEY,) + spec.CLIMATE_PCL_KEYS:
            self.assertNotIn(key, self.factory, key)
        # Media device-memory keys are not telecoding either (only the CD
        # option ACS_BTEL_CDC_000 overlaps); none of them may carry values.
        for key in spec.MEDIA_PCL_KEYS:
            if key == 'ERG_OVIP_ACS_BTEL_CDC_000':
                continue
            self.assertNotIn(key, self.factory, key)


class GeneratedAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not spec.FACTORY_DOC.exists():
            raise unittest.SkipTest('firmware rootfs not staged')
        cls.factory = spec.load_factory()
        cls.specs = spec.app_specs(cls.factory)

    def _seed_lines(self, tag):
        path = ASSETS / f'pcl-{tag}.txt'
        self.assertTrue(path.exists(), path)
        out = {}
        for line in path.read_text().splitlines():
            if not line or line.startswith('#'):
                continue
            key, hexdata = line.split('\t')
            out[key] = bytes.fromhex(hexdata)
        return out

    def test_seed_values_match_the_shipped_document_exactly(self):
        registry = spec.registry_defaults()
        for unit, (tag, _declared, seeds) in self.specs.items():
            lines = self._seed_lines(tag)
            self.assertEqual(sorted(lines), sorted(seeds), unit)
            for key, raw in lines.items():
                if key in self.factory:
                    self.assertEqual(raw, self.factory[key], f'{unit}:{key}')
                    continue
                # Climate fixture choice: every seeded registry key is a
                # single-byte resource the registry defines, set to 01 as the
                # documented emulator assumption (never claimed as the car's
                # coding).
                self.assertEqual(tag, 'climate', f'{unit}:{key}')
                self.assertIn(key, spec.CLIMATE_FIXTURE_PRESENT)
                self.assertEqual(registry[key][0], 1)
                self.assertEqual(raw, b'\x01')

    def test_rct_rows_declare_every_key_with_room_for_the_payload(self):
        for unit, (tag, declared, seeds) in self.specs.items():
            path = ASSETS / f'rct-factory-{tag}.itz'
            self.assertTrue(path.exists(), path)
            rows = read_rct_rows(path)
            for key in declared:
                self.assertIn(key, rows, f'{unit}:{key}')
                size, blob = rows[key]
                self.assertEqual(size, CFG_SIZE)
                policy, storage, rtype, perm, max_size = struct.unpack_from(
                    '<iiiii', blob, 0)
                self.assertEqual(rtype, 0)      # key resource
                self.assertEqual(perm, 0)       # read/write
                payload = self.factory.get(key, b'')
                self.assertGreaterEqual(max_size, len(payload))
                responsible = blob[20:20 + PERS_MAX].split(b'\0')[0]
                self.assertEqual(responsible.decode(), unit)

    def test_every_climate_row_is_local_storage(self):
        # The master regression came from storage=1 (shared) rows: PCL refuses
        # to create a shared resource missing from the PRCT, and CKey::save
        # failing is what leaves mRequestedAppId unset. The climate unit's own
        # diagnoses read these keys, so storage=0 (local) is the safe baseline
        # and must never drift.
        path = ASSETS / 'rct-factory-climate.itz'
        self.assertTrue(path.exists(), path)
        rows = read_rct_rows(path)
        self.assertTrue(rows)
        for key, (_size, blob) in rows.items():
            policy, storage, rtype, perm, max_size = struct.unpack_from(
                '<iiiii', blob, 0)
            self.assertEqual(storage, 0, f'{key}: shared/custom storage')
            self.assertEqual(rtype, 0, f'{key}: not a key resource')
            self.assertEqual(policy, 1, f'{key}: policy')
            self.assertGreaterEqual(max_size, 1, key)

    def test_media_has_no_invented_values(self):
        self.assertEqual(self._seed_lines('media'), {})
        # ClimateApplication imports no pcl* symbol, so nothing is seeded for
        # its unit either; the RCT exists only because the DiagnosisService it
        # loads through QSF does use PCL, and it declares the three climate
        # telecoding keys without payloads (the shipped factory document has no
        # climate value).
        _, declared, seeds = self.specs['ovip-sys-veh-climate']
        # The only seeded climate values are the documented emulator fixture
        # choice (01 on the features the owner's photos show); everything else
        # stays at the shipped 00.
        self.assertEqual(set(seeds), set(spec.CLIMATE_FIXTURE_PRESENT))
        self.assertEqual(self._seed_lines('climate'),
                         {k: b'\x01' for k in spec.CLIMATE_FIXTURE_PRESENT})
        # Declared = the three keys captured from InternetApplication plus
        # every climate resource the shipped registry CSV defines. Nothing
        # else, and no value: the registry's own default is 00 (absent).
        self.assertTrue(set(spec.CLIMATE_PCL_KEYS) <= set(declared))
        registry = spec.registry_defaults()
        self.assertTrue(registry, 'shipped registry CSV missing')
        self.assertEqual(set(declared) - set(spec.CLIMATE_PCL_KEYS),
                         set(registry) - set(spec.CLIMATE_PCL_KEYS))

    def test_climate_registry_sizes_match_the_shipped_defaults(self):
        # The RCT row must have room for exactly the size the registry
        # declares, and the shipped default payload must fit.
        registry = spec.registry_defaults()
        self.assertIn('ERG_OVIP_DFZ_BTEL_AIRFLOW_BY_INC_000', registry)
        size, data = registry['ERG_OVIP_DFZ_BTEL_AIRFLOW_BY_INC_000']
        self.assertEqual(size, 1)
        self.assertEqual(data, b'\x00')

    def test_settings_privacy_is_declared_but_not_seeded(self):
        _, declared, seeds = self.specs[spec.SETTINGS_APP_ID]
        self.assertIn(spec.PRIVACY_KEY, declared)
        self.assertNotIn(spec.PRIVACY_KEY, seeds)


class SeederContract(unittest.TestCase):
    def test_seeder_source_uses_the_real_pcl_symbols(self):
        src = (REPO / 'emulator-rt' / 'guest-src' / 'nac_pcl_seed.c').read_text()
        self.assertIn('pclInitLibrary', src)
        self.assertIn('pclKeyWriteData(0, key, 0, 0, raw, (unsigned int)n)', src)
        self.assertIn('NAC_PCL_SEED_WRITE', src)
        self.assertIn('NAC_PCL_SEED_DONE', src)
        # pclKeyWriteData returns the byte count it stored (rc=1 for a 1-byte
        # value, rc=2 for 0b01), so success is rc>0; only a negative code is a
        # failure (run2: ok=9 fail=0 with the internet fixture).
        self.assertIn('if (rc > 0) ok++; else fail++;', src)
        self.assertNotIn('if (rc == 0) ok++;', src)

    def test_build_links_the_guest_persistence_client(self):
        build = (REPO / 'emulator-rt' / 'guest-src' /
                 'build_pcl_seed.sh').read_text()
        self.assertIn('libpersistence_client_library.so.7', build)
        self.assertIn('libNacPclSeed.so', build)

    def test_hook_is_opt_in_and_waits_for_pers_admin(self):
        hook = (REPO / 'emulator-rt' / 'guest' / 'services.d' /
                '17-pcl-fixture.sh').read_text()
        self.assertIn('NAC_RT_PCL_FIXTURE:-0', hook)
        self.assertIn('pidof pers_admin_svc', hook)
        self.assertIn('libNacPclSeed.so', hook)
        self.assertIn('NAC_PCL_FIXTURE_DONE', hook)


class UserProfileNameFixture(unittest.TestCase):
    """SettingsApi.selectedUserName comes from PCL, not from ProfileManagement.

    libSettingsHMILib.so.1.0.0 registers ERG_OVIP_PROFILE_NAME_1..3 as
    CPersistence keys (registration table at file 0x716d0). The shipped factory
    document and the emb registry carry no profile-name resource, so the names
    are user data and the fixture must stay opt-in and marked as fixture.
    """

    NAMES = spec.SETTINGS_PROFILE_NAME_KEYS

    def _fixture_values(self):
        values = {}
        text = (ASSETS / 'pcl-settings-userprofile.txt').read_text()
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            key, hexv = line.split('\t')
            values[key] = bytes.fromhex(hexv)
        return values

    def test_fixture_names_are_the_keys_the_settings_lib_registers(self):
        text = (ASSETS / 'pcl-settings-userprofile.txt').read_text()
        self.assertIn(f'# app: {spec.SETTINGS_APP_ID}', text)
        self.assertNotIn('ovip-sys-hmi-settings-app', text)
        values = self._fixture_values()
        self.assertEqual(list(values), list(self.NAMES))
        for key, raw in values.items():
            self.assertTrue(raw, f'{key}: empty payload')
            self.assertTrue(raw.isascii(), f'{key}: not plain text')

    def test_fixture_file_is_not_a_factory_document_value(self):
        if not spec.FACTORY_DOC.exists():
            self.skipTest('firmware rootfs not staged')
        factory = spec.load_factory()
        registry = spec.registry_defaults()
        for key in self.NAMES:
            self.assertNotIn(key, factory)
            self.assertNotIn(key, registry)

    def test_profile_names_are_declared_in_the_rct_but_not_seeded(self):
        # A write-only key can never be read back: the locally created RCT row
        # has a zeroed PersistenceConfigurationKey_s, so pclKeyGetSize() is 0.
        # The declaration is the fix; the name bytes stay opt-in fixture data.
        _, declared, seeds = spec.app_specs({})[spec.SETTINGS_APP_ID]
        for key in self.NAMES:
            self.assertIn(key, declared)
            self.assertNotIn(key, seeds)

    def test_committed_settings_rct_has_the_profile_rows_under_the_right_id(self):
        path = ASSETS / 'rct-factory-settings.itz'
        rows = read_rct_rows(path)
        # Exact set: a stale row from an older key list must not survive.
        self.assertEqual(sorted(rows), sorted(spec.SETTINGS_PCL_KEYS))
        values = self._fixture_values()
        for key in self.NAMES:
            self.assertIn(key, rows)
            size, blob = rows[key]
            self.assertEqual(size, CFG_SIZE)
            policy, storage, rtype, perm, max_size = struct.unpack_from(
                '<iiiii', blob, 0)
            self.assertEqual((policy, storage, rtype, perm), (1, 0, 0, 0))
            self.assertGreaterEqual(max_size, len(values[key]), key)
            responsible = blob[20:20 + PERS_MAX].split(b'\0')[0].decode()
            self.assertEqual(responsible, spec.SETTINGS_APP_ID)

    def test_base_settings_seed_does_not_contain_the_names(self):
        text = (ASSETS / 'pcl-settings.txt').read_text()
        self.assertTrue(text.startswith(f'# app: {spec.SETTINGS_APP_ID}\n'))
        self.assertNotIn('PROFILE_NAME', text)

    def test_hook_uses_the_shipped_settings_app_id(self):
        hook = (REPO / 'emulator-rt' / 'guest' / 'services.d' /
                '17-pcl-fixture.sh').read_text()
        self.assertIn('ovip-sys-hmi-settings)', hook)
        self.assertNotIn('ovip-sys-hmi-settings-app', hook)
        self.assertIn(spec.SETTINGS_APP_ID, hook)

    def test_hook_gate_is_opt_in(self):
        hook = (REPO / 'emulator-rt' / 'guest' / 'services.d' /
                '17-pcl-fixture.sh').read_text()
        self.assertIn('NAC_RT_PCL_PROFILE_NAMES:-0', hook)
        self.assertIn('pcl-settings-userprofile.txt', hook)
        self.assertIn('EMULATOR FIXTURE, not car data', hook)

    def test_settings_witness_starts_the_persistence_services(self):
        """A settings-only witness must not skip app_services.

        pers_admin_svc is started by hmi-start's app_services(), and PCL init
        fails with -36 without it. apps has set NAC_RT_APP_SERVICES=1 for its
        own reason; settings-only runs need the same prerequisite so the
        opt-in profile names can be written through pclKeyWriteData.
        """
        src = (REPO / 'tools' / 'six_tile_witness.py').read_text()
        self.assertIn("'settings' in SELECTED", src)
        self.assertIn("if 'apps' in SELECTED or 'settings' in SELECTED:", src)
        self.assertIn("os.environ.setdefault('NAC_RT_APP_SERVICES', '1')", src)

    def test_hook_knobs_are_forwarded_by_the_host_lane(self):
        """The same failure class as NAC_TILE_MMS_MODE, one file over.

        ``qemu_rt3.py`` forwards only the env names listed in its NAC_RT_* and
        verbatim literals. ``17-pcl-fixture.sh`` reads NAC_RT_PCL_PROFILE_NAMES
        and NAC_RT_PCL_FIXTURE_WAIT, but the NAC_RT_* list carried only
        PCL_FIXTURE / PCL_FIXTURE_APPS / PCL_PRIVACY_BYTE, so a host that set
        the opt-in still seeded no profile names and Settings kept its
        placeholder. Source scan: the lists are literals and a behavioural test
        would need a QEMU boot.
        """
        import re
        src = (REPO / 'tools' / 'qemu_rt3.py').read_text()
        hook = (REPO / 'emulator-rt' / 'guest' / 'services.d' /
                '17-pcl-fixture.sh').read_text()
        m = re.search(r"for name in \('NAC_MOCK_BROKER'.*?\):", src, re.S)
        self.assertIsNotNone(m, 'the verbatim passthrough list moved; '
                                'update this test')
        block = m.group(0)
        for knob in ('NAC_RT_PCL_PROFILE_NAMES', 'NAC_RT_PCL_FIXTURE_WAIT'):
            self.assertIn(knob, hook, f'{knob} is not read by the hook')
            self.assertIn(f"'{knob}'", block,
                          f'{knob} is read in the guest but not forwarded by '
                          f'qemu_rt3.py')


class SettingsIdentityAndBuilder(unittest.TestCase):
    """The Settings PCL namespace and the RCT writer must not drift again.

    Static RE (notes/re/settings-pers-admin-2026-12-06.md §B.2/§C.3):
    `libSettingsHMILib` passes the literal `ovip-sys-hmi-settings` to
    CPersistence, and `ovip-sys-hmi-settings-app` occurs nowhere in the shipped
    rootfs. The old id made the fixture write to a directory SettingsApp never
    opened.
    """

    def test_app_spec_uses_the_shipped_literal(self):
        specs = spec.app_specs({})
        self.assertIn(spec.SETTINGS_APP_ID, specs)
        self.assertEqual(spec.SETTINGS_APP_ID, 'ovip-sys-hmi-settings')
        self.assertNotIn('ovip-sys-hmi-settings-app', specs)

    def test_guest_rct_staging_uses_the_shipped_literal(self):
        src = (REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh').read_text()
        self.assertIn('ovip-sys-hmi-settings)', src)
        self.assertIn(' ovip-sys-hmi-settings ', src)
        self.assertNotIn('ovip-sys-hmi-settings-app', src)

    def test_builder_rewrites_the_rct_and_has_no_stale_rows(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'rct-factory-settings.itz'
            # Pre-seed a stale row the way an older key list would have left it.
            con = sqlite3.connect(path)
            con.execute('CREATE TABLE LocalDB (ResourceID TEXT PRIMARY KEY, '
                        'DataSize INTEGER, Data BLOB)')
            con.execute('INSERT INTO LocalDB VALUES (?, ?, ?)',
                        ('STALE_OLD_KEY', 212, b'\0' * 212))
            con.commit()
            con.close()
            n = spec.build_unit(d, spec.SETTINGS_APP_ID, 'settings',
                                spec.SETTINGS_PCL_KEYS, (), {})
            self.assertEqual(n, 0)
            rows = read_rct_rows(path)
        self.assertEqual(sorted(rows), sorted(spec.SETTINGS_PCL_KEYS))
        for _size, blob in rows.values():
            self.assertEqual(blob[20:20 + PERS_MAX].split(b'\0')[0].decode(),
                             spec.SETTINGS_APP_ID)
        # The committed asset must be exactly what the generator writes.
        self.assertEqual(rows, read_rct_rows(ASSETS / 'rct-factory-settings.itz'))


if __name__ == '__main__':
    unittest.main()
