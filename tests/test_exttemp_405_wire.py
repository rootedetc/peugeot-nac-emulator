"""Offline tests for the outside-temperature wire signal 405 path (G3).

The chain under test, end to end, all offline:

  host env NAC_MOCK_EXT_TEMP_RAW=117
    -> tools/qemu_rt3.py forwards the knob VERBATIM to the guest
    -> emulator-rt/guest/services.d/20-vehicle-status.sh (and the
       stock-overlay copy) forward it EXPLICITLY at the helper launch
       (the run9 §1.2 lead: a knob only present in the guest shell env is
       dropped at the helper launch, so the launch list is the contract)
    -> libNacMockVehicle.so serves id 405 with that raw byte
       (case 405 -> ext_temp_raw(); empty/unset keeps the 185 default, which
       is what makes the explicit forward safe)
    -> the shipped CExtTemperature converts (raw - 80) * 5 tenths degC
       (raw 117 -> 185 tenths -> 18.5 C; raw > 250 -> unavailable)
    -> tools/ext_temperature_readout.py reads the wire records fail-closed.

Run: python3 -m unittest tests.test_exttemp_405_wire
"""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import ext_temperature_readout as readout  # noqa: E402

HOOKS = (
    REPO / 'emulator-rt/guest/services.d/20-vehicle-status.sh',
    REPO / 'emulator-rt/guest/stock-overlay/scripts/mocks/20-vehicle-status.sh',
)
MOCK_SRC = REPO / 'emulator-rt/guest-src/nac_mock_vehicle.c'
QEMU_RT3 = REPO / 'tools/qemu_rt3.py'
HMI_START = REPO / 'emulator-rt/guest/hmi-start.sh'


class HookForwarding(unittest.TestCase):
    """The §1.2 lead: the knob must be in the helper launch list of BOTH copies."""

    def test_both_hook_copies_exist(self):
        for hook in HOOKS:
            self.assertTrue(hook.is_file(), hook)

    def test_launch_list_forwards_the_knob(self):
        for hook in HOOKS:
            text = hook.read_text()
            # The assignment must sit in the launch prefix (before LD_PRELOAD),
            # not only in a comment or a top-level default.
            prefix = text[:text.index('LD_PRELOAD')]
            self.assertIn('NAC_MOCK_EXT_TEMP_RAW="$NAC_MOCK_EXT_TEMP_RAW"',
                          prefix, hook)

    def test_top_level_default_preserves_the_caller_value(self):
        for hook in HOOKS:
            text = hook.read_text()
            self.assertIn('NAC_MOCK_EXT_TEMP_RAW=${NAC_MOCK_EXT_TEMP_RAW:-}',
                          text, hook)

    def test_empty_value_keeps_the_helper_default(self):
        # The explicit forward passes "" when the caller left the knob unset;
        # the helper must treat empty exactly like unset (default 185), or the
        # forward would silently change every existing lane.
        src = MOCK_SRC.read_text()
        body = src[src.index('static int ext_temp_raw(void)'):]
        body = body[:body.index('\n}')]
        self.assertIn('if (!env || !env[0]) return EXT_TEMP_RAW_DEFAULT;', body)
        self.assertIn('#define EXT_TEMP_RAW_DEFAULT 185', src)

    def test_empty_value_keeps_the_default_source_label(self):
        # The EXT_TEMP marker must not claim source=NAC_MOCK_EXT_TEMP_RAW
        # when the caller left the knob unset but the hook forwarded "".
        src = MOCK_SRC.read_text()
        self.assertIn('const char *raw_env = getenv("NAC_MOCK_EXT_TEMP_RAW");',
                      src)
        self.assertIn('raw_env && raw_env[0]', src)


class HostForwarding(unittest.TestCase):
    def test_qemu_rt3_forwards_the_knob_verbatim(self):
        src = QEMU_RT3.read_text()
        self.assertIn("'NAC_MOCK_EXT_TEMP_RAW'", src)

    def test_fixture_seed_block_is_in_hmi_start(self):
        src = HMI_START.read_text()
        self.assertIn('NAC_EXT_TEMP_AVAIL_SEED '
                      'key=ERG_OVIP_AD4_BTEL_T_EXT_000 value=01', src)


