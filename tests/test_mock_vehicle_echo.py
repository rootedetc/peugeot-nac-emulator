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
            'NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS': '60000',
            'NAC_MOCK_CLOCK_STATUS_PULSE_MS': '6000',
            'NAC_MOCK_CLOCK_STATUS_PULSE_MAX': '6',
            'NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS': '60000',
            'NAC_MOCK_CLOCK_STATUS_PULSE_ID': '737',
        })
        self.assertIn('NAC_MOCK_VEHICLE_LOG_SENDS=1', lines)
        self.assertIn('NAC_MOCK_VEHICLE_GETS=1', lines)
        self.assertIn('NAC_MOCK_VEHICLE_ECHO=736=9', lines)
        self.assertIn('NAC_MOCK_VEHICLE_ECHO_EVERY_MS=30000', lines)
        self.assertIn('NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS=60000', lines)
        self.assertIn('NAC_MOCK_CLOCK_STATUS_PULSE_MS=6000', lines)
        self.assertIn('NAC_MOCK_CLOCK_STATUS_PULSE_MAX=6', lines)
        self.assertIn('NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS=60000', lines)
        self.assertIn('NAC_MOCK_CLOCK_STATUS_PULSE_ID=737', lines)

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

    def test_pulse_grammar_is_strict(self):
        for key in ('NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS',
                    'NAC_MOCK_CLOCK_STATUS_PULSE_MS',
                    'NAC_MOCK_CLOCK_STATUS_PULSE_MAX',
                    'NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS',
                    'NAC_MOCK_CLOCK_STATUS_PULSE_ID'):
            for bad in ('-1', 'x', '1.5', ''):
                with self.assertRaises(SystemExit):
                    stock_full_boot.mock_env_lines({key: bad})

    def test_qemu_rt3_forwards_the_same_knobs(self):
        # The diagnostic lane passes NAC_MOCK_* verbatim; the list is an
        # explicit allowlist there too.
        src = (ROOT / 'tools/qemu_rt3.py').read_text()
        for name in ('NAC_MOCK_VEHICLE_LOG_SENDS', 'NAC_MOCK_VEHICLE_ECHO',
                     'NAC_MOCK_VEHICLE_ECHO_EVERY_MS', 'NAC_MOCK_VEHICLE_GETS',
                     'NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS',
                     'NAC_MOCK_CLOCK_STATUS_PULSE_MS',
                     'NAC_MOCK_CLOCK_STATUS_PULSE_MAX',
                     'NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS',
                     'NAC_MOCK_CLOCK_STATUS_PULSE_ID'):
            self.assertIn(f"'{name}'", src)


if __name__ == '__main__':
    unittest.main()
