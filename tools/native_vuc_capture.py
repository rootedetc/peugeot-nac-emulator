"""Supplemental QMP burst around the first real stock HOME show call.

Run only via the gate. This is diagnostic evidence, never a P0 verdict.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time

from PIL import Image
from native_p0_witness import (build_click, build_spawn_env, inspect_rootfs_drive,
                               Qmp, qemu_descendants, verify_run_cleanup)


def digest(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


def capture(out, tap):
    if (os.getenv('NAC_QEMU_GATE_HELD'), os.getenv('NAC_QEMU_SLOT')) != ('1', '1'):
        raise SystemExit('Slot 1 gate required')
    root = Path(os.environ['NAC_ASSETS']) / 'firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img'
    out.mkdir(parents=True, exist_ok=False)
    trace = out / 'home-trace.local'
    result = dict(before=digest(root), frames=[], vehicle_tested=False,
                  installable=False, installability_verified=False)
    with tempfile.TemporaryDirectory(dir='/tmp') as tmp, (out/'console.log').open('wb') as log:
        sock = Path(tmp)/'monitor'
        env = build_spawn_env(os.environ, sock)
        env['NAC_HOME_PLUGIN_OUT'] = str(trace)
        proc = subprocess.Popen(['sh', 'run-native-qemu.sh', '--stock-os'],
                                env=env, stdin=subprocess.DEVNULL, stdout=log,
                                stderr=subprocess.STDOUT, start_new_session=True)
        try:
            until = time.monotonic() + 260
            while proc.poll() is None and time.monotonic() < until:
                if trace.exists() and 'carousel event=show_call ' in trace.read_text():
                    break
                time.sleep(.15)
            else:
                raise RuntimeError('No verified show_call')
            start = time.monotonic()
            (pid, argv), = qemu_descendants(proc.pid)
            result.update(pid=pid, argv=argv, drive=inspect_rootfs_drive(argv, root))
            if not result['drive']['verified']:
                raise RuntimeError('Snapshot identity not verified')
            qmp = Qmp(sock)
            for i in range(55):
                path = out / f'frame-{i:02}.ppm'
                reply = qmp.screendump(path)
                if 'error' in reply:
                    raise RuntimeError(reply)
                with Image.open(path) as im:
                    im.save(path.with_suffix('.png'), compress_level=1)
                    result['frames'].append([i, time.monotonic()-start, im.size])
                    # Only tap after visible content at all six known label
                    # positions. Manual inspection still determines identity.
                    if tap and 'tap' not in result and im.size == (1920, 720) and all(
                            max(im.crop((x-115,y-106,x+115,y+106)).getextrema()[0]) > 140
                            for x in (565, 1355) for y in (120, 360, 600)):
                        result['tap'] = [i, time.monotonic()-start, 550, 110]
                        for events in build_click(550, 110, 1920, 720):
                            if 'error' in qmp.send(events):
                                raise RuntimeError('QMP input failed')
                            time.sleep(.1)
                path.unlink()
                time.sleep(.35)
            qmp.close()
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    proc.wait(25)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
            result['after'] = digest(root)
            result['cleanup'] = verify_run_cleanup(proc, sock, result if 'pid' in result else None)
            (out/'capture.json').write_text(json.dumps(result, indent=2)+'\n')
            if result['before'] != result['after'] or not result['cleanup']['verified_no_descendants']:
                raise RuntimeError('Integrity or cleanup failure')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('out', type=Path)
    args.add_argument('--tap', action='store_true')
    ns = args.parse_args()
    capture(ns.out.resolve(), ns.tap)
