"""Tests for the hardened QEMU gate in tools/bench_boot.py (offline, no QEMU).

The hardened tools/qemu_gate.sh (main, 2026-11-28) refuses to acquire or clear
the lock while any qemu-system-arm process is alive, which stops the
orphan-QEMU race. bench_boot.acquire_gate() implements the same rule for the
Python lanes (instant-boot included): orphan wait, and stale locks are only
cleared when no QEMU is alive.
"""
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

import bench_boot  # noqa: E402


class TestShellGateProcessStates(unittest.TestCase):
    def test_zombies_excluded_but_unknown_states_counted(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)
            (path / 'pgrep').write_text('#!/bin/sh\nprintf "11\\n12\\n13\\n"\n')
            (path / 'ps').write_text('#!/bin/sh\ncase "$4" in 11) echo Z;; 12) echo S;; 13) exit 1;; esac\n')
            for name in ('pgrep', 'ps'):
                (path / name).chmod(0o755)
            env = dict(os.environ, PATH=td + os.pathsep + os.environ['PATH'])
            env.pop('NAC_KEEPER_QEMU_PATTERN', None)
            result = subprocess.check_output(
                ['sh', '-c', '. tools/qemu_gate_lib.sh; qemu_alive_pids'],
                cwd=root, env=env, text=True)
            self.assertEqual(result.splitlines(), ['12', '13'])


class TestAnyQemuAlive(unittest.TestCase):
    def test_only_zombies_do_not_block_but_unknown_states_do(self):
        def run(args, **kwargs):
            if args[0] == 'pgrep':
                return mock.Mock(stdout='11\n12\n', returncode=0)
            return mock.Mock(stdout={'11': 'Z\n', '12': 'Z+\n'}[args[-1]], returncode=0)
        with mock.patch('subprocess.run', side_effect=run):
            self.assertFalse(bench_boot.any_qemu_alive())
        def unavailable(args, **kwargs):
            if args[0] == 'pgrep':
                return mock.Mock(stdout='11\n', returncode=0)
            raise OSError('ps unavailable')
        with mock.patch('subprocess.run', side_effect=unavailable):
            self.assertTrue(bench_boot.any_qemu_alive())

    def test_pgrep_result_parsed(self):
        with mock.patch('subprocess.run') as run:
            run.return_value = mock.Mock(stdout='1234\n', returncode=0)
            self.assertTrue(bench_boot.any_qemu_alive())
            run.return_value = mock.Mock(stdout='', returncode=1)
            self.assertFalse(bench_boot.any_qemu_alive())

    def test_proc_fallback_when_pgrep_missing(self):
        def fake_run(*a, **k):
            raise OSError('no pgrep')
        with mock.patch('subprocess.run', side_effect=fake_run), \
                mock.patch('os.listdir', return_value=['1', 'self', '999']), \
                mock.patch('builtins.open', mock.mock_open(read_data=b'qemu-system-arm\n')):
            self.assertTrue(bench_boot.any_qemu_alive())
        with mock.patch('subprocess.run', side_effect=OSError), \
                mock.patch('os.listdir', return_value=['1']), \
                mock.patch('builtins.open', mock.mock_open(read_data=b'python3\n')):
            self.assertFalse(bench_boot.any_qemu_alive())


