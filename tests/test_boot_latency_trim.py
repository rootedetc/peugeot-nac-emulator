"""Offline checks for the live launcher and initramfs fast paths."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = (ROOT / 'run-native-qemu.sh').read_text()
STAGE = (ROOT / 'emulator-rt/guest/stock-overlay/stage.sh').read_text()


class BootLatency(unittest.TestCase):
    def test_paused_probe_quits_and_checks_exit_status(self):
        probe = LAUNCHER.split('elif [ "$usb_probe" = auto ]; then', 1)[1].split(
            '\n    fi', 1)[0]
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / 'qemu'
            stub.write_text("""#!/bin/sh
grep -q '"execute":"quit"' || exit 3
exit "$RESULT"
""")
            stub.chmod(0o755)
            for status, supported in [('0', '1'), ('1', '0')]:
                out = subprocess.check_output(
                    ['sh', '-eu', '-c', probe + '\necho "$usb_probe"'],
                    env={'PATH': '/bin:/usr/bin', 'qemu': str(stub),
                         'audio_usb_bus': 'usb-bus.0', 'RESULT': status},
                    text=True, timeout=1.5)
                self.assertEqual(out.strip(), supported)

    def test_live_and_prepare_layers_match(self):
        layers = LAUNCHER[LAUNCHER.index('    # Keep the pre-VUC overlay'):
                          LAUNCHER.index('    # Refresh the entry point')]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ['vuc', 'nav_map', 'nav_holder', 'connectivity']:
                (root / name).write_text(name + ' ')
            for prepare in ['0', '1']:
                (root / 'overlay.img').write_text('base ')
                subprocess.run(['sh', '-eu', '-c', layers], check=True, cwd=root,
                               env={'PATH': '/bin:/usr/bin', 'tmp': tmp,
                                    'prepare_only': prepare, 'vuc_cpio': 'vuc',
                                    'nav_map_cpio': 'nav_map', 'nav_holder_cpio': 'nav_holder',
                                    'connectivity_cpio': 'connectivity'})
                self.assertEqual((root / 'boot.img').read_text(),
                                 'base vuc nav_map nav_holder connectivity ')

    def test_recovery_batch_preserves_empty_units_and_dropins(self):
        body = STAGE.split("<<'NAC_STAGE_FILTER'", 1)[1].split(
            '\n', 1)[1].split('\nNAC_STAGE_FILTER', 1)[0]
        body = body.replace('/run/nac-etc-systemd', './ram').replace(
            '/mnt/root/', './missing/')
        with tempfile.TemporaryDirectory() as tmp:
            ram = Path(tmp) / 'ram'
            (ram / 'a.service.d').mkdir(parents=True)
            for name in ['a.service', 'b.service', 'a.service.d/a.conf']:
                (ram / name).write_text('OnFailure=recovery@a.service\n')
            subprocess.run(['sh', '-ec', 'bb() { echo "$1" >> calls; command "$@"; }\n'
                            'BB=bb\n' + body], check=True, cwd=tmp)
            calls = (Path(tmp) / 'calls').read_text().splitlines()
            self.assertEqual(calls.count('awk'), 1)
            self.assertEqual(calls.count('mv'), 2)
            for name in ['a.service', 'b.service', 'a.service.d/a.conf']:
                self.assertEqual((ram / name).read_bytes(), b'')
