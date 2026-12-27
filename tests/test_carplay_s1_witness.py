#!/usr/bin/env python3
"""Unit tests for tools/carplay_s1_witness.py (offline; 0 QEMU).

The tool decides whether W-CARPLAY-S1 may claim a CarPlay service owner, so
these tests pin the fail-closed behaviour: a claim only on the full evidence
chain (sweep complete, app running, owner probe ran, availability-gate log
line captured, and the name owned or the service lib mapped), and honesty
flags that never flip.

Run: python3 -m unittest tests.test_carplay_s1_witness -v
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import carplay_s1_witness as W  # noqa: E402
import stock_full_boot as SFB  # noqa: E402

GOOD_CONSOLE = (
    'NAC_FULLOS_CARPLAY_GUARD env=[none] shim=[none]\n'
    'NAC_FULLOS_CARPLAY_DIRECT state=alive pid=316\n'
    'NAC_FULLOS_CARPLAY_LOG_BEGIN\n'
    'Time has been changed\n'
    'CarPlay session is not enabled\n'
    'NAC_FULLOS_CARPLAY_LOG_END\n'
    'CPS1_BEGIN\n'
    'CPS1_APP 316\n'
    'CPS1_MAP 316 libCarPlayQtService.so\n'
    'CPS1_MAP 316 libCarPlayDBusSvcAdaptorPlugin.so\n'
    'CPS1_OWNER 316\n'
    'CPS1_NAMES 1\n'
    'CPS1_UNIT inactive\n'
    'CPS1_UNFOC inactive\n'
    'CPS1_I2C 0\n'
    'CPS1_DONE\n')


class TestSweepScript(unittest.TestCase):
    def test_lines_fit_console_width(self):
        for line in W.SWEEP_SCRIPT.splitlines():
            self.assertLessEqual(len(line), 80, line)

    def test_sweep_is_read_only(self):
        body = W.SWEEP_SCRIPT.replace('2>/dev/null', '')
        for bad in ('>', 'rm ', 'mv ', 'dd ', 'mkfs', 'tee '):
            self.assertNotIn(bad, body)

    def test_install_commands_stage_into_tmp_only(self):
        lines = W.sweep_install_commands()
        self.assertEqual(lines[0], 'mkdir -p /tmp/nac')
        self.assertTrue(lines[1].startswith('cat > /tmp/nac/cps1-sweep.sh'))
        self.assertIn('CPS1EOF', lines)
        self.assertEqual(lines[-1], 'sh /tmp/nac/cps1-sweep.sh')
        self.assertTrue(all(len(l) <= 80 for l in lines))

    def test_sweep_script_parses_with_host_sh(self):
        with tempfile.TemporaryDirectory() as td:
            script = Path(td) / 'cps1-sweep.sh'
            script.write_text(W.SWEEP_SCRIPT)
            proc = subprocess.run(['/bin/sh', '-n', str(script)],
                                  capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_sweep_script_runs_and_is_harmless(self):
        # The sweep is a pure reader: without dbus/systemd it still terminates
        # 0 and emits BEGIN/OWNER/DONE (empty answers are no-claims).
        with tempfile.TemporaryDirectory() as td:
            script = Path(td) / 'cps1-sweep.sh'
            script.write_text(W.SWEEP_SCRIPT)
            proc = subprocess.run(['/bin/sh', str(script)],
                                  capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for marker in ('CPS1_BEGIN', 'CPS1_OWNER', 'CPS1_DONE'):
            self.assertIn(marker, proc.stdout)


class TestParsing(unittest.TestCase):
    def test_full_console_parses_every_field(self):
        sweep = W.parse_sweep(GOOD_CONSOLE)
        self.assertTrue(sweep['begin_seen'])
        self.assertTrue(sweep['complete'])
        self.assertEqual(sweep['app_pids'], [316])
        self.assertEqual(sweep['owner'], 316)
        self.assertEqual(sweep['names'], 1)
        self.assertEqual(sweep['unit_state'], 'inactive')
        self.assertEqual(sweep['unfoc_state'], 'inactive')
        self.assertEqual(sweep['i2c'], 0)
        self.assertEqual(sweep['maps'], [
            {'pid': 316, 'lib': 'libCarPlayQtService.so'},
            {'pid': 316, 'lib': 'libCarPlayDBusSvcAdaptorPlugin.so'},
        ])

    def test_malformed_tokens_are_ignored(self):
        sweep = W.parse_sweep('CPS1_APP\nCPS1_APP pid\nCPS1_MAP 316\n'
                              'CPS1_OWNER\nCPS1_NAMES x\nCPS1_I2C many\n'
                              'CPS1_DONE\n')
        self.assertEqual(sweep['app_pids'], [])
        self.assertEqual(sweep['maps'], [])
        self.assertIsNone(sweep['owner'])
        self.assertTrue(sweep['owner_seen'])  # probe ran, answer unusable
        self.assertIsNone(sweep['names'])
        self.assertIsNone(sweep['i2c'])
        self.assertTrue(sweep['complete'])

    def test_truncated_sweep_is_incomplete(self):
        text = GOOD_CONSOLE.replace('CPS1_DONE\n', '')
        self.assertFalse(W.parse_sweep(text)['complete'])

    def test_stock_carplay_block(self):
        stock = W.parse_stock_carplay(GOOD_CONSOLE)
        self.assertEqual(stock['direct_state'], 'alive')
        self.assertEqual(stock['direct_pid'], 316)
        self.assertTrue(stock['gate_disabled_line_seen'])
        self.assertIn('CarPlay session is not enabled', stock['app_log'])

    def test_unterminated_app_log_block(self):
        text = ('NAC_FULLOS_CARPLAY_DIRECT state=alive pid=316\n'
                'NAC_FULLOS_CARPLAY_LOG_BEGIN\n'
                'CarPlay session is not enabled\n')
        stock = W.parse_stock_carplay(text)
        self.assertIsNone(stock['app_log'])
        self.assertFalse(stock['gate_disabled_line_seen'])


class TestVerdicts(unittest.TestCase):
    def view(self, text):
        return W.merge_view(text)

    def test_owned_console_passes(self):
        ok, reason = W.verdict(self.view(GOOD_CONSOLE))
        self.assertTrue(ok)
        self.assertEqual(reason, 'service_owned')

    def test_mapped_lib_without_owner_also_passes(self):
        # The plan's OR-rule: owner pid on the bus name OR libCarPlayQtService
        # mapped in a live process.
        text = GOOD_CONSOLE.replace('CPS1_OWNER 316\n', 'CPS1_OWNER none\n')
        ok, reason = W.verdict(self.view(text))
        self.assertTrue(ok)
        self.assertEqual(reason, 'service_owned')

    def test_no_ownership_evidence_fails_closed(self):
        text = GOOD_CONSOLE.replace('CPS1_OWNER 316\n', 'CPS1_OWNER none\n')
        text = text.replace('CPS1_MAP 316 libCarPlayQtService.so\n', '')
        ok, reason = W.verdict(self.view(text))
        self.assertFalse(ok)
        self.assertEqual(reason, 'service_unowned')

    def test_truncated_sweep_fails_closed(self):
        ok, reason = W.verdict(self.view(
            GOOD_CONSOLE.replace('CPS1_DONE\n', '')))
        self.assertFalse(ok)
        self.assertEqual(reason, 'sweep_incomplete')

    def test_missing_sweep_with_living_app_fails_closed(self):
        text = '\n'.join(l for l in GOOD_CONSOLE.splitlines()
                         if not l.startswith('CPS1')) + '\n'
        ok, reason = W.verdict(self.view(text))
        self.assertFalse(ok)
        self.assertEqual(reason, 'sweep_not_run')

    def test_exited_app_fails_closed(self):
        text = GOOD_CONSOLE.replace('state=alive pid=316', 'state=exited rc=1')
        text = text.replace('CPS1_APP 316\n', '')
        ok, reason = W.verdict(self.view(text))
        self.assertFalse(ok)
        self.assertEqual(reason, 'carplay_app_not_running')

    def test_missing_gate_log_line_fails_closed(self):
        text = GOOD_CONSOLE.replace('CarPlay session is not enabled\n', '')
        ok, reason = W.verdict(self.view(text))
        self.assertFalse(ok)
        self.assertEqual(reason, 'dipo_gate_no_data')

    def test_empty_console_fails_closed(self):
        ok, reason = W.verdict(self.view(''))
        self.assertFalse(ok)
        self.assertEqual(reason, 'no_evidence')

    def test_half_delivered_sweep_fails_closed(self):
        ok, reason = W.verdict(self.view('CPS1_BEGIN\nCPS1_APP 316\n'))
        self.assertFalse(ok)
        self.assertEqual(reason, 'sweep_incomplete')

    def test_gate_line_is_observation_not_claim(self):
        # No disabled line, but the app log was captured: "open-unproven",
        # never "enabled".
        text = GOOD_CONSOLE.replace('CarPlay session is not enabled\n', '')
        view = self.view(text)
        self.assertEqual(view['dipo_gate'], 'open-unproven')
        self.assertIsNone(view['dipo_gate_line'])

    def test_coprocessor_absence_recorded(self):
        view = self.view(GOOD_CONSOLE)
        self.assertEqual(view['coprocessor'], {
            'known': True, 'i2c_nodes': 0, 'present': False})

    def test_coprocessor_without_data_is_no_claim(self):
        view = self.view('CPS1_BEGIN\nCPS1_DONE\n')
        self.assertIsNone(view['coprocessor']['present'])
        self.assertFalse(view['coprocessor']['known'])


class TestSummary(unittest.TestCase):
    def test_honesty_flags_never_flip(self):
        for text in (GOOD_CONSOLE,
                     GOOD_CONSOLE.replace('CPS1_OWNER 316', 'CPS1_OWNER none'),
                     ''):
            with tempfile.TemporaryDirectory() as td:
                summary = W.build_summary(W.merge_view(text), td)
                self.assertFalse(summary['vehicle_tested'])
                self.assertFalse(summary['installable'])
                self.assertFalse(summary['installability_verified'])
                self.assertEqual(summary['snapshot'], 'on')
                self.assertEqual(summary['gate'], 'tools/qemu_gate.sh')
                self.assertEqual(summary['lane'], 'W-CARPLAY-S1')

    def test_task_named_markers(self):
        with tempfile.TemporaryDirectory() as td:
            summary = W.build_summary(W.merge_view(GOOD_CONSOLE), td)
            self.assertTrue(summary['carplay_app_running'])
            self.assertTrue(summary['carplay_qt_service_owned'])
            self.assertEqual(summary['dipo_pcl_gate']['key'],
                             'ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000')
            self.assertEqual(summary['dipo_pcl_gate']['value'], 'closed')
            self.assertFalse(summary['coprocessor_present'])

    def test_summary_written_to_disk(self):
        with tempfile.TemporaryDirectory() as td:
            W.build_summary(W.merge_view(GOOD_CONSOLE), td)
            data = json.loads((Path(td) / 'summary.json').read_text())
            self.assertEqual(data['reason'], 'service_owned')
            self.assertTrue(data['pass'])


class TestGate(unittest.TestCase):
    def test_refused_outside_gate(self):
        ok, reason = W.gate_check({})
        self.assertFalse(ok)
        self.assertEqual(reason, 'not_under_gate')
        ok, reason = W.gate_check({'NAC_QEMU_GATE_HELD': '0'})
        self.assertFalse(ok)
        self.assertEqual(reason, 'not_under_gate')

    def test_accepted_under_gate(self):
        ok, reason = W.gate_check({'NAC_QEMU_GATE_HELD': '1'})
        self.assertTrue(ok)
        self.assertEqual(reason, 'ok')

    def test_snapshot_off_refused(self):
        ok, reason = W.gate_check({'NAC_QEMU_GATE_HELD': '1',
                                   'NAC_QEMU_SNAPSHOT': 'off'})
        self.assertFalse(ok)
        self.assertEqual(reason, 'snapshot_off')


class TestSweepDelivery(unittest.TestCase):
    """The sweep must actually reach the guest.

    Wave 15 (c091d036) failed closed with sweep_not_run because nothing
    delivered the CPS1 block into the stock_full_boot run: the stock lane has
    no guest command channel (systemd owns the console, QEMU stdin DEVNULL),
    so the delivery is build-time: live mode arms NAC_FULLOS_CPS1_SWEEP=1,
    build_image() packs SWEEP_SCRIPT + the with-cps1 marker into the RAM-only
    overlay, and report.sh runs the sweep before NAC_FULLOS_REPORT_DONE.
    """

    def test_live_env_arms_sweep_by_default(self):
        self.assertEqual(W.live_child_env({})['NAC_FULLOS_CPS1_SWEEP'], '1')

    def test_live_env_arms_sweep_from_the_host_environment(self):
        with mock.patch.dict(os.environ, {'NAC_FULLOS_CPS1_SWEEP': '1'},
                             clear=True):
            self.assertEqual(W.live_child_env()['NAC_FULLOS_CPS1_SWEEP'], '1')

    def test_live_env_respects_explicit_zero(self):
        env = W.live_child_env({'NAC_FULLOS_CPS1_SWEEP': '0'})
        self.assertEqual(env['NAC_FULLOS_CPS1_SWEEP'], '0')

    def test_live_env_forwards_invalid_value_to_fail_the_build(self):
        # stock_full_boot.main() rejects anything but 0/1; forwarding the raw
        # value (not sanitising it) keeps a typo a loud build failure.
        env = W.live_child_env({'NAC_FULLOS_CPS1_SWEEP': '2'})
        self.assertEqual(env['NAC_FULLOS_CPS1_SWEEP'], '2')

    def test_build_image_wiring_calls_the_packer(self):
        source = Path(SFB.__file__).read_text()
        self.assertIn('add_cps1_sweep(builder)', source)
        self.assertIn('NAC_FULLOS_CPS1_SWEEP',
                      Path(SFB.__file__).read_text())

    def test_packer_packs_sweep_and_marker(self):
        builder = SFB.Builder()
        SFB.add_cps1_sweep(builder, {'NAC_FULLOS_CPS1_SWEEP': '1'})
        records = {r['name']: r['body']
                   for r in SFB.cpio_parse(builder.finish())
                   if r['name'] != 'TRAILER!!!'}
        self.assertEqual(records.get('nac-full/scripts/with-cps1'), b'1\n')
        self.assertEqual(records.get('nac-full/scripts/cps1-sweep.sh'),
                         W.SWEEP_SCRIPT.encode())

    def test_packer_packs_nothing_without_the_knob(self):
        for env in ({}, {'NAC_FULLOS_CPS1_SWEEP': ''},
                    {'NAC_FULLOS_CPS1_SWEEP': '0'}):
            builder = SFB.Builder()
            SFB.add_cps1_sweep(builder, env)
            names = [r['name'] for r in SFB.cpio_parse(builder.finish())]
            self.assertFalse(any('cps1' in n for n in names), env)

    def test_packed_sweep_is_read_only(self):
        builder = SFB.Builder()
        SFB.add_cps1_sweep(builder, {'NAC_FULLOS_CPS1_SWEEP': '1'})
        records = {r['name']: r['body']
                   for r in SFB.cpio_parse(builder.finish())
                   if r['name'] != 'TRAILER!!!'}
        body = records['nac-full/scripts/cps1-sweep.sh'].decode()
        body = body.replace('2>/dev/null', '')
        for bad in ('>', 'rm ', 'mv ', 'dd ', 'mkfs', 'tee '):
            self.assertNotIn(bad, body)

    def test_report_sh_runs_packed_sweep_before_report_done(self):
        report = (ROOT / 'emulator-rt' / 'guest' / 'stock-overlay' /
                  'report.sh').read_text()
        self.assertIn('/run/nac-full/with-cps1', report)
        self.assertIn('/run/nac-full/cps1-sweep.sh', report)
        # The actual echo of the stop marker, not the header comment.
        done = report.index('echo "NAC_FULLOS_REPORT_DONE"')
        self.assertLess(report.index('/run/nac-full/with-cps1'), done,
                        'the sweep must precede the marker that stops the host')

    def test_report_sh_still_parses(self):
        proc = subprocess.run(
            ['/bin/sh', '-n', str(ROOT / 'emulator-rt' / 'guest' /
                                  'stock-overlay' / 'report.sh')],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)


class TestCarPlayServiceUnit(unittest.TestCase):
    """NAC_FULLOS_CARPLAY_UNIT: opt-in stock CarPlay service unit (S1).

    The S1 sweep proved the unit file is absent from the stock lane's staged
    unit tree (CPS1_UNIT=unknown, owner=none). The plan's S1 step is service
    activation: with the knob on, build_image() packs the overlay's own unit
    file plus a nac-full-os.target Wants= drop-in into the RAM-only overlay,
    so stock systemd starts the real CarPlayApplication service unit on boot.
    The knob off must leave the image byte-identical, and only 0/1 are valid.
    """

    UNIT = SFB.CARPLAY_UNIT
    DROPIN = SFB.CARPLAY_UNIT_TARGET_DROPIN
    UNIT_RECORD = 'nac-full/run/systemd/system/' + SFB.CARPLAY_UNIT

    def packed(self, builder):
        return {r['name']: r['body'] for r in SFB.cpio_parse(builder.finish())
                if r['name'] != 'TRAILER!!!'}

    # ---- validation: 0/1 only ------------------------------------------------

    def test_flag_off_by_default_and_for_zero(self):
        for env in ({}, {'NAC_FULLOS_CARPLAY_UNIT': ''},
                    {'NAC_FULLOS_CARPLAY_UNIT': '0'}):
            self.assertFalse(SFB.carplay_unit_armed(env), env)

    def test_flag_accepts_only_one_as_on(self):
        self.assertTrue(SFB.carplay_unit_armed({'NAC_FULLOS_CARPLAY_UNIT': '1'}))

    def test_flag_rejects_everything_but_0_and_1(self):
        for bad in ('2', 'true', 'yes', 'on', '01', ' 1'):
            with self.assertRaises(SystemExit, msg=bad):
                SFB.carplay_unit_armed({'NAC_FULLOS_CARPLAY_UNIT': bad})

    def test_main_rejects_invalid_value_before_any_boot(self):
        # The CLI knob loop fires before ensure_gate(), so an invalid value
        # fails the build loudly and touches no QEMU.
        env = dict(os.environ, NAC_FULLOS_CARPLAY_UNIT='2')
        proc = subprocess.run(
            [sys.executable, str(ROOT / 'tools' / 'stock_full_boot.py')],
            capture_output=True, text=True, timeout=60, env=env)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('NAC_FULLOS_CARPLAY_UNIT must be 0 or 1', proc.stderr)

    def test_knob_is_in_the_cli_validation_list(self):
        source = Path(SFB.__file__).read_text()
        self.assertIn("'NAC_FULLOS_CARPLAY_UNIT'", source)

    # ---- default-off inertness ----------------------------------------------

    def test_packer_packs_nothing_without_the_knob(self):
        for env in ({}, {'NAC_FULLOS_CARPLAY_UNIT': ''},
                    {'NAC_FULLOS_CARPLAY_UNIT': '0'}):
            builder = SFB.Builder()
            SFB.add_carplay_unit(builder, env)
            names = [r['name'] for r in SFB.cpio_parse(builder.finish())]
            self.assertFalse(any('carplay' in n for n in names), env)

    def test_default_image_excludes_the_unit_from_the_tree(self):
        for env in ({}, {'NAC_FULLOS_CARPLAY_UNIT': '0'},
                    {'NAC_FULLOS_CARPLAY_UNIT': '0',
                     'NAC_FULLOS_APP_WATCH': '1'}):
            excludes = SFB.overlay_unit_excludes(env)
            self.assertIn(self.UNIT, excludes, env)

    def test_build_image_wiring_calls_the_packer_and_the_excluder(self):
        source = Path(SFB.__file__).read_text()
        self.assertIn('add_carplay_unit(builder)', source)
        self.assertIn('overlay_unit_excludes(os.environ)', source)

    # ---- overlay packing when =1 ----------------------------------------------

    def test_armed_packer_packs_the_target_dropin(self):
        builder = SFB.Builder()
        SFB.add_carplay_unit(builder, {'NAC_FULLOS_CARPLAY_UNIT': '1'})
        records = self.packed(builder)
        self.assertEqual(
            records.get(self.DROPIN),
            b'[Unit]\nWants=' + self.UNIT.encode() + b'\n')

    def test_armed_dropin_sits_at_the_stage_sh_glob_depth(self):
        # stage.sh copies /nac-full/run/systemd/system/* and */* only: the
        # drop-in must sit exactly one level under the systemd/system tree or
        # it never reaches /run/nac-etc-systemd.
        prefix = 'nac-full/run/systemd/system/'
        self.assertTrue(self.DROPIN.startswith(prefix + 'nac-full-os.target.d/'))
        self.assertNotIn('/', self.DROPIN[len(prefix):].split('/', 1)[1])

    def test_armed_tree_walk_packs_the_unit_file(self):
        excludes = SFB.overlay_unit_excludes({'NAC_FULLOS_CARPLAY_UNIT': '1'})
        self.assertNotIn(self.UNIT, excludes)
        builder = SFB.Builder()
        builder.add_tree(SFB.OVERLAY / 'run', 'nac-full/run', skip=excludes)
        records = self.packed(builder)
        self.assertIn(self.UNIT_RECORD, records)

    def test_unit_file_is_our_own_copy_with_the_stock_shape(self):
        # Shape from notes/re/carplay-emulator-plan-2026-12-10.md section 2:
        # shipped binary, Type=notify, WantedBy=unfocussed.target. The QPA
        # substitution comes from the zz-nac-qemu.conf drop-in, so the unit
        # itself keeps the stock wayland ExecStart line.
        unit = SFB.OVERLAY / 'run/systemd/system' / self.UNIT
        self.assertTrue(unit.is_file())
        data = SFB.parse_unit_text(unit.read_text())
        self.assertEqual(data['Service.ExecStart'],
                         ['/usr/share/ovip/CarPlayApplication/'
                          'CarPlayApplication -platform wayland'])
        self.assertEqual(data['Service.Type'], ['notify'])
        self.assertEqual(data['Install.WantedBy'], ['unfocussed.target'])

    def test_lane_dropin_overrides_the_platform(self):
        data = SFB.parse_unit(
            SFB.OVERLAY / 'run/systemd/system' /
            'ovip-sys-conn-carplayapplication.service.d/zz-nac-qemu.conf')
        self.assertEqual(data['Service.ExecStart'],
                         ['', '/usr/share/ovip/CarPlayApplication/'
                          'CarPlayApplication -platform offscreen'])

    def test_unit_is_not_masked_today(self):
        self.assertNotIn(self.UNIT, SFB.mask_list())

    def test_unmask_guarantee_refuses_a_masked_unit(self):
        # stage.sh applies mask.list AFTER the overlay copy, so a mask entry
        # would silently win over the packed unit file. The packer must refuse
        # the build instead of shipping a masked "included" unit.
        with mock.patch.object(SFB, 'mask_list',
                               return_value=[self.UNIT]):
            with self.assertRaises(SystemExit):
                SFB.add_carplay_unit(SFB.Builder(),
                                     {'NAC_FULLOS_CARPLAY_UNIT': '1'})


class TestCli(unittest.TestCase):
    def test_self_test_cli(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / 'tools' / 'carplay_s1_witness.py'),
             '--self-test'], capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('CPS1_SELF_TEST PASS', proc.stdout)
        self.assertIn('0 QEMU', proc.stdout)

    def test_print_sweep_cli(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / 'tools' / 'carplay_s1_witness.py'),
             '--print-sweep'], capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('CPS1_BEGIN', proc.stdout)
        self.assertIn('CPS1_DONE', proc.stdout)
        self.assertIn('CPS1EOF', proc.stdout)

    def test_from_console_cli_owned(self):
        with tempfile.TemporaryDirectory() as td:
            console = Path(td) / 'console.log'
            console.write_text(GOOD_CONSOLE)
            out = Path(td) / 'out'
            proc = subprocess.run(
                [sys.executable, str(ROOT / 'tools' / 'carplay_s1_witness.py'),
                 '--from-console', str(console), '--out', str(out)],
                capture_output=True, text=True, timeout=60)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads((out / 'summary.json').read_text())
            self.assertTrue(data['pass'])
            self.assertEqual(data['reason'], 'service_owned')
            self.assertTrue((out / 'markers-cps1.txt').exists())
            self.assertTrue((out / 'carplay-app-log.txt').exists())
            self.assertTrue((out / 'carplay-service-contract.txt').exists())

    def test_from_console_cli_empty_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            console = Path(td) / 'console.log'
            console.write_text('boot noise only\n')
            out = Path(td) / 'out'
            proc = subprocess.run(
                [sys.executable, str(ROOT / 'tools' / 'carplay_s1_witness.py'),
                 '--from-console', str(console), '--out', str(out)],
                capture_output=True, text=True, timeout=60)
            self.assertNotEqual(proc.returncode, 0)
            data = json.loads((out / 'summary.json').read_text())
            self.assertFalse(data['pass'])
            self.assertEqual(data['reason'], 'no_evidence')
            self.assertFalse(data['vehicle_tested'])
            self.assertFalse(data['installable'])
            self.assertFalse(data['installability_verified'])

    def test_from_console_requires_out(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / 'tools' / 'carplay_s1_witness.py'),
             '--from-console', '/dev/null'], capture_output=True, text=True,
            timeout=60)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('--out', proc.stderr)


if __name__ == '__main__':
    unittest.main()
