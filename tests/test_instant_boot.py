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
import rt_viewer  # noqa: E402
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


class TestParkProbeTransport(unittest.TestCase):
    """The probe port must be reachable from the host in BOTH ownership modes."""

    KEYS = ('NAC_RT_LOADVM', 'NAC_RT_STREAM_PARK', 'NAC_RT_STREAM_PARK_PORT',
            'NAC_QEMU_EXTRA', 'NAC_RT_PORT', 'NAC_RT_DISK_OVERLAY')

    def setUp(self):
        self._saved = {k: os.environ.get(k) for k in self.KEYS}

    def tearDown(self):
        for k, v in self._saved.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v

    def _clean(self):
        for k in self.KEYS:
            os.environ.pop(k, None)
        # argv-only tests must not depend on the host's live port state: the
        # pre-spawn guard refuses a probe port another lane already holds, and
        # here no QEMU is ever launched.
        os.environ['NAC_QEMU_ARGV_DRY'] = '1'

    def test_guest_booted_viewer_gets_the_probe_hostfwd(self):
        self._clean()
        argv = qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/i'), Path('/d'))
        nic = argv[argv.index('-nic') + 1]
        self.assertIn('hostfwd=tcp::5605-:10.0.2.15:5605', nic)
        os.environ['NAC_RT_STREAM_PARK_PORT'] = '5777'
        argv = qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/i'), Path('/d'))
        self.assertIn('hostfwd=tcp::5777-:10.0.2.15:5777', argv[argv.index('-nic') + 1])

    def test_no_forward_when_no_park_but_yes_on_a_loadvm_boot(self):
        self._clean()
        os.environ['NAC_RT_STREAM_PARK'] = '0'
        argv = qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/i'), Path('/d'))
        self.assertNotIn('hostfwd', argv[argv.index('-nic') + 1])
        self._clean()
        os.environ['NAC_RT_DISK_OVERLAY'] = str(TEST_OVERLAY)
        TEST_OVERLAY.parent.mkdir(parents=True, exist_ok=True)
        TEST_OVERLAY.write_bytes(b'')
        try:
            # a -loadvm boot is exactly where the forward is REQUIRED: the
            # restored bridge parks and only hostfwd can reach its listener
            os.environ['NAC_RT_LOADVM'] = 'nacready'
            argv = qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/i'), Path('/d'))
            self.assertIn('hostfwd=tcp::5605-:10.0.2.15:5605', argv[argv.index('-nic') + 1])
        finally:
            TEST_OVERLAY.unlink(missing_ok=True)

    def test_qemu_extra_is_a_plain_argument_list(self):
        self._clean()
        os.environ['NAC_QEMU_EXTRA'] = ('-netdev,user,id=n0p,hostfwd=tcp::5605-:10.0.2.15:5605,'
                                        '-device,imx.enet,netdev=n0p')
        argv = qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/i'), Path('/d'))
        # comma = argument boundary by design (a -netdev value carries its own
        # commas); the device pair is therefore spelled as two items
        self.assertEqual(argv[-4:], ['hostfwd=tcp::5605-:10.0.2.15:5605', '-device',
                                     'imx.enet', 'netdev=n0p'])
        self.assertEqual([a for a in argv if a.startswith('hostfwd=')],
                         ['hostfwd=tcp::5605-:10.0.2.15:5605'])
        self.assertIn('-netdev', argv)
        for bad in ('rm,/ -rf /', '-device;id=x', "-kernel,/nope"):
            os.environ['NAC_QEMU_EXTRA'] = bad
            with self.assertRaises(SystemExit):
                qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/i'), Path('/d'))
        os.environ['NAC_QEMU_EXTRA'] = '-loadvm,other'
        with self.assertRaises(SystemExit):
            qemu_rt3.qemu_argv('/qemu', Path('/tmp/run'), Path('/i'), Path('/d'))

    def test_gate_passes_the_extra_through_exported_only(self):
        gate = (ROOT / 'tools/qemu_gate.sh').read_text()
        self.assertIn('export NAC_QEMU_EXTRA', gate)
        # the gate never re-splits caller text (qemu_rt3 owns the grammar)
        self.assertNotIn('eval "$NAC_QEMU_EXTRA"', gate)


class TestOverlayManagement(unittest.TestCase):
    def test_ensure_overlay_backed_by_readonly_base(self):
        if not qemu_rt3.ROOTFS_SD.is_file():
            self.skipTest('rootfs-sd.img absent (gitignored firmware tree): '
                          'set NAC_ASSETS to the pinned checkout (see ASSETS.md)')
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

    def test_lane_env_carries_an_exported_bare_det_knob(self):
        """W90: NAC_PROFILE_DET is a BARE guest knob (not NAC_RT_*).

        lane_env starts from the caller env, so an exported NAC_PROFILE_DET=1
        must ride along verbatim into the launch env; unset stays unset
        (opt-in, guest default 0).
        """
        overlay = ROOT / 'emulator-rt/images/x.qcow2'
        with EnvGuard():
            os.environ.pop('NAC_PROFILE_DET', None)
            try:
                unset = instant_boot.lane_env('smoke', None, 'smoke')
                self.assertNotIn('NAC_PROFILE_DET', unset)
                os.environ['NAC_PROFILE_DET'] = '1'
                got = instant_boot.lane_env('smoke', None, 'smoke')
                self.assertEqual(got.get('NAC_PROFILE_DET'), '1')
            finally:
                os.environ.pop('NAC_PROFILE_DET', None)

    def test_lane_env_forwarded_keys_names_the_bare_knobs_explicitly(self):
        """The lane_env -> os.environ filter must not drop bare guest knobs.

        A NAC_RT_*-only filter silently measures the B8 det treatment "off"
        in the guest (run7/8 / B15 inert-knob class); the filter must forward
        the explicit bare names and nothing else generic.
        """
        env = {'NAC_RT_SMP': '4', 'NAC_QEMU_GATE_HELD': '1',
               'NAC_PROFILE_DET': '1', 'NAC_PROFILE_MOCK_OP1_TICKS': '15',
               'PATH': '/usr/bin', 'NAC_UNRELATED': '1', 'SECRET': 'x'}
        got = instant_boot.lane_env_forwarded_keys(env)
        self.assertEqual(got.get('NAC_PROFILE_DET'), '1')
        self.assertEqual(got.get('NAC_PROFILE_MOCK_OP1_TICKS'), '15')
        self.assertEqual(got.get('NAC_RT_SMP'), '4')
        self.assertEqual(got.get('NAC_QEMU_GATE_HELD'), '1')
        for dropped in ('PATH', 'NAC_UNRELATED', 'SECRET'):
            self.assertNotIn(dropped, got)

    def test_evidence_snapshot_records_the_bare_det_knob(self):
        """instant_boot evidence uses bench_boot.env_snapshot: the knob a run
        claims must appear in its recorded env (W90 honesty gap)."""
        import bench_boot
        snap = bench_boot.env_snapshot({'NAC_PROFILE_DET': '1',
                                        'NAC_RT_SMP': '4', 'PATH': '/x'})
        self.assertEqual(snap.get('NAC_PROFILE_DET'), '1')
        self.assertNotIn('PATH', snap)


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


