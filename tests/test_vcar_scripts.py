#!/usr/bin/env python3
"""Run the guest vcar scripts on the host with a stubbed clock and mount table.

Two bugs made the 2026-12-18 slot-2 `--vcar` log inconclusive, and both are
observable without QEMU:

* ``vcar-audit.sh`` slept 10+30+60+90 s, i.e. 190 s in total, so the fourth
  sample landed past the operator timeout and ``VCAR_AUDIT_DONE`` never printed.
  The offsets are sample times; the script must wait 90 s overall and print the
  terminal marker.
* ``vcar-seed.sh`` checked ``/proc/mounts`` once, before the persist medium was
  mounted, and turned that race into a permanent skip. It must poll for a
  bounded time, report how long it waited, and still calibrate when the medium
  appears late.

No device, firmware or QEMU is touched: ``sleep`` (and, for the seed, the PCL
probe) are stubs, and the mount table is a fixture file.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / 'emulator-rt/guest/stock-overlay/scripts'
AUDIT = SCRIPTS / 'vcar-audit.sh'
SEED = SCRIPTS / 'vcar-seed.sh'


def write_exec(path, text):
    path.write_text(text)
    path.chmod(0o755)
    return path


class ScriptRunTest(unittest.TestCase):
    """Shared fixture: a real /bin/sh, a real awk, and stubbed tools."""

    def setUp(self):
        if os.name != 'posix':
            self.skipTest('POSIX shell required')
        self.sh = shutil.which('sh')
        self.awk = shutil.which('awk')
        if not self.sh or not self.awk:
            self.skipTest('sh and awk required')
        self.tmp = Path(tempfile.mkdtemp(prefix='vcar-scripts-'))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.bin = self.tmp / 'bin'
        self.bin.mkdir()
        self.sleep_log = self.tmp / 'sleeps.log'
        self.sleep_log.write_text('')

    def base_env(self):
        env = dict(os.environ)
        env['PATH'] = str(self.bin) + os.pathsep + env['PATH']
        env['NAC_FAKE_SLEEP_LOG'] = str(self.sleep_log)
        return env

    def run_script(self, script, env, timeout=120):
        return subprocess.run([self.sh, str(script)], env=env, text=True,
                              capture_output=True, timeout=timeout)

    def sleeps(self):
        text = self.sleep_log.read_text().split()
        return [int(value) for value in text]


class AuditRunTest(ScriptRunTest):
    """Four audit samples must complete inside a 90 s schedule."""

    def setUp(self):
        super().setUp()
        if not Path('/proc/mounts').exists():
            self.skipTest('/proc/mounts required by the audit script')
        self.uptime = self.tmp / 'uptime'
        self.uptime.write_text('45.00 200.00\n')
        write_exec(self.bin / 'cut',
                   '#!/bin/sh\nexec %s \'NR==1{print $1}\' '
                   '"$NAC_FAKE_UPTIME"\n' % self.awk)
        write_exec(self.bin / 'sleep',
                   '#!/bin/sh\n'
                   'echo "$1" >> "$NAC_FAKE_SLEEP_LOG"\n'
                   + self.awk + ' -v add="$1" '
                   '\'NR==1{printf "%.2f 200.00\\n", $1 + add; next}\' '
                   '"$NAC_FAKE_UPTIME" > "$NAC_FAKE_UPTIME.next"\n'
                   'mv "$NAC_FAKE_UPTIME.next" "$NAC_FAKE_UPTIME"\n')
        write_exec(self.bin / 'systemctl', '#!/bin/sh\nexit 0\n')

    def env(self):
        env = self.base_env()
        env['NAC_FAKE_UPTIME'] = str(self.uptime)
        return env

    def test_all_four_samples_reach_the_terminal_marker(self):
        proc = self.run_script(AUDIT, self.env())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = proc.stdout
        self.assertEqual(out.count('VCAR_BEGIN '), 4)
        self.assertEqual(out.count('VCAR_END rc='), 4)
        self.assertEqual(out.rstrip().splitlines()[-1], 'VCAR_AUDIT_DONE samples=4')

    def test_the_whole_schedule_is_ninety_seconds_not_one_ninety(self):
        proc = self.run_script(AUDIT, self.env())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        sleeps = self.sleeps()
        # Deadlines 10/30/60/90 from start: deltas 10, 20, 30, 30.
        self.assertEqual(sleeps, [10, 20, 30, 30])
        self.assertEqual(sum(sleeps), 90)
        # The stubbed clock advanced to start+90, i.e. the last sample landed on
        # its deadline and no later, and no sample ran early.
        self.assertEqual(self.uptime.read_text().split()[0], '135.00')
        uptimes = [line.split('uptime=')[1] for line in proc.stdout.splitlines()
                   if line.startswith('VCAR_BEGIN ')]
        self.assertEqual(uptimes, ['55.00', '75.00', '105.00', '135.00'])

    def test_without_a_readable_clock_the_offsets_still_do_not_add_up(self):
        """No /proc/uptime must not resurrect the 190 s cumulative schedule."""
        write_exec(self.bin / 'cut', '#!/bin/sh\nexit 0\n')
        proc = self.run_script(AUDIT, self.env())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.sleeps(), [10, 20, 30, 30])
        self.assertEqual(proc.stdout.count('VCAR_BEGIN '), 4)
        self.assertIn('clock=delta', proc.stdout)
        self.assertEqual(proc.stdout.rstrip().splitlines()[-1],
                         'VCAR_AUDIT_DONE samples=4')

    def test_a_completed_sample_ends_rc_zero_not_systemctl_s_status(self):
        """`systemctl --failed` exits 1 early in boot; that is not the sample's rc.

        The recorded slot-2 log ended all three samples with `rc=1`, so a reader
        could not tell a completed sample from a failed one. The query now has
        its own line and a sample that ran to completion ends `rc=0`.
        """
        write_exec(self.bin / 'systemctl',
                   '#!/bin/sh\nprintf "bluetooth.service loaded failed failed\\n"\n'
                   'exit 1\n')
        proc = self.run_script(AUDIT, self.env())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = proc.stdout
        self.assertEqual(out.count('VCAR_UNITS rc=1 failed=1'), 4)
        self.assertEqual(out.count('VCAR_END rc=0'), 4)
        self.assertNotIn('VCAR_END rc=1', out)
        self.assertIn('bluetooth.service loaded failed failed', out)

    def test_a_stalled_systemctl_is_bounded_and_does_not_truncate(self):
        """A hung D-Bus query must not push the later samples past the timeout."""
        systemctl = write_exec(self.bin / 'systemctl',
                               '#!/bin/sh\n/bin/sleep 3\nexit 1\n')
        self.assertTrue(systemctl.is_file())
        env = self.env()
        env['VCAR_AUDIT_UNIT_TIMEOUT_S'] = '1'
        proc = self.run_script(AUDIT, env, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.count('VCAR_BEGIN '), 4)
        self.assertEqual(proc.stdout.rstrip().splitlines()[-1],
                         'VCAR_AUDIT_DONE samples=4')
        self.assertEqual(proc.stdout.count('VCAR_UNITS rc=124 failed=0'), 4)
        # The deadlines are still the offsets, not the stalled query's runtime.
        self.assertEqual(self.uptime.read_text().split()[0], '135.00')


class SeedRunTest(ScriptRunTest):
    """The seed script polls for /Data/mnt-wt instead of skipping at once."""

    def setUp(self):
        super().setUp()
        self.mounts = self.tmp / 'mounts'
        self.mounts.write_text('')
        self.mount_point = self.tmp / 'mnt-wt'
        self.mount_point.mkdir()
        self.seed_dir = self.tmp / 'vcar'
        self.seed_dir.mkdir()
        (self.seed_dir / 'evil.txt').write_text('key\t01\n')
        (self.seed_dir / 'evil.itz').write_bytes(b'itz-evil')
        self.probe = write_exec(
            self.tmp / 'probe.sh',
            '#!/bin/sh\necho "NAC_PCL_SEED_DONE app=$NAC_PCL_SEED_APP ok=3 fail=0"\n')
        write_exec(self.bin / 'sleep',
                   '#!/bin/sh\n'
                   'echo 1 >> "$NAC_FAKE_SLEEP_LOG"\n'
                   'if [ -n "$NAC_FAKE_MOUNT_AFTER" ]; then\n'
                   '    n=$(wc -l < "$NAC_FAKE_SLEEP_LOG")\n'
                   '    if [ "$n" -ge "$NAC_FAKE_MOUNT_AFTER" ]; then\n'
                   '        printf \'%s\\n\' "$NAC_FAKE_MOUNT_LINE" '
                   '>> "$NAC_FAKE_MOUNTS"\n'
                   '    fi\n'
                   'fi\n')

    def env(self, wait=0, mount_after=None):
        env = self.base_env()
        env.update(NAC_VCAR_MOUNTS=str(self.mounts),
                   NAC_VCAR_MOUNT_POINT=str(self.mount_point),
                   NAC_VCAR_SEED_DIR=str(self.seed_dir),
                   NAC_VCAR_MNT_WAIT_S=str(wait),
                   NAC_VCAR_PCL_PROBE=str(self.probe),
                   NAC_VCAR_PCL_PRELOAD=str(self.tmp / 'absent.so'),
                   NAC_VCAR_SEED_MARK_DIR=str(self.tmp),
                   NAC_FAKE_MOUNTS=str(self.mounts))
        if mount_after is not None:
            env['NAC_FAKE_MOUNT_AFTER'] = str(mount_after)
            env['NAC_FAKE_MOUNT_LINE'] = (
                '/dev/persist %s ext4 rw 0 0' % self.mount_point)
        return env

    def test_an_absent_medium_is_polled_then_skipped(self):
        proc = self.run_script(SEED, self.env(wait=3))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(self.sleeps()), 3)     # bounded, not unbounded
        self.assertIn('VCAR_MNT_WT_ABSENT path=%s' % self.mount_point, proc.stdout)
        self.assertIn('waited=3s', proc.stdout)
        self.assertIn('VCAR_CALIBRATION_SKIPPED_no_snapshot_mount', proc.stdout)
        self.assertNotIn('VCAR_SEED app=', proc.stdout)
        self.assertEqual(list(self.mount_point.iterdir()), [])

    def test_a_tmpfs_mount_point_is_not_the_persist_medium(self):
        self.mounts.write_text('tmpfs %s tmpfs rw 0 0\n' % self.mount_point)
        proc = self.run_script(SEED, self.env(wait=0))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('VCAR_CALIBRATION_SKIPPED_no_snapshot_mount', proc.stdout)
        self.assertEqual(self.sleeps(), [])

    def test_the_udev_symlink_is_accepted_without_waiting(self):
        self.mounts.write_text(
            '/dev/disk/by-label/persist %s ext4 rw 0 0\n' % self.mount_point)
        proc = self.run_script(SEED, self.env(wait=5))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('VCAR_MNT_WT_READY path=%s source=/dev/disk/by-label/persist'
                      ' waited=0s' % self.mount_point, proc.stdout)
        self.assertEqual(self.sleeps(), [])

    def test_a_medium_that_appears_during_the_wait_is_calibrated(self):
        proc = self.run_script(SEED, self.env(wait=5, mount_after=2))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(self.sleeps()), 2)
        self.assertIn('VCAR_MNT_WT_READY path=%s source=/dev/persist waited=2s'
                      % self.mount_point, proc.stdout)
        self.assertNotIn('VCAR_CALIBRATION_SKIPPED', proc.stdout)
        self.assertIn('VCAR_SEED app=evil', proc.stdout)
        self.assertIn('NAC_PCL_SEED_DONE app=evil ok=3 fail=0', proc.stdout)
        self.assertTrue((self.tmp / 'nac-pcl-seeded-evil').is_file())
        table = self.mount_point / 'evil' / 'resource-table-cfg.itz'
        self.assertTrue(table.is_file())
        for sub in ('node', 'defaultData', 'user/1', 'shared_public'):
            self.assertTrue(
                (self.mount_point / 'evil' / sub / 'resource-table-cfg.itz').is_file())

    def test_preload_readback_has_no_post_constructor_delay(self):
        self.add_namespace('zed')
        self.mounts.write_text('/dev/persist %s ext4 rw 0 0\n' % self.mount_point)
        busybox = write_exec(self.bin / 'busybox', """#!/bin/sh
            printf '%s %s %s\n' "$NAC_PCL_SEED_APP" "$NAC_PCL_SEED_READBACK" "$*"
        """)
        seed = self.tmp / 'seed.sh'
        seed.write_text(SEED.read_text().replace('/bin/busybox', str(busybox)))
        env = self.env()
        env['NAC_VCAR_PCL_PROBE'] = ''
        # A readable placeholder selects the preload branch. Use an empty
        # file so the host loader can ignore it while the applet is stubbed.
        Path(env['NAC_VCAR_PCL_PRELOAD']).touch()
        proc = self.run_script(seed, env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('evil 1 true\n', proc.stdout)
        self.assertIn('zed 1 true\n', proc.stdout)
        self.assertEqual(self.sleeps(), [])

    def add_namespace(self, app):
        (self.seed_dir / ('%s.txt' % app)).write_text('key\t01\n')
        (self.seed_dir / ('%s.itz' % app)).write_bytes(b'itz-' + app.encode())

    def test_a_write_failure_names_the_namespace_and_keeps_the_others(self):
        """`set -e` used to abort the unit on the first failed copy.

        A medium that goes read-only (or fills up) must not cost the remaining
        namespaces their resource tables, and the console must say which app and
        which step failed instead of dying silently.
        """
        self.add_namespace('zed')
        self.mounts.write_text('/dev/persist %s ext4 rw 0 0\n' % self.mount_point)
        # A dangling symlink where the table has to go makes `cp` fail for that
        # app only (`[ -e ]` is false, so the script really tries the copy).
        (self.mount_point / 'evil').mkdir()
        (self.mount_point / 'evil' / 'resource-table-cfg.itz').symlink_to(
            self.tmp / 'gone' / 'table.itz')
        proc = self.run_script(SEED, self.env(wait=0))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('VCAR_SEED_FAIL app=evil step=copy path=%s'
                      % (self.mount_point / 'evil' / 'resource-table-cfg.itz'),
                      proc.stdout)
        self.assertNotIn('VCAR_SEED app=evil', proc.stdout)
        # The later namespace is still seeded and probed.
        self.assertIn('VCAR_SEED app=zed', proc.stdout)
        self.assertIn('NAC_PCL_SEED_DONE app=zed ok=3 fail=0', proc.stdout)

    def test_a_failing_readback_probe_does_not_abort_the_next_namespace(self):
        self.add_namespace('zed')
        self.mounts.write_text('/dev/persist %s ext4 rw 0 0\n' % self.mount_point)
        probe = write_exec(
            self.tmp / 'probe.sh',
            '#!/bin/sh\n'
            'if [ "$NAC_PCL_SEED_APP" = evil ]; then exit 1; fi\n'
            'echo "NAC_PCL_SEED_DONE app=$NAC_PCL_SEED_APP ok=3 fail=0"\n')
        env = self.env(wait=0)
        env['NAC_VCAR_PCL_PROBE'] = str(probe)
        proc = self.run_script(SEED, env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('VCAR_SEED_FAIL app=evil step=readback', proc.stdout)
        self.assertIn('NAC_PCL_SEED_DONE app=zed ok=3 fail=0', proc.stdout)
        self.assertFalse((self.tmp / 'nac-pcl-seeded-evil').exists())
        self.assertTrue((self.tmp / 'nac-pcl-seeded-zed').is_file())

    def test_an_empty_seed_directory_is_named_not_faked(self):
        (self.seed_dir / 'evil.txt').unlink()
        (self.seed_dir / 'evil.itz').unlink()
        self.mounts.write_text('/dev/persist %s ext4 rw 0 0\n' % self.mount_point)
        proc = self.run_script(SEED, self.env(wait=0))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('VCAR_SEED_NONE dir=%s' % self.seed_dir, proc.stdout)
        self.assertNotIn('VCAR_SEED app=', proc.stdout)
        self.assertEqual(list(self.mount_point.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
