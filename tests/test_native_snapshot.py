import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import native_snapshot as snapshot


class NativeSnapshotTest(unittest.TestCase):
    def test_create_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'new'
            root = Path(tmp) / 'root.img'
            with patch.object(subprocess, 'run') as run:
                snapshot.prepare(directory, root, None)
                run.assert_called_once_with(
                    ['qemu-img', 'create', '-f', 'qcow2', '-b', str(root),
                     '-F', 'raw', directory / 'root.qcow2'], check=True)
                with self.assertRaises(FileExistsError):
                    snapshot.prepare(directory, root, None)

    def test_reject_incomplete_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'mnt-wt.img').touch()
            with self.assertRaises(ValueError):
                snapshot.validate(directory, None)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            with patch.object(subprocess, 'check_output', side_effect=[
                    json.dumps(info), '{"format":"qcow2"}']):
                with self.assertRaises(ValueError):
                    snapshot.validate(directory, 'enabled')

    def test_save_error_keeps_guest_alive(self):
        with patch.object(snapshot, 'Qmp') as connect:
            client = connect.return_value
            client.cmd.return_value = {'return': 'Error: migration blocked'}
            with self.assertRaises(RuntimeError):
                snapshot.save('test')
            self.assertEqual(client.cmd.call_count, 1)
            client.close.assert_called_once()

    def test_vuc_migration(self):
        patch_text = (ROOT / 'tools/patches/qemu-vuc-sync.patch').read_text()
        for field in ('UINT32(vuc_home_seen', 'UINT8(vuc_rx_seq',
                      'TIMER_PTR(vuc_clock'):
            self.assertIn('VMSTATE_' + field, patch_text)
        self.assertNotIn('VMSTATE_TIMER_PTR(vuc_home_poll', patch_text)

    def test_cocoa_dry_run(self):
        cmd = [ROOT / 'run-native-qemu.sh', '--stock-ui', '--display', 'cocoa',
               '--scale', '2', '--loadvm', 'test', '--print-config']
        output = subprocess.check_output(cmd, text=True)
        self.assertIn('display=cocoa,zoom-to-fit=on', output)
        self.assertIn('--loadvm', output)
        self.assertNotEqual(subprocess.run(cmd + ['--savevm', 'test']).returncode, 0)

    def test_snapshot_lane_is_macos_only_with_a_reason(self):
        """A Linux host must hear why --savevm/--loadvm cannot work there.

        The capture path is the __APPLE__ block (block.c copyfile + link) of
        tools/patches/qemu-arm-secure-cp15-migrate.patch, so a Linux arm-softmmu
        build legitimately has none; the launcher used to drop that with a bare
        exit 2.
        """
        launcher = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertIn('is macOS-only', launcher)
        self.assertIn('__APPLE__', launcher)
        self.assertNotIn('[ "$(uname -s)" = Darwin ] || exit 2', launcher)
        patch = (ROOT / 'tools/patches'
                 / 'qemu-arm-secure-cp15-migrate.patch').read_text()
        self.assertIn('#ifdef __APPLE__', patch)
