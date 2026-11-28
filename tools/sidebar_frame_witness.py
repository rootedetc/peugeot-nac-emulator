#!/usr/bin/env python3
"""Capture the WHD carousel frame and prove both sidebars painted real pixels.

The boot bench's markers cannot see a blank sidebar: the carousel marker only
says the capture window attached. This witness boots the combined lane, waits
for NAC_RT_COMBINED_CAROUSEL_READY plus a settle delay, saves the last frame as
PNG, and counts non-black pixels in the left (0..320) and right (1600..1920)
sidebar regions. With --baseline it fails closed when either sidebar drops
below 90 % of the baseline count, which is the T-BOOT-4 acceptance gate.

It owns the shared QEMU gate itself (like tools/bench_boot.py), so do not wrap
it in tools/qemu_gate.sh.

  python3 tools/sidebar_frame_witness.py --label tboot4-base \
      --out evidence/tboot4/base.png --json evidence/tboot4/base.json
  NAC_RT_MASTER_EARLY=1 python3 tools/sidebar_frame_witness.py \
      --label tboot4-early --out evidence/tboot4/early.png \
      --json evidence/tboot4/early.json --baseline evidence/tboot4/base.json

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from bench_boot import DEFAULT_MARKERS, acquire_gate, release_gate, env_snapshot  # noqa: E402
from rt_viewer import ViewerServer, save_png  # noqa: E402

CAROUSEL = 'NAC_RT_COMBINED_CAROUSEL_READY'
PHASES = (
    'NAC_ROOTFS_OK', 'NAC_RT_NET_READY', 'NAC_HMI_START_BEGIN',
    'NAC_RT_MASTER_EARLY_STARTED', 'NAC_RT_MASTER_EARLY_SKIPPED',
    'NAC_RT_MASTER_EARLY_REUSED', 'NAC_RT_MASTER_EARLY_READY',
    'NAC_RT_MASTER_EARLY_TIMEOUT', 'NAC_RT_SIDEBAR_EARLY',
    'NAC_RT_SIDEBAR_SERVICES_STARTED', 'NAC_HMI_START_END',
    'NAC_RT_MASTER_READY_FOR_COMBINED', 'NAC_RT_COMBINED_HMI_PID',
    'NAC_RT_COMBINED_HMI_READY', CAROUSEL,
)


def region_nonblack(frame, x0, x1):
    p, w = frame.pixels, frame.width
    n = 0
    for y in range(frame.height):
        row = y * w * 3
        for x in range(x0, x1):
            i = row + x * 3
            if p[i] or p[i + 1] or p[i + 2]:
                n += 1
    return n


def hmi_frame(server):
    """The live HMI frame: the named stream first, latest_frame as fallback.

    six_tile_witness reads server.latest_frame; the named stream is stricter
    (it is the raw HMI surface, not a composite) and is preferred here. Both
    exist in single-port mode; the fallback keeps the witness working if the
    stream name is not registered.
    """
    for frame in (server.stream_frames.get('hmi'), server.latest_frame):
        if frame is not None and (frame.width, frame.height) == (1920, 720) \
                and not frame.black:
            return frame
    return None


def sidebar_verdict(stats, base=None, min_pixels=1000, ratio=0.9):
    """Fail-closed T-BOOT-4 sidebar gate (pure; used by the witness + tests)."""
    if not stats or stats.get('w', 0) <= 0:
        return {'pass': False, 'reason': 'no_frame'}
    low = [k for k in ('left', 'right') if stats[k] <= min_pixels]
    if low:
        return {'pass': False, 'reason': 'sidebar_blank', 'blank': low}
    verdict = {'pass': True, 'reason': 'ok', 'baseline': None}
    if base is not None:
        verdict['baseline_left'] = base['left']
        verdict['baseline_right'] = base['right']
        verdict['left_ratio'] = round(stats['left'] / base['left'], 4) if base['left'] else 0
        verdict['right_ratio'] = round(stats['right'] / base['right'], 4) if base['right'] else 0
        if any(base[k] <= min_pixels or stats[k] < base[k] * ratio
               for k in ('left', 'right')):
            verdict['pass'] = False
            verdict['reason'] = 'baseline_low'
    return verdict


def frame_stats(frame):
    return {
        'w': frame.width, 'h': frame.height, 'sequence': frame.sequence,
        'nonblack': sum(1 for i in range(0, len(frame.pixels), 3)
                        if frame.pixels[i:i + 3] != b'\x00\x00\x00'),
        'left': region_nonblack(frame, 0, 320),
        'right': region_nonblack(frame, 1600, 1920),
        'sha256': hashlib.sha256(frame.pixels).hexdigest(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--label', required=True)
    ap.add_argument('--out', type=Path, required=True, help='PNG path for the frame')
    ap.add_argument('--json', type=Path, required=True, help='JSON result path')
    ap.add_argument('--baseline', type=Path,
                    help='previous witness JSON; both sidebars must keep >=90%%')
    ap.add_argument('--settle', type=float, default=8.0,
                    help='seconds after CAROUSEL_READY before the capture (8)')
    ap.add_argument('--deadline', type=float, default=300.0)
    ap.add_argument('--frame-timeout', type=float, default=45.0,
                    help='max seconds after CAROUSEL_READY to wait for a '
                         'first non-black 1920x720 frame (45)')
    ap.add_argument('--dump-guest-log', action='store_true',
                    help='dump /tmp/nac-combined-hmi.log to the console after carousel')
    ap.add_argument('--port', type=int, default=5555,
                    help='host listener port; must match the guest stream (5555)')
    args = ap.parse_args()
    if args.baseline and not args.baseline.is_file():
        ap.error(f'missing baseline file: {args.baseline}')

    def interrupt(_signal, _frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, interrupt)

    env = dict(os.environ)
    for key, value in {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720', 'NAC_RT_COMPOSE': '1',
        'NAC_RT_STATUSBAR_SHOW': '1', 'NAC_RT_CAROUSEL_TEST': '1',
        'NAC_RT_CAROUSEL_KEEP_OPEN': '1', 'NAC_RT_SUPPRESS_ONOFF': '1',
        'NAC_RT_PEUGEOT_WELCOME': '1', 'NAC_RT_DBUS_TRACE': '0',
        'NAC_RT_HMI_TAIL': '0', 'NAC_RT_DLT': '0', 'NAC_RT_APPS': '0',
    }.items():
        env.setdefault(key, value)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    gate, gate_wait = acquire_gate()
    run_dir = Path(tempfile.mkdtemp(prefix='nac-tboot4-', dir='/tmp'))
    child = None
    try:
        with ViewerServer(port=args.port, names=['hmi']) as server:
            port = server.stream_ports['hmi']
            qenv = dict(env, NAC_RT_MODE='combined', NAC_RT_PORT=str(port),
                        NAC_RT_HMI_PORT=str(port), NAC_RT_PORTS=str(port),
                        NAC_GUEST_ENTRY='rt-start.sh',
                        NAC_QEMU_GATE_HELD='1')
            cmd = [sys.executable, '-u', str(ROOT / 'tools/qemu_rt3.py'),
                   '--run-dir', str(run_dir), '--console-commands']
            print(f'tboot4 {args.label}: port={port} run_dir={run_dir}', flush=True)
            t0 = time.monotonic()
            child = subprocess.Popen(cmd, cwd=ROOT, env=qenv,
                                     start_new_session=True)
            console = run_dir / 'console.log'
            phases = {}
            deadline = t0 + args.deadline
            while time.monotonic() < deadline:
                server.poll()
                if console.is_file():
                    text = console.read_text(errors='replace')
                    now = round(time.monotonic() - t0, 1)
                    for marker in dict.fromkeys((*DEFAULT_MARKERS, *PHASES)):
                        if marker not in phases and marker in text:
                            phases[marker] = now
                    if CAROUSEL in phases:
                        break
                if child.poll() is not None:
                    break
                time.sleep(0.05)
            if CAROUSEL not in phases:
                print(f'tboot4 {args.label}: carousel marker NOT seen', flush=True)
            if args.dump_guest_log and CAROUSEL in phases:
                (run_dir / 'extra.cmd').write_text(
                    'tail -n 120 /tmp/nac-combined-hmi.log\n')
                dump_end = time.monotonic() + 5
                while time.monotonic() < min(dump_end, deadline):
                    server.poll()
                    time.sleep(0.05)
            # Wait for the capture window AND a first non-black 1920x720 frame,
            # then settle so the sidebars/clock paint. A missing frame is a
            # bounded failure (--frame-timeout), never a 300 s gate hold.
            frame = None
            first_frame_at = None
            carousel_at = time.monotonic() if CAROUSEL in phases else None
            frame_deadline = (carousel_at or t0) + args.frame_timeout
            while time.monotonic() < deadline:
                server.poll()
                seen = hmi_frame(server)
                if seen is not None:
                    frame = seen
                    if first_frame_at is None:
                        first_frame_at = time.monotonic()
                        print(f'tboot4 {args.label}: first frame '
                              f'seq={seen.sequence} at '
                              f'{round(first_frame_at - t0, 1)}s', flush=True)
                    if time.monotonic() - first_frame_at >= args.settle:
                        break
                elif carousel_at is not None and time.monotonic() >= frame_deadline:
                    print(f'tboot4 {args.label}: NO FRAME within '
                          f'{args.frame_timeout:.0f}s of carousel', flush=True)
                    break
                if child.poll() is not None:
                    break
                time.sleep(0.05)
            print(f'tboot4 {args.label}: connected={server.connected} '
                  f'status={server.status()}', flush=True)
            if frame is None:
                stats = {'w': 0, 'h': 0, 'left': 0, 'right': 0, 'nonblack': 0,
                         'sha256': None, 'sequence': None}
                print(f'tboot4 {args.label}: NO FRAME', flush=True)
            else:
                stats = frame_stats(frame)
                save_png(frame, args.out)
            result = {
                'label': args.label,
                'env': env_snapshot(qenv),
                'host': {'machine': platform.machine(),
                         'ncpu': os.cpu_count(),
                         'qemu_version': subprocess.run(
                             [shutil.which('qemu-system-arm') or 'qemu-system-arm',
                              '--version'], capture_output=True, text=True,
                             timeout=10).stdout.splitlines()[0]},
                'gate_wait_seconds': round(gate_wait, 1),
                'phases': phases,
                'settle_seconds': args.settle,
                'frame': stats,
                'guest_log_tail': (console.read_text(errors='replace')[-6000:]
                                   if args.dump_guest_log and console.is_file() else None),
                'png': str(args.out) if frame is not None else None,
                'run_dir': str(run_dir),
                'vehicle_tested': False,
                'installable': False,
                'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
            }
            base = (json.loads(args.baseline.read_text())['frame']
                    if args.baseline else None)
            verdict = sidebar_verdict(stats, base)
            missing = [m for m in DEFAULT_MARKERS if m not in phases]
            passed = verdict['pass'] and not missing
            if missing:
                verdict['reason'] = 'missing_markers'
                verdict['missing_markers'] = missing
            result['sidebar_verdict'] = verdict
            result['pass'] = passed
            result['status'] = server.status()
            result['frames'] = server.frames
            print(f'TBOOT4 {args.label} sidebar_pass={passed} '
                  f'reason={verdict["reason"]} left={stats["left"]} '
                  f'right={stats["right"]}', flush=True)
            args.json.write_text(json.dumps(result, indent=2) + '\n')
            print(f"TBOOT4 {args.label} frame={json.dumps(stats, sort_keys=True)}",
                  flush=True)
            return 0 if passed else 1
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        release_gate(gate)


if __name__ == '__main__':
    raise SystemExit(main())
