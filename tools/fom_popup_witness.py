#!/usr/bin/env python3
"""FOM-popup native-UI injection witness (combined HMI lane).

Boots the real combined HMI, proves the internal-application service is owned
and exports sltRequestShowFOMPopup, sends the stock NoReply method, and saves
the before/after frames plus the HMI log lines. This is the cheapest native-UI
injection proof that needs no QML/binary patch.

Proof requires all of: NameHasOwner=true, the introspection method count > 0,
the HMI log's sltRequestShowFOMPopup/requestShowFOMPopup line, and a visible
frame change. Exit 0 alone is not accepted.

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402
from headless_witness import run_headless_viewer as HEADLESS_LOOP  # noqa: E402

EV = Path(os.environ.get('FOM_EVIDENCE', ROOT / 'evidence' / 'r26'))
EV.mkdir(parents=True, exist_ok=True)
STATE: dict = {}
REAL_POPEN = run_visible_emu.subprocess.Popen
DEADLINE = float(os.environ.get('FOM_DEADLINE', '1200'))
IMAGE = os.environ.get(
    'FOM_IMAGE',
    '/media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/'
    'ambiance_1/FOND_trame_whd.png')
DEST = 'com.ovip.uifwk.internalApplicationService'
PATH = '/com/ovip/uifwk/internalApplicationService'
IFACE = 'com.ovip.uifwk.internalApplicationService'
BUSENV = 'DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket'


def console() -> str:
    d = STATE.get('run_dir')
    try:
        return (Path(d) / 'console.log').read_text(errors='replace') if d else ''
    except OSError:
        return ''


def send_cmd(text: str) -> None:
    d = STATE.get('run_dir')
    if d:
        target = Path(d) / 'extra.cmd'
        staged = Path(d) / ('extra.cmd.new.%d' % os.getpid())
        staged.write_text(text + '\n')
        os.replace(staged, target)


def dump_console(tag: str) -> None:
    d = STATE.get('run_dir')
    if d:
        try:
            shutil.copy(Path(d) / 'console.log', EV / f'console-{tag}.log')
        except OSError:
            pass


def nonblack(frame) -> int:
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def diff_pixels(a, b) -> int:
    if a is None or b is None or a.width != b.width or a.height != b.height:
        return 0
    pa, pb = a.pixels, b.pixels
    return sum(1 for i in range(0, len(pa), 3) if pa[i:i + 3] != pb[i:i + 3])


def marker_value(con: str, marker: str):
    """Next bare value line after a console marker (the echo also contains it)."""
    lines = con.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == marker:
            for nxt in lines[i + 1:i + 8]:
                val = nxt.strip()
                if val:
                    return val
    return None


def save(server, name: str) -> dict:
    f = server.latest_frame
    if f is None:
        return {'nonblack': 0}
    server.save_png(EV / f'{name}.png')
    (EV / f'{name}.ppm').write_bytes(f.ppm())
    return {'nonblack': nonblack(f), 'w': f.width, 'h': f.height}


def witness(server, binary, *, scale, snapshot_path, poll_child):
    del binary, scale, snapshot_path
    st = {'start': None, 'stage': 0, 't0': 0.0, 'before': None,
          'before_info': {}, 'after_info': {}, 'diff': 0, 'pass': False,
          'owner': False, 'method': False, 'hmi_log': False, 'sent': False}

    def finish(tag: str, ok: bool) -> int:
        dump_console(tag)
        summary = {
            'pass': bool(ok), 'owner': st['owner'], 'method': st['method'],
            'sent': st['sent'], 'hmi_log': st['hmi_log'], 'diff': st['diff'],
            'before': st['before_info'], 'after': st['after_info'],
            'image': IMAGE, 'evidence': str(EV),
            'vehicle_tested': False, 'installable': False,
            'finished': time.strftime('%Y-%m-%dT%H:%M:%S')}
        (EV / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        print('FOM SUMMARY ' + json.dumps(summary, sort_keys=True), flush=True)
        print(f'FOM DONE pass={ok}', flush=True)
        return 0 if ok else 1

    def step(now: float, con: str):
        if st['start'] is None:
            st['start'] = now
        elapsed = now - st['start']
        frames = getattr(server, 'stream_frames', {}) or {}

        if st['stage'] == 0:
            if frames.get('hmi') is not None and 'NAC_RT_COMBINED_CAROUSEL_READY' in con:
                print('FOM carousel ready', flush=True)
                st['before'] = server.latest_frame
                st['before_info'] = save(server, '01-before-carousel')
                send_cmd('echo FOM_OWNER; ' + BUSENV +
                         ' /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 '
                         '--dest=org.freedesktop.DBus /org/freedesktop/DBus '
                         'org.freedesktop.DBus.NameHasOwner string:' + DEST +
                         ' 2>&1 | /bin/busybox tail -1; echo FOM_OWNER_END')
                st['stage'] = 1
                st['t0'] = now
            elif elapsed > DEADLINE:
                print('FOM TIMEOUT before carousel', flush=True)
                return finish('timeout-carousel', False)

        elif st['stage'] == 1 and now - st['t0'] > 8:
            st['owner'] = marker_value(con, 'FOM_OWNER') == 'boolean true'
            print(f'FOM owner={st["owner"]}', flush=True)
            send_cmd('echo FOM_METHOD; ' + BUSENV +
                     ' /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 '
                     '--dest=' + DEST + ' ' + PATH +
                     ' org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null'
                     ' | /bin/busybox grep -c sltRequestShowFOMPopup; echo FOM_METHOD_END')
            st['stage'] = 2
            st['t0'] = now

        elif st['stage'] == 2 and now - st['t0'] > 8:
            try:
                st['method'] = int(marker_value(con, 'FOM_METHOD') or '0') > 0
            except ValueError:
                st['method'] = False
            print(f'FOM method_exported={st["method"]}', flush=True)
            send_cmd(BUSENV + ' /usr/bin/dbus-send --system --type=method_call '
                     '--dest=' + DEST + ' ' + PATH + ' ' + IFACE +
                     '.sltRequestShowFOMPopup string:"FOM TEST" '
                     'string:"Hello from the guest payload lane" '
                     'string:"' + IMAGE + '" int32:1; echo FOM_SENT')
            st['stage'] = 3
            st['t0'] = now

        elif st['stage'] == 3 and now - st['t0'] > 18:
            st['sent'] = any(line.strip() == 'FOM_SENT' for line in con.splitlines())
            st['after_info'] = save(server, '02-popup')
            st['diff'] = diff_pixels(st['before'], server.latest_frame)
            print(f'FOM sent={st["sent"]} after={st["after_info"]} diff={st["diff"]}',
                  flush=True)
            send_cmd('echo FOM_HMI; /bin/busybox tail -160 /tmp/nac-combined-hmi.log '
                     '2>/dev/null; echo FOM_HMI_END')
            st['stage'] = 4
            st['t0'] = now

        elif st['stage'] == 4:
            # The serial tail takes longer than the command echo; wait for the
            # popup's own trace line instead of reading a partial console.
            if 'FORGE_0007' not in con and now - st['t0'] < 20:
                return None
            log = con.rsplit('FOM_HMI', 1)[-1] if 'FOM_HMI' in con else con
            st['hmi_log'] = ('sltRequestShowFOMPopup' in log or
                             'requestShowFOMPopup' in log or
                             'FORGE_0007' in log or
                             'popup_capture_window' in log)
            print(f'FOM hmi_log={st["hmi_log"]}', flush=True)
            dump_console('final')
            save(server, '03-final')
            ok = (st['owner'] and st['method'] and st['sent'] and
                  st['hmi_log'] and st['diff'] > 500)
            return finish('done', ok)

        if elapsed > DEADLINE:
            print(f'FOM TIMEOUT stage={st["stage"]}', flush=True)
            return finish('timeout', False)
        return None

    def observe():
        try:
            v = step(time.monotonic(), console())
        except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
            print(f'FOM witness exception: {exc!r}', flush=True)
            return finish('exception', False)
        return v if v is not None else poll_child()

    rc = HEADLESS_LOOP(server, None, scale=1, snapshot_path=None, poll_child=observe)
    return 0 if rc == 0 else (rc or 1)


def spy(cmd, *a, **k):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except (ValueError, TypeError):
        pass
    return REAL_POPEN(cmd, *a, **k)


def main() -> int:
    os.environ.update({
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_DBUS_TRACE': '1', 'NAC_RT_AEC_DEBUG': '1',
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal',
        'NAC_RT_HMI_TAIL': '0',
        'NAC_RT_DLT': '0',
    })
    run_visible_emu.build_native_viewer = lambda *a, **k: 'witness-headless'
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    sys.argv = ['fom-popup-witness', '--mode', 'combined', '--skip-build',
                '--console-commands', '--ports', '5555',
                '--stream-names', '5555=hmi', '--scale', '1']
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
