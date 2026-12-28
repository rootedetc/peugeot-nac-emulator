"""Offline checks for the live launcher and initramfs fast paths."""
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = (ROOT / 'run-native-qemu.sh').read_text()
STAGE = (ROOT / 'emulator-rt/guest/stock-overlay/stage.sh').read_text()


class BootLatency(unittest.TestCase):
    @staticmethod
    def probe_branch():
        return LAUNCHER.split('elif [ "$usb_probe" = auto ]; then', 1)[1].split(
            '\n    fi', 1)[0]

    def run_probe(self, probe, env, timeout=1.5):
        return subprocess.run(
            ['sh', '-eu', '-c', probe + '\necho "$usb_probe"'],
            env=env, capture_output=True, text=True, timeout=timeout)

    def test_paused_probe_quits_and_checks_exit_status(self):
        probe = self.probe_branch()
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / 'qemu'
            stub.write_text("""#!/bin/sh
grep -q '"execute":"quit"' || exit 3
exit "$RESULT"
""")
            stub.chmod(0o755)
            for status, supported in [('0', '1'), ('1', '0')]:
                res = self.run_probe(
                    probe,
                    {'PATH': '/bin:/usr/bin', 'qemu': str(stub),
                     'audio_usb_bus': 'usb-bus.0', 'RESULT': status})
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(res.stdout.strip(), supported)

    def test_usb_probe_cache_hits_then_invalidates_on_stamp_or_binary(self):
        probe = self.probe_branch()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stub = root / 'qemu'
            stub.write_text("""#!/bin/sh
echo call >> "$CALLS"
grep -q '"execute":"quit"' || exit 3
exit "${RESULT:-0}"
""")
            stub.chmod(0o755)
            calls = root / 'calls'
            cache = root / 'cache'
            env = {'PATH': '/bin:/usr/bin', 'qemu': str(stub),
                   'audio_usb_bus': 'usb-bus.0', 'CALLS': str(calls),
                   'NAC_USB_PROBE_CACHE_DIR': str(cache), 'RESULT': '0'}

            first = self.run_probe(probe, env)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(first.stdout.strip(), '1')
            self.assertEqual(len(calls.read_text().splitlines()), 1)
            self.assertIn('cache=miss', first.stderr)
            self.assertIn('cache=store', first.stderr)
            self.assertTrue(list(cache.iterdir()))

            started = time.monotonic()
            second = self.run_probe(probe, env)
            elapsed = time.monotonic() - started
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(second.stdout.strip(), '1')
            self.assertEqual(len(calls.read_text().splitlines()), 1,
                             'cache hit must not launch the paused QEMU probe')
            self.assertIn('cache=hit', second.stderr)
            self.assertLess(elapsed, 0.5,
                            'cached probe verdict should return immediately')

            # The patch manifest beside the binary is part of the key.
            stamp = root / '.nac-patches-sha256'
            stamp.write_text('manifest-one\n')
            third = self.run_probe(probe, env)
            self.assertEqual(third.stdout.strip(), '1')
            self.assertEqual(len(calls.read_text().splitlines()), 2)
            self.assertIn('cache=miss', third.stderr)
            stamp.write_text('manifest-two\n')
            fourth = self.run_probe(probe, env)
            self.assertEqual(fourth.stdout.strip(), '1')
            self.assertEqual(len(calls.read_text().splitlines()), 3)

            # A changed binary re-probes and caches a negative verdict too,
            # keeping the exact serial fallback choice (`usb_probe=0`).
            env['RESULT'] = '1'
            stub.write_text(stub.read_text() + '# rebuilt\n')
            fifth = self.run_probe(probe, env)
            self.assertEqual(fifth.returncode, 0, fifth.stderr)
            self.assertEqual(fifth.stdout.strip(), '0')
            self.assertEqual(len(calls.read_text().splitlines()), 4)
            self.assertIn('cache=miss', fifth.stderr)
            sixth = self.run_probe(probe, env)
            self.assertEqual(sixth.stdout.strip(), '0')
            self.assertEqual(len(calls.read_text().splitlines()), 4)
            self.assertIn('cache=hit', sixth.stderr)

    def test_usb_probe_cache_defaults_to_xdg_cache_and_can_be_disabled(self):
        probe = self.probe_branch()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stub = root / 'qemu'
            stub.write_text("""#!/bin/sh
echo call >> "$CALLS"
grep -q '"execute":"quit"' || exit 3
exit 0
""")
            stub.chmod(0o755)
            calls = root / 'calls'
            xdg = root / 'xdg'
            env = {'PATH': '/bin:/usr/bin', 'qemu': str(stub),
                   'audio_usb_bus': 'usb-bus.0', 'CALLS': str(calls),
                   'XDG_CACHE_HOME': str(xdg), 'HOME': str(root / 'home')}
            res = self.run_probe(probe, env)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.strip(), '1')
            self.assertTrue((xdg / 'psa-nac-emulator').is_dir())

            env['NAC_BUILD_CACHE'] = '0'
            off_xdg = root / 'off-xdg'
            env['XDG_CACHE_HOME'] = str(off_xdg)
            for _ in range(2):
                res = self.run_probe(probe, env)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(res.stdout.strip(), '1')
            self.assertEqual(len(calls.read_text().splitlines()), 3,
                             'NAC_BUILD_CACHE=0 must always run the probe')
            self.assertFalse(off_xdg.exists())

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
