"""Offline stock HOME observer fixtures. No guest or real devices."""
import hashlib
import shutil
from pathlib import Path
import subprocess
import tempfile
import unittest

WATCH = (Path(__file__).resolve().parents[1] /
         'emulator-rt/guest/stock-overlay/gal-shim/home-watch.sh')


class HomeWatch(unittest.TestCase):
    def test_report_vuc_observation(self):
        report = (WATCH.parent.parent / 'report.sh').read_text()
        observer = report.split('vuc_observe() {', 1)[1].split('\nif [ -f /run/nac-full/home-watch.sh ]; then', 1)[0]
        observer = 'vuc_observe() {' + observer
        self.assertIn('vuc_observe /dev/vuc_sys /proc "$_vuc_pid"', report)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            node = root / 'vuc_sys'
            node.touch()
            fds = root / 'proc/123/fd'
            fds.mkdir(parents=True)
            def run(pid='123', prefix=''):
                return subprocess.check_output(
                    ['sh', '-c', prefix + observer + '\nvuc_observe "$1" "$2" "$3"',
                     'sh', str(node), str(root / 'proc'), pid], text=True)
            self.assertIn('state=no', run())
            (fds / '4').symlink_to(node)
            out = run()
            self.assertIn('state=yes', out)
            self.assertIn('mode_major_minor_dev_inode=', out)
            self.assertIn('NAC_FULLOS_VUC_LS metadata=', out)
            fallback = 'stat() { return 1; }\n'
            self.assertIn('state=yes', run(prefix=fallback))
            self.assertIn('state=unknown', run(prefix=fallback + 'readlink() { return 1; }\n'))
            (fds / '4').unlink()
            alias = root / 'alias'
            alias.hardlink_to(node)
            (fds / '4').symlink_to(alias)
            self.assertIn('state=yes', run())
            self.assertIn('state=unknown', run(prefix=fallback))
            (fds / '4').unlink()
            for i in range(257):
                (fds / str(i)).symlink_to(root / 'other')
            self.assertIn('state=unknown', run(prefix=fallback))
            for path in fds.iterdir():
                path.unlink()
            (fds / '5').symlink_to(root / 'vanished')
            self.assertIn('state=unknown', run())
            self.assertIn('state=not-running', run(''))
            node.unlink()
            self.assertIn('state=unknown', run())

    def test_opt_in_window(self):
        home = (WATCH.parent.parent / 'stock-home.sh').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            stamp = Path(tmp) / 'uptime'
            stamp.write_text('235.31 0.00\n')
            body = home.split('nsm_read()')[0].replace('/proc/uptime', str(stamp))
            body = body.replace('/run/nac-full/home-watch.sh', tmp + '/watch')
            body = body.replace('/run/nac-home-window', tmp + '/window')
            body += '\nsample_runup before\nsample_runup after\n'
            def run():
                return subprocess.check_output(['sh', '-c', body], text=True, timeout=3)
            self.assertNotIn('NAC_HOME_WINDOW', run())
            self.assertFalse((Path(tmp) / 'window').exists())
            (Path(tmp) / 'watch').touch()
            self.assertIn('NAC_HOME_WINDOW phase=before uptime=235.31', run())
            self.assertIn('NAC_HOME_WINDOW phase=after uptime=235.31', run())

            self.assertEqual((Path(tmp) / 'window').read_text(), '235.31 235.31\n')

    def test_dlt_clock_window_and_overflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            window = root / 'window'
            window.write_text('123.48 133.78\n')
            (root / 'uptime').write_text('193.91 0.00\n')
            script = (WATCH.read_text().split('sample()')[0]
                      .replace('/run/nac-home-window', str(window))
                      .replace('/tmp/dltoffline', tmp)
                      .replace('/proc/uptime', str(root / 'uptime'))
                      .replace('/usr/bin/timeout -t 15 /usr/bin/dlt-convert -a', 'cat'))
            def row(ticks, text, ctx='CMgr', app='UIMP'):
                return f'1 2026/11/24 12:12:00.000000 {ticks} 002 ECU1 {app} {ctx} {text}\n'

            def run(latest):
                (root / 'one.dlt').write_text(
                    row(990000, 'early') * 22 + row(1234799, 'just_before') +
                    row(1234800, 'first_home', 'HMCL') +
                    row(1337800, 'pressed') * 14 +
                    row(1402424, 'runup once', 'FWKT') +
                    row(1437800, 'requestShow at_limit', 'HMCL', 'UIAP') +
                    row(1437801, 'just_after') + row(latest, 'noise', 'DATS'))
                return subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'],
                                               text=True, timeout=3)

            out = run(1920058)
            self.assertIn('mode=window', out)
            self.assertEqual(out.count(' early'), 4)
            self.assertIn('first_home', out)
            self.assertIn('runup once', out)
            self.assertIn('at_limit', out)
            self.assertNotIn('just_', out)
            self.assertEqual(out.count(' pressed'), 11)
            self.assertIn('NAC_HOME_DLT_COUNTS input outside=24/4 inside=15/12', out)
            self.assertIn('matches=41 shown=18 overflow=23', out)
            for stale in (192005, 19200580):
                out = run(stale)
                self.assertIn('mode=fallback', out)
                self.assertEqual(out.count(' early'), 16)
                self.assertNotIn('first_home', out)
            window.write_text('unknown 133.78\n')
            self.assertIn('mode=fallback', run(1920058))

    def test_post_window_screen_panel_quota_and_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'window').write_text('100 110\n')
            uptime = root / 'uptime'
            script = (WATCH.read_text().split('sample()')[0]
                      .replace('/run/nac-home-window', str(root / 'window'))
                      .replace('/tmp/dltoffline', tmp)
                      .replace('/proc/uptime', str(uptime))
                      .replace('/usr/bin/timeout -t 15 /usr/bin/dlt-convert -a', 'cat'))

            def row(ticks, text):
                return f'1 date time {ticks} 002 ECU1 UIAP HMCL {text}\n'

            (root / 'one.dlt').write_text(
                row(1050000, 'requestShow pre') * 20 +
                row(1100000, 'requestShow retry_start') +
                row(1300000, 'showMainScreen delayed') +
                row(1700000, 'requestShow retry_end') +
                row(1700001, 'showMainScreen after_end') +
                row(1700000, 'noise'))
            def run(now):
                uptime.write_text(f'{now} 0\n')
                return subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'], text=True)

            out = run(170)
            self.assertIn('requestShow retry_start', out)
            self.assertIn('showMainScreen delayed', out)
            self.assertIn('requestShow retry_end', out)
            self.assertIn('cutoff=170.0000 target=170.0000 reached_target=yes', out)
            self.assertIn('NAC_HOME_DLT_POST_WINDOW_COUNTS panel=1/1 screen=2/2', out)
            out = run(169)
            self.assertIn('reached_target=no', out)  # future DLT clock fails alignment
            out = run(200)
            self.assertIn('mode=fallback', out)
            self.assertIn('cutoff=unknown', out)
            self.assertNotIn('requestShow retry_end', out)
            log = root / 'one.dlt'
            log.write_text(row(1300000, 'showMainScreen delayed') + row(1500000, 'noise'))
            out = run(150)
            self.assertIn('cutoff=150.0000 target=170.0000 reached_target=no', out)

    def test_post_window_named_buckets_are_bounded_and_clock_gated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'window').write_text('100 110\n')
            uptime = root / 'uptime'
            script = (WATCH.read_text().split('sample()')[0]
                      .replace('/run/nac-home-window', str(root / 'window'))
                      .replace('/tmp/dltoffline', tmp)
                      .replace('/proc/uptime', str(uptime))
                      .replace('/usr/bin/timeout -t 15 /usr/bin/dlt-convert -a', 'cat'))

            def row(ticks, text):
                return f'1 date time {ticks} 002 ECU1 UIAP HMCL {text}\n'

            (root / 'one.dlt').write_text(
                row(1200000, 'requestShow chatter') * 30 +
                ''.join(row(1300000, f'MenuPopup_GeneralMenu show {i}') for i in range(14)) +
                row(1400000, 'HMI_2115 result') +
                ''.join(row(1500000, f'ONOFF_0017_ModuleIsCharging zone {i}') for i in range(14)) +
                row(1700001, 'ONOFF_0017_ModuleIsCharging too_late') +
                row(1700000, 'noise'))
            uptime.write_text('170 0\n')
            out = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'], text=True)
            self.assertIn('MenuPopup_GeneralMenu show 11', out)
            self.assertNotIn('MenuPopup_GeneralMenu show 12', out)
            self.assertIn('ONOFF_0017_ModuleIsCharging zone 11', out)
            self.assertNotIn('ONOFF_0017_ModuleIsCharging zone 12', out)
            self.assertNotIn('too_late', out)
            self.assertIn('NAMED_COUNTS menu=15/12 charging=14/12', out)
            uptime.write_text('200 0\n')
            out = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'], text=True)
            self.assertIn('mode=fallback', out)
            self.assertNotIn('NAMED_COUNTS', out)
            self.assertNotIn('ONOFF_0017_ModuleIsCharging zone', out)

    def test_lifecycle_bucket_and_launcher_patterns(self):
        # W87: applicationStarted/Paused and onEnterUserOnState/VisualOffState
        # lines classify as "life" with their own retention bucket (16 outside
        # the HOME window, not the state bucket's 4). Launcher replay/cache
        # lines and the handler's unsupported-command warning classify input.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'window').write_text('100.00 110.00\n')
            (root / 'uptime').write_text('120.00 0.00\n')
            script = (WATCH.read_text().split('sample()')[0]
                      .replace('/run/nac-home-window', str(root / 'window'))
                      .replace('/tmp/dltoffline', tmp)
                      .replace('/proc/uptime', str(root / 'uptime'))
                      .replace('/usr/bin/timeout -t 15 /usr/bin/dlt-convert -a', 'cat'))

            def row(ticks, text, ctx='FWKT', app='UIAP'):
                return (f'1 2026/11/24 12:12:00.000000 {ticks} 002 ECU1 {app} '
                        f'{ctx} log info V 1 [ {text}]\n')

            rows = (
                row(500000, 'void CHMIInternalApplicationMain::applicationStarted()') * 20 +
                row(1050000, 'void CHMIInternalApplicationMain::applicationPaused()') +
                row(1060000, 'void CCarouselHandler::onEnterUserOnState()') +
                row(1070000, 'void CCarouselHandler::onEnterVisualOffState()') +
                row(600000, 'CControlService:onRegistrationFinished called', 'CTLS', 'UIMP') +
                row(1080000, 'CControlService:onAvailableUpdatesForApplication: get update call failed!', 'CTLS', 'UIMP') +
                row(1080000, 'onRegistrationFinished unrelated', 'OTHER', 'UIMP') +
                row(1150000, 'void Launcher::triggerCachedKey()', 'FWKT', 'UIMP') +
                row(1160000, 'void Launcher::processInputEvent(int, bool)', 'FWKT', 'UIMP') +
                row(1170000, 'unsuported hmi command') +
                row(1190000, 'noise', 'DATS'))
            (root / 'one.dlt').write_text(rows)
            out = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'],
                                          text=True, timeout=3)
            self.assertIn('mode=window', out)
            self.assertEqual(
                out.count('void CHMIInternalApplicationMain::applicationStarted()'), 16)
            self.assertEqual(out.count('NAC_HOME_DLT life '), 19)
            self.assertIn('applicationPaused()', out)
            self.assertIn('onEnterUserOnState()', out)
            self.assertIn('onEnterVisualOffState()', out)
            self.assertEqual(out.count('NAC_HOME_DLT control '), 2)
            self.assertIn('get update call failed!', out)
            self.assertNotIn('onRegistrationFinished unrelated', out)
            self.assertEqual(out.count('NAC_HOME_DLT input '), 3)
            self.assertIn('triggerCachedKey()', out)
            self.assertIn('processInputEvent(int, bool)', out)
            self.assertIn('unsuported hmi command', out)
            self.assertNotIn(' noise', out)
            self.assertIn('NAC_HOME_DLT_COUNTS life outside=20/16 inside=3/3', out)
            self.assertIn('NAC_HOME_DLT_COUNTS control outside=1/1 inside=1/1', out)
            self.assertIn('NAC_HOME_DLT_COUNTS screen outside=0/0 inside=0/0', out)
            self.assertEqual(out.count('NAC_HOME_DLT_COUNTS '), 6)

            # A stale clock selects only the first 16 lifecycle rows.
            (root / 'uptime').write_text('200.00 0.00\n')
            out = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'],
                                          text=True, timeout=3)
            self.assertIn('NAC_HOME_DLT_COUNTS life fallback=23/16', out)
            self.assertNotIn('inside=', out)
            self.assertNotIn('onEnterUserOnState()', out)
            self.assertIn('matches=28 shown=21 overflow=7', out)

    def test_retained_log_and_page_samples(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, value in [('pan', '0,720'), ('virtual_size', '1920,1440'),
                                ('stride', '7680'), ('bits_per_pixel', '32')]:
                (root / name).write_text(value + '\n')
            for n in range(3):
                (root / f'{n}.dlt').write_text(
                    'clock noise\n' + 'commandReceived 32\n' * 40 +
                    'UserOn\nshowInternalPanel\nrequestShow HMI_2115\n')
            device = root / 'pixels'
            with device.open('wb') as stream:
                stream.seek(1080 * 7680)
                stream.write(b'a' * (4 * 7680))
            script = (WATCH.read_text().replace('/tmp/dltoffline', tmp)
                      .replace('/sys/class/graphics/fb0', tmp)
                      .replace('/run/nac-home-window', tmp + '/window')
                      .replace('/dev/fb0', str(device))
                      .replace('/run/nac-home-band.', tmp + '/nac-home-band.')
                      .replace('/proc/uptime', str(root / 'pan'))
                      .replace('sleep 2', 'break')
                      .replace('/usr/bin/timeout', 'guest_timeout')
                      .replace('/usr/bin/dlt-convert -a', 'cat'))
            # Reject the numeric-first syntax that guest BusyBox treats as
            # an executable name, even on hosts with GNU timeout.
            script = '''guest_timeout() {
                [ "$1" = -t ] && [ "$2" = 15 ] || return 127
                shift 2
                "$@"
            }
            ''' + script

            def run(body):
                result = subprocess.check_output(['sh', '-c', body], text=True, timeout=5)
                self.assertFalse(list(root.glob('nac-home-band.*')))
                return result

            self.assertNotIn('command -v', script)
            self.assertIn('digest=$(/usr/bin/sha256sum ', script)
            self.assertIn('NAC_HOME_FB_SKIP=sha256sum',
                          run(script.replace('/usr/bin/sha256sum', tmp + '/missing')))
            script = script.replace('/usr/bin/sha256sum', shutil.which('sha256sum'))
            out = run(script)
            self.assertEqual(out.count('NAC_HOME_DLT input '), 32)
            self.assertEqual(out.count('decoder_rc=0 matches=43'), 2)
            for kind in ('life', 'panel', 'screen'):
                self.assertIn('NAC_HOME_DLT ' + kind, out)
            self.assertNotIn('clock noise', out)
            self.assertIn('before=0,720 after=0,720', out)
            for i, byte in enumerate((b'\0', b'a')):
                expected = hashlib.sha256(byte * (4 * 7680)).hexdigest()
                self.assertIn(f'sha256_{i}={expected}', out)
            failed = run(script.replace(shutil.which('sha256sum'), shutil.which('false')))
            self.assertIn('NAC_HOME_FB_ERROR=read_or_checksum', failed)
            self.assertIn('sha256_0=unknown sha256_1=unknown', failed)
            device.write_bytes(b'')
            out = run(script.replace('cat "$f"', 'false'))
            self.assertIn('decoder_rc=1 matches=0', out)
            self.assertIn('sha256_0=unknown sha256_1=unknown', out)
            self.assertEqual(device.stat().st_size, 0)
            (root / 'stride').unlink()
            self.assertIn('NAC_HOME_FB_SKIP=layout', run(script))
