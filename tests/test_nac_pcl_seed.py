#!/usr/bin/env python3
"""Offline pins for libNacPclSeed extra PCL/RCT rows.

The vcar fixture historically omitted the vehicle-settings presence key and
several climate CFG keys. The seeder now declares those RCT rows and writes
the factory/diagnosis values through the real PCL client.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / 'emulator-rt/guest-src/nac_pcl_seed.c'
BUILD = ROOT / 'emulator-rt/guest-src/build_pcl_seed.sh'
SENSOR = ROOT / 'emulator-rt/guest/stock-overlay/vcar-sensor.conf'


class PclSeedExtras(unittest.TestCase):
    def test_drive_vehicle_settings_presence_and_factory_families(self):
        source = SEED.read_text()
        self.assertIn('ERG_OVIP_DSF_BTEL_VEHICLE_000', source)
        # Factory XVV/RLVV feature flags, not stalk-demand triggers.
        self.assertIn('{ "ERG_DSW_BTEL_RLVV_MEMORIZATION_000", "01" }', source)
        self.assertIn('{ "ERG_DSX_BTEL_RLVV_SELECTION_000", "01" }', source)
        self.assertIn('{ "ERG_DTG_BTEL_XVV_DMD_000", "01" }', source)
        self.assertIn('{ "ERG_OVIP_DRU_BTEL_FAMILY_NAME_1_000", "03" }', source)
        self.assertIn('{ "ERG_OVIP_DRV_BTEL_FAMILY_NAME_2_000", "02" }', source)
        self.assertIn('{ "ERG_DRW_BTEL_FAMILY_NAME_3_000", "06" }', source)
        self.assertIn('{ "ERG_DRX_BTEL_FAMILY_NAME_4_000", "01" }', source)
        self.assertIn('NAC_PCL_SEED_RCT_EXTRA', source)
        self.assertIn('sqlite3_open', source)

    def test_climate_cfg_keys_missing_from_pcl_climate_txt(self):
        source = SEED.read_text()
        for key in (
            'ERG_OVIP_D8W_BTEL_ATT_DG_PRES_RECYCL_000',
            'ERG_OVIP_DBE_BTEL_ATT_DG_PRES_MONO_000',
            'ERG_OVIP_D90_BTEL_ATT_DG_PRES_AQS_000',
            'ERG_OVIP_DFV_BTEL_TEMP_ADJUST_000',
        ):
            self.assertIn(key, source)
        self.assertIn('{ "ERG_OVIP_DBE_BTEL_ATT_DG_PRES_MONO_000", "02" }', source)

    def test_settings_profile_name_keys(self):
        source = SEED.read_text()
        self.assertIn('ERG_OVIP_PROFILE_NAME_1', source)
        self.assertIn('44656d6f', source)
        self.assertIn('ovip-sys-hmi-settings', source)

    def test_build_links_guest_sqlite(self):
        build = BUILD.read_text()
        self.assertIn('libsqlite3.so.0', build)

    def test_extra_rct_blob_matches_fixture_custom_id_offset(self):
        source = SEED.read_text()
        self.assertIn('blob[20 + 64 + 64 + 0] = \'A\'', source)
        self.assertIn('customID is A_CUSTOM_ID at offset 148', source)
        self.assertNotIn('blob[20 + 64 + 0] = \'A\'', source)

    def test_vcar_sensor_keeps_climate_and_drive_state_on(self):
        conf = SENSOR.read_text()
        self.assertIn('Environment=NAC_MOCK_VEHICLE_CLIMATE_STATE=1\n', conf)
        self.assertIn('Environment=NAC_MOCK_VEHICLE_DRIVE_STATE=1\n', conf)
        self.assertIn('Environment=NAC_MOCK_VEHICLE_DEFAULT=1\n', conf)


if __name__ == '__main__':
    unittest.main()
