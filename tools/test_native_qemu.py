"""Offline checks only. Never invoke a QEMU executable."""
from pathlib import Path
import os
import subprocess
import unittest
import tempfile
import shutil

ROOT = Path(__file__).resolve().parents[1]


class NativeQemu(unittest.TestCase):
    @unittest.skipUnless(shutil.which('cc'), 'host C compiler required')
    def test_framebuffer_and_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'mock'
            subprocess.run(['cc', '-std=c11', ROOT / 'tools/test_native_fb.c',
                            '-o', binary], check=True)
            subprocess.run([binary], check=True, capture_output=True)

    def test_shell_and_gate(self):
        for name in ('run-native-qemu.sh', 'tools/build_qemu_native.sh',
                     'emulator-rt/guest/native-init.sh', 'emulator-rt/guest/native-tablet.sh',
                     'emulator-rt/guest/rt-start.sh'):
            subprocess.run(['sh', '-n', ROOT / name], check=True)
        env = dict(os.environ)
        env.pop('NAC_QEMU_GATE_HELD', None)
        result = subprocess.run([ROOT / 'run-native-qemu.sh'], env=env, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'qemu_gate.sh', result.stderr)

    def test_display_and_storage(self):
        script = (ROOT / 'run-native-qemu.sh').read_text()
        for arg in ('-display cocoa', 'usb-tablet,bus=usb-bus.3', '-nic none',
                    'format=raw,snapshot=on', '-DNAC_NATIVE_FB', 'rdinit=/nac/native-init.sh'):
            self.assertIn(arg, script)
        self.assertEqual(script.count('-drive '), 1)
        self.assertNotIn('hostfwd', script)
        tree = (ROOT / 'tools/native-lcdif.dtsi').read_text()
        for field in ('0x02400000', '<0 6 4>', '<1920>', '<720>', 'fsl,imx28-lcdif'):
            self.assertIn(field, tree)

    def test_patch_set(self):
        build = (ROOT / 'tools/build_qemu_native.sh').read_text()
        for flag in ('--enable-cocoa', 'v11.1.4', '--target-list=arm-softmmu'):
            self.assertIn(flag, build)
        for name, tokens in [
            ('qemu-imx6-gpt-3mhz.patch', ['+    CLK_HIGH_DIV']),
            ('qemu-11.1.4-lcdif.patch', ['TYPE_IMX6UL_LCDIF', 'FSL_IMX6_IPU_1_ADDR',
                                         'FSL_IMX6_IPU1_SYNC_IRQ', 'select IMX6UL_LCDIF'])]:
            self.assertIn(name, build)
            patch = ROOT / 'tools/patches' / name
            subprocess.run(['git', 'apply', '--stat', patch], cwd=ROOT, check=True,
                           stdout=subprocess.PIPE)
            for token in tokens:
                self.assertIn(token, patch.read_text())


if __name__ == '__main__':
    unittest.main()
