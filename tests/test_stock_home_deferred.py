"""Exercise the deferred HOME worker with a private host FIFO."""
import os
import subprocess
import unittest
from tests import test_stock_home_retry as fixture

FRAME = fixture.FRAME


class DeferredHome(unittest.TestCase):
    def run_deferred(self):
        return subprocess.check_output(
            ['sh', '-c', self.script, 'sh', 'deferred'], text=True, timeout=3,
            env=dict(os.environ, NAC_STOCK_HOME_DEFERRED='1', NAC_STOCK_HOME_RETRY='0'))

    def setUp(self):
        fixture.HomeRetry.setUp(self)
        self.pending = self.pending.parent / 'nac-home-deferred.pending'

    def test_worker_waits_and_consumes_arm_once(self):
        self.pending.touch()
        self.marker.touch()
        self.run_deferred()
        self.assertEqual(os.read(self.fd, 32), FRAME)
        self.assertFalse(self.pending.exists())
        self.run_deferred()
        with self.assertRaises(BlockingIOError):
            os.read(self.fd, 32)

    def test_timeout_and_missing_reader_do_not_write(self):
        self.pending.touch()
        self.assertIn('marker_timeout', self.run_deferred())
        self.marker.touch()
        self.run_deferred()
        self.pending.touch()
        self.reader.unlink()
        self.assertIn('no_master_fifo', self.run_deferred())
        with self.assertRaises(BlockingIOError):
            os.read(self.fd, 32)

    def test_marker_arrives_during_wait(self):
        self.pending.touch()
        self.script = self.script.replace(
            '        :\n        i=$((i+1))',
            f'        [ "$i" != 2 ] || touch "{self.marker}"\n        i=$((i+1))')
        self.run_deferred()
        self.assertEqual(os.read(self.fd, 32), FRAME)

    def test_builder_defines_bounded_worker_after_broker(self):
        from pathlib import Path
        builder = (Path(__file__).resolve().parents[1] / 'tools/build_gal_shim_overlay.py').read_text()
        block = builder.split("if os.environ.get('NAC_STOCK_HOME_DEFERRED') == '1':", 1)[1].split("if os.environ.get('NAC_STOCK_HOME_RETRY') == '1':\n            # Run", 1)[0]
        self.assertIn('After=nac-broker.service', block)
        self.assertIn('timeout -t 70', block)
        self.assertIn('deferred HOME conflicts with HOME retry', block)
