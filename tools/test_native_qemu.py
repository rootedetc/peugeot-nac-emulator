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
                     'emulator-rt/guest/stock-overlay/stage.sh'):
            subprocess.run(['sh', '-n', ROOT / name], check=True)
        env = dict(os.environ)
        env.pop('NAC_QEMU_GATE_HELD', None)
        result = subprocess.run([ROOT / 'run-native-qemu.sh'], env=env, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'qemu_gate.sh', result.stderr)

    def test_display_and_storage(self):
        script = (ROOT / 'run-native-qemu.sh').read_text()
        # The window backend reaches QEMU as "$display_arg": the resolved
        # `-display sdl` lane adds show-cursor=on there so QEMU never hides the
        # host pointer (ui/sdl2.c sdl_hide_cursor) — see the host pointer-grab
        # guard tests/test_native_sdl_pointer_grab.py.
        for arg in ('-display "$display_arg"', 'nac_sdl_nograb',
                    'usb-tablet,bus=usb-bus.3', '-nic none',
                    'format=raw,snapshot=on', '-DNAC_NATIVE_FB', 'systemd.unit=',
                    '-accel "$accel"', 'accel=tcg,thread=multi'):
            self.assertIn(arg, script)
        self.assertNotIn('tb-size=512', script)
        persist_hook = (ROOT / 'tools/native_vuc_persist_hook.sh').read_text()
        # usb-bus.1 is the persist disk's own controller: usb-bus.0 carries the
        # --usb-mp3 medium (the guest's /dev/sda) and usb-bus.3 the tablet.
        self.assertIn('usb-storage,drive=nacvucpersist,bus=usb-bus.1',
                      persist_hook)
        self.assertNotIn('usb-storage,drive=nacvucpersist,bus=usb-bus.0',
                         persist_hook)
        self.assertNotIn('usb-storage,drive=nacvucpersist,bus=usb-bus.3',
                         persist_hook)
        self.assertEqual(script.count('-drive '), 1)
        # hostfwd is an explicit opt-in only (NAC_NATIVE_NET_HOSTFWD, proved by
        # tests/test_native_net.py); the default lane keeps `-nic none`.
        self.assertIn('${NAC_NATIVE_NET_HOSTFWD:-}', script)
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

    I2C_ALIASES = {
        'i2c0': '/soc/aips-bus@02100000/i2c@021a0000',
        'i2c1': '/soc/aips-bus@02100000/i2c@021a4000',
        'i2c2': '/soc/aips-bus@02100000/i2c@021a8000',
    }

    def test_dtsi_pins_i2c_aliases_to_hardware_addresses(self):
        """A disabled bus must be absent, not leave 021a8000 named i2c-1.

        The pinned DT aliases gpio/mmc/serial/spi only, so Linux 3.10 numbers
        the i2c adapters in probe order; disabling 021a4000 (the ADV7182
        timeout bus) renumbers the surviving 021a8000 to i2c-1, as the native
        Linux logs show. Pin the three real hardware addresses instead, and
        keep the disable that removes the timeout storm.
        """
        tree = (ROOT / 'tools/native-lcdif.dtsi').read_text()
        self.assertIn('&{/aliases}', tree)
        for alias, path in self.I2C_ALIASES.items():
            self.assertIn('%s = "%s";' % (alias, path), tree)
        # the timeout fix stays: 021a4000 is still disabled
        self.assertIn('&{/soc/aips-bus@02100000/i2c@021a4000} {\n'
                      '    status = "disabled";', tree)

    def test_composed_dtb_aliases_addresses_and_input_bytes(self):
        """Compose board-rt.dtb + the dtsi exactly as the launcher does.

        Offline only: dtc/fdtget read the composed blob and the pinned input
        DTB is hashed before and after, so the shipped bytes stay identical.
        The aliases are DT-verified only -- whether the pinned 3.10 kernel
        honours i2cN aliases for adapter numbering cannot be proven here.
        """
        dtb = ROOT / 'firmware/w4-44.07.33.32/emulator/images/board-rt.dtb'
        if not dtb.is_file():
            self.skipTest('pinned board-rt.dtb not present')
        if not (shutil.which('dtc') and shutil.which('fdtget')):
            self.skipTest('dtc and fdtget required')
        import hashlib

        def sha(path):
            return hashlib.sha256(path.read_bytes()).hexdigest()

        before = sha(dtb)
        tmp = Path(tempfile.mkdtemp())
        try:
            dts = tmp / 'board.dts'
            out = tmp / 'board.dtb'
            subprocess.run(['dtc', '-qqq', '-I', 'dtb', '-O', 'dts',
                            '-o', str(dts), str(dtb)], check=True)
            with open(dts, 'a') as handle:
                handle.write((ROOT / 'tools/native-lcdif.dtsi').read_text())
            subprocess.run(['dtc', '-qqq', '-I', 'dts', '-O', 'dtb',
                            '-o', str(out), str(dts)], check=True)

            def fdtget(kind, node, prop):
                return subprocess.check_output(
                    ['fdtget', '-t', kind, str(out), node, prop],
                    text=True).strip()

            for alias, path in self.I2C_ALIASES.items():
                self.assertEqual(fdtget('s', '/aliases', alias), path)
            # i2c1 names the disabled controller: asking for it yields an
            # absent bus, never 021a8000 under a wrong controller number.
            self.assertEqual(fdtget('s', self.I2C_ALIASES['i2c1'], 'status'),
                             'disabled')
            self.assertEqual(fdtget('s', self.I2C_ALIASES['i2c0'], 'status'),
                             'okay')
            self.assertEqual(fdtget('s', self.I2C_ALIASES['i2c2'], 'status'),
                             'okay')
            # the framebuffer lane is untouched by the alias block
            self.assertEqual(fdtget('s', '/soc/lcdif@02400000', 'compatible'),
                             'fsl,imx28-lcdif')
            self.assertEqual(fdtget('i', '/clocks/lcdif-clock',
                                    'clock-frequency'), '96590000')
            timing = '/soc/lcdif@02400000/panel/display-timings/timing0'
            self.assertEqual(fdtget('i', timing, 'hactive'), '1920')
            self.assertEqual(fdtget('i', timing, 'vactive'), '720')
            self.assertEqual(fdtget('i', timing, 'clock-frequency'), '96583680')
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(sha(dtb), before)


