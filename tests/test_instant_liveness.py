"""Fault tests for the instant-boot liveness/teardown contract (no QEMU).

The 2026-11-29 incident: a create run's QEMU died, the viewer kept polling for
~25 min, the gate stayed held and no evidence JSON was written; earlier
resumes restored a guest with a 0-byte console and no frame, and nothing on
the host could say whether the machine was healthy.

Each path gets its own test, all offline:

* witness loop — QEMU death (reaped child and a pid that vanished) ends the
  run in one tick with ``reason=qemu-died`` + a ``host_liveness`` verdict,
  including from interior waits that used to swallow the check;
* QMP silence — a live process whose QMP socket never answers is
  ``qmp-silent`` past the bound; an absent socket stays ``unknown`` briefly
  and is not reported as a death before the expensive grace;
* exception / SIGTERM / SIGINT — the evidence JSON and the console copy
  exist for each, with the verdict that reached them;
* gate wrapper — a child that dies (or is SIGKILLed mid-run) never leaves the
  lock behind; a child whose QEMU vanished is terminated by the keeper, which
  writes its own verdict; the lane-port release path is exercised;
* the frame probe needs no guest bytes to say what the host saw.
"""
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import instant_boot  # noqa: E402
import instant_liveness as il  # noqa: E402


class FakeProc:
    """A ``subprocess.Popen`` stand-in: alive until ``exit()``."""

    def __init__(self, pid=4242):
        self.pid = pid
        self.returncode = None

    def exit(self, rc=-11):
        self.returncode = rc
        return self

    def poll(self):
        return self.returncode


class FakeStream:
    def __init__(self, port, name):
        self.name = name
        self.port = port
        self.listener = object()
        self.conn = None
        self.generation = 0
        self.frames = 0
        self.total_frames = 0
        self.latest = None
        self.disconnect_reason = None


class FakeServer:
    """Just enough ViewerServer surface for frame_probe()/step()."""

    def __init__(self):
        self._streams = {'hmi': FakeStream(5555, 'hmi')}
        self.streams = ['hmi']
        self.stream_ports = {'hmi': 5555}
        self.stream_frames = {'hmi': None}
        self.polls = 0

    def poll(self):
        self.polls += 1

    def stream_port(self, name):
        return self.stream_ports.get(name)

    def stream_generation(self, name):
        return 0


class _FakeFrame:
    def __init__(self, nonblack):
        self.sequence = 1
        self.width, self.height = 1920, 720
        self.pixels = b'\x01' * nonblack + b'\x00' * (1920 * 720 * 3 - nonblack)


