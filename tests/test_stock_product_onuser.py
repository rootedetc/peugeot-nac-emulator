"""Offline stock HOME intervention tests with a scripted D-Bus peer."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / 'emulator-rt/guest/stock-overlay/stock-home.sh'


class ProductOnUserTest(unittest.TestCase):
    def run_guest(self, scenario='ok', enabled='1', flags='nac_product_onuser_snapshot=1',
                  busybox=None):
        script = HOME.read_text()
        functions = script[script.index('product_onuser()'):script.index(
            'if [ "${NAC_STOCK_PRODUCT_ONUSER')]
        probe = script[script.rindex('if [ "${NAC_STOCK_PRODUCT_ONUSER'):]
        fake_bus = """
bus() {
    echo "$*" >> calls
    sender=:1.4
    case "$6" in
        *.SetSessionState)
            [ "$CASE" != timeout ] || return 124
            touch wrote
            state=1
            [ "$CASE" != rejected ] || state=2
            ;;
        *.GetSessionState)
            if [ -f wrote ]; then
                state=32
                [ "$CASE" != stale ] || state=1
                [ "$CASE" != replaced ] || sender=:1.6
            else
                state=1
                [ "$CASE" != active ] || state=32
            fi
            ;;
        *) return 99 ;;
    esac
    echo "method return sender=$sender -> dest=:1.76 reply_serial=2"
    echo "   int32 $state"
    case "$6" in
        *.GetSessionState)
            echo "   int32 1"
            [ "$CASE" != malformed ] || echo '   string "extra"'
            ;;
    esac
    return 0
}
node=key_fifo
mkfifo "$node"
master_reader() { :; }
press_home() { echo HOME; }
sample_runup() { :; }
"""
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            awk_command = 'awk'
            if busybox:
                awk = directory / 'awk'
                awk.symlink_to(Path(busybox).resolve())
                awk_command = shlex.quote(str(awk))
            (directory / 'cmdline').write_text(flags + '\n')
            if scenario == 'repeat':
                (directory / 'attempted').mkdir()
            script = fake_bus + functions.replace(
                '/usr/bin/timeout -t 3 -s KILL /usr/bin/dbus-send', 'bus'
            ).replace('/proc/cmdline', 'cmdline').replace(
                '/run/nac-product-onuser.attempted', 'attempted'
            ).replace('| awk -v', f'| {awk_command} -v') + probe
            output = subprocess.check_output(
                ['sh', '-c', script], cwd=tmp, text=True, timeout=5,
                env=dict(os.environ, CASE=scenario, NAC_STOCK_PRODUCT_ONUSER=enabled),
            )
            calls = directory / 'calls'
            return output, calls.read_text().splitlines() if calls.exists() else []

    def test_default_and_snapshot_guards(self):
        for scenario, enabled, flags, home in (
            ('ok', '0', 'nac_product_onuser_snapshot=1', True),
            ('ok', '1', 'nac_product_onuser_snapshot=10', False),
            ('repeat', '1', 'nac_product_onuser_snapshot=1', False),
        ):
            with self.subTest(scenario=scenario, enabled=enabled, flags=flags):
                output, calls = self.run_guest(scenario, enabled, flags)
                self.assertEqual('HOME' in output.splitlines(), home)
                self.assertEqual(calls, [])

    def test_one_stock_write_before_home(self):
        output, calls = self.run_guest()
        self.assertEqual(len(calls), 3)
        self.assertTrue(calls[0].endswith('GetSessionState string:ProductLcSession int32:1'))
        self.assertIn('--dest=:1.4 ', calls[1])
        self.assertTrue(calls[1].endswith(
            'SetSessionState string:ProductLcSession '
            'string:org.nac.emulator.HomeDiagnostic int32:1 int32:32'
        ))
        self.assertEqual(calls[0], calls[2])
        self.assertLess(output.index('readback_confirmed'), output.index('\nHOME\n'))

    @unittest.skipUnless(os.environ.get('NAC_TEST_BUSYBOX'),
                         'set NAC_TEST_BUSYBOX to a host BusyBox 1.21.1 binary')
    def test_treatment_reply_with_stock_era_busybox_awk(self):
        busybox = os.environ['NAC_TEST_BUSYBOX']
        output, calls = self.run_guest(busybox=busybox)
        self.assertIn(
            'reply=method return sender=:1.4 -> dest=:1.76 reply_serial=2'
            '    int32 1    int32 1', output,
        )
        self.assertEqual(len(calls), 3)
        self.assertIn('--dest=:1.4 ', calls[1])
        self.assertIn('readback_confirmed', output)
        self.assertIn('HOME', output.splitlines())

        output, calls = self.run_guest('malformed', busybox=busybox)
        self.assertEqual(len(calls), 1)
        self.assertIn('unconfirmed_home_skipped', output)
        self.assertNotIn('HOME', output.splitlines())

    def test_unexpected_responses_stop_without_retry_or_restoration(self):
        for scenario, count in (
            ('active', 1), ('malformed', 1), ('rejected', 2),
            ('timeout', 2), ('stale', 3), ('replaced', 3),
        ):
            with self.subTest(scenario=scenario):
                output, calls = self.run_guest(scenario)
                self.assertEqual(len(calls), count)
                self.assertNotIn('HOME', output.splitlines())
                self.assertIn('unconfirmed_home_skipped', output)

    def test_retry_consumes_latch_once_after_runup(self):
        script = HOME.read_text()
        retry = script[
            script.index('if [ "${1:-}" = retry ]; then'):script.index('# zonesChanged')]
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'pending').write_text('1')
            (directory / 'runup').touch()
            os.mkfifo(directory / 'fifo')
            prefix = """node=fifo
