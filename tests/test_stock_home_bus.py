"""Check the real GDBus listener against a private, controlled peer."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class HomeBus(unittest.TestCase):
    def test_owner_deadline_and_overflow(self):
        if not shutil.which('pkg-config') or subprocess.call(
                ['pkg-config', '--exists', 'gio-2.0']):
            self.skipTest('Host GIO development files unavailable')
        flags = subprocess.check_output(
            ['pkg-config', '--cflags', '--libs', 'gio-2.0'], text=True).split()
        with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
            server = Path(tmp) / 'server'
            watch = Path(tmp) / 'watch'
            for exe, src in ((server, 'tests/stock_home_bus_fixture.c'),
                             (watch, 'emulator-rt/guest-src/nac_home_bus.c')):
                subprocess.run(['cc', '-Wall', '-Wextra', '-Werror', '-DWATCH_MS=1200',
                                str(ROOT / src), '-o', str(exe), *flags], check=True)
            def run(name, **env):
                with subprocess.Popen([server, 'unix:path=' + tmp + '/' + name],
                                      stdout=subprocess.PIPE, text=True,
                                      env=dict(os.environ, **env)) as peer:
                    try:
                        address = peer.stdout.readline().strip()
                        self.assertTrue(address.startswith('unix:path='))
                        return subprocess.check_output(
                            [watch], env=dict(os.environ, DBUS_SYSTEM_BUS_ADDRESS=address),
                            timeout=5, text=True)
                    finally:
                        peer.terminate()

            out = run('ready')
            self.assertIn('owner=:1.7', out)
            self.assertIn('owner=:1.8', out)
            rows = [s for s in out.splitlines() if s.startswith('NAC_HOME_BUS_SIGNAL')]
            self.assertEqual(len(rows), 16)
            self.assertIn('sender=:1.7', rows[0])
            self.assertIn('(32, 0, 178)', rows[0])
            self.assertIn('sender=:1.8', rows[1])
            self.assertIn('(33, 0, 178)', rows[1])
            self.assertIn('closed=0 signals=22 ignored=2 changes=1 overflow=6', out)
            deadline = int(out.split('deadline_ms=')[1].split()[0])
            end = int(out.split('NAC_HOME_BUS_END t_ms=')[1].split()[0])
            self.assertTrue(deadline <= end < deadline + 500)

            out = run('late', FIXTURE_NO_OWNER='1')
            self.assertIn('owner=unverified', out)
            self.assertNotIn('sender=:1.7', out)
            self.assertIn('sender=:1.8', out)
            self.assertIn('signals=21 ignored=3 changes=1 overflow=5', out)