class TestEvidenceJsonSafety(unittest.TestCase):
    """Regression for the smoke-1 lost evidence: a JSON-unsafe field must never
    kill the evidence write (the witness keeps a set of stream generations)."""

    def test_json_safe_handles_the_smoke1_shape(self):
        phases = {'hmi_generations': {9, 3, 5}, 'reconnect_markers': {},
                  't_first_frame_after_load_s': 1.25, 'reload': None}
        safe = instant_boot.json_safe({'phases': phases, 'path': Path('/x'),
                                       'raw': b'\x01\x02', 'nan': float('nan')})
        # must not raise (this is what json.dump(result) used to do)
        dumped = json.dumps(safe, allow_nan=False)
        back = json.loads(dumped)
        self.assertEqual(back['phases']['hmi_generations'], [3, 5, 9])
        self.assertEqual(back['path'], '/x')
        self.assertEqual(back['raw'], '0102')
        self.assertIsNone(back['nan'])

    def test_write_evidence_flushes_sets_on_every_exit(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'nested' / 'instant-smoke-smoke-1.json'
            result = {'mode': 'smoke', 'label': 'smoke-1', 'reason': 'ok',
                      'phases': {'hmi_generations': {4, 2}, 'done': False}}
            self.assertIsNone(instant_boot.write_evidence(path, result))
            data = json.loads(path.read_text())
            self.assertEqual(data['phases']['hmi_generations'], [2, 4])
            self.assertEqual(data['reason'], 'ok')

    def test_write_evidence_never_raises(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)  # a directory: open() fails with IsADirectoryError
            err = instant_boot.write_evidence(path, {'mode': 'smoke',
                                                     'phases': {'gens': {1}}})
            self.assertIsNotNone(err)
            self.assertIn('Error', err)


class TestParseInfoSnapshots(unittest.TestCase):
    SAMPLE = ('List of snapshots present on all disks:\r\n'
              'ID      TAG               VM_SIZE                DATE        VM_CLOCK     ICOUNT\r\n'
              '--      nacready          404 MiB 2026-11-28 16:43:38  0000:01:08.139         --\r\n')

    def test_parses_vm_state_size(self):
        parsed = instant_boot.parse_info_snapshots(self.SAMPLE, 'nacready')
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed['vm_state_bytes'], 404 * 1024 * 1024)
        self.assertEqual(parsed['vm_clock'], '0000:01:08.139')

    def test_missing_tag_or_zero_size_rejected(self):
        self.assertIsNone(instant_boot.parse_info_snapshots(self.SAMPLE, 'other'))
        zero = self.SAMPLE.replace('404 MiB', '0 KiB')
        parsed = instant_boot.parse_info_snapshots(zero, 'nacready')
        self.assertEqual(parsed['vm_state_bytes'], 0)  # caller requires > 0


class TestDropAllStreams(unittest.TestCase):
    def test_restore_barrier_blocks_stale_and_accepts_fresh(self):
        import socket
        import threading
        from rt_viewer import FRAME_HEADER, ViewerServer

        def send_frame(sock, width=4, height=4, seq=1):
            pixels = bytes((width * height * 3))
            sock.sendall(FRAME_HEADER.pack(b'NACF', seq, width, height, len(pixels)) + pixels)

        def pump(server, predicate, timeout=5.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                server.poll()
                if predicate():
                    return True
                time.sleep(0.01)
            return False

        with ViewerServer(port=0) as server:
            hold = threading.Event()

            def guest():
                with socket.create_connection(('127.0.0.1', server.port)) as sock:
                    send_frame(sock)
                    hold.wait(8)

            t = threading.Thread(target=guest, daemon=True)
            t.start()
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            self.assertTrue(server.can_queue(10, 10))
            gen_before = server.generation
            hmi_before = server.stream_generation('hmi')

            epoch = server.drop_all_streams('test loadvm')
            # Barrier contract: drop_all_streams returns the generation AS OF
            # the barrier (pre-bump). Everything accepted afterwards must be
            # strictly newer -- the first post-barrier connection lands on
            # epoch+1, so the production fresh-check `generation > epoch`
            # accepts exactly the first frame after the restore. (The old
            # assertGreater here encoded the post-bump value, which rejected
            # that first frame and starved the smoke interaction.)
            self.assertGreaterEqual(epoch, gen_before)
            # The smoke freshness baseline is the PER-STREAM counter: the
            # barrier must not move it (the next accept does), because
            # comparing a stream's 0..N counter with server.generation (36 in
            # smoke-2) can never become "newer".
            self.assertEqual(server.stream_generation('hmi'), hmi_before)
            self.assertIsNone(server.latest_frame, 'held frame must be cleared at the barrier')
            self.assertFalse(server.can_queue(10, 10), 'stale epoch must not accept input')
            hold.set()

            # fresh connection after the barrier -> new generation, input works
            with socket.create_connection(('127.0.0.1', server.port)) as sock:
                send_frame(sock, seq=2)
                self.assertTrue(pump(server, lambda: server.latest_frame is not None
                                     and server.generation > epoch))
                self.assertTrue(server.can_queue(10, 10))
                self.assertGreater(server.stream_generation('hmi'), hmi_before)


class TestRouterReset(unittest.TestCase):
    def test_reset_clears_press_debounce_and_focus(self):
        import nac_tile_router

        class FakeServer:
            def __init__(self):
                self.focus = 'media'
                self.streams = ()
                self.latest_frame = None

            def set_focus(self, name):
                self.focus = name

        server = FakeServer()
        with tempfile.TemporaryDirectory() as td:
            router = nac_tile_router.TileRouter(server, Path(td), log=lambda *a: None)
            router._press = (10, 10, 'hmi')
            router._last_launch['media'] = time.monotonic()
            router.reset()
            self.assertIsNone(router._press)
            self.assertEqual(router._last_launch, {})
            self.assertEqual(server.focus, 'hmi')


class TestStreamPark(unittest.TestCase):
    """Capture barrier: park before savevm, release through the mailbox.

    The bridge's PARKED marker lands in the guest-local HMI log (stderr
    redirect), so the driver waits for the host-observable effect: the HMI
    connection drops.
    """

    def setUp(self):
        self._state = dict(instant_boot.STATE)
        self._wait = instant_boot.PARK_WAIT_S
        instant_boot.PARK_WAIT_S = 1.0
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = Path(self.tmp.name)
        (self.run_dir / 'console.log').write_text('boot\n')
        instant_boot.STATE.clear()
        instant_boot.STATE.update({'run_dir': str(self.run_dir)})

    def tearDown(self):
        instant_boot.PARK_WAIT_S = self._wait
        instant_boot.STATE.clear()
        instant_boot.STATE.update(self._state)
        self.tmp.cleanup()

    def _console_append(self, text):
        with (self.run_dir / 'console.log').open('a') as f:
            f.write(text + '\n')

    def test_park_requires_the_hmi_socket_to_drop(self):
        server = _FakeServer()
        hmi = server._streams['hmi']
        info = instant_boot.park_request()
        # the stage stays pending while the poll loop runs; the drop is only
        # visible once server.poll() processed the EOF (simulated here by the
        # fake bridge closing the socket between polls)
        self.assertIsNone(instant_boot.park_poll(info, server))
        hmi.conn = None   # host sees EOF
        self.assertEqual(instant_boot.park_poll(info, server), 'parked')
        self.assertTrue(info['parked'])
        self.assertEqual(info['ack'], 'hmi-socket-dropped')
        self.assertEqual((self.run_dir / 'extra.cmd').read_text().strip(),
                         f'touch {instant_boot.PARK_FILE}')

    def test_park_timeout_is_reported_not_claimed(self):
        server = _FakeServer()
        info = instant_boot.park_request()
        info['t_request'] -= instant_boot.PARK_WAIT_S + 0.1
        self.assertEqual(instant_boot.park_poll(info, server), 'failed')
        self.assertFalse(info['parked'])
        self.assertIn('still connected', info['error'])

    def test_park_stage_never_blocks_the_poll_loop(self):
        # the smoke-6 lesson, as a contract: park_poll must return without
        # sleeping while the socket is still connected
        server = _FakeServer()
        info = instant_boot.park_request()
        t0 = time.monotonic()
        self.assertIsNone(instant_boot.park_poll(info, server))
        self.assertLess(time.monotonic() - t0, 0.5)

    def test_park_without_an_hmi_stream_times_out_fail_closed(self):
        server = _FakeServer()
        del server._streams['hmi']
        info = instant_boot.park_request()
        info['t_request'] -= instant_boot.PARK_WAIT_S + 0.1
        self.assertEqual(instant_boot.park_poll(info, server), 'failed')
        self.assertFalse(info['parked'])

    def test_unpark_writes_the_release_command(self):
        info = instant_boot.unpark_stream()
        self.assertTrue(info['sent'])
        self.assertEqual((self.run_dir / 'extra.cmd').read_text().strip(),
                         f'rm -f {instant_boot.PARK_FILE}')

    def test_bridge_source_uses_the_same_markers(self):
        # drift guard: the guest bridge latches on the file and prints exactly
        # the markers the driver waits for
        src = (ROOT / 'emulator-rt/guest-src/nac_stream_bridge.c').read_text()
        for token in (instant_boot.PARK_FILE, instant_boot.PARK_MARKER,
                      instant_boot.UNPARK_MARKER, 'NAC_RT_STREAM_PARK'):
            self.assertIn(token, src)


def _free_tcp_port():
    """An OS-allocated loopback port, so tests never collide with a lane."""
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


class _ReleaseServer:
    """A real ViewerServer whose probe port behaves like the parked bridge.

    A listener IS opened only while the guest is parked; a connection on it and
    byte 0x01 both record, which is exactly what the host must send.
    """

    def __init__(self, port, probe_port=None):
        self.port = port
        self.probe_port = probe_port if probe_port is not None else port + 100
        self._parked = True
        self.accepted = []
        self._listener = None

    def open_parked_listener(self, port=None):
        sock = socket.socket()
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('127.0.0.1', self.probe_port if port is None else port))
        self.probe_port = sock.getsockname()[1]
        sock.listen(1)
        sock.settimeout(5)
        self._listener = sock
        return sock

    def close_parked_listener(self):
        if self._listener is not None:
            self._listener.close()
            self._listener = None
        self._parked = False

    # ViewerServer surface the release path touches
    def stream_port(self, name):
        return self.port if name == 'hmi' else None

    @property
    def stream_ports(self):
        return {'hmi': self.port, 'media': self.port + 1}

    def probe_stream_release(self, port, timeout=2.0, label='park'):
        # The production method dials rt_viewer.HOST (the slirp gateway on a
        # QEMU-owned run); the test listener is on loopback.
        original = rt_viewer.HOST
        rt_viewer.HOST = '127.0.0.1'
        try:
            return rt_viewer.ViewerServer.probe_stream_release(self, port, timeout, label)
        finally:
            rt_viewer.HOST = original


