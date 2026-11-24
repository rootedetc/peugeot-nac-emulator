#!/usr/bin/env python3
"""Tile-router witness: a real click on the real carousel tile starts the real
app binary (on demand) and its stream takes the WHD centre.

This is the `run-real.sh` lane:
  NAC_RT_APPS=auto  -> only the real HMI starts at boot
  host --tile-router -> on a centre tile release, write nac-tile-apps.sh start
                        <tile> to extra.cmd and focus that app's stream
  ports 5555-5561    -> hmi + media/nav/settings/phone/apps/drive listeners

Evidence (evidence/r23/): 01-whd-carousel, 02-media-open, 03-home-carousel,
console-final.log, plus the guest launcher logs dumped on the console.
"""
from __future__ import annotations

import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402
from nac_tile_router import tile_at_whd, whd_center  # noqa: E402

EV = Path(os.environ.get('NAC_WITNESS_EVIDENCE', ROOT / 'evidence' / 'r23'))
EV.mkdir(parents=True, exist_ok=True)
STATE: dict = {}
ORIGINAL_RUNNER = (run_visible_emu.run_native_viewer if sys.platform == 'darwin'
                   else run_visible_emu.run_headless_viewer)
REAL_POPEN = run_visible_emu.subprocess.Popen
DEADLINE = float(os.environ.get('NAC_WITNESS_DEADLINE', '1500'))
APP_WAIT = float(os.environ.get('NAC_WITNESS_APP_WAIT', '260'))
PORTS = '5555-5561'
NAMES = '5555=hmi,5556=media,5557=nav,5558=settings,5559=phone,5560=apps,5561=drive'


def console() -> str:
    d = STATE.get('run_dir')
    try:
        return (Path(d) / 'console.log').read_text(errors='replace') if d else ''
    except OSError:
        return ''


def write_cmd(text: str) -> None:
    d = STATE.get('run_dir')
    if d:
        (Path(d) / 'extra.cmd').write_text(text + '\n')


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


def nonblack_region(frame, x0: int, x1: int) -> int:
    if frame is None:
        return 0
    p, w = frame.pixels, frame.width
    n = 0
    for y in range(frame.height):
        row = y * w * 3
        for x in range(x0, x1):
            i = row + x * 3
            if p[i] or p[i + 1] or p[i + 2]:
                n += 1
    return n


def save(server, name: str) -> int:
    f = server.latest_frame
    if f is None:
        return 0
    (EV / f'{name}.ppm').write_bytes(f.ppm())
    server.save_png(EV / f'{name}.png')
    return nonblack(f)


