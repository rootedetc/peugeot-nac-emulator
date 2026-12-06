#!/usr/bin/env python3
"""Boot-speed benchmark harness (issue #1): one gated combined-lane boot,
wall-clock timestamps to guest console markers, JSON result.

Usage:
  python3 tools/bench_boot.py --label smp4 \
      [--deadline 1800] [--env NAC_RT_SMP=4] [--watch all] [--frame] ...
  NAC_RT_SMP=4 NAC_RT_TCG_THREAD=multi python3 tools/bench_boot.py --label smp4

Runs through tools/qemu_gate.sh (one QEMU globally), boots the combined lane
headless with a single HMI stream, polls the guest console.log for markers,
then terminates the guest. Result: evidence/boot-bench/<label>.json with
wall seconds per marker. Never backgrounds QEMU outside the gate.
vehicle_tested=false, installable=false.
"""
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

DEFAULT_MARKERS = (
    'NAC_RT_NET_READY',
    'NAC_HMI_START_BEGIN',
    'NAC_RT_MASTER_READY_FOR_COMBINED',
    'NAC_RT_COMBINED_PORTS',
    'NAC_RT_COMBINED_HMI_PID',
    'NAC_RT_COMBINED_HMI_READY',
    'NAC_RT_COMBINED_CAROUSEL_READY',
)

# Intermediate boot markers for `--watch all`: they split the measured boot into
# the phases the boot lane compares (kernel/rootfs, hmi-start staging, display
# stack waits, master, HMI Qt/QML init). They are printed as phase_markers and
# are NEVER part of the acceptance set.
BOOT_PHASES = (
    'NAC_ROOTFS_OK',
    'NAC_RT_NET_READY',
    'NAC_HMI_START_BEGIN',
    'NAC_RT_SYSTEMD_USER_READY',
    'NAC_RT_SYSTEMD_USER_TIMEOUT',
    'NAC_RT_SIDEBAR_SERVICES_STARTED',
    'NAC_RT_NSC_STARTED',
    'NAC_HMI_START_END',
    'NAC_RT_DISPCFG_READY',
    'NAC_RT_DISPCFG_FAIL',
    'NAC_RT_DISPMGR_READY',
    'NAC_RT_DISPMGR_TIMEOUT',
    'NAC_RT_MASTER_READY_FOR_COMBINED',
    'NAC_RT_COMBINED_PORTS',
    'NAC_RT_HMI_LAUNCH',
    'NAC_RT_COMBINED_HMI_PID',
    'NAC_RT_COMBINED_HMI_READY',
    'NAC_RT_COMBINED_CAROUSEL_READY',
)