class TestParkRelease(unittest.TestCase):
    """The post-restore release that does not depend on guest input."""

    def setUp(self):
        self._state = dict(instant_boot.STATE)
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = Path(self.tmp.name)
        (self.run_dir / 'console.log').write_text('')
        instant_boot.STATE.clear()
        instant_boot.STATE.update({'run_dir': str(self.run_dir)})
        self.env = {k: os.environ.get(k) for k in
                    ('NAC_RT_STREAM_PARK', 'NAC_RT_STREAM_PARK_AUTO_S',
                     'NAC_RT_STREAM_PARK_PORT')}
        os.environ.pop('NAC_RT_STREAM_PARK_PORT', None)

    def tearDown(self):
        for k, v in self.env.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
        instant_boot.STATE.clear()
        instant_boot.STATE.update(self._state)
        self.tmp.cleanup()

    def test_bridge_source_has_the_liveness_release(self):
        # drift guard: the guest implements exactly what the host sends
        src = (ROOT / 'emulator-rt/guest-src/nac_stream_bridge.c').read_text()
        for token in ('PARK_PROBE_BYTE 1', 'NAC_RT_STREAM_PARK_LISTEN',
                      'NAC_RT_STREAM_PARK_RELEASE', 'NAC_RT_STREAM_PARK_AUTO_S',
                      'NAC_RT_STREAM_PARK_PORT', 'stream_park_release_marker',
                      'clock_gettime'):
            self.assertIn(token, src)
        self.assertIn("'NAC_RT_STREAM_PARK_PORT'", (ROOT / 'tools/qemu_rt3.py').read_text())

    def test_probe_port_is_derived_from_the_bound_stream(self):
        class _Server:
            port = 5555

            def stream_port(self, name):
                return self.port if name == 'hmi' else None

        server = _Server()
        os.environ.pop('NAC_RT_STREAM_PARK_PORT', None)
        # +50 stays inside the lane's 100-port slot block (+100 would be the
        # next slot's hmi port under the fleet slot policy)
        self.assertEqual(instant_boot.park_probe_port(server), 5605)
        os.environ['NAC_RT_STREAM_PARK_PORT'] = '5757'
        self.assertEqual(instant_boot.park_probe_port(server), 5757)
        os.environ.pop('NAC_RT_STREAM_PARK_PORT', None)
        # an ephemeral port near the top of the range cannot be probed: say so
        # (None) instead of silently probing a truncated/wrong port
        server.port = 65500
        self.assertIsNone(instant_boot.park_probe_port(server))
        server.port = None
        self.assertIsNone(instant_boot.park_probe_port(server))

    def test_serial_ack_probe_sends_exactly_one_byte_0x01(self):
        server = _ReleaseServer(5555)
        listener = server.open_parked_listener(0)      # OS picks the probe port
        os.environ['NAC_RT_STREAM_PARK_PORT'] = str(server.probe_port)
        info = {'probe': None}
        self.assertIsNone(instant_boot.release_parked(info, server))
        conn, _ = listener.accept()
        conn.settimeout(3)
        self.assertEqual(conn.recv(16), b'\x01')
        self.assertEqual(conn.recv(16), b'')          # nothing else was sent
        conn.close()
        self.assertTrue(info['probe']['sent'])
        self.assertEqual(info['probe']['byte'], '01')
        server.close_parked_listener()

    def test_refused_probe_retries_then_fails_honestly(self):
        # Port listening but refuses (RESET) until the bridge latches, then the
        # burst gives up: the evidence must say "never accepted", not claim it.
        server = _ReleaseServer(5555, probe_port=_free_tcp_port())
        os.environ['NAC_RT_STREAM_PARK_PORT'] = str(server.probe_port)
        info = {'probe': None, 't_start': time.monotonic()}
        self.assertIsNone(instant_boot.release_parked(info, server))
        self.assertFalse(info['probe']['sent'])
        # the retry budget expires without the listener ever appearing
        info['t_start'] -= instant_boot.RELEASE_PROBE_BUDGET_S + 0.1
        self.assertEqual(instant_boot.release_parked(info, server), 'failed')
        self.assertIn('never accepted', info['error'])

    def test_probe_is_repeated_until_the_listener_appears(self):
        """resume-1 sent ONE probe at t=0, was refused, and never re-sent."""
        server = _ReleaseServer(5555, probe_port=_free_tcp_port())
        os.environ['NAC_RT_STREAM_PARK_PORT'] = str(server.probe_port)
        info = {'probe': None, 't_start': time.monotonic()}
        self.assertIsNone(instant_boot.release_parked(info, server))
        self.assertEqual(info['probe_attempts'], 1)
        # a second call inside the spacing window must NOT re-send
        self.assertIsNone(instant_boot.release_parked(info, server))
        self.assertEqual(info['probe_attempts'], 1)
        # the listener comes up (the guest's park window ran after restore)
        listener = server.open_parked_listener()
        info['t_last_probe'] -= instant_boot.RELEASE_PROBE_SPACING_S + 0.01
        self.assertIsNone(instant_boot.release_parked(info, server))
        self.assertGreaterEqual(info['probe_attempts'], 2)
        self.assertTrue(info['probe']['sent'])
        conn, _ = listener.accept()
        conn.settimeout(3)
        self.assertEqual(conn.recv(8), b'\x01')
        conn.close()
        server.close_parked_listener()

    def test_probe_gives_up_loudly_after_the_budget(self):
        server = _ReleaseServer(5555, probe_port=_free_tcp_port())
        os.environ['NAC_RT_STREAM_PARK_PORT'] = str(server.probe_port)
        info = {'probe': None,
                't_start': time.monotonic() - instant_boot.RELEASE_PROBE_BUDGET_S - 1}
        self.assertEqual(instant_boot.release_parked(info, server), 'failed')
        self.assertIn('never accepted', info['error'])
        self.assertTrue(info['gave_up'])
        # no repeated GAVE UP / no further connects
        before = info['probe_attempts']
        self.assertEqual(instant_boot.release_parked(info, server), 'failed')
        self.assertEqual(info['probe_attempts'], before)

    def test_accepted_probe_is_resent_until_the_release_is_proven(self):
        """Wave 3I runs 1-2: the probe was ACCEPTED at loadvm+0.055 s while the
        vCPU was frozen, probe_attempts stayed 1, and the byte was never
        re-sent -- "sent" proves only the host-side connect+send. The probe
        must be re-sent paced until a fresh frame proves the release."""
        server = _ReleaseServer(5555, probe_port=_free_tcp_port())
        os.environ['NAC_RT_STREAM_PARK_PORT'] = str(server.probe_port)
        listener = server.open_parked_listener()
        info = {'probe': None, 't_start': time.monotonic()}
        self.assertIsNone(instant_boot.release_parked(info, server))
        self.assertTrue(info['probe']['sent'])
        self.assertEqual(info['probe_attempts'], 1)
        conn, _ = listener.accept()
        conn.settimeout(3)
        self.assertEqual(conn.recv(8), b'\x01')   # first byte delivered
        conn.close()
        # inside the resend window: no re-send
        self.assertIsNone(instant_boot.release_parked(info, server))
        self.assertEqual(info['probe_attempts'], 1)
        # after the resend interval: the byte goes out AGAIN (the first one may
        # have been swallowed by a frozen guest)
        info['t_probe_resent'] = time.monotonic() - instant_boot.RELEASE_PROBE_RESEND_S - 0.01
        self.assertIsNone(instant_boot.release_parked(info, server))
        self.assertEqual(info['probe_attempts'], 2)
        conn, _ = listener.accept()
        conn.settimeout(3)
        self.assertEqual(conn.recv(8), b'\x01')
        conn.close()
        # once the fresh frame proves the release, re-sending stops
        info['released'] = True
        info['t_probe_resent'] = time.monotonic() - instant_boot.RELEASE_PROBE_RESEND_S - 0.01
        self.assertEqual(instant_boot.release_parked(info, server), 'released')
        self.assertEqual(info['probe_attempts'], 2)
        server.close_parked_listener()

    def test_console_unpark_is_requeued_with_a_retry_counter(self):
        """_watch_extra types a mailbox command only when extra.cmd CHANGES, so
        an unpark typed while the guest was frozen is never re-delivered."""
        info = {'t_start': time.monotonic()}
        instant_boot.requeue_console_unpark(info)
        # inside the resend window: nothing re-queued
        self.assertNotIn('console_retries', info)
        info['t_console_resent'] = time.monotonic() - instant_boot.CONSOLE_UNPARK_RESEND_S - 0.01
        instant_boot.requeue_console_unpark(info)
        self.assertEqual(info['console_retries'], 1)
        self.assertIn('unpark retry 1', (self.run_dir / 'extra.cmd').read_text())
        info['t_console_resent'] = time.monotonic() - instant_boot.CONSOLE_UNPARK_RESEND_S - 0.01
        instant_boot.requeue_console_unpark(info)
        self.assertEqual(info['console_retries'], 2)
        self.assertIn('unpark retry 2', (self.run_dir / 'extra.cmd').read_text())
        # once the release is proven, re-queueing stops
        info['released'] = True
        info['t_console_resent'] = time.monotonic() - instant_boot.CONSOLE_UNPARK_RESEND_S - 0.01
        instant_boot.requeue_console_unpark(info)
        self.assertEqual(info['console_retries'], 2)

    def test_hmi_tail_is_opt_in_so_park_markers_become_visible(self):
        self.assertEqual(instant_boot.PINNED_PROFILE['NAC_RT_HMI_TAIL'], '0')
        saved = dict(instant_boot.PINNED_PROFILE)
        old = os.environ.get('NAC_INSTANT_HMI_TAIL')
        try:
            os.environ['NAC_INSTANT_HMI_TAIL'] = '1'
            import importlib
            mod = importlib.import_module('instant_boot')
            reloaded = mod._pinned_hmi_tail() if hasattr(mod, '_pinned_hmi_tail') else None
            if reloaded is not None:
                self.assertEqual(reloaded, '1')
        finally:
            if old is None:
                os.environ.pop('NAC_INSTANT_HMI_TAIL', None)
            else:
                os.environ['NAC_INSTANT_HMI_TAIL'] = old
            instant_boot.PINNED_PROFILE.clear()
            instant_boot.PINNED_PROFILE.update(saved)

    def test_release_verdict_is_guest_side_and_names_its_mode(self):
        server = _ReleaseServer(5555)
        info = {'probe': {'sent': True}, 't_start': 0.0}
        self.assertIsNone(instant_boot.await_release_update(info, server, fresh_frame_at=None))
        self.assertEqual(instant_boot.await_release_update(info, server,
                                                          fresh_frame_at=1.25), 'released')
        self.assertEqual(info['mode'], 'cache-or-direct')
        self.assertEqual(info['fresh_frame_at_s'], 1.25)
        # the bridge markers are guest-local: absence is UNKNOWN, not timer
        self.assertFalse(info['bridge_markers']['timer'])

    def test_timer_marker_decides_the_mode_when_the_bridge_logs_it(self):
        server = _ReleaseServer(5555)
        (self.run_dir / 'console.log').write_text(
            'NAC_RT_STREAM_PARK_RELEASE reason=timer seconds=60\n'
            'NAC_RT_STREAM_UNPARKED reason=timer\n')
        info = {'probe': {'sent': True}, 't_start': 0.0}
        instant_boot.await_release_update(info, server, fresh_frame_at=61.0)
        self.assertEqual(info['mode'], 'timer')
        self.assertEqual(info['bridge_markers']['timer'], 1)

    def test_parked_capture_is_the_default_again(self):
        self.assertEqual(instant_boot.PINNED_PROFILE['NAC_RT_STREAM_PARK'], '1')
        # the probe owns the normal path; the timer gets its own measured run
        self.assertEqual(instant_boot.PINNED_PROFILE['NAC_RT_STREAM_PARK_AUTO_S'], '0')
        os.environ['NAC_RT_STREAM_PARK'] = '1'
        self.assertTrue(instant_boot.park_enabled())
        os.environ['NAC_RT_STREAM_PARK_AUTO_S'] = '0'
        self.assertEqual(instant_boot.park_auto_seconds(), 0)   # pinned: no timer
        os.environ['NAC_RT_STREAM_PARK_AUTO_S'] = '25'
        self.assertEqual(instant_boot.park_auto_seconds(), 25)
        os.environ.pop('NAC_RT_STREAM_PARK_AUTO_S')
        self.assertEqual(instant_boot.park_auto_seconds(), instant_boot.PARK_AUTO_DEFAULT_S)

    def test_release_cmd_is_the_guest_booted_transport(self):
        server = _ReleaseServer(5555)
        cmd = instant_boot.release_cmd(server)
        self.assertIn('./run-real.sh --resume', cmd)
        self.assertIn('forward host tcp::5605 -> guest 10.0.2.15:5605', cmd)
        # run-real.sh must actually install that forward and pre-enable the park
        script = (ROOT / 'run-real.sh').read_text()
        self.assertIn('NAC_QEMU_EXTRA="-netdev,user,id=n0p,hostfwd=tcp::$NAC_RT_STREAM_PARK_PORT', script)
        self.assertIn('export NAC_RT_STREAM_PARK=1', script)
        self.assertIn('--watch', script)


