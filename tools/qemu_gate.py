from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def any_qemu_alive():
    """True if any qemu-system-arm process is alive (hardened-gate rule).

    Mirrors tools/qemu_gate.sh (main, hardened 2026-11-28): the gate must never
    be acquired, and a stale lock must never be cleared, while a QEMU is still
    running — that is the orphan case that previously allowed two QEMUs.
    """
    try:
        out = subprocess.run(['pgrep', '-x', 'qemu-system-arm'],
                             capture_output=True, text=True, timeout=10)
        return bool(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        # pgrep missing: fall back to a /proc scan
        for entry in os.listdir('/proc'):
            if not entry.isdigit():
                continue
            try:
                with open(f'/proc/{entry}/comm', 'rb') as f:
                    if f.read().strip() == b'qemu-system-arm':
                        return True
            except OSError:
                continue
        return False


# Set when this process reused a gate held by one of its ancestors, so the
# evidence can say "the wrapper owned the gate" instead of "waited 0 s".
NESTED_GATE: dict = {}


def _ancestors_cache():
    """ancestor_pids(), computed once per process (the chain does not change)."""
    cached = NESTED_GATE.get('_ancestors')
    if cached is None:
        cached = set(ancestor_pids())
        NESTED_GATE['_ancestors'] = cached
    return cached


def ancestor_pids():
    """Pids of every process above this one (nearest first), for nested gates.

    tools/qemu_gate.sh is the mandated wrapper, and the Python lanes also take
    the same lock themselves (stock_full_boot). A
    lane started as `sh tools/qemu_gate.sh python3 tools/stock_full_boot.py ...`
    therefore had its own parent holding the lock it was waiting for: create-5
    (2026-11-29) burned a 25-minute slot this way and was killed while still
    printing "waiting for qemu gate ... held by pid <its own wrapper>".
    """
    pids = []
    pid = os.getpid()
    for _ in range(32):
        try:
            out = subprocess.run(['ps', '-o', 'ppid=', '-p', str(pid)],
                                 capture_output=True, text=True, timeout=5)
            ppid = int(out.stdout.strip() or 0)
        except (OSError, ValueError, subprocess.SubprocessError):
            return pids
        if ppid <= 1 or ppid == pid:
            return pids
        pids.append(ppid)
        pid = ppid
    return pids


class GateWaitAborted(Exception):
    """Raised when a caller-supplied stop_event ends a gate wait.

    Only unit tests pass stop_event: it lets a test park a worker thread in
    the wait path and then release it deterministically, instead of leaking a
    daemon thread that outlives its mocks and goes on waiting against the
    real host state (sibling QEMU slots) forever. Runtime lanes never pass
    it, so the hardened wait rules below are unchanged for them.
    """


def acquire_gate(stop_event=None):
    """Take the shared QEMU gate here, before t0, and return (lock_dir, waited).

    The bench used to let run_visible_emu.py acquire tools/qemu_gate.sh inside
    the timed region, so a queued run recorded other lanes' QEMU time as boot
    time (e.g. 551 s marker timestamps for a ~62 s boot). Holding the gate in
    the bench makes t0 == gate acquired == QEMU start and reports the queue
    wait separately. Stale-lock handling matches the hardened
    tools/qemu_gate.sh: a stale lock is only cleared when NO qemu-system-arm
    process is alive, and the gate is never acquired while an orphan QEMU runs.

    stop_event (optional, tests only): a threading.Event; when set while this
    call is waiting, GateWaitAborted is raised instead of waiting on.
    """
    lock = Path(os.environ.get('NAC_QEMU_GATE', '/tmp/nac-qemu-gate.lock'))
    start = time.monotonic()
    announced = 0.0
    # Nested run under tools/qemu_gate.sh: the wrapper already holds the gate
    # for us -- the legacy lock, or slot N of the multi-slot gate. Taking a
    # second lock here would either deadlock (create-5) or silently hold the
    # legacy lock while the QEMU runs in a slot. Reuse what the wrapper owns;
    # if that lock is gone (stale env), fall through and acquire normally.
    if os.environ.get('NAC_QEMU_GATE_HELD') == '1':
        slot = os.environ.get('NAC_QEMU_SLOT')
        wrapped = (lock.with_name(lock.name + f'.slot{slot}') if slot else lock)
        if wrapped.is_dir():
            NESTED_GATE['reused'] = {'pid': None, 'lock': str(wrapped),
                                    'slot': int(slot) if slot else None,
                                    'via': 'wrapper-env'}
            return wrapped, time.monotonic() - start
    while True:
        if stop_event is not None and stop_event.is_set():
            raise GateWaitAborted(f'gate wait for {lock} aborted by stop_event')
        if any_qemu_alive() and not lock.exists():
            # Orphan path (hardened rule): a QEMU is running without the lock.
            # Wait for it to exit; never start a second QEMU. When the lock
            # exists, the mkdir loop below serializes us against the holder.
            waited = time.monotonic() - start
            if waited - announced >= 15:
                announced = waited
                print(f'bench: qemu-system-arm is running without the gate lock; '
                      f'waiting for it to exit ({waited:.0f}s so far)', flush=True)
            time.sleep(2)
            continue
        try:
            lock.mkdir()
        except FileExistsError:
            pid = None
            try:
                pid = int((lock / 'pid').read_text().strip())
            except (OSError, ValueError):
                pass
            # Two independent signals that this lock is OUR gate, never a
            # foreign one: the holder is one of our ancestors (process truth),
            # or the holder exported NAC_QEMU_GATE_HELD into our environment --
            # tools/qemu_gate.sh does that right after writing its pid, and only
            # the holder's own descendants can inherit it. A foreign holder can
            # satisfy neither, so serialization against other lanes is intact.
            inherited_hold = (bool(os.environ.get('NAC_QEMU_GATE_HELD'))
                              and pid is not None
                              and pid == os.getppid())
            if pid is not None and (pid in _ancestors_cache() or inherited_hold):
                # Nested run: this lock IS this process's gate, held by the
                # wrapper that started it. Waiting would deadlock (create-5),
                # and clearing it would break the wrapper's own serialization.
                # Reuse it: t0 is still "gate held", and release_gate() refuses
                # to remove a lock whose pid file is not ours.
                waited = time.monotonic() - start
                print(f'bench: gate {lock} already held by ancestor pid {pid} '
                      f'(nested run); reusing it', flush=True)
                NESTED_GATE['reused'] = {'pid': pid, 'lock': str(lock)}
                return lock, waited
            if pid is not None:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    if any_qemu_alive():
                        # Hardened rule: stale lock but a QEMU is still running —
                        # do NOT clear it (that is the two-QEMU orphan case).
                        print(f'bench: stale gate {lock} (pid {pid} gone) but a QEMU '
                              f'is still running; waiting', flush=True)
                        time.sleep(2)
                        continue
                    print(f'bench: clearing stale qemu gate {lock} (pid {pid} gone)',
                          flush=True)
                    shutil.rmtree(lock, ignore_errors=True)
                    continue
                except PermissionError:
                    pass
            waited = time.monotonic() - start
            if waited - announced >= 15:
                announced = waited
                print(f'bench: waiting for qemu gate {lock} '
                      f'(held by pid {pid}); {waited:.0f}s so far', flush=True)
            time.sleep(2)
            continue
        try:
            (lock / 'pid').write_text(str(os.getpid()))
        except OSError:
            pass
        return lock, time.monotonic() - start


def release_gate(lock):
    try:
        if (lock / 'pid').read_text().strip() == str(os.getpid()):
            shutil.rmtree(lock, ignore_errors=True)
    except OSError:
        pass
