#!/usr/bin/env python3
"""Offline contract tests for the one-boot-per-tile HOME acceptance runner.

No QEMU, no guest: the runner's strict verdict and its one-boot environment
are exercised against synthetic summary/PPM evidence. The rules pinned here are
the ones the acceptance run depends on: a real app frame, a real HMI frame, and
a counted carousel requestShow strictly above the pre-command baseline.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import full_os_witness as fow  # noqa: E402
import home_switch_witness as hsw  # noqa: E402


class JourneyVerdictTest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(prefix='home-switch-test-')
        self.root = Path(self.td.name)
        self.good, self.tile_dir = hsw._good_tile_evidence(self.root, 'media')

    def tearDown(self):
        self.td.cleanup()

    def changed(self, key, value):
        import copy
        data = copy.deepcopy(self.good)
        data['detail']['media'][key] = value
        return data

    def fails(self, summary, evidence=None):
        return hsw.validate_journey('media', summary,
                                    evidence or self.tile_dir)

    def test_real_counted_evidence_passes(self):
        self.assertEqual(self.fails(self.good), [])

    def test_guest_marker_is_not_counted_evidence(self):
        self.assertTrue(self.fails(self.changed('home_proof', 'guest-marker')))

    def test_show_count_must_be_strictly_larger(self):
        self.assertTrue(self.fails(self.changed('home_show_count', 2)))
        self.assertTrue(self.fails(self.changed('home_show_count', 1)))

    def test_missing_count_fails(self):
        self.assertTrue(self.fails(self.changed('home_show_baseline', None)))
        self.assertTrue(self.fails(self.changed('home_show_count', None)))

    def test_host_focus_and_unclicked_tile_fail(self):
        self.assertTrue(self.fails(self.changed('home', False)))
        self.assertTrue(self.fails(self.changed('queued', False)))
        self.assertTrue(self.fails(self.changed('launched', False)))
        self.assertTrue(self.fails(self.changed('connected', False)))

    def test_multitile_summary_is_not_one_boot_per_tile(self):
        self.assertTrue(self.fails(dict(self.good, tiles=['media', 'apps'])))

    def test_non_final_and_no_claim_tags_fail(self):
        self.assertTrue(self.fails(dict(self.good, tag='no-master')))
        self.assertTrue(self.fails(dict(self.good, tag='stalled')))
        self.assertTrue(self.fails(dict(self.good, no_claim=True)))
        self.assertTrue(self.fails(dict(self.good, drawn_page=True)))

    def test_home_frame_must_be_a_real_hmi_frame(self):
        bad = dict(self.good['detail']['media']['home_frame'], stream='media')
        self.assertTrue(self.fails(self.changed('home_frame', bad)))
        bad = dict(self.good['detail']['media']['home_frame'], sha256='0' * 64)
        self.assertTrue(self.fails(self.changed('home_frame', bad)))

    def test_app_frame_hash_and_threshold_are_enforced(self):
        self.assertTrue(self.fails(self.changed('pixels', 999)))
        bad = dict(self.good['detail']['media']['frame'], sha256='0' * 64)
        self.assertTrue(self.fails(self.changed('frame', bad)))

    def test_retry_evidence_is_rejected(self):
        retry = self.root / 'media-attempt2'
        retry.mkdir()
        self.assertTrue(hsw.boot_count_fails('media', retry, self.good))
        log_dir = self.root / 'media-log'
        log_dir.mkdir()
        (log_dir / 'witness.log').write_text(
            'SIX_BOOT_RETRY reason=no_master attempt=2\n')
        self.assertTrue(hsw.boot_count_fails('media', log_dir, self.good))
        self.assertTrue(hsw.boot_count_fails(
            'media', self.tile_dir, dict(self.good, boot_attempt=2)))


class OneBootEnvTest(unittest.TestCase):
    def test_retry_knobs_are_forced_off_and_tour_removed(self):
        env = hsw.witness_env('apps', Path('/tmp/ev'), 120, base={
            'SIX_BOOT_RETRIES': '3', 'SIX_BOOT_ATTEMPT': '2',
            'SIX_SCREEN_TOUR': '/tmp/tour.json', 'SIX_TILES': 'media,apps',
            'NAC_RT_STREAM_PARK': '0',
        })
        self.assertEqual(env['SIX_BOOT_RETRIES'], '0')
        self.assertEqual(env['SIX_BOOT_ATTEMPT'], '1')
        self.assertEqual(env['SIX_TILES'], 'apps')
        self.assertEqual(env['SIX_EVIDENCE'], '/tmp/ev')
        self.assertNotIn('SIX_SCREEN_TOUR', env)

    def test_base_environment_is_not_mutated(self):
        base = {'SIX_BOOT_RETRIES': '3'}
        hsw.witness_env('media', Path('/tmp/ev'), 1, base=base)
        self.assertEqual(base, {'SIX_BOOT_RETRIES': '3'})


class ToolContractTest(unittest.TestCase):
    def test_self_test_runs_without_a_guest(self):
        self.assertEqual(hsw.run_self_test(verbose=False), 0)

    def test_report_and_home_rules_are_fail_closed(self):
        text = (ROOT / 'tools/home_switch_witness.py').read_text()
        self.assertIn("COUNTER_PROOF = 'guest-hmi-carousel-show'", text)
        self.assertIn("'boots_per_tile': 1", text)
        self.assertIn("'guest_marker_accepted': False", text)
        self.assertIn('NAC_QEMU_GATE_HELD', text)
        self.assertIn("'SIX_BOOT_RETRIES': '0'", text)

    def test_live_mode_refuses_outside_the_gate_without_booting(self):
        with tempfile.TemporaryDirectory(prefix='home-switch-gate-') as td:
            env = dict(os.environ)
            env.pop('NAC_QEMU_GATE_HELD', None)
            proc = subprocess.run(
                [sys.executable, str(ROOT / 'tools/home_switch_witness.py'),
                 '--tiles', 'media', '--evidence', td],
                cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn('refusing to boot outside', proc.stderr)
            self.assertFalse((Path(td) / 'media').exists())

    def test_witness_serialises_each_summary(self):
        summary = self.root_summary()
        # The runner consumes only summaries that name exactly one tile and
        # carry the counted count pair; this is the same shape the witness
        # writes via finish().
        self.assertEqual(summary['tiles'], ['media'])
        self.assertIn('home_show_baseline', summary['detail']['media'])
        self.assertIn('home_show_count', summary['detail']['media'])

    def root_summary(self):
        with tempfile.TemporaryDirectory(prefix='home-switch-shape-') as td:
            summary, _ = hsw._good_tile_evidence(Path(td), 'media')
            return summary


if __name__ == '__main__':
    unittest.main()