class TestConsoleAck(unittest.TestCase):
    """Restored-console delivery proof (qemu_rt3.ConsoleAck)."""

    class _Serial:
        def __init__(self, initial=b''):
            self.tail = initial
            self.received = len(initial)

        def feed(self, data):
            self.tail += data
            self.received += len(data)

        def contains(self, pattern):
            import re
            return re.search(pattern, self.tail) is not None

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_pristine_console_is_required_before_a_dry_probe(self):
        log = self._Serial(b'late output')
        ack = qemu_rt3.ConsoleAck(self.tmp.name, log, open(os.devnull, 'w'))
        self.assertFalse(ack.at_zero())
        self.assertFalse(ack.probe(_NullProc(), arm=False))
        self.assertEqual(ack.state, 'console-not-pristine')

    def test_dry_probe_is_never_claimed_delivered_without_the_console(self):
        log = self._Serial()
        ack = qemu_rt3.ConsoleAck(self.tmp.name, log, open(os.devnull, 'w'))
        self.assertTrue(ack.probe(_NullProc(), arm=False, delay=0))
        self.assertIsNone(ack.poll())
        self.assertEqual(ack.timeout(), 'silent')
        self.assertEqual(ack.evidence()['console_bytes_now'], 0)

    def test_armed_probe_is_acknowledged_by_its_own_output(self):
        log = self._Serial()
        ack = qemu_rt3.ConsoleAck(self.tmp.name, log, open(os.devnull, 'w'))
        self.assertTrue(ack.probe(_NullProc(), arm=True, delay=0))
        self.assertIn(qemu_rt3.CONSOLE_PROBE_ARM, ack.probe_line)
        log.feed(b'PRESENT\n')
        self.assertEqual(ack.poll(), 'present')
        self.assertTrue(ack.evidence()['armed'])

    def test_probe_is_one_short_paced_line(self):
        proc = _NullProc()
        ack = qemu_rt3.ConsoleAck(self.tmp.name, self._Serial(), open(os.devnull, 'w'))
        ack.probe(proc, arm=False, delay=0)
        ack.probe(proc, arm=True, delay=0)
        self.assertEqual(proc.written, b'test -e /tmp/nac-console-probe && echo PRESENT\n'
                                        b'touch /tmp/nac-console-probe; test -e '
                                        b'/tmp/nac-console-probe && echo PRESENT\n')
        self.assertLess(len(qemu_rt3.CONSOLE_PROBE_ARM) + len(qemu_rt3.CONSOLE_PROBE_DRY) + 2, 120)