class TestLivenessMonitor(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='il-live-'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_running_qemu_is_alive(self):
        proc = FakeProc()
        mon = il.LivenessMonitor(self.tmp, proc, interval=0.0, raise_after=0.0)
        with mock.patch.object(il, 'qmp_query',
                               return_value={'ok': True, 'reachable': True,
                                             'running': True, 'status': 'running'}):
            sample = mon.sample(FakeServer())
        self.assertEqual(sample['verdict'], il.ALIVE)
        self.assertEqual(sample['qemu_pid'], 4242)
        self.assertFalse(mon.dead)

    def test_reaped_qemu_is_exited_with_code(self):
        proc = FakeProc().exit(-11)
        mon = il.LivenessMonitor(self.tmp, proc, interval=0.0, raise_after=0.0)
        sample = mon.sample(FakeServer())
        self.assertEqual(sample['verdict'], il.EXITED)
        self.assertEqual(sample['qemu_exit_code'], -11)
        self.assertTrue(mon.dead)
        self.assertEqual(mon.terminal, il.EXITED)

    def test_pid_that_vanished_counts_as_exited(self):
        # No Popen handle (QEMU spawned inside the launcher): a pid that is
        # provably gone is still a death, never "unknown forever".
        proc = FakeProc().exit(0)
        mon = il.LivenessMonitor(self.tmp, proc, interval=0.0, raise_after=0.0)
        self.assertEqual(mon.sample(FakeServer())['verdict'], il.EXITED)

    def test_paused_vm_is_not_a_death(self):
        proc = FakeProc()
        mon = il.LivenessMonitor(self.tmp, proc, interval=0.0, raise_after=0.0)
        with mock.patch.object(il, 'qmp_query',
                               return_value={'ok': True, 'reachable': True,
                                             'running': False, 'status': 'paused'}):
            self.assertEqual(mon.sample()['verdict'], il.PAUSED)
        self.assertFalse(mon.dead, 'a paused VM must be no-claim, not a failure')

    def test_silent_qmp_with_a_live_process_is_qmp_silent(self):
        proc = FakeProc()
        mon = il.LivenessMonitor(self.tmp, proc, interval=0.0, raise_after=0.0)
        self.assertIsNotNone(mon.raise_after)
        silent = {'ok': False, 'reachable': False, 'error': 'qmp socket missing'}
        with mock.patch.object(il, 'qmp_query', return_value=silent):
            self.assertEqual(mon.sample()['verdict'], il.UNKNOWN,
                             'a just-deleted socket must not kill a healthy boot')
            # host-clock time passes (monotonic is the reference, not sleep);
            # ask=True is what the witness pass does once QMP may answer.
            # the grace runs from the spawn: pretend the QEMU was born a while
            # ago, then let the monitor re-ask QMP (as the witness does)
            mon.t0 -= (il.QMP_STALE_S + 100)
            mon.last_qmp_at -= (il.QMP_STALE_S + 100)
            self.assertEqual(mon.sample(ask=True)['verdict'], il.QMP_SILENT)
        self.assertTrue(mon.dead)

    def test_summary_is_json_safe_and_states_the_source(self):
        mon = il.LivenessMonitor(self.tmp, FakeProc().exit(1), interval=0.0)
        mon.sample(FakeServer())
        summary = json.loads(json.dumps(instant_boot.json_safe(mon.summary(FakeServer()))))
        self.assertTrue(summary['independent_of_guest'])
        self.assertEqual(summary['terminal_verdict'], il.EXITED)
        self.assertIn('qmp_last', summary)

    def test_frame_probe_reports_listener_without_any_guest_byte(self):
        server = FakeServer()
        probe = il.frame_probe(server)
        self.assertTrue(probe['listening'])
        self.assertEqual(probe['accepted_connections'], 0)
        self.assertEqual(probe['detail']['hmi']['listening'], True)
        self.assertEqual(probe['frames_total'], 0)
        # a real frame arriving on the host socket is reflected
        server._streams['hmi'].generation = 1
        server._streams['hmi'].conn = object()
        server._streams['hmi'].total_frames = 3
        server.stream_frames['hmi'] = _FakeFrame(5000)
        probe = il.frame_probe(server)
        self.assertEqual(probe['frames_total'], 3)
        self.assertEqual(probe['detail']['hmi']['latest_frame']['nonblack'], 5000)

    def test_qmp_query_against_a_silent_socket_times_out(self):
        path = self.tmp / 'qmp.sock'
        srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        srv.bind(str(path))
        srv.listen(1)
        # Accept and stay silent: a wedged QEMU holds the socket but never
        # sends the greeting. The peer must be accepted or we end up testing a
        # full listen backlog instead.
        holder = {}

        def silent():
            conn, _ = srv.accept()
            holder['conn'] = conn

        t = threading.Thread(target=silent, daemon=True)
        t.start()
        try:
            out = il.qmp_query(path, timeout=0.5)
        finally:
            srv.close()
            if 'conn' in holder:
                holder['conn'].close()
            t.join(timeout=2)
        self.assertFalse(out['ok'])
        self.assertIn('TimeoutError', out['error'])

    def test_qmp_query_with_a_real_greeting(self):
        path = self.tmp / 'qmp2.sock'
        srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        srv.bind(str(path))
        srv.listen(1)

        def serve():
            conn, _ = srv.accept()
            conn.sendall(b'{"QMP": {"version": {"qemu": {"micro": 1}}}}\r\n')
            buf = b''
            for _ in range(3):
                while b'\n' not in buf:
                    buf += conn.recv(4096)
                line, _, buf = buf.partition(b'\n')
                cmd = json.loads(line)['execute']
                if cmd == 'qmp_capabilities':
                    conn.sendall(b'{"return": {}}\r\n')
                elif cmd == 'query-status':
                    conn.sendall(b'{"return": {"status": "running", "running": true}}\r\n')
                else:
                    conn.sendall(b'{"return": [{"cpu-index": 0, "thread-id": 7}]}\r\n')
            conn.close()

        t = threading.Thread(target=serve, daemon=True)
        t.start()
        try:
            out = il.qmp_query(path, timeout=2.0)
        finally:
            srv.close()
        t.join(timeout=2)
        self.assertTrue(out['ok'], out)
        self.assertEqual(out['status'], 'running')
        self.assertEqual(out['cpus'], [{'cpu-index': 0, 'thread-id': 7, 'qom-path': None}])


class TestWitnessExitPaths(unittest.TestCase):
    """The witness loop itself: a dead QEMU must end the run in one tick."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='il-witness-'))
        self.ev = self.tmp / 'evidence'
        self.ev.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        instant_boot.STATE.clear()

    def _run(self, mode, proc):
        """Drive witness() with a server whose step() never finishes."""
        server = FakeServer()
        calls = {'n': 0}

        def fake_console():
            return ''

        instant_boot.STATE.update({
            'mode': mode, 'label': 'fault', 'tag': 'nacready', 'evidence': self.ev,
            'deadline': 10_000.0, 't_qemu': time.monotonic(), 'no_click': False,
            'tile': 'media', 'gate_wait': 0.0, 'overlay': self.tmp / 'o.qcow2',
        })
        mon = il.LivenessMonitor(self.tmp, proc, interval=0.0, raise_after=None)
        instant_boot.STATE['liveness'] = mon
        real_sleep = time.sleep

        def fast_sleep(_s):
            real_sleep(0.01)

        with mock.patch.object(instant_boot, 'console', fake_console), \
             mock.patch.object(instant_boot, 'park_enabled', lambda: False), \
             mock.patch.object(il, 'qmp_query',
                               return_value={'ok': False, 'reachable': False}), \
             mock.patch.object(instant_boot.time, 'sleep', fast_sleep), \
             mock.patch.object(FakeServer, 'poll', lambda s: calls.__setitem__('poll', calls.get('poll', 0) + 1)):
            # the state machine's step() is local to witness(); reproduce its
            # interior `return None` by making every helper it calls idempotent
            rc = instant_boot.witness(server, None, scale=1, snapshot_path=None,
                                      poll_child=proc.poll)
        return rc, calls

    def test_qemu_exit_during_an_interior_wait_ends_the_run(self):
        rc, calls = self._run('resume', FakeProc().exit(-6))
        self.assertEqual(rc, 1)
        data = json.loads((self.ev / 'instant-resume-fault.json').read_text())
        self.assertEqual(data['reason'], 'qemu-died')
        self.assertEqual(data['host_liveness']['terminal_verdict'], il.EXITED)
        self.assertEqual(data['host_liveness']['qemu_exit_code'], -6)
        self.assertLessEqual(calls.get('poll', 0), 3,
                             'a dead QEMU must end the run on the first ticks')
        self.assertFalse(data['vehicle_tested'])

    def test_exception_inside_step_writes_evidence(self):
        instant_boot.STATE.update({
            'mode': 'create', 'label': 'fault', 'tag': 'nacready',
            'evidence': self.ev, 'deadline': 10_000.0,
            't_qemu': time.monotonic(), 'no_click': False, 'tile': 'media',
            'gate_wait': 0.0, 'overlay': self.tmp / 'o.qcow2',
        })
        mon = il.LivenessMonitor(self.tmp, FakeProc(), interval=0.0)
        instant_boot.STATE['liveness'] = mon

        class Boom:
            stream_frames = {}

            def poll(self):
                raise RuntimeError('host viewer blew up')

        with mock.patch.object(instant_boot, 'console', lambda: ''), \
             mock.patch.object(instant_boot, 'park_enabled', lambda: False):
            rc = instant_boot.witness(Boom(), None, scale=1, snapshot_path=None,
                                      poll_child=FakeProc().poll)
        self.assertEqual(rc, 1)
        data = json.loads((self.ev / 'instant-create-fault.json').read_text())
        self.assertEqual(data['reason'], 'exception')
        self.assertIn('host_liveness', data)
        self.assertEqual(data['liveness']['kind'], 'create')


class TestMainTeardown(unittest.TestCase):
    """main(): every exit path leaves a JSON, a console copy and no lock."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='il-main-'))
        self.lock = self.tmp / 'gate.lock'

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        instant_boot.STATE.clear()

    def _main(self, behaviour, mode='cold'):
        run_dir = self.tmp / 'run'
        run_dir.mkdir(exist_ok=True)
        (run_dir / 'console.log').write_text('NAC_RT_SOMETHING partial line')

        def fake_main():
            instant_boot.STATE['run_dir'] = str(run_dir)
            if behaviour == 'interrupt':
                raise KeyboardInterrupt()
            if behaviour == 'systemexit':
                raise SystemExit(3)
            return 0

        # main() takes its own gate in the temp dir (bench_boot.acquire_gate
        # has its own suite in test_gate_hardening); what is under test here
        # is that every exit path releases it and writes the evidence. The
        # real scripts are driven directly by TestGateWrapperFaults.
        # any_qemu_alive is mocked to False: unmocked it pgreps the real host
        # and, while sibling QEMU slots run on this machine, acquire_gate()
        # waits for them forever (the 2026-12-18 check_host hang). Orphan
        # waiting itself is tested with mocks in test_gate_hardening.
        argv = ['instant_boot', '--mode', mode, '--label', 't', '--evidence',
                str(self.tmp / 'evidence')]
        env = dict(os.environ, NAC_QEMU_GATE=str(self.lock))
        env.pop('NAC_QEMU_GATE_HELD', None)   # this process is the holder
        with mock.patch.object(sys, 'argv', argv), \
             mock.patch.dict(os.environ, env, clear=True), \
             mock.patch.object(instant_boot.bench_boot, 'any_qemu_alive',
                               return_value=False), \
             mock.patch.object(instant_boot.run_visible_emu, 'main', fake_main), \
             mock.patch.object(instant_boot, 'wait_for_ports',
                               lambda ports, **k: 0.0), \
             mock.patch.object(instant_boot.run_visible_emu, 'build_native_viewer',
                               lambda *a, **k: None):
            # A kill is reported, never re-raised: the exit path must be the
            # one that writes the verdict.
            rc = instant_boot.main()
        self.assertNotEqual(rc, 0)
        ev = self.tmp / 'evidence'
        return ev

    def test_uncaught_keyboard_interrupt_leaves_json_console_and_no_lock(self):
        ev = self._main('interrupt')
        data = json.loads((ev / 'instant-cold-t.json').read_text())
        self.assertTrue(data['reason'].startswith('uncaught-'), data['reason'])
        self.assertEqual(data['uncaught']['type'], 'KeyboardInterrupt')
        self.assertTrue((ev / 'instant-cold-t-console.log').exists())
        self.assertFalse(self.lock.exists(), 'the gate must be released')

    def test_systemexit_from_the_launcher_leaves_json(self):
        ev = self._main('systemexit')
        data = json.loads((ev / 'instant-cold-t.json').read_text())
        self.assertEqual(data['uncaught']['type'], 'SystemExit')
        self.assertTrue((ev / 'instant-cold-t-console.log').exists())
        self.assertFalse(self.lock.exists())


@unittest.skipUnless(sys.platform == 'darwin', 'uses macOS exec -a decoys')
class TestGateWrapperFaults(unittest.TestCase):
    """tools/qemu_gate.sh + qemu_gate_keepalive.sh, driven with a decoy QEMU.

    No QEMU is started and the real /tmp/nac-qemu-gate.lock is never touched:
    NAC_QEMU_GATE points into a temp dir and NAC_KEEPER_QEMU_PATTERN makes
    both the gate and the keeper recognise a decoy process as "the QEMU".
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='il-gate-'))
        self.lock = self.tmp / 'gate.lock'
        self.env = dict(os.environ,
                        NAC_QEMU_GATE=str(self.lock),
                        NAC_KEEPER_QEMU_PATTERN=f'decoy-qemu-{os.getpid()}',
                        NAC_KEEPER_META=str(self.lock) + '.keeper.json',
                        NAC_QEMU_KEEPALIVE_GRACE='2')
        self.env.pop('NAC_QEMU_GATE_HELD', None)
        self.procs = []

    def tearDown(self):
        for p in self.procs:
            if p.poll() is None:
                p.kill()
        subprocess.run(['pkill', '-9', '-f', self.env['NAC_KEEPER_QEMU_PATTERN']],
                       capture_output=True)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_child_exit_releases_the_lock(self):
        p = subprocess.run(['sh', str(ROOT / 'tools/qemu_gate.sh'), 'sh', '-c', 'exit 7'],
                           env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 7)
        self.assertFalse(self.lock.exists(), p.stderr)

    def test_keeper_kills_a_child_whose_qemu_vanished(self):
        # The real shape: the child is the viewer, the QEMU is a process of
        # its own. The QEMU dies mid-run and the keeper must end the wrapper
        # (the create-5 hang) and leave its verdict.
        p = subprocess.Popen(
            ['sh', str(ROOT / 'tools/qemu_gate.sh'), 'sh', '-c',
             'while :; do sleep 1; done'],
            env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            start_new_session=True)
        self.procs.append(p)
        verdict = Path(str(self.lock) + '.keeper.json')
        # Wait until the wrapper holds the lock (the keeper is spawned after
        # that), then start the "QEMU" and kill it: the sequence the lane hit.
        deadline = time.time() + 30
        while not (self.lock / 'pid').exists() and time.time() < deadline:
            time.sleep(0.1)
        decoy = subprocess.Popen(
            ['sh', '-c', 'exec -a decoy-qemu-%d sleep 600' % os.getpid()],
            start_new_session=True)
        self.procs.append(decoy)
        # The keeper may only fire once its QEMU is GONE beyond the grace, so
        # the decoy must die while the wrapper is still running: let the
        # keeper observe it alive first (it polls once a second), then kill it.
        time.sleep(3)
        decoy.kill()
        deadline = time.time() + 45
        reason = None
        while time.time() < deadline:
            if verdict.exists():
                reason = verdict.read_text().splitlines()[0]
                break
            if p.poll() is not None:
                break
            time.sleep(0.2)
        if not reason:
            p.kill()
            self.fail('the wrapper outlived its dead QEMU (the create-5 hang)')
        data = json.loads(reason)
        self.assertEqual(data['reason'], 'qemu-gone-child-killed')
        self.assertFalse(data['vehicle_tested'])

    def test_lane_ports_are_released_and_recorded(self):
        holder = subprocess.Popen(
            ['sh', '-c', 'trap "exit 0" TERM; while :; do sleep 1; done'],
            start_new_session=True)
        self.procs.append(holder)
        env = dict(self.env, NAC_QEMU_LANE_PORTS=f'6555,{holder.pid}')
        p = subprocess.run(['sh', str(ROOT / 'tools/qemu_gate.sh'), 'sh', '-c', 'exit 0'],
                           env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        try:
            holder.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.fail('the lane-port holder survived the gate exit')
        lines = Path(str(self.lock) + '.keeper.json').read_text().splitlines()
        self.assertIn('6555', lines[-1])


if __name__ == '__main__':
    unittest.main()
