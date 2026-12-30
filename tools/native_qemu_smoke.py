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
STOCK_MARKERS = {
    'kernel': 'Booting Linux',
    'mxsfb': 'mxsfb 2400000.lcdif: initialized',
    'initrd': 'NAC_FULLOS_INITRD_ENTRY',
    'rootfs': 'NAC_FULLOS_INITRD_ROOTFS mounted=1',
    'switch_root': 'Switching root (init:/sbin/init)',
    'prepare': 'NAC_FULLOS_PREPARE_DONE',
    'dbus': 'NAC_FULLOS_BUS_READY',
    'report': 'NAC_FULLOS_REPORT_DONE',
    **{name: f'NAC_FULLOS_MILESTONE name={name} ' for name in
       ('HOME_READY', 'SERVICES_READY', 'DIAG_COMPLETE')},
}
STOCK_FAILURES = ('NAC_FULLOS_RESCUE_SHELL', 'NAC_FULLOS_STAGE_FAIL',
                  'lcd pixel rate set failed',
                  'Kernel panic', 'unable to open an initial console')


def parse_stock_console(text):
    """Extract systemd units, failed units, D-Bus names, and procs from stock console."""
    units, failed, names, procs = [], [], {}, {}
    system_state, multi_user, failed_count = None, None, None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('NAC_FULLOS_UNIT '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            units.append((kv.get('unit', '?'), kv.get('active', '?'), kv.get('sub', '?')))
        elif s.startswith('NAC_FULLOS_FAILED '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            failed.append(f"{kv.get('unit', '?')} load={kv.get('load', '?')} "
                          f"active={kv.get('active', '?')} sub={kv.get('sub', '?')}")
        elif s.startswith('NAC_FULLOS_FAILED_COUNT '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if kv.get('n', '').isdigit():
                failed_count = int(kv['n'])
        elif s.startswith('NAC_FULLOS_SYSTEM '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            system_state = kv.get('state')
        elif s.startswith('NAC_FULLOS_MULTIUSER '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            multi_user = kv.get('active')
        elif s.startswith('NAC_FULLOS_NAME '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if 'name' in kv:
                names[kv['name']] = kv.get('owner') == '1'
        elif s.startswith('NAC_FULLOS_PROC '):
            kv = dict(tok.split('=', 1) for tok in s.split()[1:] if '=' in tok)
            if 'pattern' in kv:
                procs[kv['pattern']] = {'pid': kv.get('pid', '0'), 'comm': kv.get('comm', '-')}
    return {
        'units': units,
        'failed': failed,
        'failed_count': failed_count if failed_count is not None else len(failed),
        'systemd_state': system_state,
        'multi_user_active': multi_user,
        'dbus_names': names,
        'procs': procs,
    }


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


def stock_smoke_pass(seen, result):
    """A report and a real, lit scanout are both required."""
    return bool('report' in seen and not result['failures']
                and result.get('screen_w') == 1920
                and result.get('screen_h') == 720
                and result.get('nonblack_pixels', 0) > 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--deadline', type=float, default=180.0)
    ap.add_argument('--poll', type=float, default=10.0,
                    help='screendump interval after NAC_NATIVE_FB_FRAME until pixels are lit')
    ap.add_argument('--stock-os', action='store_true', default=True,
                    help='boot unmodified stock /sbin/init (systemd) via run-native-qemu.sh --stock-os')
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
    markers = STOCK_MARKERS if args.stock_os else MARKERS
    failures = STOCK_FAILURES if args.stock_os else FAILURES
    qemu_cmd = ['sh', str(ROOT / 'run-native-qemu.sh')] + (['--stock-os'] if args.stock_os else [])
    seen, lines = {}, []
    t0 = time.monotonic()
    proc = subprocess.Popen(qemu_cmd, cwd=ROOT, env=env,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, start_new_session=True)

    def reader():
        for raw in proc.stdout:
            console.write(raw)
            console.flush()
            text = raw.decode('utf-8', 'replace')
            lines.append(text)
            for key, token in markers.items():
                if key not in seen and token in text:
                    seen[key] = round(time.monotonic() - t0, 1)
                    print(f'[{seen[key]:6.1f}s] {key}: {text.strip()[:160]}', flush=True)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()
    result = {'mode': 'stock-os' if args.stock_os else 'diag',
              'deadline_s': args.deadline, 'snapshot_on': True, 'display': 'none',
              'vehicle_tested': False, 'installable': False}
    try:
        next_shot = None
        shot = out / 'screendump.ppm'
        while time.monotonic() - t0 < args.deadline and proc.poll() is None:
            if any(f in ''.join(lines[-50:]) for f in failures):
                break
            if args.stock_os:
                # The final report can trail the first visible frame by minutes.
                # Still sample at report time for the existing smoke verdict.
                done = 'report' in seen
                due = next_shot is None or time.monotonic() >= next_shot
                if qmp.exists() and (done or (due and 'FIRST_ILLUMINATED_FRAME' not in seen)):
                    next_shot = time.monotonic() + args.poll
                    try:
                        qmp_screendump(qmp, shot)
                        w, h, lit = ppm_stats(shot.read_bytes())
                        at = round(time.monotonic() - t0, 1)
                        if (w, h) == (1920, 720) and lit and 'FIRST_ILLUMINATED_FRAME' not in seen:
                            seen['FIRST_ILLUMINATED_FRAME'] = at
                            print(f'NAC_FULLOS_MILESTONE name=FIRST_ILLUMINATED_FRAME host_s={at}',
                                  flush=True)
                        if done:
                            print(f'[{at:6.1f}s] screendump {w}x{h} nonblack={lit}', flush=True)
                            result.update(screen_w=w, screen_h=h, nonblack_pixels=lit,
                                          screendump_s=at)
                            result.pop('screendump_error', None)
                    except Exception as exc:
                        result['screendump_error'] = repr(exc)
                if done:
                    break
            elif 'fb_frame' in seen and qmp.exists():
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
        if args.stock_os and 'screendump_s' not in result and qmp.exists() and proc.poll() is None:
            try:
                qmp_screendump(qmp, shot)
                w, h, lit = ppm_stats(shot.read_bytes())
                at = round(time.monotonic() - t0, 1)
                result.update(screen_w=w, screen_h=h, nonblack_pixels=lit, screendump_s=at)
            except Exception as exc:
                result['screendump_error'] = repr(exc)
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
                  failures=[f for f in failures if f in text],
                  fb_lines=[l.strip() for l in text.splitlines() if 'fb' in l.lower()][:40])
    if args.stock_os:
        stock = parse_stock_console(text)
        (out / 'units.tsv').write_text(
            ''.join(f'{u}\t{a}\t{s}\n' for u, a, s in stock['units']))
        (out / 'failed-units.txt').write_text(
            ''.join(f'{line}\n' for line in stock['failed']))
        result.update(systemd_state=stock['systemd_state'],
                      multi_user_active=stock['multi_user_active'],
                      watched_units=len(stock['units']),
                      failed_units=stock['failed_count'],
                      failed_unit_names=stock['failed'],
                      dbus_names=stock['dbus_names'],
                      procs=stock['procs'],
                      fb0_lit=result.get('nonblack_pixels', 0) > 0)
        result['pass'] = stock_smoke_pass(seen, result)
    else:
        result['pass'] = bool('fb_frame' in seen and result.get('nonblack_pixels', 0) > 0
                              and result.get('screen_w') == 1920 and result.get('screen_h') == 720
                              and not result['failures'])
    shot = out / 'screendump.ppm'
    if shot.exists():
        try:
            ppm_to_png(shot.read_bytes(), out / 'screendump.png')
            if args.stock_os:
                shot.unlink()
        except ValueError:
            pass
    result['qemu_left_running'] = subprocess.run(
        ['pgrep', '-f', 'qemu-system-arm'], stdout=subprocess.PIPE).stdout.decode().split()
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