class _NullProc:
    """Stand-in for the QEMU Popen: records the paced bytes, never exits."""

    def __init__(self):
        self.written = b''

    class _Stdin:
        def __init__(self, proc):
            self.proc = proc

        def write(self, data):
            self.proc.written += data

        def flush(self):
            pass

    @property
    def stdin(self):
        return self._Stdin(self)

    def poll(self):
        return None


class TestSpyMonitorOwnership(unittest.TestCase):
    """W88 regression: the Popen spy must not re-base the liveness monitor
    onto short-lived probes (w88-smoke-1 false 'qemu-died': the witness
    heartbeat's `qemu-system-arm --version` exited rc=0 in 0.1 s and the
    monitor attached to it tore down a healthy boot while QMP answered
    "running")."""

    def test_launcher_child_owns_the_monitor(self):
        self.assertTrue(instant_boot._spy_owns_monitor(
            ['/usr/bin/python3', '-u', 'tools/qemu_rt3.py', '--run-dir', '/tmp/x']))

    def test_real_qemu_boot_owns_the_monitor(self):
        self.assertTrue(instant_boot._spy_owns_monitor(
            ['/tmp/w88-i2c/bin/qemu-system-arm', '-M', 'sabrelite']))

    def test_version_probe_does_not_own_the_monitor(self):
        # bench_boot.host_snapshot(), spawned by every write_progress heartbeat
        self.assertFalse(instant_boot._spy_owns_monitor(
            ['/tmp/w88-i2c/bin/qemu-system-arm', '--version']))
        self.assertFalse(instant_boot._spy_owns_monitor(
            ['qemu-system-arm', '--version']))

    def test_other_probes_do_not_own_the_monitor(self):
        self.assertFalse(instant_boot._spy_owns_monitor(['pgrep', '-x', 'qemu-system-arm']))
        self.assertFalse(instant_boot._spy_owns_monitor(
            ['/usr/bin/python3', 'tools/prepare_rt.py']))
        self.assertFalse(instant_boot._spy_owns_monitor([]))


class TestFleetSlots(unittest.TestCase):
    """Three concurrent QEMUs: every port this lane uses comes from its slot."""

    KEYS = ('NAC_QEMU_SLOT', 'NAC_QEMU_SLOT_PREF', 'NAC_RT_SMP',
            'NAC_RT_PORT', 'NAC_RT_HMI_PORT', 'NAC_RT_STREAM_PARK_PORT')

    def setUp(self):
        self._saved = {k: os.environ.get(k) for k in self.KEYS}
        for k in self.KEYS:
            os.environ.pop(k, None)

    def tearDown(self):
        for k, v in self._saved.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v

    def test_ports_and_probe_follow_the_slot(self):
        for slot, base in ((1, 5555), (2, 5655), (3, 5755)):
            os.environ['NAC_QEMU_SLOT'] = str(slot)
            self.assertEqual(instant_boot.port_base(), base)
            self.assertEqual(instant_boot.lane_ports(), list(range(base, base + 7)))
            self.assertEqual(instant_boot.stream_names().split(',')[0], f'{base}=hmi')
            self.assertEqual(instant_boot.park_probe_port_now(), base + 50)

    def test_no_two_slots_share_a_port(self):
        seen = {}
        for slot in (1, 2, 3):
            os.environ['NAC_QEMU_SLOT'] = str(slot)
            ports = set(instant_boot.lane_ports()) | {instant_boot.park_probe_port_now()}
            for p in ports:
                self.assertNotIn(p, seen, f'port {p} used by slot {slot} and {seen.get(p)}')
                seen[p] = slot

    def test_probe_never_lands_on_another_slot_stream_base(self):
        # the regression this guard exists for: +100 would put slot 1's probe
        # on slot 2's hmi port
        for slot in (1, 2):
            os.environ['NAC_QEMU_SLOT'] = str(slot)
            probe = instant_boot.park_probe_port_now()
            for other in (1, 2, 3):
                os.environ['NAC_QEMU_SLOT'] = str(other)
                self.assertNotIn(probe, instant_boot.lane_ports())
            os.environ['NAC_QEMU_SLOT'] = str(slot)

    def test_lane_env_pins_the_slot_ports(self):
        os.environ['NAC_QEMU_SLOT'] = '2'
        env = instant_boot.lane_env('create', None, 'nacready')
        self.assertEqual(env['NAC_RT_PORT'], '5655')
        self.assertEqual(env['NAC_RT_HMI_PORT'], '5655')
        self.assertEqual(env['NAC_RT_STREAM_PARK_PORT'], '5705')
        self.assertEqual(env['NAC_QEMU_SLOT'], '2')

    def test_parallel_window_pins_smp_1_end_to_end(self):
        # data, not a module reload: reloading rebinds module-level objects
        # (STATE, _Fake* class references) that other tests already hold.
        os.environ['NAC_RT_SMP'] = '1'
        self.assertEqual(instant_boot._pinned_smp(), '1')
        saved = dict(instant_boot.PINNED_PROFILE)
        try:
            instant_boot.PINNED_PROFILE['NAC_RT_SMP'] = instant_boot._pinned_smp()
            env = instant_boot.lane_env('resume', None, 'nacready')
            self.assertEqual(env['NAC_RT_SMP'], '1')
        finally:
            instant_boot.PINNED_PROFILE.clear()
            instant_boot.PINNED_PROFILE.update(saved)
        self.assertEqual(instant_boot.PINNED_PROFILE['NAC_RT_SMP'], saved['NAC_RT_SMP'])

    def test_manifest_records_and_checks_the_slot(self):
        # build_manifest hashes the real boot files: rootfs-sd.img resolves
        # through NAC_ASSETS (tools/firmware_assets.py), but rt.cpio.gz is
        # THIS worktree's prepare_rt.py build product and is deliberately
        # not shared across checkouts.
        missing = [str(p) for p in (qemu_rt3.ROOTFS_SD, qemu_rt3.RT / 'rt.cpio.gz')
                   if not p.is_file()]
        if missing:
            self.skipTest('boot assets absent: ' + ', '.join(missing) +
                          ' (set NAC_ASSETS for the firmware tree; run '
                          'tools/prepare_rt.py for the runtime)')
        os.environ['NAC_QEMU_SLOT'] = '3'
        man = instant_boot.build_manifest(Path('/tmp/x.qcow2'), 'nacready')
        self.assertEqual(man['slot'], 3)
        self.assertEqual(man['probe_port'], 5805)
        self.assertEqual(man['ports'], '5755,5756,5757,5758,5759,5760,5761')
        os.environ['NAC_QEMU_SLOT'] = '1'
        self.assertNotEqual(man['slot'], instant_boot.slot_number())

    def test_run_real_shifts_ports_and_probe_by_slot(self):
        # The numbers now come from tools/qemu_slots.py (one port map for every
        # lane) instead of a second copy of the arithmetic in the shell. The
        # behaviour is pinned in tests/test_qemu_slots.py; here we only assert
        # that run-real.sh delegates and still uses slot-derived variables.
        script = (ROOT / 'run-real.sh').read_text()
        self.assertIn('import qemu_slots', script)
        self.assertIn('q.probe_port(s)', script)
        self.assertIn('IFS=\'|\' read -r SLOT PORT_BASE PARK_PROBE_PORT_DEFAULT', script)
        self.assertIn('--ports "$PORT_BASE-$((PORT_BASE + 6))"', script)