def read_ppm(path):
    """Parse a binary P6 PPM written by run_headless_viewer (no dependencies)."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    if not data.startswith(b'P6\n'):
        return None
    parts = data.split(b'\n', 3)
    if len(parts) != 4:
        return None
    try:
        width, height = (int(v) for v in parts[1].split())
    except ValueError:
        return None
    pixels = parts[3]
    if width <= 0 or height <= 0 or len(pixels) != width * height * 3:
        return None
    return width, height, pixels


def _region(pixels, width, x0, x1, height):
    """RGB bytes of columns [x0,1)..[x1) for every row, row-major."""
    out = bytearray()
    for y in range(height):
        row = y * width * 3
        out += pixels[row + x0 * 3:row + x1 * 3]
    return bytes(out)


def frame_stats(width, height, pixels):
    """Whole-frame and per-sidebar digests for the T-BOOT-4 fidelity gate.

    The boot bench's markers cannot see a blank sidebar, so an opt-in `--frame`
    capture records the pixels it scored: identical sidebar sha256 between two
    runs is byte equality of the shipped-UI sidebars, and the nonblack counts
    can be compared with the settled witness baselines (168,267 / 167,624).
    """
    import hashlib

    def nonblack(region):
        return sum(1 for i in range(0, len(region), 3)
                   if region[i] or region[i + 1] or region[i + 2])

    regions = {
        'left': (0, 320),
        'centre': (320, 1600),
        'right': (1600, 1920),
    }
    stats = {
        'w': width, 'h': height,
        'sha256': hashlib.sha256(pixels).hexdigest(),
        'nonblack': nonblack(pixels),
    }
    for name, (x0, x1) in regions.items():
        if width < x1:
            continue
        region = _region(pixels, width, x0, x1, height)
        stats[f'{name}_sha256'] = hashlib.sha256(region).hexdigest()
        stats[f'{name}_nonblack'] = nonblack(region)
    left = _region(pixels, width, 0, 320, height)
    right = _region(pixels, width, 1600, 1920, height)
    stats['sidebars_sha256'] = hashlib.sha256(left + right).hexdigest()
    return stats


def env_snapshot(env):
    """Every NAC_RT_* setting that reaches the guest/qemu_rt3, sorted.

    The old JSON echoed only NAC_RT_SMP, so a run's real configuration (MEM,
    TB_SIZE, QUIET_KERNEL, ...) could not be reproduced from its evidence.
    Only the boot lane's own NAC_RT_ namespace is recorded: no generic host
    environment, therefore no secrets (tokens/keys never live there).
    """
    return {k: env[k] for k in sorted(env) if k.startswith('NAC_RT_')}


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
    the same lock themselves (instant_boot, bench_boot, stock_full_boot). A
    lane started as `sh tools/qemu_gate.sh python3 tools/instant_boot.py ...`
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


def acquire_gate():
    """Take the shared QEMU gate here, before t0, and return (lock_dir, waited).

    The bench used to let run_visible_emu.py acquire tools/qemu_gate.sh inside
    the timed region, so a queued run recorded other lanes' QEMU time as boot
    time (e.g. 551 s marker timestamps for a ~62 s boot). Holding the gate in
    the bench makes t0 == gate acquired == QEMU start and reports the queue
    wait separately. Stale-lock handling matches the hardened
    tools/qemu_gate.sh: a stale lock is only cleared when NO qemu-system-arm
    process is alive, and the gate is never acquired while an orphan QEMU runs.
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


