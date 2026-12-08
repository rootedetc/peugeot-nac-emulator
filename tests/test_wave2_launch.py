#!/usr/bin/env python3
"""Offline tests for tools/wave2_launch.py — no QEMU, no worktree, no copy.

The wave-2 launcher turns a lane spec into (a) one worktree per lane, (b) one
gated command per lane. What can go wrong is planning, so the tests pin the
plan:

  * N lanes -> N worktrees, N commands, N distinct slots and run dirs;
  * ports follow the slot window (tools/qemu_slots.py), never a local copy;
  * slot bounds (1..10, distinct) and the run-dir length limit (70 bytes);
  * per-lane env: the B8 A/B exactly as the pin, the six g2 tile envs exactly
    as the run note (plus the 2026-12-08 W1 fix), memory per tile;
  * `--dry-run` creates nothing (no worktree, no payload, no file);
  * the payload hand-off copies the read-only image and verifies every byte;
  * a dirty reused worktree is refused (a lane never boots a half-edit).

``git worktree`` operations are exercised against a throwaway repository with
``unittest.mock.patch`` on the module's ``ROOT``, so nothing in the real
checkout can move.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_slots  # noqa: E402
import wave2_launch as W  # noqa: E402


def _g2_note_env(tile):
    """The §3 env of notes/g2-combined-2026-12-08.md, typed out independently."""
    common = {
        'NAC_RT_STREAM_PARK': '0', 'NAC_RT_SMP': '1',
        'NAC_RT_CRASH_PRELOAD': '1', 'NAC_HOME_TRACE': '1', 'NAC_HOME_HKS': '1',
        'NAC_HOME_PROBE': '0', 'NAC_HOME_CMD_RETRIES': '1',
        'SIX_HOME_TRACE': '1', 'SIX_BOOT_RETRIES': '0', 'SIX_TILE_RETRIES': '0',
        'SIX_DEADLINE': '1800', 'SIX_APP_WAIT': '300', 'SIX_PREFLIGHT_WAIT': '300',
        'NAC_QEMU_SLOTS': '10',
    }
    per = {
        'media': {'NAC_TILE_MMS_MODE': 'mock', 'NAC_MMS_MOCK_DEVICE': 'jukebox'},
        'phone': {},
        'settings': {'NAC_RT_PCL_FIXTURE': '1',
                     'NAC_RT_PCL_FIXTURE_APPS': 'ovip-sys-hmi-settings'},
        'drive': {'NAC_RT_APP_SERVICES': '1', 'NAC_RT_SEED_RCT': '1',
                  'NAC_RT_SEED_RCT_FACTORY': '1', 'NAC_RT_PCL_FIXTURE': '1',
                  'NAC_RT_PCL_FIXTURE_APPS': 'ovip-sys-veh-drive-app'},
        'apps': {'NAC_RT_APP_SERVICES': '1', 'NAC_RT_SEED_RCT': '1',
                 'NAC_RT_SEED_RCT_FACTORY': '1', 'NAC_RT_PCL_FIXTURE': '1',
                 'NAC_RT_PCL_FIXTURE_APPS': 'ovip-sys-conn-internet-app',
                 'NAC_RT_DLT': '1'},
        'nav': {'NAC_RT_NAV_FDT': '1', 'NAC_RT_NAVCORE_MOCK': '1',
                'NAC_RT_NAV_HOLDER_BIND': '1'},
    }
    env = dict(common)
    env.pop('NAC_RT_SMP')
    env.pop('NAC_QEMU_SLOTS')          # added by the plan (every lane)
    env.update(per[tile])
    return env


class PlanShape(unittest.TestCase):
    def test_n_lanes_give_n_worktrees_commands_slots_and_run_dirs(self):
        plan = W.plan_wave(wave='b8', count=3)
        self.assertEqual(len(plan['lanes']), 6)
        self.assertEqual(len({l['worktree'] for l in plan['lanes']}), 6)
        self.assertEqual(len({l['run_dir'] for l in plan['lanes']}), 6)
        self.assertEqual(len({l['slot'] for l in plan['lanes']}), 6)
        self.assertEqual(plan['slots'], [1, 2, 3, 4, 5, 6])
        for lane in plan['lanes']:
            cmd = W.lane_command(lane)
            self.assertIn('sh tools/qemu_gate.sh', cmd)
            self.assertEqual(cmd.count('sh tools/qemu_gate.sh'), 1)
            self.assertTrue(cmd.startswith('cd ' + lane['worktree']))
            self.assertIn('NAC_QEMU_SLOT_PREF=%d' % lane['slot'], cmd)
            self.assertIn('NAC_QEMU_SLOTS=10', cmd)

    def test_g2_plans_one_lane_per_tile(self):
        plan = W.plan_wave(wave='g2')
        self.assertEqual([l['tile'] for l in plan['lanes']], list(W.G2_ORDER))
        self.assertEqual(len({l['worktree'] for l in plan['lanes']}), 6)
        for lane in plan['lanes']:
            self.assertEqual(lane['branch'], 'zeron/g2-%s-%02d'
                             % (lane['tile'], lane['slot']))
            self.assertIn('tools/g2_combined.py --tile %s' % lane['tile'],
                          lane['cmd'])
            self.assertIn('--evidence %s' % lane['run_dir'], lane['cmd'])

    def test_b8_is_control_first_then_shim(self):
        plan = W.plan_wave(wave='b8', count=2)
        arms = [l['arm'] for l in plan['lanes']]
        self.assertEqual(arms, ['control', 'control', 'shim', 'shim'])

    def test_slot_start_shifts_every_lane(self):
        plan = W.plan_wave(wave='g2', slot_start=5)
        self.assertEqual(plan['slots'], [5, 6, 7, 8, 9, 10])
        for lane in plan['lanes']:
            self.assertIn('NAC_QEMU_SLOT_PREF=%d' % lane['slot'],
                          W.lane_command(lane))

    def test_worktree_names_are_unique_per_lane(self):
        a = W.plan_wave(wave='b8', worktree_root='/tmp/a')
        b = W.plan_wave(wave='g2', worktree_root='/tmp/a')
        names = [l['worktree'] for l in a['lanes'] + b['lanes']]
        self.assertEqual(len(names), len(set(names)))


class ProbeLanes(unittest.TestCase):
    """Staging probes: three boots, always no-claim, warm-up tile only."""

    def test_probe_plan_shape(self):
        plan = W.plan_wave(wave='probe')
        self.assertEqual(len(plan['lanes']), 3)
        self.assertEqual([l['arm'] for l in plan['lanes']],
                         ['nodisp', 'arm', 'shim'])
        self.assertEqual(len({l['worktree'] for l in plan['lanes']}), 3)
        self.assertEqual(plan['slots'], [1, 2, 3])
        for lane in plan['lanes']:
            self.assertEqual(lane['kind'], 'probe')
            self.assertIn('tools/six_tile_witness.py', lane['cmd'])
            self.assertEqual(lane['env']['SIX_TILES'], 'media')
            # a probe never uses the probe BUILD (a second dispatch)
            self.assertEqual(lane['env']['NAC_HOME_PROBE'], '0')
            self.assertIn('sh tools/qemu_gate.sh', W.lane_command(lane))

    def test_nodisp_stages_nothing(self):
        env = W.probe_env('nodisp')
        self.assertNotIn('NAC_RT_MASTER_GATE', env)
        self.assertNotIn('NAC_MASTER_PRELOAD', env)
        self.assertNotIn('NAC_RT_PROFILE_PROVIDER_MULTI', env)
        # the W1 hook is the lane baseline, not the experiment
        self.assertEqual(env['NAC_W1_BROKER_HOOK'], '1')

    def test_arm_and_shim_carry_the_b8_knobs(self):
        arm, shim = W.probe_env('arm'), W.probe_env('shim')
        for env in (arm, shim):
            self.assertEqual(env['NAC_RT_MASTER_GATE'], '1')
            self.assertEqual(env['NAC_MASTER_PRELOAD'],
                             '/tmp/nac/libNacMasterGateProbe.so')
            self.assertEqual(env['NAC_MASTER_GUARD'], '1')
        self.assertNotIn('NAC_RT_PROFILE_PROVIDER_MULTI', arm)
        self.assertEqual(shim['NAC_RT_PROFILE_PROVIDER_MULTI'], '1')
        self.assertEqual(shim['NAC_RT_PROFILE_MOCK'], '0')

    def test_unknown_probe_variant_is_refused(self):
        with self.assertRaises(ValueError):
            W.probe_env('disp')

    def test_probe_readout_is_no_claim(self):
        for lane in W.plan_wave(wave='probe')['lanes']:
            ro = W.verdict_readout(lane)
            self.assertEqual(ro['claimed'], False)
            self.assertIn('NAC_MASTER_PRELOAD path=', '\n'.join(ro['greps']))
            self.assertIn(lane['run_dir'], ro['report'])

    def test_probe_plus_b8_needs_more_slots(self):
        with self.assertRaises(ValueError):
            W.plan_wave(wave='all')


class SlotAndPortBounds(unittest.TestCase):
    def test_slots_outside_the_gate_range_are_refused(self):
        with self.assertRaises(ValueError) as ctx:
            W.plan_wave(wave='g2', slot_start=6)   # 6..11 > 10
        self.assertIn('outside 1..10', str(ctx.exception))

    def test_duplicate_slots_are_refused(self):
        with self.assertRaises(ValueError):
            W.check_slots([1, 1, 2])

    def test_check_slots_reports_the_bounds(self):
        self.assertEqual(W.check_slots([1, 2]),
                         {'max_slot': 10, 'count': 2, 'min': 1, 'max': 2})

    def test_b8_plus_g2_needs_more_slots_than_the_host_has(self):
        with self.assertRaises(ValueError) as ctx:
            W.plan_wave(wave='all')
        self.assertIn('12 lane(s)', str(ctx.exception))

    def test_ports_follow_the_slot_window(self):
        # the launcher must not carry its own copy of the 100*(n-1) rule
        for slot in (1, 2, 10):
            self.assertEqual(W._ports(slot), qemu_slots.slot_ports(slot))
        ws = qemu_slots.slot_ports(2)
        self.assertEqual(ws[0], 5655)
        self.assertEqual(ws[0] + 100, qemu_slots.slot_ports(3)[0])

    def test_run_dir_length_limit(self):
        W.check_run_dir('/tmp/w2/g2-media-1')           # short: fine
        with self.assertRaises(ValueError) as ctx:
            W.check_run_dir('/tmp/' + 'x' * 80)
        self.assertIn('max %d' % W.MAX_RUN_DIR_BYTES, str(ctx.exception))
        # the limit is the one the g2 observer enforces before boot
        import g2_combined  # noqa: PLC0415
        self.assertEqual(W.MAX_RUN_DIR_BYTES, g2_combined.MAX_RUN_DIR_BYTES)

    def test_long_run_root_is_refused_at_plan_time(self):
        with self.assertRaises(ValueError) as ctx:
            W.plan_wave(wave='g2', run_root='/tmp/' + 'y' * 70)
        self.assertIn('max 70', str(ctx.exception))

    def test_default_run_dirs_fit_the_socket_limit(self):
        for wave in ('b8', 'g2'):
            for lane in W.plan_wave(wave=wave)['lanes']:
                self.assertLessEqual(W.run_dir_bytes(lane['run_dir']), 70,
                                     lane['run_dir'])


class LaneEnvContents(unittest.TestCase):
    def test_b8_control_matches_the_pin(self):
        env = W.lane_env('control')
        self.assertEqual(env['NAC_RT_MASTER_GATE'], '1')
        self.assertEqual(env['NAC_MASTER_PRELOAD'],
                         '/tmp/nac/libNacMasterGateProbe.so')
        # the §6 trap: without the guard the preload is silently ignored
        self.assertEqual(env['NAC_MASTER_GUARD'], '1')
        # control must not carry the experiment
        self.assertNotIn('NAC_RT_PROFILE_PROVIDER_MULTI', env)
        self.assertNotIn('NAC_RT_PROFILE_MOCK', env)

    def test_b8_shim_is_control_plus_the_provider(self):
        ctl, shim = W.lane_env('control'), W.lane_env('shim')
        self.assertEqual(shim['NAC_RT_PROFILE_PROVIDER_MULTI'], '1')
        self.assertEqual(shim['NAC_RT_PROFILE_MOCK'], '0')
        for key, value in ctl.items():
            self.assertEqual(shim[key], value, key)

    def test_unknown_arm_is_refused(self):
        with self.assertRaises(ValueError):
            W.lane_env('probe')

    def test_b8_lane_carries_the_probe_and_no_probe_build(self):
        plan = W.plan_wave(wave='b8', count=1)
        for lane in plan['lanes']:
            env = lane['env']
            self.assertEqual(env['NAC_MASTER_PRELOAD'],
                             '/tmp/nac/libNacMasterGateProbe.so')
            self.assertEqual(env['NAC_HOME_PROBE'], '0')
            self.assertEqual(env['NAC_HOME_CMD_RETRIES'], '1')
            self.assertEqual(env['SIX_TILES'], 'media')
            self.assertEqual(env['SIX_EVIDENCE'], lane['run_dir'])

    def test_g2_tile_envs_match_the_run_note(self):
        for tile in W.G2_ORDER:
            env = W.g2_env(tile)
            want = _g2_note_env(tile)
            # the note's common block + the tile's row must be a subset of
            # what the launcher sets; nothing the note pins may be missing
            for key, value in want.items():
                self.assertEqual(env.get(key), value, '%s %s' % (tile, key))
            # memory is set per tile by the plan, not by the note
            self.assertNotIn('NAC_RT_MEM', want, tile)
            # the 2026-12-08 fix is on EVERY tile, not just apps
            self.assertEqual(env['NAC_W1_BROKER_HOOK'], '1', tile)
            self.assertEqual(env['NAC_W1_ONCE'], '1', tile)

    def test_g2_memory_per_tile(self):
        plan = W.plan_wave(wave='g2')
        mem = {l['tile']: l['env']['NAC_RT_MEM'] for l in plan['lanes']}
        self.assertEqual(mem['phone'], '1G')
        self.assertEqual(mem['nav'], '1G')
        self.assertEqual(mem['settings'], '1G')
        self.assertEqual(mem['media'], '512M')
        self.assertEqual(mem['drive'], '512M')
        self.assertEqual(mem['apps'], W.MEM_LIGHT)

    def test_unknown_tile_is_refused(self):
        with self.assertRaises(ValueError):
            W.g2_env('radio')

    def test_every_lane_is_smp1_light_and_parked_off(self):
        for lane in W.plan_wave(wave='b8')['lanes'] + \
                W.plan_wave(wave='g2')['lanes']:
            self.assertEqual(lane['env']['NAC_RT_SMP'], '1')
            self.assertIn(lane['env']['NAC_RT_MEM'], ('512M', '1G'))
            self.assertEqual(lane['env']['NAC_RT_STREAM_PARK'], '0')

    def test_env_values_are_shell_quoted_and_verbatim(self):
        env = {'A': 'x y', 'B': '1'}
        self.assertEqual(W.shell_env(env), "A='x y' B=1")
        self.assertEqual(W.shell_env({'A': 'p$q'}), "A='p$q'")

    def test_commands_never_carry_an_unguarded_helper(self):
        """A preload path with a space stays one shell word."""
        lane = W.plan_wave(wave='b8', count=1)['lanes'][0]
        lane = dict(lane, env=dict(lane['env'], NAC_MASTER_PRELOAD='/tmp/a b.so'))
        self.assertIn("NAC_MASTER_PRELOAD='/tmp/a b.so'", W.lane_command(lane))


class Readouts(unittest.TestCase):
    def test_b8_readout_names_the_gate_state_and_owned_rate(self):
        lane = W.plan_wave(wave='b8', count=1)['lanes'][0]
        ro = W.verdict_readout(lane)
        joined = '\n'.join(ro['greps'])
        self.assertIn('NAC_MASTER_GATE_THIS', joined)
        self.assertIn('NAC_MASTER_GATE_PATCH_REFUSED', joined)
        # the owned rate: one NAC_MASTER_WAIT line per boot, owned=1 or 0
        self.assertIn('NAC_MASTER_(START|WAIT|START_FAILED)', joined)
        self.assertIn('owned=1 | START_FAILED', joined)
        self.assertIn('NAC_MASTER_PRELOAD path=', joined)
        self.assertEqual(ro['claimed'], False)
        self.assertFalse(ro['shim_only'])          # control: no provider grep

    def test_shim_readout_adds_the_provider_markers(self):
        lanes = W.plan_wave(wave='b8', count=1)['lanes']
        shim = [lane for lane in lanes if lane['arm'] == 'shim'][0]
        joined = '\n'.join(W.verdict_readout(shim)['shim_only'])
        self.assertIn('NAC_PROFILE_MULTI_', joined)

    def test_g2_readout_names_the_verdict_files(self):
        for lane in W.plan_wave(wave='g2')['lanes']:
            ro = W.verdict_readout(lane)
            self.assertTrue(ro['report'].endswith('g2-verdicts.json'))
            self.assertIn(lane['run_dir'], ro['report'])
            self.assertIn('G2 LANE_ENV', '\n'.join(ro['greps']))

    def test_aggregate_command_points_at_the_planned_dirs(self):
        cmd = W.aggregate_command(run_root='/tmp/w2',
                                  slots=[1, 2, 3, 4, 5, 6])
        self.assertIn('tools/acceptance_aggregate.py', cmd)
        for tile, idx in zip(W.G2_ORDER, range(1, 7)):
            self.assertIn('/tmp/w2/g2-%s-%d' % (tile, idx), cmd)

    def test_stop_and_status_touch_only_the_lane(self):
        lane = W.plan_wave(wave='g2')['lanes'][0]
        stop = W.stop_command(lane)
        self.assertIn(lane['run_dir'] + '/qmp.sock', stop)
        self.assertNotIn('pkill', stop)
        status = ' '.join(W.status_command(lane))
        self.assertIn('.qemu-rt.lock', status)
        self.assertIn(lane['worktree'], status)


class DryRun(unittest.TestCase):
    """--dry-run prints the plan and creates NOTHING."""

    def test_dry_run_creates_no_worktree_no_dir_no_file(self):
        with tempfile.TemporaryDirectory(prefix='w2t-') as tmp:
            wt_root = Path(tmp) / 'wts'
            out = Path(tmp) / 'plan.txt'

            def no_git(*a, **k):
                raise AssertionError('dry run must not run git: %r' % (a,))

            with patch.object(W, 'ensure_worktree') as ew, \
                    patch.object(W, 'stage_payload') as sp, \
                    patch('subprocess.run', side_effect=no_git):
                rc = W.main(['--dry-run', '--lane', 'b8', '--count', '3',
                             '--worktree-root', str(wt_root),
                             '--out', str(out), '--share-payload', tmp])
            self.assertEqual(rc, 0)
            ew.assert_not_called()
            sp.assert_not_called()
            self.assertFalse(wt_root.exists())
            self.assertFalse(out.exists())

    def test_dry_run_prints_one_gated_command_per_lane(self):
        with tempfile.TemporaryDirectory(prefix='w2t-') as tmp:
            root = Path(tmp)
            rc, out, err = _run(['--dry-run', '--lane', 'g2',
                                 '--run-root', '/tmp/w2',
                                 '--worktree-root', str(root / 'w')])
            # nothing was created, not even an empty dir
            self.assertFalse((root / 'r').exists())
            self.assertFalse((root / 'w').exists())
        self.assertEqual(rc, 0, err)
        self.assertEqual(out.count('sh tools/qemu_gate.sh'), 6)
        self.assertIn('vehicle_tested=false installable=false', out)
        self.assertNotIn('Traceback', err)

    def test_dry_run_g2_slots_are_distinct_in_the_text(self):
        rc, out, _ = _run(['--dry-run', '--lane', 'g2', '--commands'])
        self.assertEqual(rc, 0)
        prefs = [int(line.split('NAC_QEMU_SLOT_PREF=')[1].split()[0])
                 for line in out.splitlines()
                 if 'NAC_QEMU_SLOT_PREF=' in line]
        self.assertEqual(len(prefs), 6)
        self.assertEqual(len(set(prefs)), 6)

    def test_all_is_refused_by_the_slot_bound_not_truncated(self):
        """--lane all (12 lanes) is refused: 12 > the 10 host slots."""
        rc, out, err = _run(['--dry-run', '--lane', 'all'])
        self.assertEqual(rc, 2)
        self.assertIn('outside 1..10', err)
        self.assertEqual(out, '')          # no partial plan printed
        self.assertNotIn('Traceback', err)

    def test_dry_run_never_writes_the_out_file(self):
        with tempfile.TemporaryDirectory(prefix='w2t-') as tmp:
            out = Path(tmp) / 'plan.txt'
            rc, text, _ = _run(['--dry-run', '--lane', 'b8', '--count', '1',
                                '--out', str(out)])
            self.assertEqual(rc, 0)
            self.assertFalse(out.exists())
            self.assertIn('WAVE-2 PLAN', text)


def _run(argv):
    proc = subprocess.run([sys.executable, str(ROOT / 'tools' /
                                              'wave2_launch.py')] + argv,
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


class WorktreeOps(unittest.TestCase):
    """git worktree / payload hand-off against a throwaway repository."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='w2repo-'))
        self.repo = self.tmp / 'repo'
        self.repo.mkdir()
        self._git('init', '-q', '-b', 'main')
        self._git('config', 'user.email', 'w2@example.invalid')
        self._git('config', 'user.name', 'w2')
        (self.repo / 'tools').mkdir()
        (self.repo / 'tools' / 'x.py').write_text('# x\n')
        self._git('add', '-A')
        self._git('commit', '-qm', 'base')
        self._patch = patch.object(W, 'ROOT', self.repo)
        self._patch.start()

    def tearDown(self):
        self._patch.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _git(self, *args, cwd=None):
        return subprocess.run(['git'] + list(args), cwd=str(cwd or self.repo),
                              capture_output=True, text=True, check=True)

    def _lane(self, name='w2-b8-01', slot=1):
        return W.plan_wave(wave='b8', count=1,
                           worktree_root=self.tmp / 'wts')['lanes'][slot - 1]

    @staticmethod
    def _quiet(*_a, **_k):
        return None

    def test_worktree_is_created_on_the_lane_branch(self):
        lane = self._lane()
        res = W.ensure_worktree(lane, base='main', log=self._quiet)
        self.assertTrue(res['created'])
        self.assertTrue((Path(lane['worktree']) / 'tools' / 'x.py').exists())
        branches = self._git('branch', '--list', lane['branch']).stdout
        self.assertIn(lane['branch'], branches)
        self.assertTrue(W.worktree_known(Path(lane['worktree']), root=self.repo))

    def test_second_call_reuses_a_clean_worktree(self):
        lane = self._lane()
        W.ensure_worktree(lane, base='main', log=self._quiet)
        res = W.ensure_worktree(lane, base='main', log=self._quiet)
        self.assertFalse(res['created'])

    def test_dirty_worktree_is_refused(self):
        lane = self._lane()
        W.ensure_worktree(lane, base='main', log=self._quiet)
        (Path(lane['worktree']) / 'tools' / 'x.py').write_text('# edited\n')
        with self.assertRaises(RuntimeError) as ctx:
            W.ensure_worktree(lane, base='main', log=self._quiet)
        self.assertIn('dirty', str(ctx.exception))

    def test_payload_is_copied_and_verified(self):
        src_wt = self._lane(slot=1)
        (Path(src_wt['worktree']) / 'emulator-rt' / 'images').mkdir(
            parents=True)
        blob = b'cpio-gz-bytes' * 100
        (Path(src_wt['worktree']) / 'emulator-rt' / 'images'
         / 'rt.cpio.gz').write_bytes(blob)
        dst_wt = W.plan_wave(wave='b8', count=1,
                             worktree_root=self.tmp / 'wts2')['lanes'][0]
        res = W.stage_payload(dst_wt, share_from=Path(src_wt['worktree']),
                              log=self._quiet)
        self.assertEqual(res['mode'], 'shared')
        copied = (Path(dst_wt['worktree']) / 'emulator-rt' / 'images'
                  / 'rt.cpio.gz')
        self.assertEqual(copied.read_bytes(), blob)
        self.assertEqual(res['images']['rt.cpio.gz'],
                         W.sha256_file(copied))
        # the source is read, never written
        self.assertEqual((Path(src_wt['worktree']) / 'emulator-rt' / 'images'
                          / 'rt.cpio.gz').read_bytes(), blob)

    def test_share_source_without_payload_is_refused(self):
        lane = self._lane()
        with self.assertRaises(RuntimeError) as ctx:
            W.stage_payload(lane, share_from=self.tmp, log=self._quiet)
        self.assertIn('rt.cpio.gz', str(ctx.exception))

    def test_existing_images_are_not_recopied(self):
        lane = self._lane()
        d = Path(lane['worktree']) / 'emulator-rt' / 'images'
        d.mkdir(parents=True)
        (d / 'rt.cpio.gz').write_bytes(b'already')
        res = W.stage_payload(lane, share_from=self.tmp, log=self._quiet)
        self.assertEqual(res['mode'], 'existing')
        self.assertEqual((d / 'rt.cpio.gz').read_bytes(), b'already')

    def test_build_is_off_unless_asked(self):
        lane = self._lane()
        res = W.stage_payload(lane, log=self._quiet)
        self.assertEqual(res['mode'], 'missing')

    def test_lock_present_reads_the_worktree_lock(self):
        lane = self._lane()
        d = Path(lane['worktree']) / 'emulator-rt' / 'images'
        d.mkdir(parents=True)
        self.assertFalse(W.lock_present(lane))
        (d / '.qemu-rt.lock').write_text('')
        self.assertTrue(W.lock_present(lane))


class Purity(unittest.TestCase):
    def test_module_starts_no_qemu(self):
        text = (ROOT / 'tools' / 'wave2_launch.py').read_text()
        self.assertNotIn('subprocess.Popen', text)
        self.assertNotIn('os.exec', text)
        # every git call is a finite `run`, never a shell
        self.assertNotIn('shell=True', text)

    def test_honesty_flags(self):
        text = (ROOT / 'tools' / 'wave2_launch.py').read_text()
        self.assertIn('vehicle_tested=false', text)
        self.assertIn('installable=false', text)
        self.assertIn("'vehicle_tested': False, 'installable': False", text)

    def test_dry_run_branch_returns_before_any_operation(self):
        text = (ROOT / 'tools' / 'wave2_launch.py').read_text()
        dry = text.index('if args.dry_run:')
        first = text.index('ensure_worktree(lane', dry)
        self.assertLess(dry, first)


if __name__ == '__main__':
    unittest.main(verbosity=2)
