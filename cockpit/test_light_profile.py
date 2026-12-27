# SPDX-License-Identifier: GPL-3.0-or-later
import subprocess
import tempfile
import gzip
import shutil
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAUNCHER = ROOT / 'run-native-qemu.sh'


class LightProfileTest(unittest.TestCase):
    def run_launcher(self, *args):
        return subprocess.run([str(LAUNCHER), *args], cwd=ROOT, capture_output=True, text=True)

    def test_opt_in_and_default(self):
        for args, expected in ((('--print-config',), 'light=0'), (('--light', '--print-config'), 'light=1')):
            result = self.run_launcher(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(expected, result.stdout)

    @unittest.skipUnless(shutil.which('cpio') and shutil.which('gzip'), 'cpio and gzip required')
    def test_generated_archive_has_only_requested_conditions(self):
        script = LAUNCHER.read_text()
        start = script.index('    if [ "$light" = 1 ]; then\n        light_root=')
        end = script.index('    boot_initrd=$tmp/boot.img', start)
        fragment = script[start:end]
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'boot.img').write_bytes(b'')
            result = subprocess.run(['sh', '-c', fragment], env={**__import__('os').environ, 'tmp': tmp, 'light': '1'}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            archive = gzip.decompress(Path(tmp, 'boot.img').read_bytes())
            listing = subprocess.run(['cpio', '-it'], input=archive, capture_output=True, check=True).stdout.decode()
            files = [line for line in listing.splitlines() if line.endswith('.conf')]
            self.assertEqual(set(files), {
                'nac-full/run/systemd/system/ovip-sys-swl-app-installer.service.d/zz-nac-light.conf',
                'nac-full/run/systemd/system/ovip-sys-mirrorlink.service.d/zz-nac-light.conf',
            })
            for name in files:
                self.assertEqual(Path(tmp, 'light', name).read_text(), '[Unit]\nConditionPathExists=/qemu/never\n')

    def test_incompatible_modes_are_rejected(self):
        for args in (('--light', '--stock-os'), ('--light', '--savevm', '/tmp/unused'),
                     ('--loadvm', '/tmp/unused', '--light')):
            result = self.run_launcher(*args, '--print-config')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('cold boot', result.stderr)


if __name__ == '__main__':
    unittest.main()
