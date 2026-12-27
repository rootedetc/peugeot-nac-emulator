"""Offline checks for the SensorFramework readiness probe."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / 'emulator-rt/guest/stock-overlay/scripts/sensordatatx-ready.sh'


class SensorDataTxTest(unittest.TestCase):
    def run_probe(self, *args):
        return subprocess.run(['sh', str(PROBE), *map(str, args)],
                              capture_output=True, check=False).returncode

    def test_shell_syntax(self):
        subprocess.run(['sh', '-n', str(PROBE)], check=True)

    def test_thread_presence_and_exact_name(self):
        with tempfile.TemporaryDirectory() as temp:
            task = Path(temp) / '42/task/43'
            task.mkdir(parents=True)
            self.assertEqual(self.run_probe(42, temp), 1)
            (task / 'comm').write_text('SensorDataTxExtra\n')
            self.assertEqual(self.run_probe(42, temp), 1)
            (task / 'comm').write_text('SensorDataTx\n')
            self.assertEqual(self.run_probe(42, temp), 0)
            self.assertEqual(self.run_probe(41, temp), 1)

    def test_invalid_pid(self):
        for pid in ('', '../42', '1*'):
            self.assertEqual(self.run_probe(pid), 2)
