#!/usr/bin/env python3
"""Offline regression tests for W63 stock-Wayland centre carousel & statusline readiness.

Verifies the virtualization-boundary drop-ins and PCL DateTimeDisp marker
staged by `emulator-rt/guest/stock-overlay/stage.sh` when `NAC_STOCK_GAL_SHIM=1`
(`with-gal-shim` present). Offline only — no QEMU, no firmware bytes touched.
vehicle_tested=false, installable=false, installability_verified=false.
"""
from __future__ import annotations

import os
import tempfile
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE_SH = ROOT / 'emulator-rt/guest/stock-overlay/stage.sh'
BUILD_GAL_SHIM = ROOT / 'tools/build_gal_shim_overlay.py'


class StockWaylandCarouselStaging(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.stage_text = STAGE_SH.read_text(encoding='utf-8')

    def test_stage_sh_posix_syntax_and_initramfs_busybox_rules(self) -> None:
        res = subprocess.run(['sh', '-n', str(STAGE_SH)], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        # Firmware initramfs ash has no arithmetic expansion $(( )) in executable lines.
        non_comment = '\n'.join(
            line for line in self.stage_text.splitlines()
            if not line.lstrip().startswith('#')
        )
        self.assertNotIn('$((', non_comment)

    def test_stock_wayland_dropins_present_and_preserve_stock_execstart(self) -> None:
        units = (
            'ovip-sys-hmi-uifwkmasterprocess.service.d/zz-nac-stock-wayland.conf',
            'ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-stock-wayland.conf',
            'ovip-sys-hmi-systemapp.service.d/zz-nac-stock-wayland.conf',
            'ovip-sys-hmi-uifwksurfacemanager.service.d/zz-nac-stock-wayland.conf',
        )
        for rel in units:
            pattern = (
                r'\$BB cat <<\'EOF\' > /run/nac-etc-systemd/'
                + re.escape(rel)
                + r'\n(.*?)\nEOF'
            )
            m = re.search(pattern, self.stage_text, re.S)
            self.assertIsNotNone(m, f'missing drop-in heredoc for {rel}')
            body = m.group(1)
            # Never override ExecStart or -platform in stock-wayland mode.
            # ExecStartPre/ExecStartPost hooks are additive and allowed.
            self.assertFalse(
                [line for line in body.splitlines()
                 if line.strip().startswith('ExecStart=')],
                f'{rel} must not override ExecStart')
            self.assertNotIn('offscreen', body, f'{rel} must not force offscreen')
            self.assertIn('Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1', body)
            self.assertIn('Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket', body)
            self.assertIn('Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket', body)
            if 'uifwkmasterprocess' in rel or 'uifwkappprocess' in rel:
                # Watchdog/start budgets live in zz-z-nac-stock-tcg.conf, which
                # sorts after zz-tcg.conf. The wayland drop-in only restores
                # ordering, QML import path and bus addresses.
                tcg = re.search(
                    r'for unit in wayland ovip-core-ssw-display-manager '
                    r'node-health-monitor \\\n'
                    r'\s+ovip-sys-hmi-uifwkmasterprocess ovip-sys-hmi-uifwkappprocess \\\n'
                    r'.*?WatchdogSec=1800s\nTimeoutStartSec=900',
                    self.stage_text, re.S)
                self.assertIsNotNone(tcg, 'missing TCG watchdog loop for master/appprocess')
                self.assertNotIn('WatchdogSec=', body)
            else:
                self.assertIn('WatchdogSec=1800s', body)

    def test_stock_wayland_dropin_count_matches_stage_marker(self) -> None:
        self.assertIn(
            'echo "NAC_FULLOS_STAGE_STOCK_WAYLAND dropins=22"',
            self.stage_text)
        begin = self.stage_text.index("        $BB mkdir -p", self.stage_text.index(
            "# Restore only the non-display"))
        end = self.stage_text.index("\nNAC_STAGE_STOCK_DROPINS", begin)
        script = self.stage_text[begin:end] + "\nNAC_STAGE_STOCK_DROPINS\n"
        script = script.replace("/run/nac-etc-systemd/", "./units/")
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["sh", "-ec", script], cwd=tmp, check=True,
                           capture_output=True)
            dropins = sorted(Path(tmp).glob("units/*.d/*.conf"))
            self.assertEqual(
                len(dropins), 22,
                "staged drop-ins: " + ", ".join(
                    str(p.relative_to(tmp)) for p in dropins))

    def test_master_before_hmi_and_datetimedisp_ordering(self) -> None:
        self.assertIn('nac-datetimedisp.service', self.stage_text)
        m_app = re.search(
            r'ovip-sys-hmi-uifwkappprocess\.service\.d/zz-nac-stock-wayland\.conf\n(.*?)\nEOF',
            self.stage_text,
            re.S,
        )
        self.assertIsNotNone(m_app)
        app_body = m_app.group(1)
        self.assertIn('ovip-sys-hmi-uifwkmasterprocess.service', app_body)
        self.assertIn('ovip-core-audio-system-adapter.service', app_body)
        self.assertIn('wayland.service', app_body)
        self.assertIn('ovip-core-ssw-carinfo.service', app_body)

    def test_audio_adapter_and_radio_get_tcg_budgets(self) -> None:
        # The stock AudioSystemAdapter unit has Type=notify + WatchdogSec=30.
        # Under TCG systemd aborted it (`watchdog timeout!`, status=6/ABRT)
        # every ~60 s, dropping the AudioConfig provider the HMI calls
        # synchronously. Its drop-in must carry the TCG watchdog/timeout budget.
        m = re.search(
            r'ovip-core-audio-system-adapter\.service\.d/zz-nac-stock-audio\.conf\n'
            r'(.*?)\nEOF', self.stage_text, re.S)
        self.assertIsNotNone(m, 'missing stock audio adapter drop-in')
        audio = m.group(1)
        self.assertIn('[Service]', audio)
        self.assertIn('WatchdogSec=0', audio)
        self.assertIn('TimeoutStartSec=900', audio)
        self.assertIn('TimeoutStopSec=600s', audio)
        self.assertNotIn('ExecStart=', audio)

        # brs-amfmcore.service is Type=notify with no TimeoutStartSec, so it
        # inherits systemd's 90 s default and timed out under TCG. Move only
        # the start deadline; the stock unit arms no watchdog.
        m = re.search(
            r'brs-amfmcore\.service\.d/zz-nac-stock-radio\.conf\n'
            r'(.*?)\nEOF', self.stage_text, re.S)
        self.assertIsNotNone(m, 'missing brs-amfmcore start-budget drop-in')
        radio = m.group(1)
        self.assertIn('[Service]', radio)
        self.assertIn('TimeoutStartSec=600s', radio)
        self.assertNotIn('WatchdogSec', radio)
        self.assertNotIn('ExecStart=', radio)
        self.assertIn('/run/nac-etc-systemd/brs-amfmcore.service.d \\\n',
                      self.stage_text)

        # pulseaudio.service is Type=notify with no TimeoutStartSec, so it
        # inherits systemd's 90 s default and timed out under TCG. Move only
        # the start deadline; the stock unit arms no watchdog.
        m = re.search(
            r'pulseaudio\.service\.d/zz-nac-stock-pulse\.conf\n'
            r'(.*?)\nEOF', self.stage_text, re.S)
        self.assertIsNotNone(m, 'missing pulseaudio start-budget drop-in')
        pulse = m.group(1)
        self.assertIn('[Service]', pulse)
        self.assertIn('TimeoutStartSec=300', pulse)
        self.assertNotIn('WatchdogSec', pulse)
        self.assertNotIn('ExecStart=', pulse)
        self.assertIn('/run/nac-etc-systemd/pulseaudio.service.d \\\n',
                      self.stage_text)

    def test_broker_stock_carousel_home_trigger_uses_stock_dbus_methods(self) -> None:
        m = re.search(
            r'nac-broker\.service\.d/zz-nac-stock-carousel\.conf\n(.*?)\nEOF',
            self.stage_text,
            re.S,
        )
        self.assertIsNotNone(m, 'missing nac-broker stock carousel drop-in')
        body = m.group(1)
        self.assertIn('ExecStartPost=/bin/sh /run/nac-full/stock-home.sh', body)
        self.assertIn('After=nac-vuc-key.service', self.stage_text)
        self.assertIn('ConditionPathExists=!/dev/vuc_key', self.stage_text)
        self.assertIn('exec 9<>/dev/vuc_key', self.stage_text)
        home = (STAGE_SH.parent / 'stock-home.sh').read_text()
        self.assertIn('Environment=NAC_STOCK_FOREGROUND=1', body)
        self.assertNotIn('sltLUCEnable', home)
        self.assertIn('nsm_read GetSessionState string:HmiSessionState int32:1', home)
        self.assertIn('sltSetFirstTimeRunupIsDone|V:s:HMIInternalApplication', home)
        self.assertNotIn('sltForceInputNotification', home)
        self.assertIn('/tmp/nac/services.d/libNacShmShow.so', home)
        self.assertIn('NAC_SHMSHOW_NAME=HMI_2115', home)
        self.assertIn('NAC_SHMSHOW_ACTION=show', home)

    def test_native_registration_and_settings_activation(self):
        broker = (STAGE_SH.parent / 'broker.sh').read_text()
        block = broker[broker.index('session_target=$IDEST'):broker.index('# Genuine WHD')]
        settings = broker.index('# Settings is also')
        self.assertLess(broker.index('broker_call sltAddStatusLineGroup'), settings)
        block += broker[settings:broker.index('echo "NAC_FULLOS_HMIAFKW_FINAL"')]
        script = """
APP=HMIInternalApplication
IDEST=legacy
DEST=master
refresh_bus_names() { :; }
clear_bus_names() { :; }
owned() {
    case "$1" in
        master|legacy) [ "$STATE" != missing ] ;;
        com.ovip.interHMI.Communication.SettingsHMI) [ "$STATE" = ready ] ;;
        *) exit 2 ;;
    esac
}
stock_hmi_responsive() {
    [ "$STATE" != missing ] && [ "$STATE" != unresponsive_hmi ]
}
systemctl() {
    echo "$*"
    case "$STATE" in
        failure) return 1 ;;
        launch) STATE=ready ;;
    esac
}
stock_hmi_responsive() { return 0; }
sleep() { :; }
broker_call() { echo "$*"; }
# The slice below starts at the Settings block, so the real gate (defined at
# the top of broker.sh) is out of scope here; this test is about the Settings
# prestart states, not about the responsiveness probe.
stock_hmi_responsive() { return 0; }
""" + block.replace('/usr/bin/dbus-send', 'true')

        def run(mode, state='launch', settings_start='0'):
            return subprocess.check_output(
                ['sh', '-c', script], text=True,
                env=dict(os.environ, NAC_STOCK_FOREGROUND=mode,
                         NAC_STOCK_SETTINGS_START=settings_start,
                         STATE=state)).splitlines()

        client = 'V:s:HMIInternalApplication'
        common = [f'allocateBroker {client}',
                  f'sltStartSession {client} s:HmiSessionState s:legacy b:1',
                  f'sltInitializationDone {client}', f'setHMIInternalAppId {client}']
        self.assertEqual(run('0'), common)
        common[1] = common[1].replace('legacy', 'HmiSessionState')
        start = '--no-block start ovip-sys-hmi-settings.service'
        luc = 'NAC_STOCK_WAYLAND_LUC_ENABLE=1'
        self.assertEqual(run('1', 'launch', '0'), common + [
            luc, f'sltAlive {client} s:HmiSessionState',
            f'sltMainScreenActive {client} s:HmiSessionState',
            'NAC_STOCK_SETTINGS=skipped'])
        for state, expected in {
            'ready': ['NAC_STOCK_SETTINGS=already_owned'],
            'missing': ['NAC_STOCK_SETTINGS=missing_hmi'],
            'failure': [start, 'NAC_STOCK_SETTINGS=start_failed'],
            'launch': [start, 'NAC_STOCK_SETTINGS=queued owner=1 waits=0'],
            'timeout': [start, 'NAC_STOCK_SETTINGS=queued owner=0 waits=90'],
        }.items():
            with self.subTest(state=state):
                self.assertEqual(run('1', state, '1'), common + [
                    luc, f'sltAlive {client} s:HmiSessionState',
                    f'sltMainScreenActive {client} s:HmiSessionState'] + expected)
        self.assertNotIn('NAC_MOCK_BROKER=0', self.stage_text)

    def test_stock_node_drive_requires_success_and_readback(self):
        home = (STAGE_SH.parent / 'stock-home.sh').read_text()
        block = home[home.index('nsm_read()'):home.index('sample_runup before')]
        script = """
sleep() { :; }
bus() {
    echo 'method return sender=:1.7 reply_serial=2'
    case "$6" in
        *.GetApplicationMode) echo 'int32 0'; echo "int32 $(cat appmode)" ;;
        *.GetNodeState) echo "int32 $(cat state)"; echo "int32 $STATUS" ;;
        *.GetSessionState) echo 'int32 3'; echo 'int32 1' ;;
        *.SetApplicationMode)
            case "$MODE" in
                reject_appmode) echo 'int32 4'; return ;;
                stale_appmode) ;;
                *) echo "${7#int32:}" > appmode ;;
            esac
            echo 'int32 1' ;;
        *.SetNodeState)
            case "$MODE" in
                reject) echo 'int32 4'; return ;;
                timeout) return 1 ;;
                stalled) ;;
                *) echo "${7#int32:}" > state ;;
            esac
            echo 'int32 1' ;;
        *) exit 2 ;;
    esac
}
""" + block.replace('/usr/bin/dbus-send', 'bus')

        def run(node=2, mode='ok', status=1, app_mode=4, advance='1'):
            with tempfile.TemporaryDirectory() as tmp:
                Path(tmp, 'state').write_text(str(node))
                Path(tmp, 'appmode').write_text(str(app_mode))
                return subprocess.check_output(
                    ['sh', '-c', script], text=True, cwd=tmp, timeout=5,
                    env=dict(os.environ, MODE=mode, STATUS=str(status),
                             NAC_STOCK_NSM_ADVANCE=advance))

        skipped = run(advance='0')
        self.assertIn('method=GetApplicationMode', skipped)
        self.assertIn('method=GetNodeState', skipped)
        self.assertIn('NAC_STOCK_NSM_ADVANCE=skipped', skipped)
        self.assertNotIn('method=Set', skipped)

        out = run()
        self.assertEqual(re.findall(r'method=(Set\w+) value=(\d)', out),
                         [('SetNodeState', '3'), ('SetNodeState', '4'),
                          ('SetNodeState', '5')])
        self.assertIn('method=GetApplicationMode', out)
        self.assertLess(out.index('method=GetApplicationMode'),
                        out.index('method=GetNodeState'))
        self.assertIn('NAC_STOCK_NSM_FULLY_OPERATIONAL=1', out)
        set_lines = [line for line in out.splitlines()
                     if 'NAC_STOCK_NSM method=SetNodeState' in line]
        self.assertEqual(len(set_lines), 3)
        self.assertTrue(all('reply=' in line and 'int32 1' in line
                            for line in set_lines))
        for out in (run(5), run(6), run(status=4)):
            self.assertNotIn('method=Set', out)
        out = run(app_mode=3)
        self.assertEqual(re.findall(r'method=(Set\w+) value=(\d)', out),
                         [('SetApplicationMode', '4'), ('SetNodeState', '3'),
                          ('SetNodeState', '4'), ('SetNodeState', '5')])
        self.assertIn('NAC_STOCK_NSM_FULLY_OPERATIONAL=1', out)
        out = run(mode='reject_appmode', app_mode=3)
        self.assertIn('SetApplicationMode value=4', out)
        self.assertNotIn('SetNodeState value=3', out)
        out = run(mode='stale_appmode', app_mode=3)
        self.assertIn('NAC_STOCK_NSM_STOP=application_mode_changed', out)
        self.assertNotIn('SetNodeState value=3', out)
        for mode in ('reject', 'timeout', 'stalled'):
            out = run(mode=mode)
            self.assertNotIn('SetNodeState value=4', out)
            self.assertNotIn('FULLY_OPERATIONAL=1', out)
            self.assertIn('string:HmiSessionState', out)

    def test_vehicle_frame_requires_master_and_positive_reply(self):
        home = (STAGE_SH.parent / 'stock-home.sh').read_text()
        subprocess.run(['sh', '-n'], input=home, text=True, check=True)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            node = root / 'vuc_key'
            os.mkfifo(node)
            proc = root / '123'
            (proc / 'fd').mkdir(parents=True)
            (proc / 'comm').write_text('UIFwkMasterProc\n')
            script = home.split('nsm_read()')[0].replace(
                '/proc/', tmp + '/').replace('/dev/vuc_key', str(node))
            script = script.replace('/bin/busybox true', 'echo "$REPLY"') + '\npress_home\n'
            fd = os.open(node, os.O_RDWR | os.O_NONBLOCK)
            try:
                def run(reply):
                    return subprocess.check_output(
                        ['sh', '-c', script], text=True, timeout=3,
                        env=dict(os.environ, REPLY=reply))
                self.assertIn('no_master_fifo', run('REPLY ok type=2'))
                (proc / 'fd/4').symlink_to(node)
                self.assertNotIn('HOME_WRITE', run('REPLY error=timeout'))
                self.assertIn('HOME_WRITE=0f01240501', run('REPLY ok type=2'))
                self.assertEqual(os.read(fd, 32), bytes.fromhex('0f01240501'))
            finally:
                os.close(fd)

    def test_runup_marker_is_observed_without_gating_home(self):
        home = (STAGE_SH.parent / 'stock-home.sh').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / 'runup'
            script = home.split('nsm_read()')[0].replace(
                '/tmp/uifwk.internalapp.runup_complete', str(marker))
            script += '\nsample_runup before\n'
            def run():
                return subprocess.check_output(['sh', '-c', script], text=True, timeout=2)
            self.assertIn('RUNUP_MARKER=absent phase=before', run())
            self.assertFalse(marker.exists())
            marker.touch()
            self.assertIn('RUNUP_MARKER=present phase=before', run())
        self.assertNotIn('wait_runup', home)
        self.assertLess(home.index('sample_runup before'), home.index('\npress_home\n'))
        self.assertLess(home.index('\npress_home\n'), home.index('sample_runup after'))
        self.assertIn('NAC_SHMSHOW_WAIT_SECS=0', home)

    def test_home_skip_knob_exits_before_any_vuc_write(self):
        home = STAGE_SH.parent / 'stock-home.sh'
        out = subprocess.check_output(
            ['sh', str(home)], text=True, timeout=5,
            env=dict(os.environ, NAC_STOCK_HOME_SKIP='1'))
        self.assertIn('NAC_STOCK_HOME_SKIP=env', out)
        self.assertNotIn('NAC_STOCK_HOME_WRITE', out)

    def test_stock_net_wait_uses_screen_key_without_claiming_runup(self):
        g = STAGE_SH.parent
        def block(path):
            return path.read_text().split('# Stock Wayland has no diagnostic')[1].split(
                '\n', 1)[1].split('\n\n', 1)[0]
        code = block(g / 'scripts/mocks/40-nav-internet.sh')
        self.assertEqual(code, block(g.parent / 'services.d/40-nav-internet.sh'))
        with tempfile.TemporaryDirectory() as tmp:
            hook = (g / 'scripts/mocks/40-nav-internet.sh').read_text()
            lookup = hook[hook.index('nac_mock_w4_keyfile()'):].split('\n}', 1)[0] + '\n}\n'
            script = (lookup + code).replace('/tmp/', tmp + '/')
            def run(shim=True):
                return subprocess.check_output(['sh', '-c', script], text=True,
                    env=dict(os.environ, TMPDIR=tmp, NAC_MOCK_W4_SHIM_MARKER=(
                        tmp if shim else tmp + '/missing'), NAC_MOCK_NAV_NET_HMI_WAIT='0'))
            self.assertIn('HMI_TIMEOUT wait=0s source=screen_key', run())
            (Path(tmp) / 'qipc_sharedmemory_shmscreensuifwkovip123').touch()
            self.assertIn('KEY_FOUND wait=0s source=screen_key', run())
            self.assertNotIn('HMI_READY', run())
            self.assertIn('HMI_TIMEOUT wait=0s source=egl', run(False))
            (Path(tmp) / 'nac-rt-hmi.log').write_text('NAC_RT_HOOK_eglSwapBuffers')
            self.assertIn('HMI_READY wait=0s source=egl', run(False))

    def test_post_report_monitor_has_no_input_or_framebuffer_writes(self):
        self.assertIn('After=nac-report.service', self.stage_text)
        self.assertIn('stock-home.sh observe', self.stage_text)
        home = (STAGE_SH.parent / 'stock-home.sh').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            fb = Path(tmp)
            (fb / 'pan').write_text('0,720\n')
            script = home.replace('/sys/class/graphics/fb0', tmp).replace(
                '/proc/uptime', str(fb / 'pan')).replace('sleep 1', 'break')
            out = subprocess.check_output(['sh', '-c', script, 'sh', 'observe'],
                                          text=True, timeout=3)
            self.assertIn('pan=0,720 blank=unknown', out)
            self.assertNotIn('HOME', out)
            self.assertEqual((fb / 'pan').read_text(), '0,720\n')

    def test_datetimedisp_marker_enabled_in_stock_gal_mode(self) -> None:
        self.assertIn(': > /run/nac-full/with-datetimedisp', self.stage_text)
        self.assertIn('NAC_FULLOS_STAGE_COMPOSE=stock-wayland gal=1 datetimedisp=1', self.stage_text)

    def test_stage_strips_recovery_onfailure_from_all_hmi_units(self) -> None:
        # regression: /tmp/nac-vuc-sync-probe/boot.log (base 8d11d031)
        #   "...uifwkmasterprocess.service operation timed out..."
        #   "Triggering OnFailure= dependencies of ...systemapp.service."
        #   "Failed to enqueue OnFailure= job: Cannot assign requested address"
        #   "Triggering OnFailure= dependencies of ...uifwkmasterprocess.service."
        # recovery@.service is masked (mask.list), so systemd 204 cannot
        # enqueue recovery@%p:{1,3}.service (-> EADDRNOTAVAIL) for any unit
        # still carrying OnFailure=. stage.sh now filters recovery@ and
        # conn_recovery@ jobs from every RAM unit and drop-in, so master,
        # systemapp and surfacemanager lose theirs too. Execute the actual
        # filter text against fake RAM unit copies.
        units = (
            'ovip-sys-hmi-uifwkmasterprocess.service',
            'ovip-sys-hmi-uifwkappprocess.service',
            'ovip-sys-hmi-systemapp.service',
            'ovip-sys-hmi-uifwksurfacemanager.service',
            'ovip-sys-media-app.service',
        )
        mask = (STAGE_SH.parent / 'mask.list').read_text()
        self.assertIn('\nrecovery@.service\n', '\n' + mask)
        start = self.stage_text.index(
            '    # Promote lower-priority stock definitions')
        end = self.stage_text.index(
            '    echo "NAC_FULLOS_STAGE_RECOVERY filtered=1"', start)
        end = self.stage_text.index('\n', end) + 1
        block = self.stage_text[start:end]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ram = root / 'ram'
            ram.mkdir()
            for unit in units:
                (ram / unit).write_text(
                    '[Unit]\nDescription="x"\n'
                    'OnFailure=recovery@%p:3.service keep.service\n'
                    'After=wayland.service\n'
                    '[Service]\nExecStart=/usr/bin/true\n')
            dropin = ram / (units[0] + '.d')
            dropin.mkdir()
            (dropin / '99-test.conf').write_text(
                '[Unit]\nOnFailure=conn_recovery@%p:1.service keep2.service\n')
            # one listed unit absent from the RAM tree: filter must skip it
            (ram / units[-1]).unlink()
            (root / 'vendor-us').mkdir()
            (root / 'vendor-lib').mkdir()
            script = (block.replace('$BB ', '')
                      .replace('/run/nac-etc-systemd', str(ram))
                      .replace('/mnt/root/usr/lib/systemd/system '
                               '/mnt/root/lib/systemd/system',
                               f'{root}/vendor-us {root}/vendor-lib'))
            out = subprocess.check_output(
                ['sh', '-c', script], text=True, timeout=5)
            self.assertIn('NAC_FULLOS_STAGE_RECOVERY filtered=1', out)
            for unit in units[:-1]:
                body = (ram / unit).read_text()
                self.assertIn('OnFailure=keep.service\n', body, unit)
                self.assertNotIn('recovery@', body, unit)
                self.assertIn('ExecStart=/usr/bin/true\n', body, unit)
            self.assertNotIn('recovery@', (dropin / '99-test.conf').read_text())
            self.assertIn('OnFailure=keep2.service\n',
                          (dropin / '99-test.conf').read_text())
            self.assertFalse((ram / units[-1]).exists())
        # nothing stage.sh itself writes for these units may re-add it
        for unit in units[:4]:
            m = re.search(
                re.escape(unit)
                + r'\.d/zz-nac-stock-wayland\.conf\n(.*?)\nEOF',
                self.stage_text, re.S)
            self.assertIsNotNone(m, unit)
            self.assertNotIn('OnFailure', m.group(1), unit)

    def test_build_gal_shim_overlay_already_refreshes_stage_sh(self) -> None:
        text = BUILD_GAL_SHIM.read_text(encoding='utf-8')
        self.assertIn("('nac-full/stage.sh', 'stage.sh')", text)
        self.assertIn('def refreshed_script_members()', text)

    def test_overlay_merge_copies_files_and_skips_gal_substitutions(self):
        m = re.search(
            r"\$BB sh <<'NAC_STAGE_OVERLAY'\n(.*?)\nNAC_STAGE_OVERLAY\n",
            self.stage_text, re.S)
        self.assertIsNotNone(m, 'missing NAC_STAGE_OVERLAY heredoc')
        block = m.group(1).replace('$BB ', '')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / 'run/systemd/system'
            dst = root / 'nac-etc-systemd'
            (src / 'ovip-sys-hmi-uifwkmasterprocess.service.d').mkdir(parents=True)
            (src / 'ovip-sys-hmi-uifwkmasterprocess.service').write_text('overlay-master\n')
            (src / 'ovip-sys-hmi-uifwkmasterprocess.service.d' /
             'zz-nac-qemu.conf').write_text('skip-me\n')
            (src / 'some-other.service.d').mkdir()
            (src / 'some-other.service.d' / 'zz-nac-stock-wayland.conf').write_text('keep\n')
            (src / 'empty.service.d').mkdir()
            dst.mkdir()
            (dst / 'ovip-sys-hmi-uifwkmasterprocess.service').write_text('stock-master\n')
            (dst / 'ovip-sys-hmi-uifwkmasterprocess.service.d').mkdir()
            script = block.replace('/nac-full/run/systemd/system', str(src)) \
                          .replace('/run/nac-etc-systemd', str(dst))
            env = dict(os.environ, stock_gal='1')
            env.pop('BB', None)
            out = subprocess.check_output(['sh', '-c', script], text=True,
                                          env=env, timeout=30)
            self.assertIn('NAC_FULLOS_STAGE_GAL_SKIP '
                          'file=ovip-sys-hmi-uifwkmasterprocess.service.d/zz-nac-qemu.conf',
                          out)
            self.assertEqual(
                (dst / 'ovip-sys-hmi-uifwkmasterprocess.service').read_text(),
                'overlay-master\n')
            self.assertFalse(
                (dst / 'ovip-sys-hmi-uifwkmasterprocess.service.d' /
                 'zz-nac-qemu.conf').exists())
            self.assertEqual(
                (dst / 'some-other.service.d' /
                 'zz-nac-stock-wayland.conf').read_text(), 'keep\n')
            self.assertFalse((dst / 'empty.service.d').exists())

    def test_media_app_orders_after_mms_and_radio_mock_masks_brscore_optin(self) -> None:
        m_media = re.search(
            r'ovip-sys-media-app\.service\.d/zz-nac-stock-wayland\.conf\n'
            r'(.*?)\nEOF', self.stage_text, re.S)
        self.assertIsNotNone(m_media, 'missing media-app stock-wayland drop-in')
        media = m_media.group(1)
        self.assertIn('Wants=media-audiomanager.service mms.service nac-native-jukebox.service', media)
        self.assertIn('After=media-audiomanager.service mms.service', media)

        self.assertIn("nac[.]radio_mock=1", self.stage_text)
        self.assertIn("/nac-full/with-radio-mock", self.stage_text)
        self.assertIn("/run/nac-full/with-radio-mock", self.stage_text)
        self.assertIn("ln -sfn /dev/null /run/nac-etc-systemd/brs-amfmcore.service", self.stage_text)
        self.assertIn("NAC_FULLOS_STAGE_RADIO_MOCK enabled=1 brs_amfmcore=masked radio_app=optional", self.stage_text)
        self.assertIn("ovip-sys-radio-app.service.d/zz-nac-stock-radio-tcg.conf", self.stage_text)
        self.assertIn("ovip-sys-radio-app.service.d/zz-mesa-wayland.conf", self.stage_text)
        self.assertIn("TimeoutStartSec=900", self.stage_text)
        radio_tcg = re.search(
            r"ovip-sys-radio-app\.service\.d/zz-nac-stock-radio-tcg\.conf\n(.*?)\nEOF",
            self.stage_text, re.S)
        self.assertIsNotNone(radio_tcg, "missing radio-app TCG drop-in")
        radio_body = radio_tcg.group(1)
        self.assertIn("nac-broker.service", radio_body)
        self.assertIn("ovip-sys-hmi-uifwkappprocess.service", radio_body)
        self.assertIn("Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1", radio_body)
        self.assertIn("StandardOutput=journal+console", radio_body)


if __name__ == '__main__':
    unittest.main()
