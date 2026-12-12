"""Offline execution of guest boot policy and display service probes."""
import subprocess
import unittest
from pathlib import Path

RT_PATH = Path(__file__).resolve().parents[1]
RT = (RT_PATH / 'emulator-rt/guest/rt-start.sh').read_text()
POLICY = RT[RT.index('configure_boot_waits()'):RT.index('\n}', RT.index('start_display_stack()'))+2]


class BootPolicy(unittest.TestCase):
    def trace(self, mode, fast, overrides=''):
        script = overrides + '\n' + POLICY + '''
start_native() { echo "start $1"; }
wait_for_name() { echo "probe $2"; return 1; }
echo "systemd $nac_systemd_wait mock ${NAC_MASTER_MOCK_WAIT_SECS:-8} watch ${NAC_MASTER_LIVENESS_WATCH:-1}"
start_display_stack
'''
        return subprocess.check_output(['/bin/sh', '-c', script], text=True,
                                       env={'NAC_RT_MODE': mode, 'NAC_RT_FAST_BOOT': fast})

    def test_default_and_other_lanes_unchanged(self):
        for mode, fast in [('combined', '0'), ('app', '1'), ('hmi', '1')]:
            trace = self.trace(mode, fast)
            self.assertIn('systemd 15 mock 8 watch 1', trace)
            self.assertIn('probe 20', trace)
            self.assertIn('probe 45', trace)

    def test_fast_preserves_launch_and_timeout_evidence(self):
        trace = self.trace('combined', '1')
        self.assertIn('systemd 2 mock 1 watch 0', trace)
        self.assertEqual(trace.count('probe 2\n'), 2)
        for marker in ('start dispmgr', 'start dispcfg', 'NAC_RT_DISPCFG_FAIL',
                       'NAC_RT_DISPMGR_TIMEOUT', 'start surface'):
            self.assertEqual(trace.count(marker), 1)

    def test_explicit_diagnostics_win(self):
        trace = self.trace('combined', '1', 'NAC_MASTER_MOCK_WAIT_SECS=7; NAC_MASTER_LIVENESS_WATCH=1')
        self.assertIn('systemd 2 mock 7 watch 1', trace)

    def test_benchmark_uses_assigned_slot(self):
        import os
        import sys
        from unittest.mock import patch
        with patch.object(sys, 'path', [str(RT_PATH / 'tools'), *sys.path]):
            import bench_boot
            with patch.dict(os.environ, {'NAC_QEMU_GATE_HELD': '1',
                                         'NAC_QEMU_SLOT': '6', 'NAC_QEMU_SLOT_PREF': '2'}), \
                    patch.object(sys, 'argv', ['bench_boot', '--label', 'offline']), \
                    patch.object(subprocess, 'Popen', side_effect=OSError) as launch:
                with self.assertRaises(OSError):
                    bench_boot.main()
                cmd = launch.call_args.args[0]
                self.assertEqual(cmd[cmd.index('--ports') + 1], '6055')
                self.assertEqual(cmd[cmd.index('--stream-names') + 1], '6055=hmi')
