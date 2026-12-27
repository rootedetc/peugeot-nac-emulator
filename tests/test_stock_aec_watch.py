"""Exercise the real libdbus observer against a dedicated private bus."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import socket
import struct
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'emulator-rt/guest-src/nac_stock_aec_watch.c'
PREFIX = 'NAC_STOCK_AEC_WATCH_'


class LauncherFlag(unittest.TestCase):
    def test_guest_observer_records_to_the_witness_console(self):
        unit = (ROOT / 'emulator-rt/guest/stock-overlay/aec-watch/'
                'nac-stock-aec-watch.service').read_text().splitlines()
        self.assertIn('StandardOutput=tty', unit)
        self.assertIn('TTYPath=/dev/console', unit)
        self.assertIn('ExecStart=/tmp/nac/nac-stock-aec-watch', unit)

    def test_observer_is_opt_in_and_stock_only(self):
        def config(*mode, value=None):
            env = {k: v for k, v in os.environ.items()
                   if not k.startswith(('NAC_STOCK_', 'NAC_NATIVE_', 'NAC_INPUT_'))}
            if value is not None:
                env['NAC_STOCK_AEC_WATCH'] = value
            return subprocess.run(['sh', ROOT / 'run-native-qemu.sh', '--print-config', *mode],
                                  env=env, capture_output=True, text=True, timeout=5)

        self.assertIn('aec_watch=0', config('--stock-os').stdout)
        self.assertIn('aec_watch=1', config('--stock-os', value='1').stdout)
        # the bare command is a stock lane now, so the knob resolves there too
        bare = config(value='1')
        self.assertEqual(bare.returncode, 0, bare.stderr)
        self.assertIn('aec_watch=1', bare.stdout)
        # the stock-lane gate stays in the launcher as defence in depth
        self.assertIn('NAC_STOCK_AEC_WATCH=1 requires --stock-os',
                      (ROOT / 'run-native-qemu.sh').read_text())
        invalid = config('--stock-os', value='yes')
        self.assertEqual(invalid.returncode, 2)
        self.assertIn('NAC_STOCK_AEC_WATCH must be 0 or 1', invalid.stderr)


class StockAecWatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for command in ('cc', 'pkg-config', 'dbus-daemon'):
            if not shutil.which(command):
                raise unittest.SkipTest(f'{command} unavailable')
        if subprocess.call(['pkg-config', '--exists', 'gio-2.0']):
            raise unittest.SkipTest('host GIO development files unavailable')
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.tmp = Path(scratch.name)
        cls.observer = cls.tmp / 'observer'
        cls.publisher = cls.tmp / 'publisher'
        cc = ['cc', '-Wall', '-Wextra', '-Werror']
        subprocess.run([*cc, '-DWATCH_MS=1200', str(SOURCE), '-o', str(cls.observer),
                        '-l:libdbus-1.so.3'], check=True)
        gio = subprocess.check_output(['pkg-config', '--cflags', '--libs', 'gio-2.0'],
                                      text=True).split()
        subprocess.run([*cc, str(ROOT / 'tests/stock_aec_watch_fixture.c'),
                        '-o', str(cls.publisher), *gio], check=True)

    @contextmanager
    def bus(self, deny=False):
        # Keep fixtures away from the host system and session buses.
        config = self.tmp / 'dbus.conf'
        block = ('<deny send_destination="org.freedesktop.DBus" '
                 'send_interface="org.freedesktop.DBus" send_member="AddMatch"/>')
        config.write_text(f'''<busconfig>
          <listen>unix:tmpdir={self.tmp}</listen>
          <policy context="default">
            <allow send_destination="*"/>
            <allow receive_sender="*"/>
            <allow own="*"/>
            {block if deny else ''}
          </policy>
        </busconfig>''')
        with subprocess.Popen(['dbus-daemon', '--nofork', '--print-address=1',
                               f'--config-file={config}'], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True) as daemon:
            try:
                address = daemon.stdout.readline().strip()
                if not address.startswith('unix:'):
                    self.fail(daemon.stderr.read())
                yield address
            finally:
                daemon.terminate()

    @contextmanager
    def run_observer(self, address):
        # The credentialled notify datagram must come from the resident process.
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as notify:
            endpoint = f'\0nac-aec-watch-{os.getpid()}'
            notify.bind(endpoint)
            notify.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            notify.settimeout(2)
            env = dict(os.environ, DBUS_SYSTEM_BUS_ADDRESS=address, NOTIFY_SOCKET='@' + endpoint[1:])
            with subprocess.Popen([self.observer], text=True, env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                try:
                    yield proc, notify
                finally:
                    if proc.poll() is None:
                        proc.kill()

    def wait_ready(self, proc, notify):
        payload, credentials, _, _ = notify.recvmsg(64, socket.CMSG_SPACE(12))
        self.assertEqual(payload, b'READY=1')
        level, kind, data = credentials[0]
        self.assertEqual((level, kind, struct.unpack('3i', data)[0]),
                         (socket.SOL_SOCKET, socket.SCM_CREDENTIALS, proc.pid))
        row = proc.stdout.readline().strip()
        match = re.fullmatch(PREFIX + r'READY uptime_ms=(\d+) unique=(:[\d.]+)', row)
        self.assertIsNotNone(match, row)
        return int(match[1]), match[2]

    def test_exact_broadcast_and_bounded_rows(self):
        with self.bus() as address, self.run_observer(address) as (proc, notify):
            start, unique = self.wait_ready(proc, notify)
            subprocess.run([self.publisher, address, unique], timeout=2, check=True)
            out, err = proc.communicate(timeout=4)
        self.assertEqual(proc.returncode, 0, err)
        rows = re.findall(PREFIX + r'SIGNAL uptime_ms=(\d+) sender=:[\d.]+ app_id=(\d+)', out)
        self.assertEqual([int(row[1]) for row in rows], list(range(100, 116)))
        self.assertTrue(all(start <= int(row[0]) < start + 1200 for row in rows))
        end = re.search(PREFIX + r'END uptime_ms=(\d+) signals=20 overflow=4 reason=deadline', out)
        self.assertIsNotNone(end, out)
        self.assertGreaterEqual(int(end[1]), start + 1200)

    @unittest.skipUnless(shutil.which('dbus-send'), 'dbus-send unavailable')
    def test_only_exact_daemon_match_is_registered(self):
        with self.bus() as address, self.run_observer(address) as (proc, notify):
            _, unique = self.wait_ready(proc, notify)
            stats = subprocess.run(['dbus-send', '--bus=' + address, '--print-reply',
                                    '--dest=org.freedesktop.DBus', '/org/freedesktop/DBus',
                                    'org.freedesktop.DBus.Debug.Stats.GetAllMatchRules'],
                                   text=True, capture_output=True, timeout=2)
            if 'org.freedesktop.DBus.Error.UnknownInterface' in stats.stderr:
                self.skipTest('dbus-daemon was built without Debug.Stats')
            self.assertEqual(stats.returncode, 0, stats.stderr)
            entries = re.findall(r'dict entry\(\s+string "([^"]+)"\s+array \[(.*?)\]',
                                 stats.stdout, re.S)
            rules = re.findall(r'string "([^"]*)"', dict(entries)[unique])
            self.assertEqual(len(rules), 1)
            self.assertEqual(set(rules[0].split(',')), {
                "type='signal'", "sender='com.ovip.afw.ApplicationExecutionControl'",
                "path='/com/ovip/afw/ApplicationExecutionControl/ControlService'",
                "interface='com.ovip.afw.ControlService.ControlServiceInterface'",
                "member='availableUpdatesForApplication'",
            })

    def test_no_events_is_only_an_empty_window(self):
        with self.bus() as address, self.run_observer(address) as (proc, notify):
            self.wait_ready(proc, notify)
            out, err = proc.communicate(timeout=4)
        self.assertEqual(proc.returncode, 0, err)
        self.assertNotIn(PREFIX + 'SIGNAL', out)
        self.assertIn('signals=0 overflow=0 reason=deadline', out)

    def assert_no_notify(self, notify):
        notify.setblocking(False)
        with self.assertRaises(BlockingIOError):
            notify.recv(64)

    def test_denied_add_match_never_signals_readiness(self):
        with self.bus(deny=True) as address, self.run_observer(address) as (proc, notify):
            out, err = proc.communicate(timeout=4)
            self.assert_no_notify(notify)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('stage=AddMatch', err)
        self.assertIn('org.freedesktop.DBus.Error.AccessDenied', err)
        self.assertNotIn(PREFIX + 'READY', out)

    def test_stalled_authentication_has_four_second_deadline(self):
        with socket.socket(socket.AF_UNIX) as stalled:
            endpoint = f'\0nac-aec-stall-{os.getpid()}'
            stalled.bind(endpoint)
            stalled.listen()
            with self.run_observer('unix:abstract=' + endpoint[1:]) as (proc, notify):
                start = time.monotonic()
                out, err = proc.communicate(timeout=6)
                elapsed = time.monotonic() - start
                self.assert_no_notify(notify)
        self.assertNotEqual(proc.returncode, 0)
        self.assertGreaterEqual(elapsed, 3.5)
        self.assertLess(elapsed, 5)
        self.assertIn('stage=startup-timeout', err)
        self.assertNotIn(PREFIX + 'READY', out)


if __name__ == '__main__':
    unittest.main()
