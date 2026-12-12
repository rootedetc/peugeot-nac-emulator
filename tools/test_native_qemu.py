"""Offline checks only. Never invoke a QEMU executable."""
from pathlib import Path
import os
import subprocess
import unittest
import tempfile
import shutil

ROOT = Path(__file__).resolve().parents[1]


class NativeQemu(unittest.TestCase):
    @unittest.skipUnless(shutil.which('cc'), 'host C compiler required')
    def test_framebuffer_and_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'mock'
            subprocess.run(['cc', '-std=c11', ROOT / 'tools/test_native_fb.c',
                            '-o', binary], check=True)
            subprocess.run([binary], check=True, capture_output=True)

    def test_shell_and_gate(self):
        for name in ('run-native-qemu.sh', 'tools/build_qemu_native.sh',
                     'emulator-rt/guest/native-init.sh', 'emulator-rt/guest/native-tablet.sh',
                     'emulator-rt/guest/rt-start.sh'):
            subprocess.run(['sh', '-n', ROOT / name], check=True)
        env = dict(os.environ)
        env.pop('NAC_QEMU_GATE_HELD', None)
        result = subprocess.run([ROOT / 'run-native-qemu.sh'], env=env, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'qemu_gate.sh', result.stderr)

    def test_display_and_storage(self):
        script = (ROOT / 'run-native-qemu.sh').read_text()
        for arg in ('NAC_NATIVE_DISPLAY:-cocoa', '-display "$display"',
                    'usb-tablet,bus=usb-bus.3', '-nic none',
                    'format=raw,snapshot=on', '-DNAC_NATIVE_FB', 'rdinit=/nac/native-init.sh'):
            self.assertIn(arg, script)
        self.assertEqual(script.count('-drive '), 1)
        self.assertNotIn('hostfwd', script)
        tree = (ROOT / 'tools/native-lcdif.dtsi').read_text()
        for field in ('0x02400000', '<0 6 4>', '<1920>', '<720>', 'fsl,imx28-lcdif'):
            self.assertIn(field, tree)

    def test_pixel_clock_round_trips_through_mxsfb(self):
        """Linux 3.10 fixed-clock rejects any clk_set_rate() != its rate.

        Regression for the 2026-12-12 owner report: the LCDIF never set
        CTRL.RUN ("lcd pixel rate set failed: -22") so the window stayed black.
        """
        import re
        tree = (ROOT / 'tools/native-lcdif.dtsi').read_text()
        fixed = int(re.search(r'fixed-clock";\s*#clock-cells = <0>;\s*'
                              r'clock-frequency = <(\d+)>', tree).group(1))
        timing = int(re.search(r'timing0 \{\s*clock-frequency = <(\d+)>', tree).group(1))
        # fb_videomode_from_videomode(): KHZ2PICOS(pixelclock / 1000)
        pixclock = 1000000000 // (timing // 1000)
        # mxsfb_enable_controller(): clk_set_rate(PICOS2KHZ(pixclock) * 1000)
        requested = (1000000000 // pixclock) * 1000
        self.assertEqual(fixed, requested)

    def boot_waits(self, env):
        rt = (ROOT / 'emulator-rt/guest/rt-start.sh').read_text()
        start = rt.index('configure_boot_waits()')
        policy = rt[start:rt.index('\nconfigure_boot_waits\n', start) + 22]
        return subprocess.check_output(
            ['/bin/sh', '-c', policy + 'echo "waits $nac_systemd_wait $nac_dispcfg_wait '
             '$nac_dispmgr_wait"'], text=True, env=env)

    def test_native_lane_gets_fast_boot(self):
        init = (ROOT / 'emulator-rt/guest/native-init.sh').read_text()
        for token in ('NAC_NATIVE_FB=1', 'NAC_RT_MODE=hmi', 'NAC_RT_FAST_BOOT=1'):
            self.assertIn(token, init)
        native = self.boot_waits({'NAC_RT_MODE': 'hmi', 'NAC_RT_FAST_BOOT': '1',
                                  'NAC_NATIVE_FB': '1'})
        self.assertIn('NAC_RT_FAST_BOOT_ACTIVE', native)
        self.assertIn('waits 2 2 2', native)
        # Other hmi lanes keep the long probes.
        stock = self.boot_waits({'NAC_RT_MODE': 'hmi', 'NAC_RT_FAST_BOOT': '1'})
        self.assertIn('waits 15 20 45', stock)
        self.assertNotIn('NAC_RT_FAST_BOOT_ACTIVE', stock)

    def test_smoke_ppm_stats(self):
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        import native_qemu_smoke
        ppm = b'P6\n3 1\n255\n' + bytes([0, 0, 0, 9, 0, 0, 0, 0, 1])
        self.assertEqual(native_qemu_smoke.ppm_stats(ppm), (3, 1, 2))
        with self.assertRaises(ValueError):
            native_qemu_smoke.ppm_stats(b'P6\n3 1\n255\n\0')
        smoke = (ROOT / 'tools/native_qemu_smoke.py').read_text()
        self.assertIn("NAC_NATIVE_DISPLAY='none'", smoke)
        self.assertIn('deadline is capped at 180', smoke)
        self.assertIn('os.killpg', smoke)

    def test_patch_set(self):
        build = (ROOT / 'tools/build_qemu_native.sh').read_text()
        for flag in ('--enable-cocoa', 'v11.1.4', '--target-list=arm-softmmu'):
            self.assertIn(flag, build)
        for name, tokens in [
            ('qemu-imx6-gpt-3mhz.patch', ['+    CLK_HIGH_DIV']),
            ('qemu-11.1.4-lcdif.patch', ['TYPE_IMX6UL_LCDIF', 'FSL_IMX6_IPU_1_ADDR',
                                         'FSL_IMX6_IPU1_SYNC_IRQ', 'select IMX6UL_LCDIF'])]:
            self.assertIn(name, build)
            patch = ROOT / 'tools/patches' / name
            subprocess.run(['git', 'apply', '--stat', patch], cwd=ROOT, check=True,
                           stdout=subprocess.PIPE)
            for token in tokens:
                self.assertIn(token, patch.read_text())


if __name__ == '__main__':
    unittest.main()