class TestAcquireGateHardening(unittest.TestCase):
    def test_never_acquires_while_orphan_qemu_alive(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / 'gate.lock'
            with mock.patch.dict(os.environ, {'NAC_QEMU_GATE': str(lock)}), \
                    mock.patch.object(bench_boot, 'any_qemu_alive', return_value=True):
                acquired = []

                def worker():
                    acquired.append(bench_boot.acquire_gate())

                t = threading.Thread(target=worker, daemon=True)
                t.start()
                t.join(timeout=2.0)
                self.assertTrue(t.is_alive(), 'gate must wait while an orphan QEMU is alive')
                self.assertFalse(lock.exists())
                self.assertEqual(acquired, [])

    def test_acquires_once_no_qemu_alive(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / 'gate.lock'
            state = {'alive': True}
            with mock.patch.dict(os.environ, {'NAC_QEMU_GATE': str(lock)}), \
                    mock.patch.object(bench_boot, 'any_qemu_alive',
                                      side_effect=lambda: state['alive']):
                result = {}

                def worker():
                    result['gate'] = bench_boot.acquire_gate()

                t = threading.Thread(target=worker, daemon=True)
                t.start()
                t.join(timeout=2.0)
                self.assertTrue(t.is_alive())
                state['alive'] = False
                t.join(timeout=5.0)
                self.assertFalse(t.is_alive())
                gate, waited = result['gate']
                self.assertEqual(gate, lock)
                self.assertTrue(lock.is_dir())
                self.assertEqual((lock / 'pid').read_text().strip(), str(os.getpid()))
                bench_boot.release_gate(gate)
                self.assertFalse(lock.exists())

    def test_stale_lock_not_cleared_while_qemu_alive(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / 'gate.lock'
            lock.mkdir()
            (lock / 'pid').write_text('999999')  # pid that does not exist
            with mock.patch.dict(os.environ, {'NAC_QEMU_GATE': str(lock)}), \
                    mock.patch.object(bench_boot, 'any_qemu_alive', return_value=True), \
                    mock.patch('os.kill', side_effect=ProcessLookupError):
                acquired = []

                def worker():
                    acquired.append(bench_boot.acquire_gate())

                t = threading.Thread(target=worker, daemon=True)
                t.start()
                t.join(timeout=2.0)
                self.assertTrue(t.is_alive(), 'must not clear a stale lock while a QEMU lives')
                self.assertTrue(lock.exists(), 'stale lock must be kept while a QEMU is alive')
                self.assertEqual(acquired, [])

    def test_stale_lock_cleared_when_no_qemu_alive(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / 'gate.lock'
            lock.mkdir()
            (lock / 'pid').write_text('999999')
            with mock.patch.dict(os.environ, {'NAC_QEMU_GATE': str(lock)}), \
                    mock.patch.object(bench_boot, 'any_qemu_alive', return_value=False), \
                    mock.patch('os.kill', side_effect=ProcessLookupError):
                gate, waited = bench_boot.acquire_gate()
                self.assertEqual(gate, lock)
                self.assertTrue(lock.is_dir())
                self.assertEqual((lock / 'pid').read_text().strip(), str(os.getpid()))
                bench_boot.release_gate(gate)


class TestNestedGate(unittest.TestCase):
    """`sh tools/qemu_gate.sh python3 <self-gating lane>` must not deadlock.

    create-5 (2026-11-29): the wrapper held the lock as its own pid and the
    child's acquire_gate() waited on that same lock until the caller killed it.
    A lock held by an ANCESTOR is this process's own gate: reuse it.
    """

    def setUp(self):
        bench_boot.NESTED_GATE.clear()

    def tearDown(self):
        bench_boot.NESTED_GATE.clear()

    def test_gate_held_by_an_ancestor_is_reused(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / 'gate.lock'
            lock.mkdir()
            (lock / 'pid').write_text(str(os.getppid()))   # the real ancestor
            with mock.patch.dict(os.environ, {'NAC_QEMU_GATE': str(lock)}):
                t0 = time.monotonic()
                gate, waited = bench_boot.acquire_gate()
                self.assertLess(time.monotonic() - t0, 2.0, 'must not wait on its own gate')
                self.assertEqual(gate, lock)
                self.assertLess(waited, 2.0)
                self.assertEqual(bench_boot.NESTED_GATE['reused']['pid'], os.getppid())
                # the wrapper still owns the lock: release must not remove it
                bench_boot.release_gate(gate)
                self.assertTrue(lock.is_dir())
                self.assertEqual((lock / 'pid').read_text().strip(), str(os.getppid()))

    def test_gate_held_by_a_foreign_process_still_waits(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / 'gate.lock'
            lock.mkdir()
            (lock / 'pid').write_text('1')   # init: alive, not an ancestor
            with mock.patch.dict(os.environ, {'NAC_QEMU_GATE': str(lock)}), \
                    mock.patch.object(bench_boot, 'any_qemu_alive', return_value=False):
                acquired = []

                def worker():
                    acquired.append(bench_boot.acquire_gate())

                t = threading.Thread(target=worker, daemon=True)
                t.start()
                t.join(timeout=2.0)
                self.assertTrue(t.is_alive(), 'a foreign holder must still serialize')
                self.assertEqual(acquired, [])
                self.assertNotIn('reused', bench_boot.NESTED_GATE)

    def test_ancestor_pids_walk_reaches_the_shell(self):
        pids = bench_boot.ancestor_pids()
        self.assertTrue(pids, 'a process started by a test runner has ancestors')
        self.assertIn(os.getppid(), pids)

    def test_wrapper_exports_its_hold(self):
        script = (Path(__file__).resolve().parents[1] / 'tools/qemu_gate.sh').read_text()
        self.assertIn('export NAC_QEMU_GATE_HELD=1', script)


if __name__ == '__main__':
    unittest.main()
