#!/usr/bin/env python3
"""Bounded headless smoke for run-native-qemu.sh. Run only through the gate:

    NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
        python3 tools/native_qemu_smoke.py --out evidence/native-qemu-<date>

The guest SD image stays snapshot=on (run-native-qemu.sh). Evidence: the raw
serial console, timestamps of the guest markers, and a QMP screendump of the
LCDIF scanout with its non-black pixel count. QEMU is always killed on exit.
"""
import argparse
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Ordered guest milestones; the last one proves HMI pixels reached /dev/fb0.
MARKERS = {
    'kernel': 'Booting Linux',
    'mxsfb': 'mxsfb 2400000.lcdif: initialized',
    'fast_boot': 'NAC_RT_FAST_BOOT_ACTIVE',
    'rootfs': 'NAC_ROOTFS_OK',
    'tablet': 'NAC_NATIVE_TABLET=',
    'hmi_launch': 'NAC_RT_HMI_LAUNCH',
    'fb_frame': 'NAC_NATIVE_FB_FRAME',
}
FAILURES = ('NAC_NATIVE_FB_UNAVAILABLE', 'NAC_NATIVE_FB_MMAP_FAILED',
            'lcd pixel rate set failed',
            'Kernel panic', 'unable to open an initial console')


def ppm_stats(data):
    """(width, height, non-black pixel count) of a binary P6 PPM."""
    match = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    if not match:
        raise ValueError('not a binary PPM')
    w, h = int(match.group(1)), int(match.group(2))
    body = data[match.end():match.end() + w * h * 3]
    if len(body) != w * h * 3:
        raise ValueError('truncated PPM')
    lit = sum(1 for i in range(0, len(body), 3) if body[i] | body[i + 1] | body[i + 2])
    return w, h, lit


def ppm_to_png(data, path):
    """Lossless RGB PNG of a P6 PPM (stdlib only) for human review."""
    import struct
    import zlib
    match = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    if not match:
        raise ValueError('not a binary PPM')
    w, h = int(match.group(1)), int(match.group(2))
    body = data[match.end():match.end() + w * h * 3]
    raw = b''.join(b'\0' + body[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(tag, payload):
        return (struct.pack('>I', len(payload)) + tag + payload +
                struct.pack('>I', zlib.crc32(tag + payload) & 0xffffffff))
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' +
                           chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) +
                           chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def qmp_screendump(sock_path, out_path, timeout=20.0):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        sock.connect(str(sock_path))
        stream = sock.makefile('rwb')

        def reply():
            while True:
                msg = json.loads(stream.readline())
                if 'return' in msg or 'error' in msg:
                    return msg

        json.loads(stream.readline())  # greeting
        for cmd in ({'execute': 'qmp_capabilities'},
                    {'execute': 'screendump', 'arguments': {'filename': str(out_path)}}):
            stream.write(json.dumps(cmd).encode() + b'\n')
            stream.flush()
            msg = reply()
            if 'error' in msg:
                raise RuntimeError(msg['error'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--deadline', type=float, default=180.0)
    ap.add_argument('--poll', type=float, default=10.0,
                    help='screendump interval after NAC_NATIVE_FB_FRAME until pixels are lit')
    args = ap.parse_args()
    if os.environ.get('NAC_QEMU_GATE_HELD') != '1':
        sys.exit('run through sh tools/qemu_gate.sh')
    if args.deadline > 180:
        sys.exit('deadline is capped at 180 s')
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    qmp = Path(tempfile.mkdtemp(prefix='nacq')) / 'q.sock'  # short AF_UNIX path
    env = dict(os.environ, NAC_NATIVE_DISPLAY='none', NAC_NATIVE_QMP=str(qmp))
    console = (out / 'console.log').open('wb')
    seen, lines = {}, []
    t0 = time.monotonic()
    proc = subprocess.Popen(['sh', str(ROOT / 'run-native-qemu.sh')], cwd=ROOT, env=env,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, start_new_session=True)

    def reader():
        for raw in proc.stdout:
            console.write(raw)
            console.flush()
            text = raw.decode('utf-8', 'replace')
            lines.append(text)
            for key, token in MARKERS.items():
                if key not in seen and token in text:
                    seen[key] = round(time.monotonic() - t0, 1)
                    print(f'[{seen[key]:6.1f}s] {key}: {text.strip()[:160]}', flush=True)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()
    result = {'deadline_s': args.deadline, 'snapshot_on': True, 'display': 'none',
              'vehicle_tested': False, 'installable': False}
    try:
        next_shot = None
        shot = out / 'screendump.ppm'
        while time.monotonic() - t0 < args.deadline and proc.poll() is None:
            if any(f in ''.join(lines[-50:]) for f in FAILURES):
                break
            if 'fb_frame' in seen and qmp.exists():
                # The first composed frames are legitimately black (no real
                # HMI surface yet); poll the LCDIF scanout until it is lit.
                if next_shot is None:
                    next_shot = time.monotonic() + 2
                if time.monotonic() >= next_shot:
                    next_shot = time.monotonic() + args.poll
                    try:
                        qmp_screendump(qmp, shot)
                        w, h, lit = ppm_stats(shot.read_bytes())
                        at = round(time.monotonic() - t0, 1)
                        print(f'[{at:6.1f}s] screendump {w}x{h} nonblack={lit}', flush=True)
                        result.update(screen_w=w, screen_h=h, nonblack_pixels=lit,
                                      screendump_s=at)
                        result.pop('screendump_error', None)
                        if lit and w == 1920 and h == 720:
                            break
                    except Exception as exc:  # recorded, never faked
                        result['screendump_error'] = repr(exc)
            time.sleep(0.5)
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
        thread.join(5)
        console.close()
    text = ''.join(lines)
    result.update(markers_s=seen, wall_s=round(time.monotonic() - t0, 1),
                  failures=[f for f in FAILURES if f in text],
                  fb_lines=[l.strip() for l in text.splitlines() if 'fb' in l.lower()][:40])
    result['pass'] = bool('fb_frame' in seen and result.get('nonblack_pixels', 0) > 0
                          and result.get('screen_w') == 1920 and result.get('screen_h') == 720
                          and not result['failures'])
    shot = out / 'screendump.ppm'
    if shot.exists():
        try:
            ppm_to_png(shot.read_bytes(), out / 'screendump.png')
        except ValueError:
            pass
    result['qemu_left_running'] = subprocess.run(
        ['pgrep', '-f', 'qemu-system-arm'], stdout=subprocess.PIPE).stdout.decode().split()
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
