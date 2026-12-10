"""Offline contract tests for the outside-temperature data fixture.

Two independent claims are pinned here:

1. Sensor id 405 is a raw half-degree byte with a +40 C offset, not tenths:
   the shipped CExtTemperature converts (raw - 0x50) * 5 to tenths. The
   historical mock value 185 would therefore display 52.5 C, not 18.5 C.
2. Availability is gated by ERG_OVIP_AD4_BTEL_T_EXT_000, read by
   CExtTemperature::SM at master start; TemperatureGroup's availability
   predicate is ``availability == 2`` (verified in the shipped plugin).

No firmware or QEMU is involved. The shipped registry/RCT assets are read
read-only; the tests skip when the firmware tree is not staged.
"""
import csv
import sqlite3
import struct
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import ext_temperature_readout as readout  # noqa: E402
import make_rct_fixture as mrf  # noqa: E402
import pcl_fixture_spec as spec  # noqa: E402

ASSETS = REPO / 'emulator-rt' / 'guest' / 'assets'
HMI_START = REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh'
MOCK_SRC = REPO / 'emulator-rt' / 'guest-src' / 'nac_mock_vehicle.c'

PERS_MAX = 64
CFG_SIZE = 20 + 3 * PERS_MAX
KEY = 'ERG_OVIP_AD4_BTEL_T_EXT_000'


def rct_rows(path):
    con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    try:
        return {rid: (size, blob) for rid, size, blob in
                con.execute('SELECT ResourceID, DataSize, Data FROM LocalDB')}
    finally:
        con.close()


GOOD_LOG = '''\
NAC_MOCK_VEHICLE_READY interfaces=ISensorServer,ISensorConnection
NAC_MOCK_VEHICLE_EXTRA id=405 value=117 len=0
NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 source=NAC_MOCK_EXT_TEMP_RAW
NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 ids=571,572,573,574,575,576,577,405,734,735,736,737,738,739,740,474,555,668
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-uifwkmasterprocess key=ERG_OVIP_AD4_BTEL_T_EXT_000 len=1 rc=1 ok
NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 len=1 hex=01
NAC_EXT_TEMP_AVAIL_SEED key=ERG_OVIP_AD4_BTEL_T_EXT_000 value=01 source=emulator-fixture
[CExtTemperature] construct
[CExtTemperature] startStateMachine
[CExtTemperature::SM] action: do_STATE_DISPLAY_SETTING
[CExtTemperature::SM] action: do_STATE_EXT_TEMP_PRES
[CExtTemperature::SM] action: do_STATE_EXT_TEMP_AVAIL
[CExtTemperature::SM] set_INFO_SET_EXT_TEMP_CFG: 2
[CExtTemperature::SM] set_INFO_SET_EXT_TEMP: 185 185
HMIMaster::sltExtTemperatureConfigChanged: 2
HMIMaster::sltExtTemperatureChanged: 185 0
SettingsImpl::updateExtTemperatureAvailability() mExtTemperatureAvailability: 2 tmpExtTemperatureAvailability: 2
SettingsImpl::updateExternalTemperature() mExtTemperature: 185 tmpExtTemperature: 185
Temperature recieved was: 185 ; Temperature formated is: 19
Temperature availability is : 2
'''


class SensorEncoding(unittest.TestCase):
    def test_raw_117_is_18_5_c(self):
        self.assertEqual(readout.expected_tenths(117), 185)
        self.assertEqual(readout.format_tenths(185), 19)

    def test_historical_185_is_52_5_c(self):
        # This is the value the old mock published while claiming 18.5 C.
        self.assertEqual(readout.expected_tenths(185), 525)
        self.assertEqual(readout.format_tenths(525), 53)

    def test_raw_above_250_means_unavailable(self):
        self.assertIsNone(readout.expected_tenths(251))
        self.assertIsNone(readout.expected_tenths(255))

    def test_mock_source_uses_the_shipped_conversion(self):
        src = MOCK_SRC.read_text()
        # The legacy default is deliberately preserved (opt-in fixture only).
        self.assertIn('#define EXT_TEMP_RAW_DEFAULT 185', src)
        self.assertIn('(raw - 0x50) * 5', src)
        self.assertRegex(src, r'case 405: buf\[0\] = \(unsigned char\)ext_temp_raw\(\)')
        # The old hard-coded literal must not bypass the override.
        self.assertNotRegex(src, r'case 405: buf\[0\] = 185')
        self.assertIn('NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=%d tenths=%d', src)
        # The correct byte is documented next to the knob.
        self.assertIn('NAC_MOCK_EXT_TEMP_RAW=117', src)


