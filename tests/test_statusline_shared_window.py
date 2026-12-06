#!/usr/bin/env python3
"""Offline contract for the shared-window status-line path (no QEMU).

The status line has two independent failure classes: the data gate inside the
shipped HMI, and the composition/grab path. These checks pin the chosen
remediation: in shared-window mode the real status QML is reparented into the
carousel window and rendered by that window's scene graph, while every
grabWindow() entry point is skipped. They also pin the read-only markers the
merged acceptance readout consumes.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import statusline_acceptance as sa  # noqa: E402

HMI = (ROOT / 'emulator-rt/guest-src/nac_hmi_trace.h').read_text()
BRIDGE = (ROOT / 'emulator-rt/guest-src/nac_stream_bridge.c').read_text()
FULLBOOT = (ROOT / 'tools/stock_full_boot.py').read_text()
SHM = (ROOT / 'emulator-rt/guest-src/nac_statusline_shm.c').read_text()
MOCK = (ROOT / 'emulator-rt/guest-src/nac_mock_vehicle.c').read_text()


class SharedWindowCompositionTest(unittest.TestCase):
    def test_shared_mode_skips_every_grabwindow_entry(self):
        self.assertIn('hmi_shared_statusbar_mode', HMI)
        self.assertIn('NAC_RT_STATUSBAR_GRAB_SKIP', HMI)
        self.assertIn('if (!hmi_statusbar_grab_allowed()) return;', HMI)
        # The event-loop grab is gated on !shared mode, not on the old switch.
        self.assertIn('} else if (getenv("NAC_RT_GRAB_STATUSLINE")) {', BRIDGE)
        self.assertIn('if (hmi_shared_statusbar_mode()) {', BRIDGE)

    def test_carousel_window_drives_the_reparented_qml(self):
        self.assertIn('hmi_statusbar_shared_tick', HMI)
        self.assertIn('hmi_statusbar_shared_tick();', BRIDGE)
        self.assertIn('NAC_RT_STATUSBAR_SHARED_KICK', HMI)
        # The tick must not re-enter QQuickItem::setParentItem on stored item
        # pointers: run2 showed the stock screen manager can destroy them.
        tick = HMI.split('static void hmi_statusbar_shared_tick(void)')[1]
        tick = tick.split('static void hmi_grab_sidebar_window', 1)[0]
        self.assertNotIn('set_parent', tick)
        self.assertNotIn('item_window', tick)
        self.assertIn('window_update', tick)
        self.assertIn('NAC_RT_STATUSBAR_SHOW_REQUEST', HMI)
        self.assertIn('&& !hmi_shared_statusbar_mode()) {', HMI)
        self.assertIn('host=statusbar-window', HMI)
        self.assertIn('window_in_top_level_list(host)', HMI)
        self.assertIn('hmi_whd_shared_window = host;', HMI)

    def test_late_data_frames_are_marked(self):
        self.assertIn('NAC_RT_STATUSBAR_FRAME seq=%u window=%p size=%dx%d swap=%u',
                      BRIDGE)
        self.assertIn('n % 30 == 0 && n < 400', BRIDGE)


class MockSensorOverrideTest(unittest.TestCase):
    def test_sensor_override_reaches_the_mock_unit(self):
        import stock_full_boot as sfb
        lines = sfb.mock_env_lines({'NAC_MOCK_VEHICLE_SIGNALS': '734=1'})
        self.assertIn('NAC_MOCK_VEHICLE_SIGNALS=734=1', lines)

    def test_sensor_override_rejects_shell_text(self):
        import stock_full_boot as sfb
        with self.assertRaises(SystemExit):
            sfb.mock_env_lines({'NAC_MOCK_VEHICLE_SIGNALS': '734=1; rm -rf /'})


class DataGateMarkerTest(unittest.TestCase):
    def test_master_getters_are_wrapped_with_exact_symbols(self):
        self.assertIn('_ZNK20SettingsSharedMemory15getDateTimeDispEv', HMI)
        self.assertIn('_ZN20SettingsSharedMemory23getExtTemperatureConfigEv', HMI)
        # Both are member calls: `this` must travel in r0. The first
        # shared-window run passed no argument to the non-const temperature
        # getter and the HMI died inside the real function.
        self.assertIn('int hmi_settings_get_ext_temperature_config(void *self)',
                      HMI)
        self.assertIn('int (*real)(void *) = dlsym(NEXT,', HMI)
        self.assertIn('real(self) : 0', HMI)

    def test_readout_accepts_the_wrapper_lines(self):
        clock = sa.eval_master_consumption(
            'SettingsSharedMemory::getDateTimeDisp : TRUE', 'clock')
        self.assertEqual('PASS', clock['status'])
        temp = sa.eval_master_consumption(
            'SettingsSharedMemory::getExtTemperatureConfig : 2', 'temperature')
        self.assertEqual('PASS', temp['status'])
        self.assertEqual('PASS', sa.eval_timegroup(
            'NAC_RT_TEMPGROUP_PROBE step=availability_exit self=0x1 '
            'avail=1 valid=1', 'temperature')['status'])

    def test_settings_fixture_declares_the_available_enum(self):
        self.assertIn('int avail = 2;', SHM)
        self.assertNotIn('int avail = 0;', SHM)

    def test_pulse_is_wired_to_the_shipped_sensor_plane(self):
        self.assertIn('clock_status_pulse_tick(now);', MOCK)
        self.assertIn('g_pulse_invalid && id == g_pulse_field_id', MOCK)


class StockLaneWiringTest(unittest.TestCase):
    def test_temp_probe_reaches_the_hmi_unit(self):
        self.assertIn("os.environ.get('NAC_RT_TEMPGROUP_PROBE') == '1'", FULLBOOT)
        self.assertIn('Environment=NAC_RT_TEMPGROUP_PROBE=1', FULLBOOT)
        self.assertIn("'NAC_RT_TEMPGROUP_PROBE'", FULLBOOT)

    def test_afw_native_is_an_opt_in_stock_dropin(self):
        self.assertIn('zz-nac-afw-native.conf', FULLBOOT)
        self.assertIn('NAC_AFW_INIT=1', FULLBOOT)
        self.assertIn('LD_PRELOAD=/tmp/nac/libNacAfwInit.so', FULLBOOT)
        self.assertIn("os.environ.get('NAC_RT_AFW_NATIVE') == '1'", FULLBOOT)

    def test_statusbar_capture_can_wait_for_a_post_attach_pulse(self):
        self.assertIn('min(args.timeout, args.frame_wait, 480)', FULLBOOT)

    def test_settings_fixture_is_seeded_before_the_group_binds(self):
        broker = (ROOT / 'emulator-rt/guest/stock-overlay/broker.sh').read_text()
        self.assertIn('NAC_FULLOS_SETTINGS_SHM_EARLY', broker)
        early = broker.split('NAC_FULLOS_SETTINGS_SHM_EARLY', 1)[1]
        self.assertIn('settings_shm', early.split('NAC_FULLOS_STATUSLINE_PROBE',
                                                 1)[0])


if __name__ == '__main__':
    unittest.main()
