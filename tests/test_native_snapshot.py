import json
import os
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

    def test_save_reuses_an_attached_qmp_client(self):
        """A -qmp unix socket serves ONE client. An observer that already holds
        it (every witness: screendumps + input events) must not make `save`
        open a second connection, which would block on the greeting forever."""
        with patch.object(snapshot, 'Qmp') as connect:
            client = connect.return_value
            client.cmd.side_effect = [{'return': ''}, {'return': {}}]
            snapshot.save('test', client=client)
            connect.assert_not_called()
            client.close.assert_not_called()
            self.assertEqual([c.args[0]['execute'] for c in client.cmd.call_args_list],
                             ['human-monitor-command', 'quit'])

    def test_save_error_keeps_guest_alive(self):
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

    def test_seed_patch_is_portable(self):
        """The overlay staging must be POSIX; macOS-only copyfile(3) silently
        produced no saved state on a Linux host (and the launcher refused to
        start there at all)."""
        patch = (ROOT / 'tools/patches/qemu-snapshot-seed.patch').read_text()
        self.assertNotIn('__APPLE__', patch)
        self.assertNotIn('copyfile', patch)
        self.assertIn('nac_snapshot_seed', patch)
        self.assertIn('link(tmp_filename, saved)', patch)
        self.assertIn('unlink(saved)', patch)
        # block.c is owned by exactly one patch now.
        secure = (ROOT / 'tools/patches/qemu-arm-secure-cp15-migrate.patch').read_text()
        self.assertNotIn('block.c', secure)
        build = (ROOT / 'tools/build_qemu_native.sh').read_text()
        self.assertIn('qemu-snapshot-seed.patch', build)

    def test_launcher_snapshot_platform_contract(self):
        """savevm/loadvm are POSIX lanes: no Darwin-only exit, a private
        TMPDIR for the staged child, and a QMP socket on both lanes."""
        text = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertNotIn('= Darwin ] || exit 2', text)
        block = text.split('if [ -n "$snapshot_mode" ]; then', 1)[1]
        block = block.split('if [ -n "${NAC_NATIVE_QMP:-}" ]', 1)[0]
        self.assertIn('Darwin)', block)
        self.assertIn('Linux)', block)
        self.assertIn('TMPDIR=$snapshot_dir', block)
        self.assertIn('NAC_NATIVE_QMP=${NAC_NATIVE_QMP:-$snapshot_dir/qmp}', block)
        # the socket default must not sit only in the --savevm branch
        save_branch = block.split('else', 1)[0]
        self.assertNotIn('NAC_NATIVE_QMP', save_branch)

    def test_witness_refuses_to_run_outside_the_gate(self):
        env = {k: v for k, v in os.environ.items() if k != 'NAC_QEMU_GATE_HELD'}
        run = subprocess.run([sys.executable,
                              str(ROOT / 'tools/native_snapshot_witness.py'),
                              '--out', tempfile.mkdtemp()], env=env,
                             capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('qemu_gate.sh', run.stderr)
