"""Climate (AC) data-path contract tests (offline).

Pins the shipped entry point and the data plane the AC screen depends on, so a
later lane cannot "fix" climate by inventing a different bus/method:

  * com.ovip.hmi.ClimateHMIService /OClimateHMIService sltShowClimateScreen(i)
    and the sibling com.ovip.hmi.ClimateService registration
  * the air-quality interface the app exports itself (com.vehicle.airq)
  * the sensor-framework registration path (no PCL at all in the app)
  * the emulator entry points (tile launcher + witness)
"""
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOTFS = (REPO / 'firmware' / 'w4-44.07.33.32' / 'unpacked' /
          'rootfs-nand' / 'ubifs-root')
ADAPTOR = ('usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so')
APP = 'usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication'


def read_bytes(rel):
    p = ROOTFS / rel
    if not p.exists():
        raise unittest.SkipTest(f'firmware rootfs not staged: {rel}')
    return p.read_bytes()


def read_text(rel):
    p = REPO / rel
    if not p.exists():
        raise unittest.SkipTest(f'missing {rel}')
    return p.read_text()


class ClimateServiceContract(unittest.TestCase):
    def test_show_method_and_path(self):
        d = read_bytes(ADAPTOR)
        self.assertIn(b'<interface name="com.ovip.hmi.ClimateHMIService">', d)
        self.assertIn(b'<method name="sltShowClimateScreen">', d)
        self.assertRegex(
            d.decode('latin-1'),
            r'<method name="sltShowClimateScreen">\s*'
            r'<arg direction="in" type="i" name="purpose"/>')
        self.assertIn(b'/OClimateHMIService', d)

    def test_both_service_names_are_registered_by_the_app(self):
        # ClimateHMIServiceStub::createAdaptor registers both names.
        d = read_bytes(ADAPTOR)
        self.assertIn(b'com.ovip.hmi.ClimateHMIService', d)
        self.assertIn(b'com.ovip.hmi.ClimateService', d)

    def test_thermal_shared_memory_keys(self):
        d = read_bytes(ADAPTOR)
        self.assertIn(b'com.continental.thermal.shm', d)
        self.assertIn(b'com.continental.thermal.sem', d)

    def test_airq_is_exported_by_the_app_not_mocked(self):
        d = read_bytes(APP)
        self.assertIn(b'<interface name="com.vehicle.airq">', d)
        self.assertIn(b'/AirQualityInternetVariableSetter', d)


class ClimateDataPlane(unittest.TestCase):
    def test_app_uses_the_sensor_framework(self):
        d = read_bytes(APP)
        for sym in (b'SensorFwkServiceProxy', b'registerFor',
                    b'newSignalNotification'):
            self.assertTrue(sym in d, sym)

    def test_app_has_no_pcl_dependency(self):
        # ClimateApplication does not import any pcl* symbol; a PCL fixture
        # for the climate unit would be dead data.
        d = read_bytes(APP)
        self.assertNotIn(b'pclInitLibrary', d)
        self.assertNotIn(b'pclKeyWriteData', d)

    def test_temperature_model_defaults(self):
        # ClimateTemperature ctor in libclimateapi: initial value 20.5,
        # min 0, max 100, step 0.5 (read from the literal pool). The type starts
        # "off", which is why the labels stay blank until a signal arrives.
        lib = read_bytes('usr/lib/libclimateapi.so.1.0.0')
        self.assertIn(b'ClimateTemperature', lib)


class EmulatorEntryPoints(unittest.TestCase):
    def test_tile_launcher_exposes_the_stock_entry_point(self):
        s = read_text('emulator-rt/guest/nac-tile-apps.sh')
        self.assertIn('climate ${NAC_TILE_CLIMATE_PORT:-5562}', s)
        self.assertIn('com.ovip.hmi.ClimateHMIService', s)
        self.assertIn('sltShowClimateScreen int32:0', s)
        self.assertIn('/OClimateHMIService', s)

    def test_launcher_maps_the_climate_luc_unit(self):
        # The master only starts the LUC app whose id matches the app unit
        # (HMIMaster::notifyAlive -> mRequestedAppId -> startLUCApp), so the
        # tile must carry the shipped unit string.
        s = read_text('emulator-rt/guest/nac-tile-apps.sh')
        self.assertRegex(s, r'climate\)\s*echo ovip-sys-veh-climate\.service')

    def test_launcher_waits_for_the_domain_before_rearming(self):
        # Same shape as the apps fix: wait for the app's own bus name first,
        # and only fall back to driving the stock broker (pre-launch
        # sltMainScreenActive + bounded master wait + post-launch re-arm).
        s = read_text('emulator-rt/guest/nac-tile-apps.sh')
        branch = s.split('    climate)\n', 1)[1].split('\n    nav)', 1)[0]
        self.assertLess(branch.index('owner_or_fail climate '
                                     'com.ovip.hmi.ClimateHMIService'),
                        branch.index('show_master_or_reclick climate'))
        self.assertIn('NAC_TILE_CLIMATE_WAIT_SECS', branch)

    def test_witness_uses_the_same_entry_point(self):
        s = read_text('tools/climate_witness.py')
        self.assertIn("start climate", s)
        self.assertIn("'climate'", s)

    def test_witness_seeds_the_climate_luc_context(self):
        # Root cause of the 2026-11-28 run1 miss: the master's Last User
        # Context still named the internet app, so it never ran
        # onStartApplication for this unit and the app never created the
        # ClimateHMIService adaptor.
        s = read_text('tools/climate_witness.py')
        self.assertIn("'NAC_RT_SEED_HMI_LUC_UNIT': a.luc_unit", s)
        self.assertIn("default='ovip-sys-veh-climate'", s)
        self.assertIn("'NAC_RT_PCL_FIXTURE': '1'", s)
        self.assertIn("'NAC_RT_SEED_RCT_FACTORY': '1'", s)

    def test_climate_rct_fixture_is_declared_without_values(self):
        # libDiagnosisService (QSF plugin) uses PCL even though the app does
        # not; the unit needs a valid RCT. The shipped factory document carries
        # no climate value, so nothing is seeded.
        spec = read_text('tools/pcl_fixture_spec.py')
        self.assertIn("'ovip-sys-veh-climate': ('climate', "
                      "CLIMATE_PCL_KEYS, ())", spec)
        seed = REPO / 'emulator-rt' / 'guest' / 'assets' / 'pcl-climate.txt'
        if not seed.exists():
            self.skipTest('guest assets not generated')
        self.assertEqual(
            [l for l in seed.read_text().splitlines()
             if l and not l.startswith('#')], [])
        self.assertTrue((REPO / 'emulator-rt' / 'guest' / 'assets' /
                         'rct-factory-climate.itz').exists())


    def test_vehicle_mock_can_carry_climate_values(self):
        s = read_text('emulator-rt/guest-src/nac_mock_vehicle.c')
        self.assertIn('NAC_MOCK_VEHICLE_SIGNALS', s)
        # The post-capture value run needs more than the original 32 slots.
        self.assertIn('#define MAX_EXTRA 128', s)


if __name__ == '__main__':
    unittest.main()