def host_snapshot():
    """Minimal host identity for cross-host comparisons (no user paths)."""
    qemu = os.environ.get('NAC_QEMU') or shutil.which('qemu-system-arm') or 'qemu-system-arm'
    version = None
    try:
        out = subprocess.run([qemu, '--version'], capture_output=True, text=True,
                             timeout=10)
        version = (out.stdout or out.stderr).splitlines()[0].strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return {
        'machine': platform.machine(),
        'release': platform.release(),
        'ncpu': os.cpu_count(),
        'qemu': os.path.basename(qemu),
        'qemu_version': version,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--label', required=True, help='run label; result at evidence/boot-bench/<label>.json')
    ap.add_argument('--deadline', type=float, default=float(os.environ.get('BENCH_DEADLINE', '1800')))
    ap.add_argument('--markers', default=','.join(DEFAULT_MARKERS))
    ap.add_argument('--watch', default='',
                    help='extra phase markers to timestamp in "phase_markers" '
                         '(comma-separated; NOT part of the acceptance set; '
                         '"all" = the built-in BOOT_PHASES split)')
    ap.add_argument('--frame', action='store_true',
                    help='capture the last frame as evidence/boot-bench/<label>.'
                         '{ppm,png} and record per-region sha256/nonblack counts '
                         '("frame") for the sidebar byte-equality gate')
    ap.add_argument('--frame-settle', type=float, default=0.0,
                    help='keep the guest running this many seconds after the '
                         'last acceptance marker before stopping (default 0: '
                         'the historical 2 s flush hold). The sidebar paint '
                         'landed ~8 s after the carousel marker on 2026-12-06, '
                         'so --frame pairs need ~8 to capture painted sidebars; '
                         'marker timestamps are unaffected')
    ap.add_argument('--slot', type=int, default=None,
                    help='gate slot whose port window to bind (default: resolve '
                         'NAC_QEMU_SLOT / NAC_QEMU_SLOT_PREF, else legacy 5555)')
    ap.add_argument('--env', action='append', default=[],
                    help='KEY=VALUE forwarded to the guest env (repeatable)')
    args = ap.parse_args()
    markers = [m for m in args.markers.split(',') if m]
    watch = BOOT_PHASES if (args.watch or '').strip() == 'all' else args.watch.split(',')
    watch = [m for m in watch if m and m not in markers]

    out_dir = ROOT / 'evidence' / 'boot-bench'
    out_dir.mkdir(parents=True, exist_ok=True)
    result_path = out_dir / f'{args.label}.json'

    env = dict(os.environ)
    env.setdefault('NAC_RT_W', '1920')
    env.setdefault('NAC_RT_H', '720')
    env.setdefault('NAC_RT_COMPOSE', '1')
    env.setdefault('NAC_RT_STATUSBAR_SHOW', '1')
    env.setdefault('NAC_RT_CAROUSEL_TEST', '1')
    env.setdefault('NAC_RT_CAROUSEL_KEEP_OPEN', '1')
    env.setdefault('NAC_RT_SUPPRESS_ONOFF', '1')
    env.setdefault('NAC_RT_PEUGEOT_WELCOME', '1')
    env.setdefault('NAC_RT_DBUS_TRACE', '0')
    env.setdefault('NAC_RT_HMI_TAIL', '0')
    env.setdefault('NAC_RT_DLT', '0')
    env.setdefault('NAC_RT_APPS', '0')
    for kv in args.env:
        key, _, value = kv.partition('=')
        if not key:
            ap.error(f'bad --env {kv!r}')
        env[key] = value

    # Slot window: the guest combined lane derives its stream port from the
    # argv below, so a slot-2/3 grant must move HMI (and the stream name) off
    # 5555 or it collides with slot 1. No slot (legacy) keeps 5555 byte for
    # byte; an explicit --slot pins the window.
    from qemu_slots import port_for, resolve_slot
    slot = resolve_slot(explicit=args.slot)
    hmi_port = port_for('hmi', slot) if slot else 5555
    # One QEMU globally. The bench owns the gate itself (unless the caller
    # already holds it), so the queue wait is NOT part of the measured boot.
    inner = [sys.executable, '-u', str(ROOT / 'tools/run_visible_emu.py'),
             '--mode', 'combined', '--skip-build', '--console-commands', '--headless',
             '--ports', str(hmi_port), '--stream-names', f'{hmi_port}=hmi',
             '--scale', '1']
    if args.frame:
        inner += ['--snapshot', str(out_dir / f'{args.label}.ppm')]
    gate = None
    gate_wait = 0.0
    cmd = inner
    # Take (or, under tools/qemu_gate.sh, reuse) the gate here so the JSON
    # records which lock was used and how long this lane actually waited: a
    # wrapper-held slot is reused without waiting, and the queue wait never
    # enters t0. A bare invocation takes the legacy single lock itself.
    gate, gate_wait = acquire_gate()
    env['NAC_QEMU_GATE_HELD'] = '1'
    print(f'bench {args.label}: gate={gate} slot={os.environ.get("NAC_QEMU_SLOT")} '
          f'slots={os.environ.get("NAC_QEMU_SLOTS")} '
          f'pref={os.environ.get("NAC_QEMU_SLOT_PREF")} '
          f'wait={gate_wait:.1f}s',
          flush=True)
    if gate_wait >= 1:
        print(f'bench {args.label}: gate acquired after {gate_wait:.0f}s wait',
              flush=True)
    print(f'bench {args.label}: {" ".join(cmd)}', flush=True)
    t0 = time.monotonic()
    try:
        proc = subprocess.Popen(cmd, cwd=ROOT, env=env, start_new_session=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    except OSError:
        if gate is not None:
            release_gate(gate)
        raise
    seen: dict[str, float] = {}
    phase: dict[str, float] = {}
    log_path = out_dir / f'{args.label}.witness.log'
    run_dir: Path | None = None
    stdout_fd = proc.stdout.fileno() if proc.stdout is not None else None
    if stdout_fd is not None:
        os.set_blocking(stdout_fd, False)
    stdout_tail = b''
    all_seen_at: float | None = None
    try:
        with log_path.open('w') as log:
            while True:
                # Non-blocking byte drain: readline() can block on a partial
                # serial line even after select(), which used to pin the whole
                # benchmark after all markers had already been seen.
                if stdout_fd is not None:
                    try:
                        chunk = os.read(stdout_fd, 65536)
                    except BlockingIOError:
                        chunk = b''
                    if chunk:
                        log.write(chunk.decode(errors='replace'))
                        log.flush()
                        stdout_tail += chunk
                        if 'logs in' in stdout_tail.decode(errors='replace') and '/tmp/nac-' in stdout_tail.decode(errors='replace'):
                            line = [ln for ln in stdout_tail.decode(errors='replace').splitlines()
                                    if 'logs in' in ln and '/tmp/nac-' in ln][-1]
                            run_dir = Path(line.split('logs in', 1)[1].strip().split()[0])
                            stdout_tail = b''
                        stdout_tail = stdout_tail[-8192:]
                if run_dir is not None and run_dir.is_dir():
                    con = run_dir / 'console.log'
                    if con.is_file():
                        text = con.read_text(errors='replace')
                        now = time.monotonic() - t0
                        for m in markers:
                            if m not in seen and m in text:
                                seen[m] = round(now, 1)
                                print(f'BENCH {args.label} marker={m} t={now:.1f}s', flush=True)
                        for m in watch:
                            if m not in phase and m in text:
                                phase[m] = round(now, 1)
                                print(f'BENCH {args.label} phase={m} t={now:.1f}s', flush=True)
                if all(m in seen for m in markers):
                    if all_seen_at is None:
                        all_seen_at = time.monotonic()
                        print(f'BENCH {args.label} all markers seen', flush=True)
                    # Keep draining the console pipe while the optional frame
                    # settle runs (a silent guest would otherwise block writing
                    # to a full pipe), then stop the boot instead of waiting
                    # for the full deadline.
                    hold = max(2.0, args.frame_settle)
                    if time.monotonic() - all_seen_at > hold:
                        break
                if proc.poll() is not None:
                    break
                if time.monotonic() - t0 > args.deadline:
                    print(f'BENCH {args.label} deadline hit', flush=True)
                    break
                time.sleep(0.5)
    finally:
        if proc.poll() is None:
            for sig, pause in ((signal.SIGTERM, 3), (signal.SIGKILL, 0)):
                try:
                    os.killpg(proc.pid, sig)
                except OSError:
                    break
                time.sleep(pause)
        rc = proc.wait()
        if gate is not None:
            release_gate(gate)
    frame = None
    if args.frame:
        ppm_path = out_dir / f'{args.label}.ppm'
        parsed = read_ppm(ppm_path)
        if parsed is None:
            print(f'bench {args.label}: --frame requested but no readable '
                  f'frame at {ppm_path}', flush=True)
        else:
            width, height, pixels = parsed
            frame = frame_stats(width, height, pixels)
            png_path = out_dir / f'{args.label}.png'
            try:
                from rt_viewer import Frame, save_png
                save_png(Frame(sequence=0, width=width, height=height,
                               pixels=pixels), png_path)
                frame['png'] = str(png_path)
            except Exception as exc:  # noqa: BLE001 - PNG is evidence, not a gate
                print(f'bench {args.label}: PNG write failed: {exc}', flush=True)
            frame['ppm'] = str(ppm_path)
    result = {
        'label': args.label,
        'rc': rc,
        'deadline': args.deadline,
        'gate_wait_seconds': round(gate_wait, 1),
        'gate': {
            'slots': os.environ.get('NAC_QEMU_SLOTS'),
            'slot': os.environ.get('NAC_QEMU_SLOT'),
            'slot_pref': os.environ.get('NAC_QEMU_SLOT_PREF'),
            'held_by_wrapper': os.environ.get('NAC_QEMU_GATE_HELD') == '1',
            'hmi_port': hmi_port,
            'nested_reuse': NESTED_GATE.get('reused'),
        },
        'env': env_snapshot(env),
        'host': host_snapshot(),
        'markers': seen,
        'phase_markers': phase,
        'frame': frame,
        'all_markers_seen': all(m in seen for m in markers),
        'wall_seconds': round(time.monotonic() - t0, 1),
        'witness_log': str(log_path),
        'vehicle_tested': False,
        'installable': False,
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    result_path.write_text(json.dumps(result, indent=2) + '\n')
    print(f'BENCH DONE {json.dumps(result, sort_keys=True)}', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