class TestProgressEvidence(unittest.TestCase):
    """A killed run must still leave its stage (create-5 wrote nothing)."""

    def setUp(self):
        self._state = dict(instant_boot.STATE)
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = Path(self.tmp.name)
        (self.run_dir / 'console.log').write_text('kernel booting\nNAC_HMI_START_BEGIN\n')
        instant_boot.STATE.clear()
        instant_boot.STATE.update({'run_dir': str(self.run_dir), 'mode': 'create',
                                   'label': 'probe', 'tag': 'nacready',
                                   'evidence_path': str(Path(self.tmp.name) / 'ev.json')})

    def tearDown(self):
        instant_boot.STATE.clear()
        instant_boot.STATE.update(self._state)
        self.tmp.cleanup()

    def test_progress_json_carries_the_stage_and_console_tail(self):
        instant_boot.write_progress('boot-wait-first-frame')
        data = json.loads(Path(instant_boot.STATE['evidence_path']).read_text())
        self.assertEqual(data['reason'], 'in-progress')
        self.assertEqual(data['stage'], 'boot-wait-first-frame')
        self.assertIn('NAC_HMI_START_BEGIN', data['console_tail'])
        self.assertGreater(data['console_bytes'], 0)
        self.assertFalse(data['installable'])

    def test_progress_never_overwrites_a_finished_run(self):
        instant_boot.STATE['finished'] = True
        instant_boot.write_progress('late')
        self.assertFalse(Path(instant_boot.STATE['evidence_path']).exists())

    def test_progress_is_throttled_but_always_writes_a_new_stage(self):
        instant_boot.write_progress('boot')
        first = Path(instant_boot.STATE['evidence_path']).stat().st_mtime_ns
        instant_boot.write_progress('boot')            # same stage: throttled
        self.assertEqual(Path(instant_boot.STATE['evidence_path']).stat().st_mtime_ns, first)
        instant_boot.write_progress('savevm')          # new stage: always written
        data = json.loads(Path(instant_boot.STATE['evidence_path']).read_text())
        self.assertEqual(data['stage'], 'savevm')

    def test_terminal_upgrade_keeps_the_stage_of_a_stopped_run(self):
        # the harness path: an in-progress JSON exists, then the run is stopped
        instant_boot.write_progress('boot-wait-first-frame')
        path = Path(instant_boot.STATE['evidence_path'])
        data = json.loads(path.read_text())
        self.assertEqual(data['reason'], 'in-progress')
        # main()'s finally performs exactly this upgrade
        data['reason'] = 'terminated-before-result'
        data['terminated_stage'] = data.get('stage')
        instant_boot.write_evidence(path, data)
        final = json.loads(path.read_text())
        self.assertEqual(final['reason'], 'terminated-before-result')
        self.assertEqual(final['terminated_stage'], 'boot-wait-first-frame')

    def test_stage_names_are_machine_readable(self):
        st = {'t_first_frame': None}
        self.assertEqual(instant_boot._stage_of('create', st), 'boot-wait-first-frame')
        st = {'t_first_frame': 71.0, 't_carousel_marker': 73.0}
        self.assertEqual(instant_boot._stage_of('create', st), 'create-ready-to-save')
        st = {'t_first_frame': 71.0, 't_carousel_marker': 73.0, 'savevm': {'valid': True}}
        self.assertEqual(instant_boot._stage_of('create', st), 'create-saved')
        rel = {'parked_capture': True, 'released': False}
        st = {'t_first_frame': 2.0}
        self.assertEqual(instant_boot._stage_of('resume', st, rel), 'resume-release-pending')


class TestManifest(unittest.TestCase):
    def setUp(self):
        self.overlay = ROOT / 'emulator-rt/images/.test-manifest.qcow2'
        self._sha = instant_boot.sha256_of
        self._qemu = instant_boot.qemu_version_line
        instant_boot.sha256_of = lambda p: 'deadbeef'
        instant_boot.qemu_version_line = lambda: 'QEMU emulator version 11.1.3 (test)'
        self._env = {k: os.environ.get(k) for k in
                     ('NAC_RT_SMP', 'NAC_RT_MEM', 'NAC_RT_NO_TABLET')}
        os.environ['NAC_RT_SMP'] = '4'
        os.environ['NAC_RT_MEM'] = '1G'
        os.environ['NAC_RT_NO_TABLET'] = '1'

    def tearDown(self):
        instant_boot.sha256_of = self._sha
        instant_boot.qemu_version_line = self._qemu
        for k, v in self._env.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
        self.overlay.unlink(missing_ok=True)
        instant_boot.manifest_path(self.overlay).unlink(missing_ok=True)

    def test_build_and_verify_roundtrip_plus_mismatch_rejection(self):
        if not qemu_rt3.ROOTFS_SD.is_file():
            self.skipTest('rootfs-sd.img absent (gitignored firmware tree): '
                          'set NAC_ASSETS to the pinned checkout (see ASSETS.md)')
        instant_boot.ensure_overlay(self.overlay, create=True)
        manifest = instant_boot.build_manifest(self.overlay, 'nacready')
        instant_boot.manifest_path(self.overlay).write_text(json.dumps(manifest))
        subprocess.run(['qemu-img', 'snapshot', '-c', 'nacready', str(self.overlay)], check=True)
        got, failures = instant_boot.verify_manifest(self.overlay, 'nacready')
        self.assertEqual(failures, [], failures)
        self.assertEqual(got['smp'], '4')
        # wrong tag refused
        _, failures = instant_boot.verify_manifest(self.overlay, 'othertag')
        self.assertTrue(any('tag' in f for f in failures))
        # topology drift in the captured manifest refused
        data = json.loads(instant_boot.manifest_path(self.overlay).read_text())
        data['smp'] = '2'
        instant_boot.manifest_path(self.overlay).write_text(json.dumps(data))
        _, failures = instant_boot.verify_manifest(self.overlay, 'nacready')
        self.assertTrue(any('smp' in f for f in failures), failures)
        # missing manifest refused
        instant_boot.manifest_path(self.overlay).unlink()
        _, failures = instant_boot.verify_manifest(self.overlay, 'nacready')
        self.assertTrue(any('no manifest' in f for f in failures))