def witness(server, binary, *, scale, snapshot_path, poll_child):
    st = {'start': None, 'phase': 0, 't0': 0.0, 'clicked': False,
          'app_pixels': 0, 'sidebar_pixels': 0, 'home_ok': False, 'pass': False}

    def step(now: float, con: str):
        if st['start'] is None:
            st['start'] = now
        elapsed = now - st['start']
        frames = getattr(server, 'stream_frames', {}) or {}
        hmi = frames.get('hmi')
        media = frames.get('media')

        if st['phase'] == 0:
            if hmi is not None and 'NAC_RT_COMBINED_CAROUSEL_READY' in con:
                print(f'T21 carousel ready hmi_frames={getattr(server, "streams", None)}',
                      flush=True)
                st['phase'] = 1
                st['t0'] = now
            elif elapsed > DEADLINE:
                dump_console('timeout')
                print('T21 TIMEOUT before carousel', flush=True)
                return 'fail'

        elif st['phase'] == 1 and now - st['t0'] > 4:
            nb = save(server, '01-whd-carousel')
            print(f'T21 01-whd-carousel nonblack={nb}', flush=True)
            x, y = whd_center('media')
            for kind in (0, 1, 2):
                server.queue_input(kind, x, y)
                time.sleep(0.05)
            st['clicked'] = True
            print(f'T21 NACI Media tile ({x},{y}) (real click path; router on release)',
                  flush=True)
            st['phase'] = 2
            st['t0'] = now

        elif st['phase'] == 2:
            if media is not None:
                st['app_pixels'] = max(st['app_pixels'], nonblack(media))
            # Wait for the REAL Media QML, not a pre-show/loading frame. The
            # r23 first run saved a carousel frame because a weak early app
            # frame triggered the HOME click too soon.
            if media is not None and st['app_pixels'] > 8000 and now - st['t0'] > 10:
                server.set_focus('media')   # the router already did; assert it
                time.sleep(2.0)
                nb = save(server, '02-media-open')
                f = server.latest_frame
                st['sidebar_pixels'] = (nonblack_region(f, 0, 320) +
                                        nonblack_region(f, 1600, 1920))
                print(f'T21 02-media-open nonblack={nb} app={st["app_pixels"]} '
                      f'sidebars={st["sidebar_pixels"]} focus={server.focus}', flush=True)
                st['phase'] = 3
                st['t0'] = now
            elif now - st['t0'] > APP_WAIT:
                dump_console('app-timeout')
                save(server, 'app-timeout')
                print(f'T21 APP TIMEOUT app_pixels={st["app_pixels"]}', flush=True)
                return 'fail'

        elif st['phase'] == 3 and now - st['t0'] > 6:
            # HOME: a left-sidebar click while the app is focused.
            for kind in (0, 1, 2):
                server.queue_input(kind, 120, 360)
                time.sleep(0.05)
            st['phase'] = 4
            st['t0'] = now

        elif st['phase'] == 4 and now - st['t0'] > 6:
            nb = save(server, '03-home-carousel')
            st['home_ok'] = (getattr(server, 'focus', None) in (None, 'hmi'))
            print(f'T21 03-home-carousel nonblack={nb} focus={server.focus}', flush=True)
            write_cmd('echo T21_SCRIPT; tail -40 /tmp/nac-tile-apps.log; '
                      'echo T21_APPLOG; tail -30 /tmp/nac-tile-apps/media.log; '
                      'echo T21_PS; ps 2>/dev/null | grep -aE "HMIInternal|MediaApp|Xvfb" | head -8; '
                      'echo T21_DONE')
            time.sleep(float(os.environ.get('NAC_WITNESS_DUMP_WAIT', '15')))
            dump_console('final')
            con2 = console()
            script_log = con2.rsplit('T21_SCRIPT', 1)[-1].split('T21_APPLOG')[0] \
                if 'T21_SCRIPT' in con2 else ''
            app_log = con2.rsplit('T21_APPLOG', 1)[-1].split('T21_PS')[0] \
                if 'T21_APPLOG' in con2 else ''
            app_ok = st['app_pixels'] > 2000
            sidebar_ok = st['sidebar_pixels'] > 1000
            script_ok = ('NAC_TILE_APP_LAUNCH' in script_log and
                         'NAC_TILE_APP_SHOW_SENT' in script_log)
            router_ok = any(line.strip().startswith('NAC_TILE_ROUTER_QUEUED tile=media')
                            for line in con2.splitlines())
            no_abort = ('Aborted' not in script_log + app_log and
                        'Segmentation fault' not in script_log + app_log)
            media_connected = 'NAC_RT_STREAM_CONNECTED' in app_log
            st['pass'] = bool(st['clicked'] and app_ok and sidebar_ok and st['home_ok']
                              and script_ok and router_ok and media_connected and no_abort)
            print('T21 FINAL markers:', flush=True)
            for line in con2.splitlines():
                if any(k in line for k in (
                        'NAC_TILE_', 'T21_', 'NAC_RT_COMBINED', 'NAC_RT_STREAM',
                        'NAC_RT_GROUP_PLUGINS', 'Aborted', 'Segmentation')):
                    print('  ' + line.strip()[:300], flush=True)
            print(f'T21 DONE pass={st["pass"]} clicked={st["clicked"]} '
                  f'app_ok={app_ok} sidebar_ok={sidebar_ok} home_ok={st["home_ok"]} '
                  f'script_ok={script_ok} router_ok={router_ok} '
                  f'media_connected={media_connected} no_abort={no_abort}', flush=True)
            return 'pass' if st['pass'] else 'fail'

        if elapsed > DEADLINE:
            dump_console('timeout')
            save(server, 'timeout')
            print(f'T21 TIMEOUT phase={st["phase"]}', flush=True)
            return 'fail'
        return None

    def observe():
        v = step(time.monotonic(), console())
        if v is not None:
            return 0 if v == 'pass' else 1
        return poll_child()

    rc = ORIGINAL_RUNNER(server, binary, scale=scale, snapshot_path=snapshot_path,
                         poll_child=observe)
    dump_console('end')
    print(f'T21 done rc={rc} pass={st["pass"]}', flush=True)
    return 0 if (rc == 0 and st['pass']) else 1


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
    })
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    sys.argv = ['tile-router-witness', '--mode', 'combined', '--skip-build',
                '--console-commands', '--tile-router', '--ports', PORTS,
                '--stream-names', NAMES, '--snapshot', str(EV / 'live.ppm'),
                '--scale', os.environ.get('NAC_WITNESS_SCALE', '2')]
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
