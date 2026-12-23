#!/usr/bin/env python3
"""Offline unit tests for tools/native_quick_climate_witness.py."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_quick_climate_witness as witness
from native_vuc_rtp import VUC_FMUX_KEYS, fmux_key_payload


class GateAndPlan(unittest.TestCase):
    def test_gate_slot_requires_held_slot(self):
        self.assertEqual(witness.gate_slot({'NAC_QEMU_GATE_HELD': '1',
                                            'NAC_QEMU_SLOT': '6'}), '6')
        for env in ({}, {'NAC_QEMU_GATE_HELD': '1'},
                    {'NAC_QEMU_GATE_HELD': '1', 'NAC_QEMU_SLOT': 'x'},
                    {'NAC_QEMU_GATE_HELD': '0', 'NAC_QEMU_SLOT': '6'}):
            with self.subTest(env=env), self.assertRaises(SystemExit):
                witness.gate_slot(env)

    def test_launcher_is_stock_ui_headless(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / 'run-native-qemu.sh').write_text('#!/bin/sh\n')
            self.assertEqual(witness.launcher_command(root),
                             ['sh', str(root / 'run-native-qemu.sh'),
                              '--stock-ui', '--headless'])
            with self.assertRaises(SystemExit):
                witness.launcher_command(root / 'missing')

    def test_quick_steps_cover_required_buttons(self):
        names = {step[0]: step for step in witness.QUICK_STEPS}
        self.assertEqual(set(names), {'climate', 'settings', 'media',
                                      'driving', 'volume_up', 'home'})
        labels = {step[1] for step in witness.QUICK_STEPS}
        self.assertEqual(labels, {'Climate', 'Settings', 'Media',
                                  'Driving functions', 'Volume up', 'HOME'})
        expected = {
            'Climate': 'climate', 'Settings': 'config', 'Media': 'media',
            'Driving functions': 'drive', 'Volume up': 'volume_up',
        }
        for step in witness.QUICK_STEPS:
            name, label, command, _timeout, _accept = step
            if command == 'home':
                self.assertEqual(name, 'home')
                continue
            self.assertEqual(command, f'fmux {expected[label]}')
            self.assertIn(expected[label], VUC_FMUX_KEYS)


class Environment(unittest.TestCase):
    def test_build_witness_env_sets_all_live_knobs(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            qemu = d / 'qemu-system-arm'
            qemu.write_bytes(b'#!/bin/sh\n')
            env = witness.build_witness_env(
                {'HOME': str(d), 'NAC_ASSETS': str(d)},
                sock=d / 'qmp', queue=d / 'inject.hex',
                counter=d / 'home.count', persist=d / 'persist',
                assets=d, qemu=qemu)
            self.assertEqual(env['NAC_NATIVE_DISPLAY'], 'none')
            self.assertEqual(env['NAC_NATIVE_QMP'], str(d / 'qmp'))
            self.assertEqual(env['NAC_NATIVE_VUC_SYNC'], '1')
            self.assertEqual(env['NAC_VUC_QEMU'], str(qemu))
            self.assertEqual(env['NAC_QEMU'], str(qemu))
            self.assertEqual(env['NAC_MOCK_VEHICLE_OBSERVE'], '1')
            self.assertEqual(env['NAC_VUC_INJECT_PATH'], str(d / 'inject.hex'))
            self.assertEqual(env['NAC_VUC_HOME_TRIGGER_PATH'], str(d / 'home.count'))
            self.assertEqual(env['NAC_VUC_PERSIST_DIR'], str(d / 'persist'))
            self.assertEqual(env['NAC_RT_STREAM_PARK'], '0')
            self.assertEqual(env['NAC_TCG_WAYLAND_GRACE'], '1')


class Parsers(unittest.TestCase):
    def test_parse_vuc_delta_queue_and_home(self):
        delta = (
            'Read : 16 MB ==> 1.86% NAC_VUC_HOME_TRIGGER seq=1 rtp_seq=1 '
            'ch=5 frame=0501240501\r\n'
            '[  343.111024] ntw: vuc_key stl is 0\r\n'
            'NAC_VUC_INJECT frames=1 dropped=0 rtp_seq=2 crc=1\n'
            '[  350.000000] ntw: vuc_key stl is 0\r\n'
        )
        parsed = witness.parse_vuc_delta(delta)
        self.assertEqual(parsed['home_trigger'],
                         [{'seq': 1, 'rtp_seq': 1, 'frame': '0501240501'}])
        self.assertEqual(parsed['inject'],
                         [{'frames': 1, 'dropped': 0, 'rtp_seq': 2, 'crc': 1}])
        self.assertEqual(len(parsed['ntw_key']), 2)
        self.assertTrue(parsed['qemu_logged'])
        self.assertTrue(parsed['guest_delivered'])
        self.assertTrue(parsed['delivered'])

    def test_parse_vuc_delta_requires_both_halves(self):
        logged_only = witness.parse_vuc_delta(
            'NAC_VUC_INJECT frames=1 dropped=0 rtp_seq=2 crc=1\n')
        self.assertTrue(logged_only['qemu_logged'])
        self.assertFalse(logged_only['delivered'])
        guest_only = witness.parse_vuc_delta(
            '[ 1.0] ntw: vuc_key stl is 0\n')
        self.assertFalse(guest_only['qemu_logged'])
        self.assertFalse(guest_only['delivered'])

    def test_parse_climate_delta(self):
        delta = (
            'NAC_MOCK_VALUE_CHANGE pid=11109 call=66 id=265 old=0 new=1\n'
            'NAC_MOCK_CLIMATE_STATUS order=265 id=641 value=0 changed=1\n'
            'NAC_MOCK_CLIMATE order=265 value=1 ac=1 ac_max=0 auto=0 '
            'recirc=0 fan=2 temp_l=10 temp_r=10\n'
            'NAC_MOCK_VEHICLE_SET call=66 n=1 total=11\n'
            'NAC_SENSOR_NOTIFY conn=2 pid=11109 n=24 round=1 nreg_after=24 '
            'part=1/3 ids=407,482,634,641,642,643,644,645\n'
            'NAC_SENSOR_NOTIFY_SENT conn=2 pid=11109 round=1 path=sensor rc=1\n'
        )
        parsed = witness.parse_climate_delta(delta)
        self.assertEqual(parsed['orders'][0]['order'], 265)
        self.assertEqual(parsed['orders'][0]['ac'], 1)
        self.assertEqual(parsed['statuses'],
                         [{'order': 265, 'id': 641, 'value': 0, 'changed': 1}])
        self.assertEqual(parsed['sets'][0]['call'], 66)
        self.assertEqual(parsed['value_changes'][0]['id'], 265)
        self.assertEqual(parsed['notify'][0]['ids'][:3], [407, 482, 634])
        self.assertEqual(parsed['notify_sent'][0]['rc'], 1)

    def test_climate_ac_feedback_requires_on_and_off_chain(self):
        on_orders = [{'order': 265, 'value': 1, 'ac': 1}]
        off_orders = [{'order': 265, 'value': 1, 'ac': 0}]
        on_status = [{'order': 265, 'id': 641, 'value': 0, 'changed': 1}]
        off_status = [{'order': 265, 'id': 641, 'value': 2, 'changed': 1}]
        self.assertTrue(witness.climate_ac_feedback(
            on_orders + off_orders, on_status + off_status)['verified'])
        self.assertFalse(witness.climate_ac_feedback(
            on_orders, on_status)['verified'])
        self.assertFalse(witness.climate_ac_feedback(
            on_orders + off_orders, on_status)['turned_off'])
        # changed=0 (a duplicate push) is not a status transition.
        self.assertFalse(witness.climate_ac_feedback(
            on_orders + off_orders,
            on_status + [dict(off_status[0], changed=0)])['turned_off'])

    def test_marker_snapshot(self):
        text = (
            'NAC_VUC_INJECT path=/tmp/run/inject.hex\n'
            'NAC_FULLOS_BROKER_MASTER owner=1 wait=27s\n'
            'NAC_FULLOS_HMIAFKW_PIDS master=8177 hmi=8978\n'
            'NAC_WHD_CAROUSEL icons=27\n'
            'NAC_FULLOS_FAILED_COUNT n=1\n'
            'NAC_FULLOS_READY verdict=ok failed_units=1\n'
            'NAC_FULLOS_REPORT_SPAN begin=302.52 end=335.66 mode=shim\n'
            'NAC_FULLOS_REPORT_DONE\n'
        )
        markers = witness.marker_snapshot(text)
        self.assertTrue(markers['report_done'])
        self.assertTrue(markers['master_owner'])
        self.assertTrue(markers['master_hmi'])
        self.assertTrue(markers['carousel_assets'])
        self.assertEqual(markers['failed'], ['1'])
        self.assertEqual(markers['ready'], ['ok'])
        self.assertEqual(markers['vuc_inject_path'], ['/tmp/run/inject.hex'])
        self.assertFalse(markers['broker_done'])
        self.assertTrue(witness.marker_snapshot(
            'NAC_FULLOS_BROKER_DONE\n')['broker_done'])
        app_text = ('NAC_STOCK_HMI_APP unit=ovip-sys-hmi-settings.service '
                    'bus=com.ovip.interHMI.Communication.SettingsHMI state=active\n')
        self.assertEqual(witness.marker_snapshot(app_text)['hmi_apps'],
                         [('ovip-sys-hmi-settings.service',
                           'com.ovip.interHMI.Communication.SettingsHMI',
                           'active')])
        self.assertEqual(witness.marker_snapshot(
            'ovip-sys-hmi-uifwkappprocess.service: main process exited, '
            'code=killed, status=6/ABRT\n')['hmi_exits'], 1)


class FrameMath(unittest.TestCase):
    def test_diff_pixels_and_region(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            a = Image.new('RGB', (200, 100), (0, 0, 0))
            b = Image.new('RGB', (200, 100), (0, 0, 0))
            ImageDraw.Draw(b).rectangle((10, 10, 19, 19), fill=(255, 255, 255))
            pa, pb = d / 'a.png', d / 'b.png'
            a.save(pa)
            b.save(pb)
            self.assertEqual(witness.diff_pixels(pa, pb), 100)
            self.assertEqual(witness.diff_region(pa, pb, (0, 0, 50, 50)), 100)
            self.assertEqual(witness.diff_region(pa, pb, (100, 0, 150, 50)), 0)
            c = Image.new('RGB', (100, 100))
            pc = d / 'c.png'
            c.save(pc)
            self.assertEqual(witness.diff_pixels(pa, pc), -1)

    def test_console_delta_reads_from_offset(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'console.log'
            path.write_text('first\nsecond\n')
            self.assertEqual(witness.read_delta(path, 6), 'second\n')
            self.assertEqual(witness.console_size(path), len('first\nsecond\n'))


class MainPreflight(unittest.TestCase):
    def test_main_requires_gate_before_creating_output(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'out'
            with mock.patch.dict(os.environ, {}, clear=True), \
                    mock.patch.object(sys, 'argv',
                                      ['witness', '--out', str(out)]):
                with self.assertRaises(SystemExit):
                    witness.main()
            self.assertFalse(out.exists())

    def test_main_preflights_before_creating_output(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'out'
            env = {'NAC_QEMU_GATE_HELD': '1', 'NAC_QEMU_SLOT': '6'}
            with mock.patch.dict(os.environ, env, clear=True), \
                    mock.patch.object(sys, 'argv',
                                      ['witness', '--out', str(out)]), \
                    mock.patch.object(witness, 'preflight',
                                      side_effect=SystemExit('missing asset')):
                with self.assertRaises(SystemExit):
                    witness.main()
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