pending=pending
runup=runup
master_reader() { return 0; }
write_frame() { echo frame >> writes; }
"""
            for _ in range(2):
                subprocess.run(['sh', '-c', prefix + retry, 'test', 'retry'],
                               cwd=tmp, env=dict(os.environ, NAC_STOCK_HOME_RETRY='1'),
                               check=True, capture_output=True, timeout=5)
            self.assertEqual((directory / 'writes').read_text().splitlines(), ['frame'])
            self.assertFalse((directory / 'pending').exists())

    def test_guest_option_guard_allows_settings_but_rejects_nsm(self):
        script = HOME.read_text()
        guard = script[script.index('if [ "${NAC_STOCK_PRODUCT_ONUSER'):
                       script.index('if [ "${NAC_STOCK_NSM_ADVANCE:-0}" = 1 ]; then')]
        for nsm, allowed in (('0', True), ('1', False)):
            with self.subTest(nsm=nsm):
                result = subprocess.run(
                    ['sh', '-c', guard + '\necho continued'], text=True,
                    capture_output=True, check=True,
                    env=dict(os.environ, NAC_STOCK_PRODUCT_ONUSER='1',
                             NAC_STOCK_SETTINGS_START='1', NAC_STOCK_NSM_ADVANCE=nsm),
                )
                self.assertEqual('continued' in result.stdout, allowed)
                self.assertEqual('conflicting_options' in result.stdout, not allowed)

    def test_launcher_rejects_unsupported_combinations(self):
        for args, overrides in (
            ([], {'NAC_STOCK_GAL_SHIM': '0', 'NAC_STOCK_HOME_TRACE': '0'}),
            (['--stock-os'], {'NAC_STOCK_GAL_SHIM': '0', 'NAC_STOCK_HOME_TRACE': '0'}),
            (['--stock-os'], {'NAC_STOCK_HOME_TRACE': '0'}),
            (['--stock-os'], {'NAC_STOCK_NSM_ADVANCE': '1'}),
            (['--stock-os'], {'NAC_STOCK_PRODUCT_ONUSER': 'yes'}),
            (['--stock-os'], {}),
            (['--stock-os'], {'NAC_STOCK_SETTINGS_START': '1'}),
            (['--stock-os'], {'NAC_STOCK_SETTINGS_START': '1', 'NAC_STOCK_NSM_ADVANCE': '1'}),
            (['--stock-os'], {'NAC_STOCK_HOME_RETRY': '1'}),
        ):
            with self.subTest(args=args, overrides=overrides):
                env = dict(PATH=os.environ['PATH'], NAC_STOCK_PRODUCT_ONUSER='1',
                           NAC_STOCK_HOME_TRACE='1', NAC_STOCK_GAL_SHIM='1')
                env.update(overrides)
                result = subprocess.run(
                    ['sh', './run-native-qemu.sh', '--print-config', *args],
                    cwd=ROOT, env=env, text=True, capture_output=True, timeout=5,
                )
                if args and (not overrides or overrides in ({'NAC_STOCK_HOME_RETRY': '1'},
                                                        {'NAC_STOCK_SETTINGS_START': '1'})):
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn('mode=stock', result.stdout)
                else:
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn('NAC_STOCK_PRODUCT_ONUSER', result.stderr)