class MockWireSource(unittest.TestCase):
    def setUp(self):
        self.src = MOCK_SRC.read_text()

    def test_id_405_serves_the_raw_byte(self):
        self.assertIn('case 405: buf[0] = (unsigned char)ext_temp_raw(); '
                      'return 1;', self.src)

    def test_405_is_in_the_known_sensor_list(self):
        self.assertIn('static const int32_t known[] = { 405,', self.src)

    def test_shipped_conversion_is_documented_at_the_source(self):
        self.assertIn('(raw - 0x50) * 5', self.src)

    def test_env_override_and_signals_override_both_reach_405(self):
        # NAC_MOCK_VEHICLE_SIGNALS=405=117 (extra table) wins over the generic
        # switch in signal_value_ex; the env knob feeds the switch default.
        self.assertIn('NAC_MOCK_EXT_TEMP_RAW', self.src)
        self.assertIn('for (i = 0; i < g_nextra; i++)', self.src)


class ShippedConversion(unittest.TestCase):
    def test_raw_117_is_18_5_c(self):
        self.assertEqual(readout.expected_tenths(117), 185)
        # TemperatureGroup::getTemperature rounds up when the remainder is
        # > 4, so 18.5 C renders as 19 - the same "19 °C" the W61-W70 native
        # sidebar captures show (evidence/p0-native-lvds-2026-12-13).
        self.assertEqual(readout.format_tenths(185), 19)
        self.assertEqual(readout.format_tenths(180), 18)

    def test_historical_default_185_is_52_5_c(self):
        self.assertEqual(readout.expected_tenths(185), 525)

    def test_raw_above_250_is_unavailable(self):
        self.assertIsNone(readout.expected_tenths(251))
        self.assertIsNone(readout.expected_tenths(255))
        self.assertEqual(readout.expected_tenths(250), 850)

    def test_offset_boundary(self):
        self.assertEqual(readout.expected_tenths(80), 0)
        self.assertEqual(readout.expected_tenths(79), -5)


class ReadoutFailClosed(unittest.TestCase):
    """The readout must never invent a wire record that the console lacks."""

    def test_empty_console_claims_nothing(self):
        result = readout.analyse('')
        self.assertEqual(result['status'], 'no-fixture')
        self.assertFalse(result['accepted'])
        self.assertEqual(result['attribution'], 'none')

    def test_mock_marker_alone_is_not_a_master_delivery(self):
        text = ('NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185\n'
                'NAC_MOCK_VEHICLE_READY\n')
        result = readout.analyse(text)
        # The mock side is observed (raw 117), but without the seeded fixture
        # and the master/group chain the run claims no sensor attribution.
        self.assertEqual(result['mock_raw'], 117)
        self.assertFalse(result['accepted'])
        self.assertEqual(result['attribution'], 'none')

    def test_conflicting_raw_sources_are_flagged(self):
        text = ('NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185\n'
                'NAC_MOCK_VEHICLE_EXTRA id=405 value=185\n')
        result = readout.analyse(text)
        self.assertTrue(result['mock_raw_conflict'])
        self.assertEqual(result['status'], 'mock-raw-conflict')
        self.assertFalse(result['accepted'])

    def test_shm_standin_is_never_promoted(self):
        text = ('NAC_SETTINGS_SHM state=write avail=0 temp=185\n'
                'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185\n')
        result = readout.analyse(text)
        self.assertEqual(result['status'], 'shm-standin')
        self.assertEqual(result['attribution'], 'shared-memory-standin')
        self.assertFalse(result['accepted'])


class ReadoutPositiveChain(unittest.TestCase):
    """A complete wire record set must reach data-path-ok offline."""

    def test_full_chain_passes(self):
        key = readout.EXT_TEMP_KEY
        text = '\n'.join([
            'NAC_MOCK_VEHICLE_READY',
            'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185',
            f'NAC_EXT_TEMP_AVAIL_SEED key={key} value=01',
            f'NAC_PCL_SEED_WRITE key={key} rc=1',
            f'NAC_PCL_SEED_READ key={key} len=1 hex=01',
            'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=11 total=11 ids=405,571',
            '[CExtTemperature::SM] set_INFO_SET_EXT_TEMP_CFG: 2',
            'HMIMaster::sltExtTemperatureConfigChanged: 2',
            'SettingsImpl::updateExtTemperatureAvailability() '
            'mExtTemperatureAvailability: 2',
            'Temperature availability is : 2',
            '[CExtTemperature::SM] set_INFO_SET_EXT_TEMP: 185',
            'Temperature recieved was: 185',
            'Temperature formated is: 19',
        ])
        result = readout.analyse(text)
        self.assertEqual(result['status'], 'data-path-ok')
        self.assertTrue(result['accepted'])
        self.assertEqual(result['attribution'], 'mock-sensor')
        self.assertEqual(result['expected_tenths'], 185)
        self.assertEqual(result['expected_display_c'], 19)


if __name__ == '__main__':
    unittest.main()
