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
                with self.assertRaises(snapshot.SnapshotError):
                    snapshot.prepare(directory, root, None)

    def test_prepare_creates_missing_parents(self):
        # The witness default snapshot dir is /tmp/opencode/nac-snap-slot<N>;
        # /tmp/opencode does not exist on a stock macOS host, so prepare must
        # create parents instead of failing before the save lane boots.
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'opencode' / 'nac-snap-slot3'
            root = Path(tmp) / 'root.img'
            with patch.object(subprocess, 'run'):
                snapshot.prepare(directory, root, None)
            self.assertTrue(directory.is_dir())

    def test_reject_incomplete_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'mnt-wt.img').touch()
            (directory / 'root.saved').touch()
            with self.assertRaises(ValueError):
                snapshot.validate(directory, None)
            (directory / 'vuc.saved').touch()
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

    def test_vuc_sync_vmstate_fields(self):
        # Renamed from a duplicate test_save_error_keeps_guest_alive: the
        # second definition shadowed the QMP save-error test above, so it
        # never ran.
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
        self.assertIn('NAC_SNAPSHOT_LOAD dir=$snapshot_dir', block)
        self.assertIn('NAC_VUC_HOME path=$NAC_VUC_HOME_TRIGGER_PATH', block)
        self.assertIn('--loadvm refused', block)
        self.assertIn('--qemu "$qemu"', block)
        self.assertIn('snapshot_topology_args=', block)
        self.assertIn('--usb-mp3 $usb_mp3_flag', block)
        self.assertIn('--nav-map $nav_map_flag', block)
        self.assertIn('--audio-live $audio_live', block)
        self.assertIn('--radio-mock $radio_mock', block)
        self.assertIn('--connectivity-mocks $connectivity_mocks', block)
        self.assertIn('--gal-layer-alpha $gal_layer_alpha', block)
        self.assertIn('check_unix_socket_path', text)
        self.assertIn('gal_layer_alpha=${NAC_STOCK_GAL_LAYER_ALPHA:-0}', text)

    def test_validate_missing_directory_fails_closed(self):
        missing = Path(tempfile.mkdtemp()) / 'no-such-snap'
        with self.assertRaises(snapshot.SnapshotError) as raised:
            snapshot.validate(missing, None)
        self.assertIn('snapshot directory missing', str(raised.exception))
        run = subprocess.run(
            [sys.executable, str(ROOT / 'tools/native_snapshot.py'),
             'validate', str(missing)],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn('snapshot directory missing', run.stderr)
        self.assertNotIn('Traceback', run.stderr)

    def test_validate_prepared_but_unsaved_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.qcow2').touch()
            with self.assertRaises(snapshot.SnapshotError) as raised:
                snapshot.validate(directory, None)
            self.assertIn('prepared but never saved', str(raised.exception))

    def test_validate_corrupt_disk_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').write_bytes(b'not-a-qcow2')
            with self.assertRaises(snapshot.SnapshotError) as raised:
                snapshot.validate(directory, None)
            self.assertIn('corrupt snapshot disk', str(raised.exception))
            self.assertIn('expected qcow2', str(raised.exception))

    def test_validate_fails_closed_on_qemu_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            snapshot.write_manifest(
                directory, state='saved', qemu_sha256='a' * 64)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu)
            self.assertIn('snapshot QEMU binary mismatch', str(raised.exception))
            self.assertIn('same qemu-system-arm', str(raised.exception))

    def test_validate_fails_closed_on_host_os_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os='Linux' if snapshot.host_os() != 'Linux' else 'Darwin')
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu)
            self.assertIn('snapshot host OS mismatch', str(raised.exception))

    def test_validate_fails_closed_on_device_topology_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            saved = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '1', 'radio_mock': '0',
                'connectivity_mocks': '0', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology=saved, **saved)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            current = dict(saved, usb_mp3='0', nav_map='1', audio_live='1',
                           audio_device='usb')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu,
                                      topology=current)
            message = str(raised.exception)
            self.assertIn('snapshot device topology mismatch', message)
            self.assertIn('usb_mp3 saved=1 current=0', message)
            self.assertIn('nav_map saved=0 current=1', message)
            self.assertIn('--usb-mp3/--nav-map/--audio-live', message)

    def test_validate_fails_closed_on_full_stack_mock_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            saved = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '0', 'radio_mock': '1',
                'connectivity_mocks': '1', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology=saved, **saved)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            current = dict(saved, radio_mock='0', connectivity_mocks='0',
                           gal_layer_alpha='1')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu,
                                      topology=current)
            message = str(raised.exception)
            self.assertIn('radio_mock saved=1 current=0', message)
            self.assertIn('connectivity_mocks saved=1 current=0', message)
            self.assertIn('gal_layer_alpha saved=0 current=1', message)
            self.assertIn('--connectivity-mocks/--gal-layer-alpha', message)

    def test_validate_fails_closed_when_old_snapshot_omits_enabled_mocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'root.saved').touch()
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            saved = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '0', 'radio_mock': '0',
                'mem': '2G', 'smp': '4',
            }
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology=saved, **saved)
            info = {'format': 'qcow2', 'snapshots': [{'name': 'nac-ready'}]}
            current = dict(saved, connectivity_mocks='1', gal_layer_alpha='0')
            with patch.object(subprocess, 'check_output',
                              return_value=json.dumps(info)):
                with self.assertRaises(snapshot.SnapshotError) as raised:
                    snapshot.validate(directory, None, qemu=qemu,
                                      topology=current)
            self.assertIn('connectivity_mocks saved=0 current=1',
                          str(raised.exception))

    def test_prepare_records_device_topology(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'snap'
            root = Path(tmp) / 'root.img'
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'qemu')
            topology = {
                'gal2d': '1', 'audio_live': '1', 'audio_device': 'usb',
                'nav_map': '1', 'usb_mp3': '1', 'radio_mock': '1',
                'connectivity_mocks': '1', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            with patch.object(subprocess, 'run'):
                snapshot.prepare(directory, root, None, qemu=qemu,
                                 topology=topology)
            manifest = json.loads((directory / 'snapshot.json').read_text())
            self.assertEqual(manifest['topology']['usb_mp3'], '1')
            self.assertEqual(manifest['radio_mock'], '1')
            self.assertEqual(manifest['connectivity_mocks'], '1')
            self.assertEqual(manifest['gal_layer_alpha'], '0')
            self.assertEqual(manifest['gal2d'], '1')
            self.assertEqual(manifest['host_os'], snapshot.host_os())
            self.assertFalse(manifest['installability_verified'])

    def test_gal2d_patch_migrates_register_state(self):
        text = (ROOT / 'tools/patches/qemu-11.1.4-nac-gal2d.patch').read_text()
        self.assertIn('VMStateDescription vmstate_nac_gal2d', text)
        self.assertIn('VMSTATE_UINT32_ARRAY(regs, NacGal2DState, 0x40 / 4)', text)
        self.assertIn('VMSTATE_UINT32(status, NacGal2DState)', text)
        self.assertIn('VMSTATE_UINT32(pixels, NacGal2DState)', text)
        self.assertIn('dc->vmsd = &vmstate_nac_gal2d', text)
        # CMD write runs the blit to completion before the vCPU continues, so
        # savevm cannot observe a half-finished rectangle.
        self.assertIn('nac_gal2d_set_status(s, nac_gal2d_exec(s, (uint32_t)value))',
                      text)

    def test_save_marks_manifest_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            sock = directory / 'qmp'
            qemu = directory / 'qemu-system-arm'
            qemu.write_bytes(b'qemu')
            with patch.object(snapshot, 'Qmp') as connect:
                client = connect.return_value
                client.cmd.side_effect = [{'return': ''}, {'return': {}}]
                snapshot.save(sock, qemu=qemu)
            manifest = json.loads((directory / 'snapshot.json').read_text())
            self.assertEqual(manifest['state'], 'saved')
            self.assertEqual(manifest['qemu_sha256'],
                             snapshot.qemu_sha256(qemu))
            self.assertFalse(manifest['vehicle_tested'])
            self.assertFalse(manifest['installable'])
            self.assertFalse(manifest['installability_verified'])
            self.assertEqual(manifest['host_os'], snapshot.host_os())

    def _inspect_fixture(self, tmp, **manifest):
        directory = Path(tmp)
        qemu = directory / 'qemu-system-arm'
        qemu.write_bytes(b'current-qemu')
        saved = {
            'gal2d': '1', 'audio_live': '1', 'audio_device': 'usb',
            'nav_map': '1', 'usb_mp3': '1', 'radio_mock': '1',
            'connectivity_mocks': '1', 'gal_layer_alpha': '0',
            'mem': '2G', 'smp': '4',
        }
        fields = dict(
            state='saved',
            qemu_sha256=snapshot.qemu_sha256(qemu),
            host_os=snapshot.host_os(),
            host_arch=snapshot.host_arch(),
            topology=saved, **saved)
        fields.update(manifest)
        snapshot.write_manifest(directory, **fields)
        (directory / 'root.saved').touch()
        return directory, qemu, saved

    def test_inspect_reports_full_stack_parity(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory, qemu, saved = self._inspect_fixture(tmp)
            report = snapshot.inspect(directory, qemu=qemu, topology=saved)
            self.assertTrue(report['compatible'])
            self.assertFalse(report['vehicle_tested'])
            self.assertFalse(report['installable'])
            self.assertFalse(report['installability_verified'])
            names = {check['name'] for check in report['checks']}
            for key in ('usb_mp3', 'nav_map', 'audio_live', 'radio_mock',
                        'connectivity_mocks'):
                self.assertIn('topology.%s' % key, names)
            text = snapshot.format_inspect_report(report)
            self.assertIn('compatible: true', text)
            self.assertIn('vehicle_tested=false', text)
            self.assertIn('topology saved:', text)
            self.assertIn('usb_mp3=1', text)
            self.assertIn('nav_map=1', text)
            self.assertTrue(any('Resume with matching flags:' in hint
                                for hint in report['hints']))

    def test_inspect_mismatch_diffs_are_actionable(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory, qemu, saved = self._inspect_fixture(tmp)
            current = dict(saved, usb_mp3='0', radio_mock='0',
                           connectivity_mocks='0', audio_live='0',
                           audio_device='none', nav_map='0')
            report = snapshot.inspect(directory, qemu=qemu, topology=current)
            self.assertFalse(report['compatible'])
            joined = ' '.join(report['mismatches'])
            self.assertIn('topology.usb_mp3 saved=1 current=0', joined)
            self.assertIn('topology.nav_map saved=1 current=0', joined)
            self.assertIn('topology.audio_live saved=1 current=0', joined)
            self.assertIn('topology.radio_mock saved=1 current=0', joined)
            self.assertIn('topology.connectivity_mocks saved=1 current=0', joined)
            self.assertTrue(any('--usb-mp3/--nav-map/--audio-live' in hint
                                for hint in report['hints']))
            run = subprocess.run(
                [sys.executable, str(ROOT / 'tools/native_snapshot.py'),
                 'inspect', str(directory), '--qemu', str(qemu),
                 '--usb-mp3', '0', '--nav-map', '0', '--audio-live', '0',
                 '--audio-device', 'none', '--radio-mock', '0',
                 '--connectivity-mocks', '0', '--gal2d', '1',
                 '--gal-layer-alpha', '0', '--mem', '2G', '--smp', '4'],
                capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertIn('MISMATCH topology.usb_mp3', run.stdout)
            self.assertIn('topology saved:', run.stdout)
            self.assertIn('topology current:', run.stdout)
            self.assertIn('compatible: false', run.stdout)
            self.assertNotIn('Traceback', run.stderr)

    def test_inspect_old_snapshot_omitted_full_stack_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            qemu = directory / 'qemu-system-arm'
            qemu.write_bytes(b'current-qemu')
            snapshot.write_manifest(
                directory, state='saved',
                qemu_sha256=snapshot.qemu_sha256(qemu),
                host_os=snapshot.host_os(),
                host_arch=snapshot.host_arch(),
                topology={'gal2d': '1', 'radio_mock': '0'})
            current = {
                'gal2d': '1', 'audio_live': '0', 'audio_device': 'none',
                'nav_map': '0', 'usb_mp3': '1', 'radio_mock': '0',
                'connectivity_mocks': '0', 'gal_layer_alpha': '0',
                'mem': '2G', 'smp': '4',
            }
            report = snapshot.inspect(directory, qemu=qemu, topology=current)
            self.assertFalse(report['compatible'])
            self.assertIn('topology.usb_mp3 saved=0 current=1',
                          ' '.join(report['mismatches']))

    def test_inspect_cli_json_and_host_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory, qemu, saved = self._inspect_fixture(
                tmp, host_os='Linux' if snapshot.host_os() != 'Linux' else 'Darwin')
            run = subprocess.run(
                [sys.executable, str(ROOT / 'tools/native_snapshot.py'),
                 'inspect', str(directory), '--qemu', str(qemu), '--json',
                 '--usb-mp3', '1', '--nav-map', '1', '--audio-live', '1',
                 '--audio-device', 'usb', '--radio-mock', '1',
                 '--connectivity-mocks', '1', '--gal2d', '1',
                 '--gal-layer-alpha', '0', '--mem', '2G', '--smp', '4'],
                capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            payload = json.loads(run.stdout)
            self.assertFalse(payload['compatible'])
            self.assertTrue(any(item.startswith('host_os ')
                                for item in payload['mismatches']))
            self.assertFalse(payload['installability_verified'])

    def test_witness_refuses_to_run_outside_the_gate(self):
        env = {k: v for k, v in os.environ.items() if k != 'NAC_QEMU_GATE_HELD'}
        run = subprocess.run([sys.executable,
                              str(ROOT / 'tools/native_snapshot_witness.py'),
                              '--out', tempfile.mkdtemp()], env=env,
                             capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('qemu_gate.sh', run.stderr)