class AvailabilityFixture(unittest.TestCase):
    def test_key_is_declared_in_the_master_rct(self):
        self.assertIn(KEY, mrf.DEFAULT_RESOURCES)
        path = ASSETS / 'rct-localdb.itz'
        rows = rct_rows(path)
        self.assertEqual(sorted(rows), sorted(mrf.DEFAULT_RESOURCES))
        self.assertIn(KEY, rows)
        size, blob = rows[KEY]
        self.assertEqual(size, CFG_SIZE)
        policy, storage, rtype, perm, max_size = struct.unpack_from(
            '<iiiii', blob, 0)
        self.assertEqual(rtype, 0)      # key resource
        self.assertEqual(perm, 0)       # read/write
        self.assertGreaterEqual(max_size, 1)
        responsible = blob[20:20 + PERS_MAX].split(b'\0')[0]
        self.assertEqual(responsible.decode(), 'ovip-sys-hmi-uifwkmasterprocess')

    def test_fixture_payload_is_the_one_byte_presence_choice(self):
        text = (ASSETS / 'pcl-master-exttemp.txt').read_text()
        values = []
        for line in text.splitlines():
            if not line or line.startswith('#'):
                continue
            key, hexdata = line.split('\t')
            values.append((key, bytes.fromhex(hexdata)))
        self.assertEqual(values, [(KEY, b'\x01')])
        self.assertIn('EMULATOR FIXTURE, not car data', text)

    def test_fixture_is_not_in_the_factory_document_or_registry_default(self):
        if not spec.FACTORY_DOC.exists():
            self.skipTest('firmware rootfs not staged')
        factory = spec.load_factory()
        self.assertNotIn(KEY, factory)
        # The shipped registry declares the resource but defaults it to 00.
        with spec.REGISTRY_CSV.open(encoding='latin-1', newline='') as fh:
            row = next(r for r in csv.reader(fh, delimiter=';')
                       if len(r) > 18 and r[1] == KEY)
        self.assertEqual(row[3], '1')
        self.assertIn('"data":"00"', row[18])
        # The fixture must stay out of the factory app specs (it is the master
        # unit, not one of the four app fixtures).
        for _unit, (tag, declared, seeds) in spec.app_specs(factory).items():
            self.assertNotIn(KEY, declared, tag)
            self.assertNotIn(KEY, seeds, tag)

    def test_seed_runs_before_master_start_and_is_opt_in(self):
        src = HMI_START.read_text()
        self.assertIn('NAC_RT_EXT_TEMP_AVAIL:-0', src)
        block = src.index('NAC_EXT_TEMP_AVAIL_SEED key=')
        self.assertGreater(block, src.index('NAC_RCT_SEED units='))
        # rindex: the call site, not the start_master_guarded() definition.
        self.assertLess(block, src.rindex('start_master_guarded'))
        start = src.rindex('if [ "${NAC_RT_EXT_TEMP_AVAIL:-0}" = "1" ]',
                          0, block)
        gate = src[start:block]
        self.assertIn('master_early', gate)
        self.assertIn('libNacPclSeed.so', gate)
        self.assertIn('pcl-master-exttemp.txt', gate)
        self.assertIn('resource-table-cfg.itz', gate)
        self.assertIn('pidof pers_admin_svc', gate)
        self.assertIn('dbus_name_present org.genivi.persistence.admin', gate)

    def test_host_env_is_forwarded_to_the_guest(self):
        src = (REPO / 'tools' / 'qemu_rt3.py').read_text()
        self.assertIn("'EXT_TEMP_AVAIL'", src)
        self.assertIn("'EXT_TEMP_WAIT'", src)
        self.assertIn("'NAC_MOCK_EXT_TEMP_RAW'", src)
        # The temperature availability probe (nac_hmi_trace.h emits
        # NAC_RT_TEMPGROUP_PROBE lines) must reach the guest like its clock
        # counterpart TIMEGROUP_PROBE, or the statusline acceptance's
        # timegroup_validity stage can never see the probe exits.
        self.assertIn("'TEMPGROUP_PROBE'", src)