LAUNCHER_SCRIPT = ROOT / 'run-native-qemu.sh'


def clean_env(**extra):
    """No inherited NAC_* lane flags: the launcher must resolve alone."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(('NAC_STOCK_', 'NAC_NATIVE_', 'NAC_INPUT_',
                                'NAC_TCG_'))}
    env.pop('NAC_QEMU_GATE_HELD', None)
    env.pop('NAC_ASSETS', None)
    env.pop('NAC_RT_TB_SIZE', None)
    env.update(extra)
    return env


def resolve_config(*args, **extra_env):
    """`--print-config` (no gate, no asset scan, no boot) as a dict."""
    res = subprocess.run([str(LAUNCHER_SCRIPT), '--print-config', *args],
                         env=clean_env(**extra_env), capture_output=True,
                         text=True, timeout=120)
    if res.returncode != 0:
        raise AssertionError('rc=%s stderr=%s' % (res.returncode, res.stderr))
    line = [l for l in res.stdout.splitlines()
            if l.startswith('NAC_NATIVE_CONFIG ')]
    assert len(line) == 1, res.stdout
    return dict(part.split('=', 1) for part in line[0].split()[1:])


class StockUiErgonomics(unittest.TestCase):
    """W69 P3: the one-command Stock UI (`--stock-ui`) plus --scale/--headless.

    Every check here is offline: `--print-config` resolves the flags and env
    defaults and exits before the gate, the asset scan or any boot. The lane
    invariants that matter are (a) `--stock-ui` = --stock-os with the proven
    Stock-UI lanes armed, (b) an explicit value always wins, (c) every lane
    defaults to the display backend available on its host.
    """

    LAUNCHER = ROOT / 'run-native-qemu.sh'
    clean_env = staticmethod(clean_env)
    config = staticmethod(resolve_config)

    def test_default_display_matches_host_for_every_lane(self):
        # The bare command is the full native NAC (same lane as --stock-ui).
        # --stock-os keeps the historical headless default.
        expected = 'cocoa' if os.uname().sysname == 'Darwin' else 'none'
        self.assertEqual(self.config('--stock-os')['display'], expected)
        if os.uname().sysname == 'Darwin':
            stock_ui_display = 'cocoa'
        elif os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'):
            stock_ui_display = 'sdl'
        else:
            stock_ui_display = 'none'
        self.assertEqual(self.config('--stock-ui')['display'], stock_ui_display)
        # zero flags: the bare command resolves to that same interactive lane
        self.assertEqual(self.config()['display'], stock_ui_display)

    def test_bare_command_is_the_full_native_lane(self):
        """`./run-native-qemu.sh` with no flag and no env var boots everything."""
        cfg = self.config()
        for name, value in (('mode', 'stock'), ('gal_shim', '1'),
                            ('galcore_stub', '1'), ('lvds', '1'),
                            ('input', '1'), ('mt_touch', '1'),
                            ('hmi_apps', '1'), ('vcar', '1'),
                            ('vuc_persist', '1'), ('vuc_inject', '1')):
            self.assertEqual(cfg[name], value, name)
        # and it is exactly the documented --stock-ui lane
        self.assertEqual(cfg, self.config('--stock-ui'))
        # --stock-os stays the minimal lane (no UI/vcar defaults)
        minimal = self.config('--stock-os')
        for name in ('gal_shim', 'galcore_stub', 'lvds', 'input', 'mt_touch',
                     'hmi_apps', 'vcar'):
            self.assertEqual(minimal[name], '0', name)
        # the last lane flag on the command line wins in both directions
        self.assertEqual(self.config('--stock-os', '--stock-ui')['vcar'], '1')
        self.assertEqual(self.config('--stock-ui', '--stock-os')['vcar'], '0')

    def test_stock_ui_packs_the_tcg_watchdog_dropins_by_default(self):
        """TCG is too slow for the stock WatchdogSec; the lane disables it.

        /tmp/nac-headed-gal2d.log (uptime 299s) shows systemd SIGABRT-ing
        HMIInternalApplication-platformwayland (PID 4079) and
        ovip-core-audio-system-adapter.service, then a multi-100 MB core dump
        that blanked the screen and froze the VM. The drop-ins that carry
        WatchdogSec=0 are packed only when NAC_TCG_WATCHDOG=1, so the stock-UI
        lane must arm it with no env var at all.
        """
        self.assertEqual(self.config('--stock-ui')['tcg_watchdog'], '1')
        self.assertEqual(self.config()['tcg_watchdog'], '1')
        # --stock-os keeps the historical stock unit files (no drop-in)
        self.assertEqual(self.config('--stock-os')['tcg_watchdog'], '0')
        # an explicit 0 still opts out, and a bad value is rejected offline
        self.assertEqual(self.config('--stock-ui',
                                     **{'NAC_TCG_WATCHDOG': '0'})['tcg_watchdog'], '0')
        res = subprocess.run([str(self.LAUNCHER), '--stock-ui', '--print-config'],
                             env=self.clean_env(NAC_TCG_WATCHDOG='yes'),
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(res.returncode, 2)
        self.assertIn('NAC_TCG_WATCHDOG must be 0 or 1', res.stderr)

    def test_radio_start_budget_is_opt_in(self):
        """brsCore keeps the shipped 90 s start deadline unless asked for more.

        The shipped brs-amfmcore.service is Type=notify with no
        TimeoutStartSec, so it inherits systemd's 90 s default; under TCG the
        radio core was still activating when that expired and systemd aborted
        it (`operation timed out. Aborting with crashDump.`, Result=timeout).
        The launcher must not widen the deadline behind the operator's back:
        the lane reports an inert default, an explicit 1 opts in, and a bad
        value is rejected before any boot.
        """
        self.assertEqual(self.config('--stock-ui')['radio_budget'], '0')
        self.assertEqual(self.config()['radio_budget'], '0')
        self.assertEqual(self.config('--stock-os')['radio_budget'], '0')
        self.assertEqual(self.config('--stock-ui',
                                     **{'NAC_TCG_RADIO_BUDGET': '1'})['radio_budget'],
                         '1')
        res = subprocess.run([str(self.LAUNCHER), '--stock-ui', '--print-config'],
                             env=self.clean_env(NAC_TCG_RADIO_BUDGET='yes'),
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(res.returncode, 2)
        self.assertIn('NAC_TCG_RADIO_BUDGET must be 0 or 1', res.stderr)

    def test_stock_ui_needs_zero_env_vars(self):
        """`./run-native-qemu.sh --stock-ui` alone is a complete interactive VM."""
        cfg = self.config('--stock-ui')
        self.assertEqual(cfg['hmi_apps'], '1')   # stock HMI app set loads
        self.assertEqual(cfg['vcar'], '1')       # virtual car overlay
        self.assertEqual(cfg['input'], '1')
        # Cocoa runs independently of X11 and Wayland.
        cfg = self.config('--stock-ui', **{'DISPLAY': '', 'WAYLAND_DISPLAY': ''})
        self.assertEqual(cfg['display'], 'cocoa' if os.uname().sysname == 'Darwin' else 'none')
        self.assertEqual(cfg['sdl_video_driver'], '')

    def test_stock_ui_opt_outs_still_win(self):
        cfg = self.config('--stock-ui', **{'NAC_STOCK_HMI_APPS': '0',
                                           'NAC_STOCK_VCAR': '0'})
        self.assertEqual(cfg['hmi_apps'], '0')
        self.assertEqual(cfg['vcar'], '0')
        self.assertEqual(self.config('--stock-ui', '--no-vcar')['vcar'], '0')
        self.assertEqual(self.config('--stock-ui', '--vcar')['vcar'], '1')

    def test_linux_sdl_lane_pins_the_wayland_driver(self):
        """SDL2's x11/XWayland path segfaults on this build; default to wayland."""
        if os.uname().sysname != 'Linux':
            self.skipTest('SDL video driver defaulting is a Linux concern')
        cfg = self.config('--stock-ui', '--display', 'sdl',
                          **{'WAYLAND_DISPLAY': 'wayland-1',
                             'SDL_VIDEODRIVER': ''})
        self.assertEqual(cfg['display'], 'sdl')
        self.assertEqual(cfg['sdl_video_driver'], 'wayland')
        # an explicit driver is never overridden
        cfg = self.config('--stock-ui', '--display', 'sdl',
                          **{'WAYLAND_DISPLAY': 'wayland-1',
                             'SDL_VIDEODRIVER': 'x11'})
        self.assertEqual(cfg['sdl_video_driver'], 'x11')
        # no Wayland session, no invented driver
        cfg = self.config('--stock-ui', '--display', 'sdl',
                          **{'WAYLAND_DISPLAY': '', 'SDL_VIDEODRIVER': ''})
        self.assertEqual(cfg['sdl_video_driver'], '')
        # headless never touches SDL
        cfg = self.config('--stock-ui', '--headless',
                          **{'WAYLAND_DISPLAY': 'wayland-1',
                             'SDL_VIDEODRIVER': ''})
        self.assertEqual(cfg['display'], 'none')
        self.assertEqual(cfg['sdl_video_driver'], '')

    def test_native_stock_smp_keeps_default_and_honors_request(self):
        self.assertEqual(self.config('--stock-os', NAC_RT_SMP='')['smp'], '4')
        self.assertEqual(self.config('--stock-os', NAC_RT_SMP='1')['smp'], '1')
        result = subprocess.run(
            [str(self.LAUNCHER), '--stock-os', '--print-config'],
            env=self.clean_env(NAC_RT_SMP='5'), capture_output=True, text=True,
            timeout=120)
        self.assertEqual(result.returncode, 2)
        self.assertIn('NAC_RT_SMP must be 1, 2, 3 or 4', result.stderr)

    def test_native_tcg_keeps_mttcg_and_default_tb(self):
        """MTTCG stays thread=multi; tb-size is opt-in after the 2026-11-28 audit."""
        cfg = self.config('--stock-os')
        self.assertEqual(cfg['smp'], '4')
        self.assertEqual(cfg['tb_size'], 'default')
        cfg = self.config('--stock-os', NAC_RT_TB_SIZE='512')
        self.assertEqual(cfg['tb_size'], '512')
        result = subprocess.run(
            [str(self.LAUNCHER), '--stock-os', '--print-config'],
            env=self.clean_env(NAC_RT_TB_SIZE='0'), capture_output=True, text=True,
            timeout=120)
        self.assertEqual(result.returncode, 2)
        self.assertIn('NAC_RT_TB_SIZE must be an integer MiB value 1..4096',
                      result.stderr)
        launcher = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertIn('accel=tcg,thread=multi', launcher)
        self.assertIn('-accel "$accel"', launcher)

    def test_stock_ui_arms_the_proven_lanes(self):
        cfg = self.config('--stock-ui')
        self.assertEqual(cfg['mode'], 'stock')
        self.assertEqual(cfg['gal_shim'], '1')
        self.assertEqual(cfg['galcore_stub'], '1')
        self.assertEqual(cfg['lvds'], '1')
        self.assertEqual(cfg['input'], '1')
        self.assertEqual(cfg['mt_touch'], '1')
        # and the interactive window, unless the host has no Cocoa backend
        if os.uname().sysname == 'Darwin':
            self.assertEqual(cfg['display'], 'cocoa')
        # the alias resolves identically
        self.assertEqual(self.config('--interactive'), cfg)

    def test_explicit_zero_wins_over_stock_ui(self):
        cfg = self.config('--stock-ui', **{'NAC_STOCK_GAL_SHIM': '0',
                                           'NAC_STOCK_LVDS': '0',
                                           'NAC_STOCK_MT_TOUCH': '0'})
        self.assertEqual(cfg['gal_shim'], '0')
        self.assertEqual(cfg['galcore_stub'], '1')
        self.assertEqual(cfg['lvds'], '0')
        self.assertEqual(cfg['input'], '1')
        self.assertEqual(cfg['mt_touch'], '0')

    def test_stock_ui_rejects_rejected_values_like_stock_os(self):
        res = subprocess.run([str(self.LAUNCHER), '--stock-ui', '--print-config'],
                             env=self.clean_env(NAC_STOCK_GAL_SHIM='2'),
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(res.returncode, 2)
        self.assertIn('NAC_STOCK_GAL_SHIM must be 0 or 1', res.stderr)
        res = subprocess.run([str(self.LAUNCHER), '--stock-ui', '--print-config'],
                             env=self.clean_env(NAC_STOCK_MT_TOUCH='1',
                                                NAC_STOCK_INPUT='0'),
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(res.returncode, 2)
        self.assertIn('requires NAC_STOCK_INPUT=1', res.stderr)

    def test_headless_and_display_none_keep_the_clean_fallback(self):
        for args, env in ((('--stock-ui', '--headless'), {}),
                          (('--stock-ui', '--display', 'none'), {}),
                          (('--stock-ui', '--display=none'), {}),
                          (('--stock-ui',), {'NAC_NATIVE_DISPLAY': 'none'})):
            cfg = self.config(*args, **env)
            self.assertEqual(cfg['display'], 'none', (args, env))
            self.assertEqual(cfg['gal_shim'], '1', (args, env))
        # an explicit --display wins over the env var
        cfg = self.config('--stock-ui', '--display', 'cocoa',
                          **{'NAC_NATIVE_DISPLAY': 'none'})
        self.assertTrue(cfg['display'].startswith('cocoa'), cfg)

    def test_scale_and_zoom_to_fit(self):
        """1:1 pixels keep the plain `-display cocoa` argv (no regression)."""
        if os.uname().sysname != 'Darwin':
            self.skipTest('Cocoa backend is macOS-only')
        self.assertEqual(self.config('--stock-ui')['display'], 'cocoa')
        self.assertEqual(self.config('--stock-ui', '--scale', '1')['display'],
                         'cocoa')
        cfg = self.config('--stock-ui', '--scale', '2')
        self.assertEqual(cfg['display'], 'cocoa,zoom-to-fit=on')
        self.assertEqual(cfg['scale'], '2')
        self.assertEqual(self.config('--stock-ui', '--scale=2')['display'],
                         'cocoa,zoom-to-fit=on')
        # explicit zoom control, including turning it back off
        self.assertEqual(self.config('--stock-ui', '--zoom-to-fit')['display'],
                         'cocoa,zoom-to-fit=on')
        # an explicit request is spelled out, even when it turns it back off
        self.assertEqual(self.config('--stock-ui', '--scale', '2',
                                     '--no-zoom-to-fit')['display'],
                         'cocoa,zoom-to-fit=off')
        self.assertEqual(self.config('--stock-ui',
                                     '--no-zoom-to-fit')['display'],
                         'cocoa,zoom-to-fit=off')
        # headless: nothing to scale, no suboption is invented
        self.assertEqual(self.config('--stock-ui', '--scale', '2',
                                     '--headless')['display'], 'none')

    def test_sdl_scale_sets_fullscreen_and_keeps_the_backend_name(self):
        cfg = self.config('--stock-ui', '--display', 'sdl', '--scale', '2')
        self.assertEqual(cfg['display'], 'sdl')
        self.assertEqual(cfg['scale'], '2')
        self.assertEqual(cfg['fullscreen'], '1')
        self.assertEqual(self.config('--stock-ui', '--display', 'sdl',
                                     '--zoom-to-fit')['fullscreen'], '1')
        self.assertEqual(self.config('--stock-ui', '--display', 'sdl',
                                     '--scale', '2',
                                     '--no-zoom-to-fit')['fullscreen'], '0')

    def test_bad_scale_is_rejected(self):
        for value in ('0', 'x', '', '-1'):
            res = subprocess.run([str(self.LAUNCHER), '--scale', value,
                                  '--print-config'],
                                 env=self.clean_env(),
                                 capture_output=True, text=True, timeout=120)
            self.assertEqual(res.returncode, 2, (value, res.stdout, res.stderr))
            self.assertIn('--scale', res.stderr)

    def test_help_documents_the_one_command(self):
        res = subprocess.run([str(self.LAUNCHER), '--help'],
                             env=self.clean_env(), capture_output=True,
                             text=True, timeout=120)
        self.assertEqual(res.returncode, 0, res.stderr)
        for token in ('sh tools/qemu_gate.sh ./run-native-qemu.sh --full',
                      '--full', '--stock-ui', '--scale', '--headless',
                      '--print-config', '--radio-mock', '--audio-live',
                      '--usb-mp3', '--nav-map', '--savevm', '--loadvm',
                      'Cocoa', 'SDL2', 'PSA.NKS', 'NAC_ASSETS',
                      'e2fsprogs', 'libsdl2-dev', 'libpulse-dev',
                      'nac_quick_buttons.py', '/usr/bin/python3',
                      'python3-tk', 'NAC_STOCK_VUC_PERSIST',
                      'vehicle_tested=false', 'installable=false',
                      'installability_verified=false'):
            self.assertIn(token, res.stdout)

    def test_readme_documents_full_on_cocoa_and_sdl(self):
        readme = (ROOT / 'README.md').read_text()
        for token in ('./run-native-qemu.sh --full',
                      'Cocoa on macOS and SDL2',
                      '--audio-live', '--usb-mp3', '--nav-map',
                      '--savevm', '--loadvm', '--scale 2',
                      'PSA.NKS', 'NAC_ASSETS', 'e2fsprogs',
                      'libsdl2-dev', 'libpulse-dev',
                      '/usr/bin/python3 tools/nac_quick_buttons.py',
                      'python3-tk',
                      'vehicle_tested=false', 'installable=false',
                      'installability_verified=false'):
            self.assertIn(token, readme)

    def test_missing_assets_and_qemu_name_the_fix(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp) / 'empty-assets'
            assets.mkdir()
            res = subprocess.run(
                [str(self.LAUNCHER), '--prepare-only'],
                env=self.clean_env(NAC_ASSETS=str(assets)),
                capture_output=True, text=True, timeout=120)
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn('missing', res.stderr)
            self.assertIn('NAC_ASSETS', res.stderr)
            self.assertIn(str(assets), res.stderr)

            img = assets / 'firmware/w4-44.07.33.32/emulator/images'
            img.mkdir(parents=True)
            for name in ('board-rt.dtb', 'zImage', 'rootfs-sd.img'):
                (img / name).write_bytes(b'nac-offline-stub')
            initrd = assets / 'emulator-rt/images'
            initrd.mkdir(parents=True)
            (initrd / 'rt-stock-full.cpio.gz').write_bytes(b'nac-offline-stub')
            missing_qemu = Path(tmp) / 'no-qemu-system-arm'
            res = subprocess.run(
                [str(self.LAUNCHER), '--prepare-only'],
                env=self.clean_env(NAC_ASSETS=str(assets),
                                   NAC_QEMU=str(missing_qemu)),
                capture_output=True, text=True, timeout=120)
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn(str(missing_qemu), res.stderr)
            self.assertIn('build_qemu_native.sh', res.stderr)
            self.assertIn('NAC_QEMU', res.stderr)

    def test_launcher_names_sdl_pulse_and_e2fs_fixes(self):
        script = self.LAUNCHER.read_text()
        for token in ('this QEMU has no SDL2 display backend',
                      'libsdl2-dev',
                      '--audio-live needs the PulseAudio audiodev',
                      'libpulse-dev',
                      'brew install e2fsprogs',
                      'apt install e2fsprogs',
                      '/opt/homebrew/opt/e2fsprogs/sbin'):
            self.assertIn(token, script)

    def test_unknown_argument_still_fails_closed(self):
        res = subprocess.run([str(self.LAUNCHER), '--stock-ui', '--bogus'],
                             env=self.clean_env(), capture_output=True,
                             text=True, timeout=120)
        self.assertEqual(res.returncode, 2)
        self.assertIn('unknown argument', res.stderr)


class VucPersistHook(unittest.TestCase):
    """Lane 3 seam: NAC_STOCK_VUC_PERSIST is inert by default and fails closed.

    The launcher owns the seam only (tools/native_vuc_persist_hook.sh belongs to
    Lane 3), so these tests use NAC_STOCK_VUC_HOOK to exercise the contract
    without shipping anyone else's file.
    """

    LAUNCHER = LAUNCHER_SCRIPT
    HOOK_LINE = 'NAC_STOCK_VUC_PERSIST hook='
    clean_env = staticmethod(clean_env)
    resolve_config = staticmethod(resolve_config)

    def run_launcher(self, *args, **extra_env):
        return subprocess.run([str(self.LAUNCHER), *args],
                              env=self.clean_env(**extra_env),
                              capture_output=True, text=True, timeout=300)

    def test_default_is_the_disposable_persist_medium(self):
        # Since the 1:1 /dev/persist lane, every stock boot gets the medium so
        # the shipped Data-mnt-wt.mount has something to mount; an explicit
        # NAC_STOCK_VUC_PERSIST=0 still disables it. The bare command is the
        # full stock lane, so it arms it too.
        self.assertEqual(resolve_config('--stock-ui')['vuc_persist'], '1')
        self.assertEqual(resolve_config('--vcar')['vuc_persist'], '1')
        self.assertEqual(resolve_config()['vuc_persist'], '1')
        self.assertEqual(
            resolve_config('--stock-ui', NAC_STOCK_VUC_PERSIST='0')
            ['vuc_persist'], '0')
        self.assertEqual(
            resolve_config(NAC_STOCK_VUC_PERSIST='0')['vuc_persist'], '0')
        script = self.LAUNCHER.read_text()
        self.assertIn('vuc_persist=${NAC_STOCK_VUC_PERSIST:-0}', script)
        # nothing is sourced and no argv is invented on the default path
        self.assertIn('if [ "$vuc_persist" = 1 ]; then', script)
        self.assertIn('if [ -n "${vuc_qemu_args:-}" ]; then', script)
        self.assertEqual(script.count('-drive '), 1)

    def test_strict_grammar(self):
        res = self.run_launcher('--stock-ui', '--print-config',
                                NAC_STOCK_VUC_PERSIST='2')
        self.assertEqual(res.returncode, 2)
        self.assertIn('NAC_STOCK_VUC_PERSIST must be 0 or 1', res.stderr)
        # The bare command is a stock lane, so an explicit 1 is accepted there
        # (it is the resolved default anyway).
        self.assertEqual(resolve_config(NAC_STOCK_VUC_PERSIST='1')
                         ['vuc_persist'], '1')
        # The stock-lane gate stays in the launcher as defence in depth: an
        # overlay can never be armed on a lane that is not the stock OS.
        self.assertIn('NAC_STOCK_VUC_PERSIST=1 requires --stock-os',
                      self.LAUNCHER.read_text())

    def test_missing_hook_fails_clearly(self):
        missing = Path(tempfile.mkdtemp()) / 'no-such-hook.sh'
        res = self.run_launcher('--stock-os', '--print-config',
                                NAC_STOCK_VUC_PERSIST='1',
                                NAC_STOCK_VUC_HOOK=str(missing))
        self.assertEqual(res.returncode, 2)
        self.assertIn('NAC_STOCK_VUC_PERSIST=1 requires', res.stderr)
        self.assertIn('no-such-hook.sh', res.stderr)
        self.assertIn('vuc_cpio', res.stderr)
        shutil.rmtree(missing.parent, ignore_errors=True)

    def test_hook_is_sourced_only_in_the_stock_lane(self):
        assets = self._assets()
        if not assets or not shutil.which('dtc') or not shutil.which('cpio'):
            self.skipTest('requires local board assets, dtc and cpio')
        tmp = Path(tempfile.mkdtemp())
        try:
            # A hook that hands the launcher an extra initramfs member: the
            # printed line proves the value came from the sourced hook.
            member = tmp / 'vuc.cpio.gz'
            src = tmp / 'member.txt'
            src.write_text('nac-vuc-hook-probe\n')
            subprocess.run(['/bin/sh', '-c',
                            'printf "member.txt\\n" | cpio -o -H newc --quiet '
                            '| gzip -c > "$1"', 'sh', str(member)],
                           cwd=tmp, check=True, capture_output=True)
            hook = tmp / 'hook.sh'
            hook.write_text('vuc_cpio=%s\nvuc_qemu_args=""\n' % member)
            res = self.run_launcher('--stock-os', '--prepare-only',
                                    NAC_ASSETS=str(assets),
                                    NAC_STOCK_VUC_PERSIST='1',
                                    NAC_STOCK_VUC_HOOK=str(hook))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn(self.HOOK_LINE, res.stdout)
            self.assertIn(str(hook), res.stdout)
            self.assertIn(str(member), res.stdout)
            # explicit opt-out suppresses even a supplied hook
            res = self.run_launcher('--stock-os', '--prepare-only',
                                    NAC_ASSETS=str(assets), NAC_STOCK_VUC_PERSIST="0",
                                    NAC_STOCK_VUC_HOOK=str(hook))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn(self.HOOK_LINE, res.stdout)
            self.assertNotIn('--stock-ui', res.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_gal2d_toggle_in_config_and_launcher(self):
        # Default is NAC_GAL2D=1 (gal2d=1 in resolved config).
        res = self.run_launcher('--stock-ui', '--print-config')
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('gal2d=1', res.stdout)

        # NAC_GAL2D=0 disables the preload and logs gal2d=0.
        res = self.run_launcher('--stock-ui', '--print-config', NAC_GAL2D='0')
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('gal2d=0', res.stdout)

        # Non-0/1 values fail closed before booting.
        res = self.run_launcher('--stock-ui', '--print-config', NAC_GAL2D='2')
        self.assertEqual(res.returncode, 2)
        self.assertIn('NAC_GAL2D must be 0 or 1', res.stderr)

        # Launcher only appends --gal2d-map when gal2d=1.
        launcher = (Path(__file__).resolve().parents[1]
                    / 'run-native-qemu.sh').read_text()
        self.assertIn('if [ "$gal2d" = 1 ]; then', launcher)
        self.assertIn('gal2d_map_arg="--gal2d-map $tmp/gal/libNacGal2dMap.so"',
                      launcher)
        self.assertIn('qemu_needs_gal2d_marker', launcher)

    def _assets(self):
        for cand in (Path.cwd(), Path.home() / 'Documents/peugeot'):
            if ((cand / 'emulator-rt/images/rt-stock-full.cpio.gz').is_file()
                    and (cand / 'firmware/w4-44.07.33.32/emulator/images/'
                         'board-rt.dtb').is_file()
                    and (cand / 'tools/zig/zig').is_file()):
                return cand
        return None


if __name__ == '__main__':
    unittest.main()
