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

    def native_init_exports(self, extra_env=None):
        """Evaluate native-init.sh's export preamble and return its env.

        native-init.sh is guest PID 1 (it calls /nac/enter-guest.sh and then
        sleeps forever), so the test runs only the preamble: everything up to
        the enter-guest call, with the call replaced by `env`.
        """
        init = (ROOT / 'emulator-rt/guest/native-init.sh').read_text()
        preamble = init.split('/bin/sh /nac/enter-guest.sh')[0]
        env = {'PATH': '/usr/bin:/bin'}
        if extra_env:
            env.update(extra_env)
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / 'preamble.sh'
            script.write_text(preamble + 'env\n')
            out = subprocess.check_output(['sh', str(script)], text=True, env=env)
        return dict(line.split('=', 1) for line in out.splitlines() if '=' in line)

    def test_native_init_enables_trace_and_shared_layout(self):
        """Wave 59 root cause: native-init.sh never exported NAC_RT_TRACE_HMI.

        Every capture hook in nac_hmi_trace.h is gated on NAC_RT_TRACE_HMI=1;
        without it hmi_last_rendered stays NULL, comp_surface_count stays
        0 and /dev/fb0 stays black even when NAC_NATIVE_FB_FRAME fires. The
        native lane must derive the same combined-lane trio as run-real.sh
        (trace + reparent + shared layout from the status-bar flag), and unset
        NAC_RT_STATUSBAR_REPARENT when it is 0 (the reparent helper checks
        presence, even for the string "0").
        """
        env = self.native_init_exports()
        self.assertEqual(env['NAC_RT_TRACE_HMI'], '1')
        self.assertEqual(env['NAC_RT_STATUSBAR_REPARENT'], '1')
        self.assertEqual(env['NAC_RT_STATUSBAR_SHARED_LAYOUT'], '1')
        # The framebuffer/compose lane flags stay on.
        self.assertEqual(env['NAC_RT_COMPOSE'], '1')
        self.assertEqual(env['NAC_RT_STATUSBAR_SHOW'], '1')
        self.assertEqual(env['NAC_RT_FAST_BOOT'], '1')
        # An explicit 0 must unset REPARENT (presence check) while SHARED
        # keeps the caller's explicit 0 and TRACE still derives from the
        # always-on status bar.
        off = self.native_init_exports({'NAC_RT_STATUSBAR_REPARENT': '0'})
        self.assertNotIn('NAC_RT_STATUSBAR_REPARENT', off)
        self.assertEqual(off['NAC_RT_STATUSBAR_SHARED_LAYOUT'], '0')
        self.assertEqual(off['NAC_RT_TRACE_HMI'], '1')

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
                                         'FSL_IMX6_IPU1_SYNC_IRQ', 'select IMX6UL_LCDIF']),
            # W62: linux mxsfb waits on CTRL1.VSYNC_EDGE_IRQ (bit 8) for
            # MXCFB_WAIT_FOR_VSYNC; upstream's model only had CUR_FRAME_DONE,
            # so every vsync wait timed out after 1 s.
            ('qemu-11.1.4-lcdif-vsync.patch', ['+    FIELD(CTRL1, VSYNC_EDGE_IRQ, 8, 1)',
                                              '+    FIELD(CTRL1, VSYNC_EDGE_IRQ_EN, 12, 1)',
                                              'bool vsync_edge',
                                              'imx6ul_lcdif_frame_tick',
                                              'timer_pending'])]:
            self.assertIn(name, build)
            patch = ROOT / 'tools/patches' / name
            subprocess.run(['git', 'apply', '--stat', patch], cwd=ROOT, check=True,
                           stdout=subprocess.PIPE)
            for token in tokens:
                self.assertIn(token, patch.read_text())

    def test_stock_os_mode_and_smoke(self):
        script = (ROOT / 'run-native-qemu.sh').read_text()
        for token in ('--stock-os', 'rt-stock-full.cpio.gz',
                      'NAC_NATIVE_STOCK_UNIT:-nac-full-os.target',
                      'systemd.log_target=console'):
            self.assertIn(token, script)
        env = dict(os.environ)
        env.pop('NAC_QEMU_GATE_HELD', None)
        res = subprocess.run([ROOT / 'run-native-qemu.sh', '--stock-os'],
                             env=env, capture_output=True)
        self.assertEqual(res.returncode, 2)
        self.assertIn(b'qemu_gate.sh', res.stderr)

        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        import native_qemu_smoke
        sample = '\n'.join([
            'NAC_FULLOS_SYSTEM state=degraded waited=5s',
            'NAC_FULLOS_MULTIUSER active=active',
            'NAC_FULLOS_UNIT unit=dbus.service active=active sub=running',
            'NAC_FULLOS_FAILED unit=bluetooth.service load=loaded active=failed sub=failed',
            'NAC_FULLOS_FAILED_COUNT n=1',
            'NAC_FULLOS_NAME name=org.ovip.uifwk owner=1',
            'NAC_FULLOS_PROC pattern=HMIInternalApplication pid=412 comm=HMIInternalApp',
        ])
        parsed = native_qemu_smoke.parse_stock_console(sample)
        self.assertEqual(parsed['systemd_state'], 'degraded')
        self.assertEqual(parsed['multi_user_active'], 'active')
        self.assertEqual(parsed['failed_count'], 1)
        self.assertEqual(parsed['units'], [('dbus.service', 'active', 'running')])
        self.assertTrue(parsed['dbus_names']['org.ovip.uifwk'])
        self.assertEqual(parsed['procs']['HMIInternalApplication']['pid'], '412')
        smoke = (ROOT / 'tools/native_qemu_smoke.py').read_text()
        self.assertIn('--stock-os', smoke)
        self.assertIn('STOCK_MARKERS', smoke)

    def test_stock_os_fb0_overlay_wiring(self):
        """Wave 60: the stock lane must present the HMI on /dev/fb0, not only
        stream it (nothing listens under -nic none). The bridge overlay is
        packed from the run-native-qemu.sh build and the HMI drop-in sets the
        fb0-lane env before systemd starts the real HMI."""
        script = (ROOT / 'run-native-qemu.sh').read_text()
        dropin = 'ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-native-fb.conf'
        self.assertIn(dropin, script)
        for token in ('Environment=NAC_NATIVE_TABLET=/dev/input/event0',
                      'Environment=NAC_RT_TRACE_HMI=1',
                      'Environment=NAC_RT_STATUSBAR_REPARENT=1',
                      'Environment=NAC_RT_STATUSBAR_SHARED_LAYOUT=1',
                      'nac-full/helpers/libNacStreamBridge.so'):
            self.assertIn(token, script)
        # The existing mxsfb/fb tests stay; this is a wiring-only regression.
        tree = (ROOT / 'tools/native-lcdif.dtsi').read_text()
        self.assertIn('i2c@021a4000', tree)

    def test_dtsi_i2c1_disable_keeps_mxsfb(self):
        """Wave 60: the unpopulated i2c1 controller is disabled so the boot
        stops waiting on its timeout storm, while the LCDIF lane and every
        shipped file stay byte-identical."""
        import re
        tree = (ROOT / 'tools/native-lcdif.dtsi').read_text()
        self.assertIn('&{/soc/aips-bus@02100000/i2c@021a4000}', tree)
        self.assertIn('status = "disabled"', tree)
        # The i2c override must not remove the LCDIF panel lane.
        self.assertIn('lcdif@02400000', tree)
        self.assertIn('clock-frequency = <96590000>', tree)


if __name__ == '__main__':
    unittest.main()
