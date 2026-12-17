#!/usr/bin/env python3
"""B3 push-vs-pull knobs must reach the stock lane's mock, and only validly.

The mock service carries its own Environment= list, so a host knob that the
image builder does not spell out never reaches the helper (the whole statusline
probe silently ran without NAC_RT_MOCK_VERBOSE for that reason). These tests
pin the allowlist, the strict grammar and the env-key mapping.
"""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qemu_rt3  # noqa: E402
import stock_full_boot  # noqa: E402


class MockEnvTest(unittest.TestCase):
    def test_b3_knobs_are_forwarded(self):
        lines = stock_full_boot.mock_env_lines({
            'NAC_MOCK_VEHICLE_LOG_SENDS': '1',
            'NAC_MOCK_VEHICLE_GETS': '1',
            'NAC_MOCK_VEHICLE_ECHO': '736=9',
            'NAC_MOCK_VEHICLE_ECHO_EVERY_MS': '30000',
        })
        self.assertIn('NAC_MOCK_VEHICLE_LOG_SENDS=1', lines)
        self.assertIn('NAC_MOCK_VEHICLE_GETS=1', lines)
        self.assertIn('NAC_MOCK_VEHICLE_ECHO=736=9', lines)
        self.assertIn('NAC_MOCK_VEHICLE_ECHO_EVERY_MS=30000', lines)

    def test_verbose_host_name_maps_to_the_helper_name(self):
        # The helper reads NAC_MOCK_VEHICLE_VERBOSE; the laned env (and the HMI
        # unit) use NAC_RT_MOCK_VERBOSE. The service must translate, not pass
        # the NAC_RT_ name through (the helper never reads it).
        lines = stock_full_boot.mock_env_lines({'NAC_RT_MOCK_VERBOSE': '1'})
        self.assertIn('NAC_MOCK_VEHICLE_VERBOSE=1', lines)
        self.assertNotIn('NAC_RT_MOCK_VERBOSE=1', lines)

    def test_echo_grammar_is_strict(self):
        for bad in ('736=', '=9', 'x=9', '736=9,', '70000=9'):
            with self.assertRaises(SystemExit):
                stock_full_boot.mock_env_lines({'NAC_MOCK_VEHICLE_ECHO': bad})
        self.assertIn('NAC_MOCK_VEHICLE_ECHO=734=next,736=9',
                      stock_full_boot.mock_env_lines(
                          {'NAC_MOCK_VEHICLE_ECHO': '734=next,736=9'}))

    def test_flags_reject_other_values(self):
        for key in ('NAC_MOCK_VEHICLE_LOG_SENDS', 'NAC_MOCK_VEHICLE_GETS'):
            with self.assertRaises(SystemExit):
                stock_full_boot.mock_env_lines({key: 'yes'})

    def test_pulse_knobs_are_forwarded_and_strict(self):
        env = {'NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS': '60000',
               'NAC_MOCK_CLOCK_STATUS_PULSE_MS': '6000',
               'NAC_MOCK_CLOCK_STATUS_PULSE_MAX': '8',
               'NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS': '45000',
               'NAC_MOCK_CLOCK_STATUS_PULSE_ID': '737'}
        lines = stock_full_boot.mock_env_lines(env)
        for key, value in env.items():
            self.assertIn(f'{key}={value}', lines)
        for bad in ('-1', '1e3', 'yes', ' 1'):
            with self.assertRaises(SystemExit):
                stock_full_boot.mock_env_lines(
                    {'NAC_MOCK_CLOCK_STATUS_PULSE_MAX': bad})

    def test_mock_drives_the_pulse_from_the_main_loop(self):
        src = (ROOT / 'emulator-rt/guest-src/nac_mock_vehicle.c').read_text()
        self.assertIn('clock_status_pulse_tick(now);', src)
        self.assertIn('NAC_MOCK_CLOCK_STATUS_PULSE phase=invalid', src)
        self.assertIn('NAC_MOCK_CLOCK_STATUS_PULSE phase=valid', src)
        # 0x7f is CarInfo's per-field invalid sentinel; the pulse must inject
        # it only for the configured field id.
        self.assertIn('g_pulse_invalid && id == g_pulse_field_id', src)
        self.assertIn('buf[0] = 0x7f;', src)

    def test_carinfo_signal_watch_print_is_bounded(self):
        # The 2026-12-12 settings tour: the HMI clock keeps the CarInfo
        # DateTime signals alive, one stderr line per signal flooded the UART,
        # TOUR_LOG round trips passed 15 s and a shredded command echo was
        # read as a crash line. The watch print must stay bounded exactly like
        # the SET log (first calls plus every 50th; verbose logs every call).
        src = (ROOT / 'emulator-rt/guest-src/nac_mock_vehicle.c').read_text()
        at = src.index('NAC_MOCK_CARINFO_SIGNAL member=%s path=%s sig=%s')
        block = src[:at]
        self.assertIn('cstreq(iface, CARINFO_DATETIME_IFACE)', block)
        self.assertIn('static int carinfo_sig_lines;', block)
        self.assertIn('carinfo_sig_lines++;', block)
        gate = block.rindex('if (g_verbose || carinfo_sig_lines <= 5')
        self.assertLess(gate, at)
        self.assertIn('carinfo_sig_lines % 50 == 0', block[gate:at])

    def test_qemu_rt3_forwards_the_same_knobs(self):
        # The diagnostic lane passes NAC_MOCK_* verbatim; the list is an
        # explicit allowlist there too.
        src = (ROOT / 'tools/qemu_rt3.py').read_text()
        for name in ('NAC_MOCK_VEHICLE_LOG_SENDS', 'NAC_MOCK_VEHICLE_ECHO',
                     'NAC_MOCK_VEHICLE_ECHO_EVERY_MS', 'NAC_MOCK_VEHICLE_GETS'):
            self.assertIn(f"'{name}'", src)


if __name__ == '__main__':
    unittest.main()
