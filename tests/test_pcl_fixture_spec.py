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
        _, declared, seeds = self.specs['ovip-sys-hmi-settings-app']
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

    NAMES = ('ERG_OVIP_PROFILE_NAME_1', 'ERG_OVIP_PROFILE_NAME_2',
             'ERG_OVIP_PROFILE_NAME_3')

    def test_fixture_names_are_the_keys_the_settings_lib_registers(self):
        text = (ASSETS / 'pcl-settings-userprofile.txt').read_text()
        keys = []
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            key, hexv = line.split('\t')
            keys.append(key)
            raw = bytes.fromhex(hexv)
            self.assertTrue(raw, f'{key}: empty payload')
            self.assertTrue(raw.isascii(), f'{key}: not plain text')
        self.assertEqual(keys, list(self.NAMES))

    def test_fixture_file_is_not_a_factory_document_value(self):
        if not spec.FACTORY_DOC.exists():
            self.skipTest('firmware rootfs not staged')
        factory = spec.load_factory()
        registry = spec.registry_defaults()
        for key in self.NAMES:
            self.assertNotIn(key, factory)
            self.assertNotIn(key, registry)

    def test_profile_names_stay_out_of_the_factory_fixture_spec(self):
        if not spec.FACTORY_DOC.exists():
            self.skipTest('firmware rootfs not staged')
        _, declared, seeds = spec.app_specs(spec.load_factory())[
            'ovip-sys-hmi-settings-app']
        for key in self.NAMES:
            self.assertNotIn(key, declared)
            self.assertNotIn(key, seeds)

    def test_hook_gate_is_opt_in(self):
        hook = (REPO / 'emulator-rt' / 'guest' / 'services.d' /
                '17-pcl-fixture.sh').read_text()
        self.assertIn('NAC_RT_PCL_PROFILE_NAMES:-0', hook)
        self.assertIn('pcl-settings-userprofile.txt', hook)
        self.assertIn('EMULATOR FIXTURE, not car data', hook)


class ClimateCfgGates(unittest.TestCase):
    """ST_CLIM_TYPING_CFG / ST_CLIM_AC_MAX_CFG enable on exactly value 1.

    Static RE (notes/re/climate-cfg-values-2026-12-11.md §2, §4): the shipped
    getters return `value == 1`, fed from the two PCL keys below. The fixture
    must seed both at 01; TEMP_MIX / TEMP_ADJUST stay unseeded (no gate).
    """

    CFG_GATE_KEYS = (
        'ERG_OVIP_D9Y_BTEL_ATT_DG_PRES_TYPAGE_000',
        'ERG_OVIP_DBI_BTEL_ATT_DG_PRES_AC_MAX_000',
    )

    def test_cfg_gate_keys_are_in_the_climate_fixture(self):
        for key in self.CFG_GATE_KEYS:
            self.assertIn(key, spec.CLIMATE_FIXTURE_PRESENT, key)

    def test_cfg_gate_keys_are_seeded_01_in_pcl_climate_txt(self):
        path = ASSETS / 'pcl-climate.txt'
        self.assertTrue(path.exists(), path)
        seeds = {}
        for line in path.read_text().splitlines():
            if not line or line.startswith('#'):
                continue
            key, hexdata = line.split('\t')
            seeds[key] = bytes.fromhex(hexdata)
        for key in self.CFG_GATE_KEYS:
            self.assertEqual(seeds.get(key), b'\x01', key)

    def test_temp_mix_and_temp_adjust_stay_unseeded(self):
        # Proven to have no enabling comparison in the shipped code; seeding a
        # value would claim semantics the shipped binaries do not have.
        for key in ('ERG_OVIP_BTEL_ATT_DG_TYPE_MIX_000',
                    'ERG_OVIP_DFV_BTEL_TEMP_ADJUST_000'):
            self.assertNotIn(key, spec.CLIMATE_FIXTURE_PRESENT, key)
            seeded = (ASSETS / 'pcl-climate.txt').read_text()
            self.assertNotIn(key, seeded)


if __name__ == '__main__':
    unittest.main()
