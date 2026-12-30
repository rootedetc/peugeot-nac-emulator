"""Offline tests for snapshot identity and the launcher's automatic branch."""
import gzip
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import native_snapshot as snapshots
import native_snapshot_select as selector
from stock_full_boot import cpio_record


class IdentityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.files = [self.directory / name for name in
                      ('qemu', 'kernel', 'dtb', 'base', 'boot', 'root')]
        for path in self.files:
            path.write_bytes(path.name.encode())
        self.pack()
        self.inputs = self.files + ['sabrelite', '2G', '4', 'none', 'sdl', 'stock']
        self.identity = selector.fingerprint(*self.inputs)

    def pack(self, data=b'overlay', stamp=1):
        layer = cpio_record('stage', data, ino=stamp, mtime=stamp)
        self.files[4].write_bytes(b'base' + gzip.compress(layer, mtime=stamp))

    def test_repack_and_input_changes(self):
        self.pack(stamp=2)
        self.assertEqual(selector.fingerprint(*self.inputs), self.identity)
        for path in self.files[:4]:
            with self.subTest(path=path):
                original = path.read_bytes()
                path.write_bytes(b'changed')
                self.assertNotEqual(selector.fingerprint(*self.inputs), self.identity)
                path.write_bytes(original)
        self.pack(b'changed')
        self.assertNotEqual(selector.fingerprint(*self.inputs), self.identity)

    def test_host_cache_link_count_is_not_guest_content(self):
        def cached(count):
            layer = cpio_record('cached', b'content', mode=0o100644,
                                ino=count, nlink=count)
            self.files[4].write_bytes(b'base' + gzip.compress(layer))
            return selector.fingerprint(*self.inputs)
        self.assertEqual(cached(6), cached(7))

    def test_each_topology_field(self):
        for index in range(len(self.files), len(self.inputs)):
            with self.subTest(index=index):
                changed = self.inputs.copy()
                changed[index] = 'other'
                self.assertNotEqual(selector.fingerprint(*changed), self.identity)

    def test_record_survives_save_and_corrupt_manifest_is_rejected(self):
        snapshots.write_manifest(self.directory, state='prepared')
        subprocess.run([sys.executable, ROOT / 'tools/native_snapshot_select.py',
                        'record', self.directory, *self.inputs], check=True)
        snapshots.mark_saved(self.directory, qemu=self.files[0])
        selector.select(self.directory, self.inputs)
        snapshots.manifest_path(self.directory).write_text('{')
        with self.assertRaises(snapshots.SnapshotError):
            selector.select(self.directory, self.inputs)

    def test_saved_matching_only(self):
        for fields in ({}, dict(state='saved'), dict(state='prepared', identity=self.identity),
                       dict(state='saved', identity='other')):
            snapshots.write_manifest(self.directory, **fields)
            with self.assertRaises(ValueError):
                selector.select(self.directory, self.inputs)
        snapshots.write_manifest(self.directory, state='saved', identity=self.identity)
        selector.select(self.directory, self.inputs)


class LauncherTests(unittest.TestCase):
    def branch(self, settings='', valid=True):
        # Exercise the actual shell decision without staging firmware or starting QEMU.
        script = (ROOT / 'run-native-qemu.sh').read_text()
        start = script.index('snapshot_skip=\n')
        end = script.index('if [ -n "$snapshot_mode" ]; then', start)
        setup = """
        snapshot_mode= NAC_SNAPSHOT_DIR=. orig_pwd=$PWD vuc_persist=0
        NAC_CHIPIDEA_OTG=0
        snapshot_identity() { return 0; }
        python3() { return %d; }
        """ % (0 if valid else 1)
        return subprocess.run(['sh', '-c', setup + settings + '\n' + script[start:end]
                               + 'echo "$snapshot_mode"'], capture_output=True,
                              text=True, check=True)

    def test_auto_and_cold(self):
        self.assertEqual(self.branch().stdout.strip(), '--loadvm')
        for result in (self.branch(valid=False), self.branch('NAC_SNAPSHOT_DIR=/dev/null'),
                       self.branch('snapshot_identity() { return 1; }')):
            self.assertIn('NAC_SNAPSHOT_COLD', result.stderr)
            self.assertFalse(result.stdout.strip())

    def test_opt_out(self):
        for flag in ('cold_boot', 'gles_bridge', 'NAC_CHIPIDEA_OTG', 'guest_hook_flag',
                     'light', 'home_trace_plugin', 'usb_mp3_flag', 'nav_map_flag',
                     'audio_live', 'bt_hci'):
            with self.subTest(flag=flag):
                result = self.branch(flag + '=1')
                self.assertIn('NAC_SNAPSHOT_COLD', result.stderr)
                self.assertFalse(result.stdout.strip())

    def test_cli_aliases(self):
        for flag in ('--cold-boot', '--no-snapshot'):
            result = subprocess.run([ROOT / 'run-native-qemu.sh', flag, '--print-config'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