class TestSmokeLaneEnv(unittest.TestCase):
    def test_smoke_uses_stock_base_without_overlay_or_loadvm(self):
        with EnvGuard():
            env = instant_boot.lane_env('smoke', None, 'smoke')
            self.assertNotIn('NAC_RT_DISK_OVERLAY', env)
            self.assertNotIn('NAC_RT_LOADVM', env)
            self.assertEqual(env['NAC_RT_SMP'], '4')
            self.assertEqual(env['NAC_RT_NO_TABLET'], '1')


class _FakeFrame:
    def __init__(self, w, h, seq=1, fill=1):
        self.width, self.height, self.sequence = w, h, seq
        self.pixels = bytes([fill]) * (w * h * 3)


class _FakeStream:
    def __init__(self, name, gen=1):
        self.name = name
        self.generation = gen
        self.frame_generation = gen
        self.conn = object()   # a live connection (None only once parked)


class _FakeServer:
    """Just enough ViewerServer for instant_boot.Interaction (no sockets)."""

    def __init__(self):
        self._streams = {'hmi': _FakeStream('hmi'), 'media': _FakeStream('media')}
        self.stream_frames = {'hmi': _FakeFrame(1920, 720)}
        self.focus = 'hmi'
        self.queued = []
        self.can = True

    def can_queue(self, x, y, scale=1):
        return self.can and self._streams['hmi'].frame_generation == self._streams['hmi'].generation

    def queue_input(self, kind, x, y, scale=1):
        if not self.can_queue(x, y):
            return False
        self.queued.append((kind, x, y))
        return True


class TestInteractionMachine(unittest.TestCase):
    """The resume/smoke interaction proof, offline: non-blocking stages, fresh
    generation required, real app frame + guest HOME delta verdict."""

    def setUp(self):
        self._state = dict(instant_boot.STATE)
        self._home_wait = instant_boot.HOME_WAIT_S
        instant_boot.HOME_WAIT_S = 0.4
        self.tmp = tempfile.TemporaryDirectory()
        run_dir = Path(self.tmp.name)
        (run_dir / 'console.log').write_text('boot\n')
        instant_boot.STATE.clear()
        instant_boot.STATE.update({'run_dir': str(run_dir), 'tile': 'media'})
        self.run_dir = run_dir

    def tearDown(self):
        instant_boot.HOME_WAIT_S = self._home_wait
        instant_boot.STATE.clear()
        instant_boot.STATE.update(self._state)
        self.tmp.cleanup()

    def _con(self):
        return (self.run_dir / 'console.log').read_text()

    def _append(self, text):
        with (self.run_dir / 'console.log').open('a') as f:
            f.write(text + '\n')

    def _advance_to_home_cmd(self, inter, server, st):
        # wait_input -> click
        for _ in range(50):
            inter.step(st)
            if inter.stage != 'wait_input':
                break
            time.sleep(0.01)
        self.assertEqual(inter.stage, 'app_frame')
        self.assertEqual(len(server.queued), 3)  # tile move/press/release
        # router markers + real app frame
        self._append('NAC_TILE_ROUTER_QUEUED tile=media seq=1')
        self._append('NAC_TILE_APP_LAUNCH tile=media pid=1 port=5556')
        server.stream_frames['media'] = _FakeFrame(1280, 720, seq=9)
        server._streams['media'].generation = 2
        server._streams['media'].frame_generation = 2
        for _ in range(50):
            inter.step(st)
            if inter.stage != 'app_frame':
                break
            time.sleep(0.01)
        self.assertEqual(inter.stage, 'home_cmd')

    def test_tile_open_and_stock_0x20_home_proof(self):
        server = _FakeServer()
        server._streams['hmi'].generation = 5
        server._streams['hmi'].frame_generation = 5
        inter = instant_boot.Interaction(server, 'media', epoch=4, base_rel=time.monotonic())
        st = {}
        self._advance_to_home_cmd(inter, server, st)
        self.assertIsNotNone(st.get('t_input_ready_s'))
        self.assertTrue(inter.click['queued'])
        self.assertTrue(inter.click['open'])
        # HOME is the stock 0x20 command through the guest mailbox, not a click
        verdict = inter.step(st)
        self.assertIsNone(verdict)
        self.assertEqual(inter.stage, 'home_proof')
        self.assertEqual((self.run_dir / 'extra.cmd').read_text().strip(),
                         instant_boot.HOME_CMD)
        self.assertNotIn((0, 120, 150), server.queued)
        # guest proof: broker REPLY ok AND a NEW counted requestShow
        self._append('NAC_TILE_HOME_CMD sent=1 command=32 '
                     'client=HMIInternalApplication reply=ok')
        self._append(instant_boot.HOME_SHOW_MARKER + ' id=0x2')
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and verdict is None:
            verdict = inter.step(st)
            time.sleep(0.01)
        self.assertEqual(verdict, 'ok', inter.home)
        self.assertTrue(inter.home['attempted'])
        self.assertTrue(inter.home['cmd_reply_ok'])
        self.assertEqual(inter.home['proof'], 'guest-hmi-carousel-show')
        self.assertTrue(inter.home['pass'])
        self.assertEqual(inter.home['shows_delta'], 1)
        self.assertEqual(len(server.queued), 3, 'only the tile click may be sent')

    def test_home_without_new_requestshow_is_a_fail(self):
        server = _FakeServer()
        server._streams['hmi'].generation = 5
        server._streams['hmi'].frame_generation = 5
        inter = instant_boot.Interaction(server, 'media', epoch=4, base_rel=time.monotonic())
        st = {}
        self._advance_to_home_cmd(inter, server, st)
        inter.step(st)
        # the broker answers ok, but the HMI never opens the carousel again
        self._append('NAC_TILE_HOME_CMD sent=1 command=32 '
                     'client=HMIInternalApplication reply=ok')
        verdict = None
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and verdict is None:
            verdict = inter.step(st)
            time.sleep(0.02)
        self.assertEqual(verdict, 'fail')
        self.assertFalse(inter.home['pass'])
        self.assertEqual(inter.home['proof'], 'none')
        self.assertTrue(inter.click['open'], 'the tile proof itself still stands')

    def test_home_broker_error_is_a_fail_without_host_focus(self):
        server = _FakeServer()
        server._streams['hmi'].generation = 5
        server._streams['hmi'].frame_generation = 5
        inter = instant_boot.Interaction(server, 'media', epoch=4, base_rel=time.monotonic())
        st = {}
        self._advance_to_home_cmd(inter, server, st)
        inter.step(st)
        self._append('NAC_TILE_HOME_CMD sent=0 command=32 '
                     'client=HMIInternalApplication reply=error=ServiceUnknown')
        verdict = None
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and verdict is None:
            verdict = inter.step(st)
            time.sleep(0.02)
        self.assertEqual(verdict, 'fail')
        self.assertFalse(inter.home['pass'])
        self.assertEqual(inter.home['proof'], 'none')
        self.assertIn('broker', inter.home.get('error', ''))

    def test_stale_epoch_is_not_input_ready(self):
        server = _FakeServer()
        server._streams['hmi'].generation = 3
        server._streams['hmi'].frame_generation = 3   # no frame on the NEW conn yet
        inter = instant_boot.Interaction(server, 'media', epoch=3, base_rel=time.monotonic())
        inter.input_deadline = 0.2
        st = {}
        verdict = None
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline and verdict is None:
            verdict = inter.step(st)
            time.sleep(0.02)
        self.assertEqual(verdict, 'fail')
        self.assertIsNone(st.get('t_input_ready_s'))
        self.assertEqual(server.queued, [], 'no click may be sent on a stale epoch')


