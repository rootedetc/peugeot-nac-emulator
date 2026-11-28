"""Offline tests for the instant-boot (QEMU savevm/loadvm) lane.

No QEMU is started here. Covered:

* tools/qemu_rt3.py host knobs: NAC_RT_DISK_OVERLAY switches the SD drive to a
  qcow2 overlay without snapshot=on (the base keeps its read-only snapshot=on
  default), NAC_RT_LOADVM appends -loadvm <tag>, and invalid values are
  rejected before any QEMU exists.
* tools/instant_boot.py: overlay creation over the read-only firmware base
  (backing chain + base untouched), snapshot tag listing, lane_env per mode.
* tools/qmp_client.py against a fake QMP server: greeting/capabilities, event
  skipping, human-monitor-command success, and the exact error text of a failed
  savevm (the sd-card/slirp failure mode is surfaced verbatim).
* run-real.sh still parses (sh -n) with the new --resume/--snapshot options.
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_rt3  # noqa: E402
import instant_boot  # noqa: E402
from qmp_client import QmpClient, QmpError  # noqa: E402

TEST_OVERLAY = ROOT / 'emulator-rt/images/.test-instant-boot.qcow2'


class EnvGuard:
    """Save/restore the NAC_RT_DISK_OVERLAY / NAC_RT_LOADVM knobs."""

    KEYS = ('NAC_RT_DISK_OVERLAY', 'NAC_RT_LOADVM')

    def __enter__(self):
        self.saved = {k: os.environ.get(k) for k in self.KEYS}
        for k in self.KEYS:
            os.environ.pop(k, None)
        return self

    def __exit__(self, *exc):
        for k in self.KEYS:
            os.environ.pop(k, None)
        for k, v in self.saved.items():
            if v is not None:
                os.environ[k] = v


def argv_with(env):
    with EnvGuard():
        os.environ.update(env)
        return qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/initrd'), Path('/dtb'))


class TestQemuArgvKnobs(unittest.TestCase):
    def test_cold_default_keeps_snapshot_on_base(self):
        argv = argv_with({})
        drive = argv[argv.index('-drive') + 1]
        self.assertIn('snapshot=on', drive)
        self.assertIn('format=raw', drive)
        self.assertIn(str(qemu_rt3.ROOTFS_SD), drive)
        self.assertNotIn('-loadvm', argv)

    def test_overlay_replaces_drive_and_drops_snapshot(self):
        TEST_OVERLAY.parent.mkdir(parents=True, exist_ok=True)
        TEST_OVERLAY.write_bytes(b'')  # existence is what qemu_rt3 validates
        try:
            argv = argv_with({'NAC_RT_DISK_OVERLAY': str(TEST_OVERLAY)})
            drive = argv[argv.index('-drive') + 1]
            self.assertIn(str(TEST_OVERLAY), drive)
            self.assertIn('format=qcow2', drive)
            self.assertNotIn('snapshot=on', drive)
            # base image must not appear as the drive file any more
            self.assertNotIn(str(qemu_rt3.ROOTFS_SD), drive)
        finally:
            TEST_OVERLAY.unlink(missing_ok=True)

    def test_loadvm_appended_and_tag_validated(self):
        TEST_OVERLAY.write_bytes(b'')
        try:
            argv = argv_with({'NAC_RT_DISK_OVERLAY': str(TEST_OVERLAY),
                              'NAC_RT_LOADVM': 'nacready'})
            self.assertEqual(argv[argv.index('-loadvm') + 1], 'nacready')
            with self.assertRaises(SystemExit):
                argv_with({'NAC_RT_LOADVM': 'bad tag;rm'})
        finally:
            TEST_OVERLAY.unlink(missing_ok=True)

    def test_overlay_validation(self):
        with self.assertRaises(SystemExit):  # under firmware/
            with EnvGuard():
                os.environ['NAC_RT_DISK_OVERLAY'] = str(qemu_rt3.FW / 'x.qcow2')
                qemu_rt3.disk_overlay()
        with self.assertRaises(SystemExit):  # wrong suffix
            with EnvGuard():
                os.environ['NAC_RT_DISK_OVERLAY'] = '/tmp/x.img'
                qemu_rt3.disk_overlay()
        with self.assertRaises(SystemExit):  # outside the repo
            with EnvGuard():
                os.environ['NAC_RT_DISK_OVERLAY'] = '/tmp/x.qcow2'
                qemu_rt3.disk_overlay()
        with self.assertRaises(SystemExit):  # missing file
            with EnvGuard():
                os.environ['NAC_RT_DISK_OVERLAY'] = str(ROOT / 'emulator-rt/images/.nope.qcow2')
                qemu_rt3.disk_overlay()


class TestOverlayManagement(unittest.TestCase):
    def test_ensure_overlay_backed_by_readonly_base(self):
        overlay = ROOT / 'emulator-rt/images/.test-instant-overlay.qcow2'
        try:
            base_stat = qemu_rt3.ROOTFS_SD.stat()
            instant_boot.ensure_overlay(overlay, create=True)
            self.assertTrue(overlay.is_file())
            info = subprocess.run(['qemu-img', 'info', str(overlay)],
                                  capture_output=True, text=True, check=True).stdout
            self.assertIn('file format: qcow2', info)
            self.assertIn(str(qemu_rt3.ROOTFS_SD), info)  # backing file
            self.assertIn('backing file format: raw', info)
            # the base was not modified by creating/using the overlay
            after = qemu_rt3.ROOTFS_SD.stat()
            self.assertEqual((base_stat.st_size, base_stat.st_mtime_ns),
                             (after.st_size, after.st_mtime_ns))
            self.assertFalse(instant_boot.snapshot_present(overlay, 'nacready'))
            subprocess.run(['qemu-img', 'snapshot', '-c', 'nacready', str(overlay)],
                           check=True)
            self.assertTrue(instant_boot.snapshot_present(overlay, 'nacready'))
            subprocess.run(['qemu-img', 'snapshot', '-d', 'nacready', str(overlay)],
                           check=True)
            self.assertFalse(instant_boot.snapshot_present(overlay, 'nacready'))
        finally:
            overlay.unlink(missing_ok=True)

    def test_ensure_overlay_refuses_to_create_when_not_allowed(self):
        overlay = ROOT / 'emulator-rt/images/.test-should-not-exist.qcow2'
        with self.assertRaises(SystemExit):
            instant_boot.ensure_overlay(overlay, create=False)
        self.assertFalse(overlay.exists())


class TestLaneEnv(unittest.TestCase):
    def test_modes(self):
        overlay = ROOT / 'emulator-rt/images/x.qcow2'
        with EnvGuard():
            cold = instant_boot.lane_env('cold', overlay, 'nacready')
            self.assertNotIn('NAC_RT_DISK_OVERLAY', cold)
            self.assertNotIn('NAC_RT_LOADVM', cold)
            create = instant_boot.lane_env('create', overlay, 'nacready')
            self.assertEqual(create['NAC_RT_DISK_OVERLAY'], str(overlay))
            self.assertNotIn('NAC_RT_LOADVM', create)
            resume = instant_boot.lane_env('resume', overlay, 'nacready')
            self.assertEqual(resume['NAC_RT_DISK_OVERLAY'], str(overlay))
            self.assertEqual(resume['NAC_RT_LOADVM'], 'nacready')
            self.assertEqual(resume['NAC_RT_MODE'] if 'NAC_RT_MODE' in resume else 'combined',
                             'combined') if 'NAC_RT_MODE' in resume else None
            for env in (cold, create, resume):
                self.assertEqual(env['NAC_RT_W'], '1920')
                self.assertEqual(env['NAC_RT_PAYLOAD_MENU'], '0')


class FakeQmp(threading.Thread):
    """A minimal QMP server: greeting, capabilities, scripted command replies."""

    def __init__(self, path, replies):
        super().__init__(daemon=True)
        self.path = path
        self.replies = list(replies)  # list of dicts sent in order per command
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.listener.bind(str(path))
        self.listener.listen(1)

    def run(self):
        conn, _ = self.listener.accept()
        f = conn.makefile('rw')
        f.write(json.dumps({'QMP': {'version': {'qemu': {'major': 11}}}}) + '\n')
        f.flush()
        for line in f:
            req = json.loads(line)
            if req['execute'] == 'qmp_capabilities':
                f.write(json.dumps({'return': {}}) + '\n')
            else:
                reply = self.replies.pop(0) if self.replies else {'return': {}}
                if reply.get('event_first'):
                    f.write(json.dumps({'event': 'STOP', 'data': {}}) + '\n')
                f.write(json.dumps(reply['msg']) + '\n')
            f.flush()
        conn.close()


class TestQmpClient(unittest.TestCase):
    def test_human_monitor_and_error_text(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'qmp.sock'
            server = FakeQmp(path, [
                {'msg': {'return': 'State saved to snapshot "nacready"\n'}, 'event_first': True},
                {'msg': {'error': {'class': 'GenericError',
                                   'desc': "Device 'sd-card' does not support savevm"}}},
            ])
            server.start()
            with QmpClient(path, timeout=10) as qmp:
                out = qmp.human_monitor('savevm nacready')
                self.assertIn('nacready', out)
                with self.assertRaises(QmpError) as ctx:
                    qmp.human_monitor('savevm nacready')
                self.assertIn("Device 'sd-card' does not support savevm", str(ctx.exception))
                self.assertEqual(ctx.exception.error['class'], 'GenericError')
            server.join(timeout=5)

    def test_query_snapshots(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'qmp.sock'
            server = FakeQmp(path, [
                {'msg': {'return': [{'name': 'nacready', 'vm_state_size': 123}]}},
            ])
            server.start()
            with QmpClient(path, timeout=10) as qmp:
                snaps = qmp.query_snapshots()
                self.assertEqual(snaps[0]['name'], 'nacready')
            server.join(timeout=5)


class TestHelpersAndScript(unittest.TestCase):
    def test_nonblack_and_console_block(self):
        class F:
            pixels = bytes([0, 0, 0, 1, 2, 3, 0, 0, 0])
        self.assertEqual(instant_boot.nonblack(F()), 1)
        self.assertEqual(instant_boot.nonblack(None), 0)
        text = 'xx IB_BASE_BEGIN\n42\nIB_BASE_END yy'
        self.assertEqual(instant_boot.console_block(text, 'IB_BASE_BEGIN', 'IB_BASE_END'),
                         '\n42\n')

    def test_run_real_sh_parses(self):
        out = subprocess.run(['sh', '-n', str(ROOT / 'run-real.sh')],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        text = (ROOT / 'run-real.sh').read_text()
        self.assertIn('--resume)', text)
        self.assertIn('--snapshot)', text)


if __name__ == '__main__':
    unittest.main()