class ReadoutChain(unittest.TestCase):
    def test_complete_chain_passes(self):
        result = readout.analyse(GOOD_LOG)
        self.assertTrue(result['fixture_seeded'])
        self.assertEqual(result['pcl_read_hex'], '01')
        self.assertEqual(result['mock_raw'], 117)
        self.assertEqual(result['expected_tenths'], 185)
        self.assertEqual(result['expected_display_c'], 19)
        self.assertEqual(result['observed_tenths'], 185)
        self.assertTrue(result['availability_ok'])
        self.assertTrue(result['group_available'])
        self.assertTrue(result['value_ok'])
        self.assertTrue(result['display_ok'])
        self.assertEqual(result['status'], 'data-path-ok')
        self.assertEqual(result['attribution'], 'mock-sensor')
        self.assertTrue(result['accepted'])

    def test_legacy_values_label_is_descriptive_only(self):
        # 62da13ce^ printed a hard-coded ext_temp:18.5C(temp_id405); it never
        # encoded the raw byte, so no value may be inferred from it.
        text = ('NAC_MOCK_VEHICLE_VALUES powertrain:auto '
                'published=ext_temp:18.5C(temp_id405),temp_unit:C(id576) '
                'intended=speed:0\n')
        result = readout.analyse(text)
        self.assertIsNone(result['mock_raw'])
        self.assertIsNone(result['expected_tenths'])
        self.assertEqual('18.5', result['legacy_values_label'])
        self.assertTrue(result['legacy_values_descriptive_only'])

    def test_legacy_label_never_overrides_a_wire_record(self):
        text = ('NAC_MOCK_VEHICLE_VALUES powertrain:auto '
                'published=ext_temp:18.5C(temp_id405),temp_unit:C(id576) '
                'intended=speed:0\n'
                'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 '
                'source=NAC_MOCK_EXT_TEMP_RAW\n')
        result = readout.analyse(text)
        self.assertEqual(117, result['mock_raw'])
        self.assertEqual(185, result['expected_tenths'])
        self.assertEqual(19, result['expected_display_c'])
        self.assertFalse(result['mock_raw_conflict'])

    def test_run6_console_has_no_id405_wire_record(self):
        # run6 carries only the hard-coded legacy label: the RAW=117 entry-line
        # override was not forwarded to the helper and left no wire record, so
        # neither 117 nor 185 may be inferred from the console.
        console = (REPO / 'evidence' / 'ext-temperature-2026-12-07' /
                   'run6' / 'console-final-end.log')
        result = readout.analyse(console.read_text(errors='replace'))
        self.assertIsNone(result['mock_raw'])
        self.assertEqual('18.5', result['legacy_values_label'])
        self.assertEqual('fixture-but-not-available', result['status'])

    def test_marker_tenths_contradiction_is_flagged(self):
        text = GOOD_LOG.replace('raw=117 tenths=185', 'raw=117 tenths=525')
        result = readout.analyse(text)
        self.assertEqual(result['mock_marker_tenths'], 525)
        self.assertFalse(result['mock_encoding_ok'])
        self.assertEqual(result['status'], 'mock-encoding-conflict')
        self.assertFalse(result['accepted'])

    def test_conflicting_raw_sources_are_flagged(self):
        text = GOOD_LOG.replace('id=405 value=117', 'id=405 value=185')
        result = readout.analyse(text)
        self.assertTrue(result['mock_raw_conflict'])
        self.assertEqual(result['status'], 'mock-raw-conflict')
        self.assertFalse(result['accepted'])

    def test_g3_visible_stock_text_is_not_mock_attribution(self):
        console = (REPO / 'evidence' / 'statusline-2026-12-06' /
                   'window-b-run1' / 'console.log')
        result = readout.analyse(console.read_text(errors='replace'))
        self.assertEqual(result['status'], 'shm-standin')
        self.assertEqual(result['attribution'], 'shared-memory-standin')
        self.assertFalse(result['accepted'])

    def test_missing_fixture_is_fail_closed(self):
        text = GOOD_LOG.replace(
            'NAC_EXT_TEMP_AVAIL_SEED key=' + KEY + ' value=01 '
            'source=emulator-fixture\n', '')
        text = text.replace(
            '[CExtTemperature::SM] action: do_STATE_DISPLAY_SETTING\n',
            '[CExtTemperature::SM] action: do_STATE_DISPLAY_SETTING\n'
            '[CExtTemperature::SM] DAT_DG_EXT_TEMP load error\n')
        result = readout.analyse(text)
        self.assertFalse(result['fixture_seeded'])
        self.assertEqual(result['status'], 'no-fixture')
        self.assertFalse(result['accepted'])

    def test_historical_value_is_reported_as_a_mismatch(self):
        # Old mock published raw 185 (which the shipped conversion reads as
        # 52.5 C) while the master would still put 185 (18.5 C) in the SHM.
        text = (GOOD_LOG.replace('id=405 value=117', 'id=405 value=185')
                .replace('raw=117 tenths=185', 'raw=185 tenths=525'))
        result = readout.analyse(text)
        self.assertEqual(result['expected_tenths'], 525)
        self.assertEqual(result['observed_tenths'], 185)
        self.assertEqual(result['status'], 'value-mismatch')
        self.assertFalse(result['accepted'])

    def test_unavailable_raw_is_not_treated_as_a_value(self):
        # Drop the agreeing EXTRA line so this exercises the sentinel itself,
        # not the (separately tested) conflicting-source path.
        text = GOOD_LOG.replace(
            'NAC_MOCK_VEHICLE_EXTRA id=405 value=117 len=0\n', '').replace(
            'raw=117 tenths=185', 'raw=255 tenths=-1')
        result = readout.analyse(text)
        self.assertIsNone(result['expected_tenths'])
        self.assertEqual(result['status'], 'sensor-unavailable')

    def test_direct_settings_shm_write_is_a_confounder(self):
        text = GOOD_LOG + (
            'NAC_SETTINGS_SHM state=write shmid=123 avail=0 temp=185 '
            'old_avail=0 old_temp=0\n')
        result = readout.analyse(text)
        self.assertEqual(result['status'], 'shm-standin')
        self.assertEqual(result['attribution'], 'shared-memory-standin')
        self.assertFalse(result['accepted'])


if __name__ == '__main__':
    unittest.main()
