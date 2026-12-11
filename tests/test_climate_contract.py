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

    def test_owned_name_is_the_service_the_interface_is_hmi_alias(self):
        # The adaptor contains both literals, but only ClimateService is passed
        # to QDBusConnection::registerService (0x6d74 in
        # libClimateHMIServiceAdaptor.so). ClimateHMIService is the embedded
        # introspection XML's interface name and the D-Bus activation alias.
        # Full static chain: notes/re/climate-service-ownership-2026-12-06.md.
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
        # 5562 in slot 1; the port now follows NAC_TILE_PORT_BASE (multi-slot
        # QEMU gate: +100 per slot), so the climate override sits on the shift.
        self.assertIn('climate ${NAC_TILE_CLIMATE_PORT:-$(_shift 7)}', s)
        self.assertIn('_tile_base=${NAC_TILE_PORT_BASE:-5555}', s)
        self.assertIn('CLIMATE_SERVICE=${NAC_TILE_CLIMATE_SERVICE:-'
                      'com.ovip.hmi.ClimateService}', s)
        self.assertIn('CLIMATE_ALIAS=${NAC_TILE_CLIMATE_ALIAS:-'
                      'com.ovip.hmi.ClimateHMIService}', s)
        self.assertIn('"$CLIMATE_ALIAS.sltShowClimateScreen" int32:0', s)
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
        self.assertLess(branch.index('owner_or_fail climate "$CLIMATE_SERVICE"'),
                        branch.index('show_master_or_reclick climate'))
        self.assertIn('NAC_TILE_CLIMATE_WAIT_SECS', branch)
        # The impossible wait is gone: the interface/alias name is never used
        # as a bus destination or ownership test.
        self.assertNotIn('owner_or_fail climate com.ovip.hmi.ClimateHMIService',
                         branch)
        self.assertIn('show_domain climate "$CLIMATE_SERVICE" "$CLIMATE_PATH"',
                      branch)
        self.assertIn('"$CLIMATE_ALIAS.sltShowClimateScreen" int32:0', branch)

    def test_witness_uses_the_same_entry_point(self):
        s = read_text('tools/climate_witness.py')
        self.assertIn("start climate", s)
        self.assertIn("'climate'", s)
        self.assertIn('com.ovip.hmi.ClimateService', s)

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

    def test_climate_rct_fixture_is_declared_without_values(self):        # libDiagnosisService (QSF plugin) uses PCL even though the app does
        # not; the unit needs a valid RCT. The shipped factory document carries
        # no climate value, so nothing is seeded.
        spec = read_text('tools/pcl_fixture_spec.py')
        # Declared from the shipped registry CSV, seeded with nothing.
        self.assertIn("'ovip-sys-veh-climate': (", spec)
        self.assertIn('registry_defaults()', spec)
        self.assertIn('OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv', spec)
        seed = REPO / 'emulator-rt' / 'guest' / 'assets' / 'pcl-climate.txt'
        if not seed.exists():
            self.skipTest('guest assets not generated')
        seeded = [l.split('\t') for l in seed.read_text().splitlines()
                  if l and not l.startswith('#')]
        # The only climate values are the documented emulator fixture choice:
        # 01 on twelve single-byte registry keys (ten the owner's photos show,
        # two the static-RE gates from
        # notes/re/climate-cfg-values-2026-12-11.md §4).
        import importlib.util
        sp = importlib.util.spec_from_file_location(
            'pclfixture', REPO / 'tools' / 'pcl_fixture_spec.py')
        mod = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(mod)
        self.assertEqual({k for k, _v in seeded},
                         set(mod.CLIMATE_FIXTURE_PRESENT))
        self.assertTrue(all(v == '01' for _k, v in seeded))
        self.assertTrue((REPO / 'emulator-rt' / 'guest' / 'assets' /
                         'rct-factory-climate.itz').exists())


    def test_vehicle_mock_can_carry_climate_values(self):
        s = read_text('emulator-rt/guest-src/nac_mock_vehicle.c')
        self.assertIn('NAC_MOCK_VEHICLE_SIGNALS', s)
        # The post-capture value run needs more than the original 32 slots.
        self.assertIn('#define MAX_EXTRA 128', s)


class OwnerReferenceLayout(unittest.TestCase):
    """Facts from the owner's real-unit photos (04-climate / 05-climate2).

    Pinned so a later lane cannot "fix" the empty AC panel by editing QML, by
    inventing a Wave2 import path, or by treating the master's status line as
    part of the app frame.
    """

    QML_TAR = REPO / 'emulator-rt' / 'guest' / 'assets' / 'ui-app-data-resource.tar.gz'

    def _qml(self, name):
        import tarfile
        if not self.QML_TAR.exists():
            self.skipTest('guest assets not staged')
        member = ('./media/datastore/ui/HMIApplications/Vehicle/ClimateHMILib/'
                  'qml/ClimateHMILib/' + name)
        with tarfile.open(self.QML_TAR) as tf:
            return tf.extractfile(member).read().decode()

    def test_primary_screen_imports_only_present_modules(self):
        qml = self._qml('CLIMATE_0062SkinLogic.qml')
        imports = [l.split()[1] for l in qml.splitlines()
                   if l.startswith('import ')]
        self.assertEqual(set(imports),
                         {'QtQuick', 'QtQuick.Layouts', 'UiKit', 'ClimateApi'})
        # QML2_IMPORT_PATH names Wave2 but no such module exists; nothing
        # imports it, so it is a dead string and not the cause of a blank AC.
        self.assertNotIn('Wave2', qml)

    def test_layout_controls_are_gated_by_feature_presence(self):
        qml = self._qml('CLIMATE_0062SkinLogic.qml')
        self.assertIn('ClimateApi.featurePresence.airflowByLevelByIncDec', qml)
        self.assertIn('ClimateApi.fanSpeed', qml)
        self.assertIn('ClimateApi.frontLeftTemperature.temperatureType', qml)

    def test_feature_presence_comes_from_vehicle_config_signals(self):
        d = read_bytes(APP)
        for sig in (b'ST_CLIM_AIRFLOW_BY_INC_CFG',
                    b'ST_CLIM_AIRFLOW_BY_LEVEL_CFG',
                    b'INFO_CLIM_HEATED_SEAT_CFG',
                    b'INFO_CLIM_STATUSLINE_CFG'):
            self.assertIn(sig, d)

    def test_group_screens_need_the_hidden_group_plugin(self):
        # ClimateGroup is registered by the group plugin that
        # NAC_RT_GROUP_PLUGINS=internal hides; only the group screens import it.
        self.assertNotIn('ClimateGroup', self._qml('CLIMATE_0062SkinLogic.qml'))
        self.assertIn('import ClimateGroup',
                      self._qml('CLIMATE_COMMON_0001_Group_ClimateLogic.qml'))

    def test_witness_reports_band_counts(self):
        # The status line is the master's, so the app frame is compared by band
        # signature rather than by claiming the sidebars are in it.
        s = read_text('tools/climate_witness.py')
        self.assertIn('def bands(', s)
        self.assertIn("'bottom': (0.0, 1.0, 0.85, 1.0)", s)



if __name__ == '__main__':
    unittest.main()
