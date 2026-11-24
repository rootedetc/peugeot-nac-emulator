#!/usr/bin/env python3
"""W3 probe: boot one NAC lane, capture a stream frame, dump console.

Usage:
  w3_probe.py --mode app --app /usr/bin/ovip/Radio/RadioApp --port 5562 \
      --out /tmp/w3-radio1 --secs 180 [--cmd 'shell command']...

Runs under tools/qemu_gate.sh from the repo root.  No repo edits.
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path('/Users/marko/Documents/peugeot')
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', default='app')
    ap.add_argument('--app', default='/usr/bin/ovip/Radio/RadioApp')
    ap.add_argument('--port', type=int, default=5562)
    ap.add_argument('--out', required=True)
    ap.add_argument('--secs', type=float, default=180)
    ap.add_argument('--settle', type=float, default=8)
    ap.add_argument('--cmd', action='append', default=[])
    ap.add_argument('--cmd-at', type=float, default=0.0,
                    help='send --cmd files at this elapsed time')
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    run_dir = Path('/tmp') / ('nac-w3-' + out.name)
    if run_dir.exists():
        shutil.rmtree(run_dir)
    state = {'t0': None, 'saved': 0, 'cmds_sent': False, 'last_nb': 0,
             'frames': 0}

    real_headless = run_visible_emu.run_headless_viewer
    real_native = run_visible_emu.run_native_viewer

    def console():
        try:
            return (run_dir / 'console.log').read_text(errors='replace')
        except OSError:
            return ''

    def nonblack(frame):
        if frame is None:
            return 0
        p = frame.pixels
        return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')

    def send_cmd(text):
        target = run_dir / 'extra.cmd'
        staged = run_dir / ('extra.cmd.new.%d' % os.getpid())
        staged.write_text(text + '\n')
        os.replace(staged, target)
        print('W3 CMD ->', text, flush=True)

    def witness(server, binary, *, scale, snapshot_path, poll_child):
        del binary
        state['t0'] = time.monotonic()
        print('W3 VIEWER_START', flush=True)
        while True:
            elapsed = time.monotonic() - state['t0']
            try:
                server.poll()
            except Exception as exc:  # noqa: BLE001
                print('W3 poll error', exc, flush=True)
            f = server.latest_frame
            if f is not None:
                state['frames'] += 1
                state['last_nb'] = nonblack(f)
            if args.cmd and not state['cmds_sent'] and elapsed >= args.cmd_at:
                state['cmds_sent'] = True
                for c in args.cmd:
                    send_cmd(c)
                    time.sleep(1.5)
            if not state['saved'] and elapsed >= args.secs:
                state['saved'] = 1
                if f is not None:
                    (out / 'frame.ppm').write_bytes(f.ppm())
                    server.save_png(out / 'frame.png')
                (out / 'console.log').write_text(console())
                print(f'W3 SNAPSHOT elapsed={elapsed:.0f}s frames={state["frames"]} '
                      f'nonblack={state["last_nb"]} size={f.width if f else 0}x'
                      f'{f.height if f else 0}', flush=True)
                # collect guest evidence while still alive
                for c in (
                    'echo W3_PS; ps 2>/dev/null | head -60; '
                    'echo W3_NAMES; dbus-send --system --print-reply --dest=org.freedesktop.DBus '
                    '/org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null | head -100',
                    'echo W3_LOGS; for f in /tmp/nac-hmi-*.log /tmp/nac-combined-*.log '
                    '/tmp/w3*.log /tmp/nac-radio*.log /tmp/nac-audio*.log; do '
                    '[ -f "$f" ] && echo "===== $f" && tail -80 "$f"; done 2>/dev/null; echo W3_LOGS_END',
                ):
                    send_cmd(c)
                time.sleep(args.settle)
                (out / 'console-final.log').write_text(console())
                return 0
            if elapsed > args.secs + 240:
                (out / 'console-final.log').write_text(console())
                if f is not None:
                    (out / 'frame.ppm').write_bytes(f.ppm())
                    server.save_png(out / 'frame-timeout.png')
                print('W3 TIMEOUT', flush=True)
                return 1
            if poll_child() is not None:
                (out / 'console-final.log').write_text(console())
                if f is not None:
                    (out / 'frame-exit.ppm').write_bytes(f.ppm())
                    server.save_png(out / 'frame-exit.png')
                print('W3 CHILD EXIT before snapshot', flush=True)
                return 1
            time.sleep(0.05)

    run_visible_emu.run_headless_viewer = witness
    run_visible_emu.run_native_viewer = witness
    env_backup = dict(os.environ)
    os.environ['NAC_RT_MODE'] = args.mode
    os.environ['NAC_RT_DLT'] = '0'
    os.environ['NAC_RT_HMI_TAIL'] = '0'
    os.environ['NAC_RT_SKIP_BUILD'] = '1'
    if args.mode == 'app':
        os.environ['NAC_RT_APP'] = args.app
    sys.argv = ['run_visible_emu.py', '--mode', args.mode, '--port',
                str(args.port), '--headless', '--skip-build',
                '--console-commands', '--run-dir', str(run_dir)]
    try:
        rc = run_visible_emu.main()
    finally:
        os.environ.clear()
        os.environ.update(env_backup)
        (out / 'console-exit.log').write_text(console())
    print('W3 RUNNER_RC', rc, 'run_dir', run_dir, flush=True)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
