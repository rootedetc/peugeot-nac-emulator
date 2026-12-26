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
            self.assertEqual(out.count(' early'), 22)
            self.assertIn('just_before', out)
            self.assertIn('first_home', out)
            self.assertIn('runup once', out)
            self.assertIn('at_limit', out)
            self.assertIn('just_after', out)
            self.assertEqual(out.count(' pressed'), 14)
            self.assertIn('matches=41 shown=41 overflow=0', out)
            for stale in (192005, 19200580):
                out = run(stale)
                self.assertIn('mode=fallback', out)
                self.assertEqual(out.count(' early'), 22)
                self.assertIn('first_home', out)
                self.assertIn('matches=41 shown=41 overflow=0', out)
            window.write_text('unknown 133.78\n')
            self.assertIn('mode=fallback', run(1920058))

            # Retention stays bounded: 300 outside-window rows saturate the
            # first 256 fallback slots, while the aligned in-window row is
            # still kept under its own bucket.
            (root / 'one.dlt').write_text(
                row(990000, 'early') * 300 +
                row(1234800, 'inside_row', 'HMCL') +
                row(1920058, 'noise', 'DATS'))
            aligned = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'],
                                               text=True, timeout=3)
            self.assertIn('mode=fallback', aligned)  # window still unknown
            self.assertEqual(aligned.count(' early'), 256)
            self.assertNotIn('inside_row', aligned)
            self.assertIn('matches=301 shown=256 overflow=45', aligned)
            window.write_text('123.48 133.78\n')
            aligned = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'],
                                               text=True, timeout=3)
            self.assertIn('mode=window', aligned)
            self.assertEqual(aligned.count(' early'), 256)
            self.assertIn('inside_row', aligned)
            self.assertIn('matches=301 shown=257 overflow=44', aligned)

    def test_lifecycle_bucket_and_launcher_patterns(self):
        # W87: applicationStarted/Paused and onEnterUserOnState/VisualOffState
        # lines classify as "life" with their own retention bucket. Launcher
        # replay/cache lines and the handler's unsupported-command warning
        # classify input. The widened 256-row buckets keep the full 20 early
        # startup records and the three input lines.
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
                out.count('void CHMIInternalApplicationMain::applicationStarted()'), 20)
            self.assertEqual(out.count('NAC_HOME_DLT life '), 23)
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

    def test_post_show_panel_lifecycle_patterns(self):
        # The stock loading panel can be re-shown after the HOME window. Keep
        # QML/master/broker panel lifecycle strings and do not truncate long
        # DLT lines before their diagnostic tail.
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
                return (f'1 2026/11/24 12:16:17.000000 {ticks} 002 ECU1 {app} '
                        f'{ctx} log info V 1 [ {text}]\n')

            long_tail = 'P' * 320 + 'ONOFF_0017_ModuleIsCharging:: showing'
            rows = (
                row(1050000, 'void CHMIInternalApplicationMain::showLoadingPanel()') +
                row(1050001, 'void CHMIInternalApplicationMain::sltShowPanel(Panel)') +
                row(1050002, 'void CHMIInternalApplicationMain::sltHidePanel(Panel)') +
                row(1050003, 'ONOFF_0017_ModuleIsCharging:: showing') +
                row(1050004, 'ONOFF_0017_ModuleIsCharging:: hidden') +
                row(1050005, 'void HMIMaster::sltLoadingPanelWasHidden()', 'FWKT', 'UIMP') +
                row(1050006, 'void HMIMaster::fallbackLUC()', 'FWKT', 'UIMP') +
                row(1050007, 'void HMIMaster::sltLucTimedOut()', 'FWKT', 'UIMP') +
                row(1050008, 'void ClientBroker::showInternalPanel(Panel)') +
                row(1050009, 'void ClientBroker::hideInternalPanel(Panel)') +
                row(1050010, 'void Launcher::triggerCachedKey()', 'FWKT', 'UIMP') +
                row(1050011, 'void Launcher::processInputEvent(int, bool)', 'FWKT', 'UIMP') +
                row(1050012, 'void HMIMaster::sgnShowLoadingPanel(int)') +
                row(1050013, 'void HMIMaster::sgnCloseLoadingPanel(int)') +
                row(1050014, 'void CCarouselHandler::sltSelectNextApp()') +
                row(1050015, 'void MenuPopup_GeneralMenuLogic::selectAppTimer()') +
                row(1050016, 'void MenuPopup_GeneralMenuLogic::activateCurrentFocusItem()') +
                row(1050017, 'void HMIMaster::sltCloseLoadingPanel()') +
                row(1050018, long_tail) +
                row(1190000, 'noise', 'DATS'))
            (root / 'one.dlt').write_text(rows)
            out = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'],
                                          text=True, timeout=3)
            self.assertIn('mode=window', out)
            self.assertEqual(out.count('NAC_HOME_DLT panel '), 14)
            self.assertEqual(out.count('NAC_HOME_DLT input '), 2)
            self.assertEqual(out.count('NAC_HOME_DLT screen '), 3)
            self.assertIn('matches=19 shown=19 overflow=0', out)
            for token in ('showLoadingPanel()', 'sltShowPanel(Panel)',
                          'sltHidePanel(Panel)', 'ModuleIsCharging:: showing',
                          'ModuleIsCharging:: hidden', 'sltLoadingPanelWasHidden()',
                          'fallbackLUC()', 'sltLucTimedOut()', 'showInternalPanel(Panel)',
                          'hideInternalPanel(Panel)', 'triggerCachedKey()',
                          'processInputEvent(int, bool)', 'sgnShowLoadingPanel(int)',
                          'sgnCloseLoadingPanel(int)', 'sltSelectNextApp()',
                          'selectAppTimer()', 'activateCurrentFocusItem()',
                          'sltCloseLoadingPanel()'):
                self.assertIn(token, out)
            self.assertIn('P' * 320 + 'ONOFF_0017_ModuleIsCharging:: showing', out)
            self.assertNotIn(' noise', out)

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
            self.assertEqual(out.count('NAC_HOME_DLT input '), 80)
            self.assertEqual(out.count('decoder_rc=0 matches=43 shown=43 overflow=0'), 2)
            for kind in ('life', 'panel', 'show'):
                self.assertIn('NAC_HOME_DLT ' + kind, out)
            self.assertIn('requestShow HMI_2115', out)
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

    def test_late_requestshow_survives_screen_bucket_overflow(self):
        # W24/W25 HOME DLT dumps overflowed >800 rows. Boot QML fills the
        # first-256 screen bucket, so a later MEDIA/CLIMATE requestShow must
        # still be retained from the dedicated last-N show bucket.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'window').write_text('100.00 110.00\n')
            (root / 'uptime').write_text('120.00 0.00\n')
            script = (WATCH.read_text().split('sample()')[0]
                      .replace('/run/nac-home-window', str(root / 'window'))
                      .replace('/tmp/dltoffline', tmp)
                      .replace('/proc/uptime', str(root / 'uptime'))
                      .replace('/usr/bin/timeout -t 15 /usr/bin/dlt-convert -a', 'cat'))

            def row(ticks, text, ctx='Scrn', app='UIAP'):
                return (f'1 2026/11/24 12:16:17.000000 {ticks} 002 ECU1 {app} '
                        f'{ctx} log info V 1 [ {text}]\n')

            boot = ''.join(
                row(1050000 + i, 'MenuPopup_GeneralMenuLogic.qml carousel boot %d' % i)
                for i in range(300))
            late = (
                row(1200000, 'ZoneManagementUser::requestShow( MEDIA_0001SkinLogic.qml )',
                    'Scrn', 'MA--') +
                row(1200001, 'ZoneManagementUser::requestShow(result= SR_SHOWN_UNFOCUSED ) for screen: MEDIA_0001SkinLogic.qml',
                    'Scrn', 'MA--') +
                row(1200002, 'CCarouselHandler::applicationChanged(int) appID = 3',
                    'FWKT', 'UIAP') +
                row(1200003, 'ZoneManagementUser::sgnFocusChanged(context= HMI_2115_MenuPopup_GeneralMenu , focus= TRUE ) Found Screen: CLIMATE_0055SkinLogic.qml',
                    'Scrn', 'CLAP'))
            (root / 'one.dlt').write_text(boot + late)
            out = subprocess.check_output(['sh', '-c', script + '\nobserve_dlt'],
                                          text=True, timeout=3)
            self.assertIn('MEDIA_0001SkinLogic.qml', out)
            self.assertIn('applicationChanged(int) appID = 3', out)
            self.assertIn('CLIMATE_0055SkinLogic.qml', out)
            self.assertEqual(out.count('NAC_HOME_DLT show '), 4)
            self.assertIn('overflow=', out)

    def test_carousel_watch_yields_to_the_seven_second_popup(self):
        body = WATCH.read_text()
        self.assertIn('renice 19 $$', body)
        self.assertIn('sleep 45', body)
        self.assertNotIn('sleep 20', body)
