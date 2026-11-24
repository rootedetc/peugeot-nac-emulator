#!/usr/bin/env python3
"""W3 combined-lane witness: real HMI + real RadioApp + real AudioApp.

Boots once under tools/qemu_gate.sh (the caller wraps it), binds
5555 (HMI), 5562 (RadioApp), 5563 (AudioApp) and saves each real app stream as
PNG.  No UI is drawn by this script; the only compositing is the documented
host viewer substitution for the missing winston compositor.

Usage:
  sh tools/qemu_gate.sh python3 /tmp/w3_combined_witness.py \
      --out /tmp/w3-combined --secs 900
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
from rt_viewer import save_png  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--secs', type=float, default=900)
    ap.add_argument('--settle', type=float, default=20)
    ap.add_argument('--min-pixels', type=int, default=1000)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    run_dir = Path('/tmp') / ('nac-w3c-' + out.name)
    if run_dir.exists():
        shutil.rmtree(run_dir)
    st = {'t0': None, 'saved': False, 'sent': False, 'best': {}}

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
        print('W3C CMD ->', text, flush=True)

    def witness(server, binary, *, scale, snapshot_path, poll_child):
        del binary, scale, snapshot_path
        st['t0'] = time.monotonic()
        print('W3C VIEWER_START', flush=True)
        while True:
            elapsed = time.monotonic() - st['t0']
            server.poll()
            frames = server.stream_frames
            counts = {n: nonblack(f) for n, f in frames.items()}
            for n, c in counts.items():
                st['best'][n] = max(st['best'].get(n, 0), c)
            radio = counts.get('radio', 0)
            audio = counts.get('audio', 0)
            if elapsed > 20 and int(elapsed) % 20 == 0:
                print(f'W3C t={elapsed:.0f}s streams={list(frames)} counts={counts}', flush=True)
            if (not st['saved'] and
                    radio >= args.min_pixels and audio >= args.min_pixels and
                    elapsed > 30):
                # Give the other app a little more time, then save both.
                st['saved'] = True
                for name in ('hmi', 'radio', 'audio'):
                    f = frames.get(name)
                    if f is not None:
                        save_png(f, out / f'{name}-raw.png')
                        (out / f'{name}-raw.ppm').write_bytes(f.ppm())
                # Composited views: focus each app so the WHD centre shows it.
                for name in ('radio', 'audio'):
                    if frames.get(name) is not None:
                        server.set_focus(name)
                        server.poll()
                        if server.latest_frame is not None:
                            save_png(server.latest_frame, out / f'whd-{name}.png')
                (out / 'console-mid.log').write_text(console())
                print(f'W3C SNAPSHOT elapsed={elapsed:.0f}s radio={radio} audio={audio} '
                      f'best={st["best"]}', flush=True)
                for c in (
                    'echo W3C_PS; ps 2>/dev/null | head -80; echo W3C_NAMES; '
                    'dbus-send --system --print-reply --dest=org.freedesktop.DBus '
                    '/org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null | head -160',
                    'echo W3C_LOGS; for f in /tmp/nac-radio-audio/*.log /tmp/nac-combined-*.log '
                    '/tmp/nac-hmi-*.log; do [ -f "$f" ] && echo "===== $f" && tail -100 "$f"; '
                    'done 2>/dev/null; echo W3C_LOGS_END',
                ):
                    send_cmd(c)
                time.sleep(args.settle)
                (out / 'console-final.log').write_text(console())
                return 0
            if elapsed > args.secs:
                st['saved'] = True
                for name in ('hmi', 'radio', 'audio'):
                    f = frames.get(name)
                    if f is not None:
                        save_png(f, out / f'{name}-timeout.png')
                (out / 'console-timeout.log').write_text(console())
                print(f'W3C TIMEOUT best={st["best"]}', flush=True)
                return 1
            if poll_child() is not None:
                st['saved'] = True
                for name in ('hmi', 'radio', 'audio'):
                    f = frames.get(name)
                    if f is not None:
                        save_png(f, out / f'{name}-exit.png')
                (out / 'console-exit.log').write_text(console())
                print(f'W3C CHILD EXIT best={st["best"]}', flush=True)
                return 1
            time.sleep(0.05)

    run_visible_emu.run_headless_viewer = witness
    run_visible_emu.run_native_viewer = witness
    backup = dict(os.environ)
    os.environ['NAC_RT_DLT'] = '0'
    os.environ['NAC_RT_HMI_TAIL'] = '0'
    os.environ['NAC_RT_APPS'] = 'ondemand'
    os.environ['NAC_RT_RADIO_AUDIO'] = '1'
    os.environ['NAC_RT_RADIO_AUDIO_APPS'] = '1'
    # qemu_rt3 forwards these two existing names; the hook uses them as the
    # opt-in sentinel until RADIO_AUDIO* are added to its whitelist.
    os.environ['NAC_RT_TILE_WAIT_SECS'] = '4242'
    os.environ['NAC_RT_TILE_MAX_APPS'] = '4243'
    os.environ['NAC_RT_RADIO_PORT'] = '5562'
    os.environ['NAC_RT_AUDIO_PORT'] = '5563'
    os.environ['NAC_RT_SKIP_BUILD'] = '1'
    sys.argv = ['run_visible_emu.py', '--mode', 'combined',
                '--ports', '5555,5562,5563', '--headless', '--skip-build',
                '--console-commands',
                '--stream-names', '5555=hmi,5562=radio,5563=audio',
                '--run-dir', str(run_dir)]
    try:
        rc = run_visible_emu.main()
    finally:
        os.environ.clear()
        os.environ.update(backup)
        (out / 'console-runner-exit.log').write_text(console())
    print('W3C RUNNER_RC', rc, 'run_dir', run_dir, flush=True)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
