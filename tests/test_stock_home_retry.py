"""Exercise the gated second frame using a private host FIFO only."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HOME = Path(__file__).resolve().parents[1] / 'emulator-rt/guest/stock-overlay/stock-home.sh'
FRAME = bytes.fromhex('0f01240501')


class HomeRetry(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.marker = root / 'runup'
        self.window = root / 'nac-home-window'
        self.pending = root / 'nac-home-retry.pending'
        self.node = root / 'key'
        os.mkfifo(self.node)
        self.fd = os.open(self.node, os.O_RDWR | os.O_NONBLOCK)
        self.addCleanup(os.close, self.fd)
        (root / '123/fd').mkdir(parents=True)
        (root / '123/comm').write_text('UIFwkMasterProc\n')
        self.reader = root / '123/fd/4'
        self.reader.symlink_to(self.node)
        (root / 'uptime').write_text('150.84 1.0\n')
        self.script = (HOME.read_text().split('nsm_read()')[0]
                       .replace('/tmp/uifwk.internalapp.runup_complete', str(self.marker))
                       .replace('/dev/vuc_key', str(self.node))
                       .replace('/proc/', tmp.name + '/')
                       .replace('/run/', tmp.name + '/')
                       .replace('/bin/busybox true', 'echo "$REPLY"')
                       .replace('sleep 1', ':'))
        self.script += '\nsample_runup before\npress_home\n'

    def invoke(self, mode='initial', enabled='1', reply='REPLY ok type=2'):
        return subprocess.check_output(
            ['sh', '-c', self.script, 'sh', mode], timeout=3, text=True,
            env=dict(os.environ, NAC_STOCK_HOME_RETRY=enabled, REPLY=reply))

    def test_once_on_real_transition(self):
        self.assertIn('NAC_HOME_INITIAL_WRITE uptime=150.84', self.invoke())
        self.assertTrue(self.pending.exists())
        self.assertFalse(self.marker.exists())
        self.window.write_text('131.07 143.58\n')
        self.marker.touch()
        out = self.invoke('retry')
        self.assertIn('NAC_HOME_RETRY_WRITE=0f01240501 marker=present uptime=150.84', out)
        self.assertNotIn('HOME_HK', out)
        self.assertNotIn('CAROUSEL', out)
        self.assertEqual(self.window.read_text(), '131.07 150.84\n')
        self.assertIn('not_armed', self.invoke('retry'))
        self.assertEqual(os.read(self.fd, 32), FRAME * 2)

    def test_no_transition(self):
        self.invoke()
        self.assertIn('marker_timeout', self.invoke('retry'))
        self.assertFalse(self.marker.exists())
        self.assertFalse(self.pending.exists())
        self.assertEqual(os.read(self.fd, 32), FRAME)

    def test_existing_marker_or_default_off(self):
        self.invoke(enabled='0')
        self.assertFalse(self.pending.exists())
        self.marker.touch()
        self.invoke()
        self.assertIn('not_armed', self.invoke('retry'))
        self.assertEqual(os.read(self.fd, 32), FRAME * 2)

    def test_failed_handshake_or_lost_reader(self):
        self.invoke(reply='REPLY error')
        self.assertFalse(self.pending.exists())
        self.invoke()
        self.marker.touch()
        self.reader.unlink()
        self.assertIn('no_master_fifo', self.invoke('retry'))
        self.assertEqual(os.read(self.fd, 32), FRAME)