class TestSmokePostLoadGuard(unittest.TestCase):
    """Wave 3I regression guards for the smoke post-loadvm poll loop.

    The W90 w90-det-smoke run (evidence/w90-qemu-unified-instant-boot-2026-12-18-
    slot8/instant-smoke/) ended ONE poll (~50 ms) after loadvm with
    reason=interaction-incomplete, t_first_frame_after_load_s=null and reconnect
    markers=0: commit 146319e1 had moved the final finish() into a trailing
    `if inter is not None:` block that ran EVERY poll, so a poll in which the
    interaction was still waiting (verdict None) ended the run before the
    restored bridge could reconnect and re-send its cached frame. The fix
    (a) keeps the run polling while verdict is None, (b) drives the
    input-independent release transports (probe port 0x01, in-band CLI when
    NAC_INSTANT_RELEASE_DIAG=1) every waiting poll -- post-load AND post-reload,
    because the second loadvm rewinds the guest onto the parked snapshot again --
    and (c) makes the bridge's probe/timer release permanent by unlinking the
    park marker file (the input loop re-parks whenever the file exists, so a
    probe release without a working console UART never reached the reconnect
    branch: resume-1 2026-11-29, probe accepted, 0 console bytes, no frame).
    These guards pin that structure on the real sources (no QEMU).
    """

    @classmethod
    def setUpClass(cls):
        import ast
        cls.ast = ast
        cls.source = (ROOT / 'tools/instant_boot.py').read_text()
        cls.tree = ast.parse(cls.source)

    def _seg(self, node):
        return self.ast.get_source_segment(self.source, node) or ''

    def _find(self, pred, root=None):
        for node in self.ast.walk(root if root is not None else self.tree):
            if pred(node):
                return node
        return None

    def _smoke_branch(self):
        witness = self._find(lambda n: isinstance(n, self.ast.FunctionDef)
                             and n.name == 'witness')
        self.assertIsNotNone(witness, 'witness() not found')
        step = self._find(lambda n: isinstance(n, self.ast.FunctionDef)
                          and n.name == 'step', root=witness)
        self.assertIsNotNone(step, 'witness.step not found')
        node = self._find(
            lambda n: isinstance(n, self.ast.If)
            and "mode == 'smoke'" in self._seg(n.test)
            and 'inter.step(st)' in self._seg(n), root=step)
        self.assertIsNotNone(node, 'smoke branch with the post-load interaction not found')
        return node

    def _post_load_block(self):
        """The `if inter is not None:` block that owns `verdict = inter.step(st)`."""
        smoke = self._smoke_branch()
        node = self._find(
            lambda n: isinstance(n, self.ast.If)
            and any(isinstance(s, self.ast.Assign)
                    and 'inter.step(st)' in self._seg(s) for s in n.body),
            root=smoke)
        self.assertIsNotNone(node, 'post-load interaction block not found')
        return node

    def _finish_returns(self, node):
        out = []
        for sub in self.ast.walk(node):
            if (isinstance(sub, self.ast.Return)
                    and isinstance(sub.value, self.ast.Call)
                    and isinstance(sub.value.func, self.ast.Name)
                    and sub.value.func.id == 'finish'):
                out.append(sub)
        return out

    def test_waiting_poll_returns_without_finishing(self):
        block = self._post_load_block()
        body = block.body
        self.assertGreaterEqual(len(body), 2)
        guard = body[1]
        self.assertIsInstance(guard, self.ast.If)
        self.assertIn('verdict is None', self._seg(guard.test),
                      'the waiting path must be an explicit verdict-is-None guard')
        guard_seg = self._seg(guard)
        self.assertEqual(self._finish_returns(guard), [],
                         'a waiting poll must never reach finish()')
        last = guard.body[-1]
        self.assertIsInstance(last, self.ast.Return)
        self.assertIsInstance(last.value, self.ast.Constant)
        self.assertIsNone(last.value.value, 'the waiting path returns None (keep polling)')
        # every finish() in the block sits AFTER the guard in body order, so it
        # is reachable only when the interaction produced a real verdict
        guard_idx = body.index(guard)
        for idx, stmt in enumerate(body):
            for ret in self._finish_returns(stmt):
                self.assertGreater(idx, guard_idx,
                                   'finish() reachable while the interaction waits')

    def test_waiting_poll_drives_the_input_independent_release(self):
        block = self._post_load_block()
        guard_seg = self._seg(block.body[1])
        self.assertIn('advance_diag_release(release, server, now)', guard_seg)
        self.assertIn('release_parked(release, server)', guard_seg)

    def test_loadvm_initialises_the_release_state(self):
        seg = self._seg(self._smoke_branch())
        self.assertIn("release['console'] = st['unpark']", seg)
        self.assertIn("release['t_start_inband'] = rel()", seg)
        # a fresh post-restore frame is recorded as the release proof
        self.assertIn('await_release_update(release, server', seg)

    def test_post_reload_drives_the_release_again(self):
        smoke = self._smoke_branch()
        node = self._find(
            lambda n: isinstance(n, self.ast.If)
            and "st.get('reload')" in self._seg(n.test)
            and 'post-reload' in self._seg(n), root=smoke)
        self.assertIsNotNone(node, 'post-reload branch not found')
        seg = self._seg(node)
        self.assertIn('advance_diag_release(rrel, server, now)', seg)
        self.assertIn('release_parked(rrel, server)', seg)
        # the reload setup re-arms a fresh release state + console unpark
        smoke_seg = self._seg(smoke)
        self.assertIn("st['reload']['release'] = rrel", smoke_seg)
        self.assertIn("rrel['console'] = unpark_stream()", smoke_seg)

    def test_parse_pc_extracts_the_arm_register_line(self):
        sample = ('CPU#0\nR00=80cdea20 R01=00000000 R02=0000f2f2 R03=00000000\n'
                  'R12=00000000 R13=00000000 R14=00000000 R15=801a2b40\n'
                  'PSR=60000010\n')
        self.assertEqual(instant_boot._parse_pc(sample), '801a2b40')
        x86 = 'RIP=00000000001a2b40 RFL=00000246\n'
        self.assertEqual(instant_boot._parse_pc(x86), '00000000001a2b40')
        pc_spelling = 'PC=001a2b40 CPSR=60000010\n'
        self.assertEqual(instant_boot._parse_pc(pc_spelling), '001a2b40')
        self.assertIsNone(instant_boot._parse_pc('no registers here'))
        self.assertIsNone(instant_boot._parse_pc(''))

    def test_bridge_probe_release_is_permanent(self):
        src = (ROOT / 'emulator-rt/guest-src/nac_stream_bridge.c').read_text()
        # park_window_step must unlink the marker on a probe/timer release:
        # the input loop re-enters the park branch whenever the file exists,
        # so without the unlink a probe release re-parks on the next iteration
        # and the reconnect branch is never reached.
        start = src.index('static int park_window_step')
        end = src.index('return release;', start)
        window = src[start:end]
        self.assertIn('stream_park_release_reason != 0', window)
        self.assertIn('unlink(stream_park_path);', window)
        # the CLI-inband release keeps its own unlink (drift guard on both)
        self.assertGreaterEqual(src.count('unlink(stream_park_path)'), 2)


if __name__ == '__main__':
    unittest.main()
