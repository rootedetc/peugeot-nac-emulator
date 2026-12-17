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
        self.helper = root / 'nac-full/libNacHomeCall.so'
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

    def invoke(self, mode='initial', enabled='1', reply='REPLY ok type=2', private='0'):
        env = dict(os.environ, NAC_STOCK_HOME_RETRY=enabled, REPLY=reply)
        if private is None:
            env.pop('NAC_STOCK_HOME_CALL', None)
        else:
            env['NAC_STOCK_HOME_CALL'] = private
        return subprocess.check_output(
            ['sh', '-c', self.script, 'sh', mode], timeout=3, text=True,
            env=env)

    def test_once_on_real_transition(self):
        self.assertIn('NAC_HOME_INITIAL_WRITE uptime=150.84', self.invoke())
        self.assertTrue(self.pending.exists())
        self.assertFalse(self.marker.exists())
        self.window.write_text('131.07 143.58\n')
        self.marker.touch()
        out = self.invoke('retry')
        self.assertIn('NAC_HOME_RETRY_WAIT=start uptime=150.84 attempts=0', out)
        self.assertIn('NAC_HOME_RETRY_WAIT=marker_found uptime=150.84 attempts=0', out)
        self.assertIn('NAC_HOME_RETRY_WRITE=0f01240501 marker=present uptime=150.84', out)
        self.assertNotIn('HOME_HK', out)
        self.assertNotIn('CAROUSEL', out)
        self.assertEqual(self.window.read_text(), '131.07 150.84\n')
        self.assertIn('not_armed', self.invoke('retry'))
        self.assertEqual(os.read(self.fd, 32), FRAME * 2)

    def test_no_transition(self):
        self.invoke()
        out = self.invoke('retry')
        self.assertIn('NAC_HOME_RETRY_WAIT=start uptime=150.84 attempts=0', out)
        self.assertIn('NAC_HOME_RETRY_WAIT=timeout uptime=150.84 attempts=60', out)
        self.assertIn('marker_timeout', out)
        self.assertFalse(self.marker.exists())
        self.assertFalse(self.pending.exists())
        self.assertEqual(os.read(self.fd, 32), FRAME)

    def test_poll_boundary_and_late_marker(self):
        for arrival in (21, 60, 61):
            with self.subTest(arrival=arrival):
                self.pending.write_text('armed')
                self.marker.unlink(missing_ok=True)
                ticks = Path(str(self.pending) + '.ticks')
                ticks.unlink(missing_ok=True)
                # Restore the sleep hook which setUp normally removes.
                script = self.script.replace(
                    '        :\n        i=$((i+1))',
                    f'        echo tick >> "{ticks}"; '
                    f'[ "$((i+1))" -ne {arrival} ] || touch "{self.marker}"\n'
                    '        i=$((i+1))')
                out = subprocess.check_output(
                    ['sh', '-c', script, 'sh', 'retry'], text=True, timeout=3,
                    env=dict(os.environ, NAC_STOCK_HOME_RETRY='1'))
                self.assertEqual(len(ticks.read_text().splitlines()), min(arrival, 60))
                self.assertFalse(self.pending.exists())
                outcome = 'marker_found' if arrival <= 60 else 'timeout'
                self.assertIn(f'NAC_HOME_RETRY_WAIT={outcome} uptime=150.84 attempts={min(arrival, 60)}', out)
                if arrival <= 60:
                    self.assertIn('NAC_HOME_RETRY_WRITE=', out)
                    self.assertEqual(os.read(self.fd, 32), FRAME)
                else:
                    self.assertIn('marker_timeout', out)
                    with self.assertRaises(BlockingIOError):
                        os.read(self.fd, 32)
                self.assertIn('not_armed', self.invoke('retry'))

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

    def test_private_helper_never_falls_back_or_accepts_ambiguous_reply(self):
        self.assertIn('missing_home_call', self.invoke(private='1'))
        self.helper.parent.mkdir()
        self.helper.write_bytes(b'host-shell-fixture')
        for reply in ('', 'SENT method dest', 'REPLY error=timeout', 'REPLY ok type=3',
                      'REPLY ok type=2 extra', 'REPLY ok type=2\nunexpected'):
            with self.subTest(reply=reply):
                self.assertIn('SKIP=handshake', self.invoke(private='1', reply=reply))
                self.assertFalse(self.pending.exists())
        with self.assertRaises(BlockingIOError):
            os.read(self.fd, 32)
        self.assertIn('NAC_STOCK_HOME_CALL=private', self.invoke(private='1'))
        self.assertTrue(self.pending.exists())
        self.assertEqual(os.read(self.fd, 32), FRAME)

    def test_legacy_helper_preserves_prefix_and_output(self):
        for flag in (None, '0'):
            for reply in ('', 'SENT method dest', 'REPLY error=timeout', 'REPLY ok',
                          'REPLY ok type=3', 'REPLY ok type=2 extra', 'REPLY ok type=2\nunexpected'):
                with self.subTest(flag=flag, reply=reply):
                    out = self.invoke(private=flag, reply=reply)
                    self.assertIn('NAC_STOCK_HOME_HK ' + reply + '\n', out)
                    self.assertNotIn('HOME_CALL=private', out)
                    self.assertNotIn('SKIP=handshake', out)
                    if reply.startswith('REPLY ok '):
                        self.assertEqual(os.read(self.fd, 32), FRAME)
                        self.pending.unlink()
                    else:
                        self.assertFalse(self.pending.exists())
                        with self.assertRaises(BlockingIOError):
                            os.read(self.fd, 32)

    def test_only_private_helper_rejects_valid_text_with_nonzero_exit(self):
        self.helper.parent.mkdir()
        self.helper.write_bytes(b'host-shell-fixture')
        self.script = self.script.replace('echo "$REPLY")', 'echo "$REPLY"; exit 7)')
        self.assertIn('NAC_STOCK_HOME_WRITE=0f01240501', self.invoke(private=None))
        self.assertEqual(os.read(self.fd, 32), FRAME)
        self.pending.unlink()
        self.assertIn('SKIP=handshake rc=7', self.invoke(private='1'))
        self.assertFalse(self.pending.exists())
        with self.assertRaises(BlockingIOError):
            os.read(self.fd, 32)
