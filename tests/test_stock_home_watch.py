"""Offline stock HOME observer fixtures. No guest or real devices."""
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
            body += '\nsample_runup before\nsample_runup after\n'
            def run():
                return subprocess.check_output(['sh', '-c', body], text=True, timeout=3)
            self.assertNotIn('NAC_HOME_WINDOW', run())
            (Path(tmp) / 'watch').touch()
            self.assertIn('NAC_HOME_WINDOW phase=before uptime=235.31', run())
            self.assertIn('NAC_HOME_WINDOW phase=after uptime=235.31', run())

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
                      .replace('/dev/fb0', str(device))
                      .replace('/proc/uptime', str(root / 'pan'))
                      .replace('sleep 2', 'break')
                      .replace('/usr/bin/timeout 15 /usr/bin/dlt-convert -a', 'cat'))

            def run(body):
                return subprocess.check_output(['sh', '-c', body], text=True, timeout=5)

            out = run(script)
            self.assertEqual(out.count('NAC_HOME_DLT input '), 32)
            self.assertEqual(out.count('decoder_rc=0 matches=43'), 2)
            for kind in ('state', 'panel', 'screen'):
                self.assertIn('NAC_HOME_DLT ' + kind, out)
            self.assertNotIn('clock noise', out)
            self.assertIn('before=0,720 after=0,720', out)
            crc = out.split('crc0=')[1].splitlines()[0].split(' crc1=')
            self.assertTrue(all(x.isdigit() for x in crc))
            self.assertNotEqual(*crc)
            device.write_bytes(b'')
            out = run(script.replace('cat "$f"', 'false'))
            self.assertIn('decoder_rc=1 matches=0', out)
            self.assertIn('crc0=unknown crc1=unknown', out)
            self.assertEqual(device.stat().st_size, 0)
            (root / 'stride').unlink()
            self.assertIn('NAC_HOME_FB_SKIP=layout', run(script))
