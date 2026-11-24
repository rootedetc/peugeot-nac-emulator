#!/usr/bin/env python3
"""r20 combined-lane witness: real HMI (WHD carousel + stock sidebars) AND a
real app process in ONE boot, with automated mouse-as-touch clicks.

Boot:   NAC_RT_MODE=combined   HMI -> 5555, MediaApp -> 5556
Viewer: sidebars [0,320)+[1600,1920) from the real HMI stream; centre
        [320,1600) from the focused app stream (host-only placement that the
        missing winston compositor would do).

Phases and evidence (evidence/r20/):
  01-whd-carousel.png      real HMI carousel, no app focus yet
  02-tile-pressed.png      after a NACI click on the real Media tile
  03-app-open.png          focus switched to MediaApp (real Media QML centre)
  04-after-app-clicks.png  after NACI clicks inside the real app screen
  console-final.log        full serial console
  app1.log / hmi.log       guest process logs dumped via extra.cmd

PASS requires: both NACF streams delivered frames; the app frame is non-black
(real QML, not a black pbuffer); the console shows NAC_RT_STREAM_CONNECTED for
both ports, NAC_RT_COMBINED_HMI_READY=1, the app-env marker, NACI delivery into
both processes, and no fontconfig Aborted.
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

EV = Path(os.environ.get('NAC_WITNESS_EVIDENCE', ROOT / 'evidence' / 'r20'))
EV.mkdir(parents=True, exist_ok=True)
STATE: dict = {}
ORIGINAL_RUNNER = (run_visible_emu.run_native_viewer if sys.platform == 'darwin'
                   else run_visible_emu.run_headless_viewer)
REAL_POPEN = run_visible_emu.subprocess.Popen
W, H = 1920, 720
DEADLINE = float(os.environ.get('NAC_WITNESS_DEADLINE', '1500'))

# SD-authored carousel tile centres -> WHD content-local coordinates.
TILES = {
    'media': (155, 80),
    'nav': (155, 240),
    'settings': (155, 400),
    'phone': (645, 80),
    'apps': (645, 240),
    'drive': (645, 400),
}


def tile_whd(name: str) -> tuple[int, int]:
    sx, sy = TILES[name]
    return (320 + sx * 1280 // 800, sy * 720 // 480)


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
    if not d:
        return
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
    """Full-frame count of non-black pixels in columns [x0,x1)."""
    if frame is None:
        return 0
    p, w = frame.pixels, frame.width
    total = 0
    for y in range(frame.height):
        row = y * w * 3
        for x in range(x0, x1):
            i = row + x * 3
            if p[i] or p[i + 1] or p[i + 2]:
                total += 1
    return total


def save(server, name: str) -> int:
    f = server.latest_frame
    if f is None:
        print(f'W20 save {name}: no composited frame', flush=True)
        return 0
    try:
        (EV / f'{name}.ppm').write_bytes(f.ppm())
        server.save_png(EV / f'{name}.png')
    except Exception as exc:  # noqa: BLE001
        print(f'W20 save {name} failed: {exc}', flush=True)
    return nonblack(f)


def save_raw(server, name: str) -> None:
    try:
        server.dump_stream_frames(str(EV / f'streams-{name}'))
    except Exception as exc:  # noqa: BLE001
        print(f'W20 raw dump {name} failed: {exc}', flush=True)


def witness(server, binary, *, scale, snapshot_path, poll_child):
    st = {
        'started': None, 'phase': 0, 't0': 0.0, 'app_armed': False,
        'hmi_clicked': False, 'app_pixels': 0, 'hmi_pixels': 0,
        'sidebar_pixels': 0, 'pass': False, 'frames_seen': False,
    }

    def remember_pixels() -> None:
        frames = getattr(server, 'stream_frames', {}) or {}
        hmi = frames.get('hmi')
        app = next((f for n, f in frames.items() if n != 'hmi'), None)
        if hmi is not None:
            st['hmi_pixels'] = max(st['hmi_pixels'], nonblack(hmi))
        if app is not None:
            st['app_pixels'] = max(st['app_pixels'], nonblack(app))

    def step(now: float, con: str):
        if st['started'] is None:
            st['started'] = now
        elapsed = now - st['started']
        streams = list(getattr(server, 'streams', []))
        frames = getattr(server, 'stream_frames', {}) or {}
        app_name = next((n for n in streams if n != 'hmi'), None)

        # Arm the stock show-main-screen loop as soon as the app child exists.
        if not st['app_armed'] and 'NAC_RT_COMBINED_APP_PID_1' in con:
            st['app_armed'] = True
            write_cmd('( i=0; while [ $i -lt 200 ]; do '
                      'sh /tmp/nac/nac-app-show.sh >>/tmp/nac-as-loop.log 2>&1; '
                      'sleep 12; i=$((i+1)); done ) >/tmp/nac-as-host.log 2>&1 &')
            print('W20 show-main-screen loop armed', flush=True)

        remember_pixels()

        if st['phase'] == 0:
            hmi_ok = frames.get('hmi') is not None
            app_ok = app_name is not None and frames.get(app_name) is not None
            ready = 'NAC_RT_COMBINED_HMI_READY=' in con
            if hmi_ok and app_ok and ready:
                st['frames_seen'] = True
                st['phase'] = 1
                st['t0'] = now
                print(f'W20 both streams live: {streams}; hmi_ready=1', flush=True)
            elif elapsed > DEADLINE:
                dump_console('timeout')
                save(server, 'timeout')
                print(f'W20 TIMEOUT hmi={hmi_ok} app={app_ok} ready={ready}', flush=True)
                return 'fail'

        elif st['phase'] == 1 and (
                'NAC_RT_COMBINED_CAROUSEL_READY' in con or now - st['t0'] > 90):
            if 'NAC_RT_COMBINED_CAROUSEL_READY' not in con:
                print('W20 carousel marker missing after 90s; clicking anyway', flush=True)
            nb = save(server, '01-whd-carousel')
            save_raw(server, '01-carousel')
            print(f'W20 01-whd-carousel nonblack={nb}', flush=True)
            if app_name is None:
                print('W20 no app stream name yet', flush=True)
                return 'fail'
            x, y = tile_whd('media')
            ok = server.queue_click_burst_stream('hmi', x, y)
            st['hmi_clicked'] = bool(ok)
            print(f'W20 NACI Media tile ({x},{y}) sent={ok}', flush=True)
            st['phase'] = 2
            st['t0'] = now

        elif st['phase'] == 2 and now - st['t0'] > 5:
            nb = save(server, '02-tile-pressed')
            print(f'W20 02-tile-pressed nonblack={nb}', flush=True)
            server.set_focus(app_name)
            print(f'W20 focus -> {app_name}', flush=True)
            # One explicit stock show path in addition to the 12 s loop.
            write_cmd('sh /tmp/nac/nac-app-show.sh; echo W20_SHOW_DONE')
            st['phase'] = 3
            st['t0'] = now

        elif st['phase'] == 3 and now - st['t0'] > 12:
            nb = save(server, '03-app-open')
            save_raw(server, '03-app-open')
            frame = server.latest_frame
            st['sidebar_pixels'] = (nonblack_region(frame, 0, 320) +
                                    nonblack_region(frame, 1600, 1920))
            print(f'W20 03-app-open nonblack={nb} app_stream={st["app_pixels"]} '
                  f'sidebar_pixels={st["sidebar_pixels"]}', flush=True)
            # Clicks inside the REAL app screen. The viewer's centre transform
            # sends lx = px-320 to the app, matching evidence/r18/app-live.png
            # (OPTIONS ~x110, List ~x950, SOURCES ~x1165 in app space).
            for x, y in ((430, 675), (1270, 675), (1485, 675), (1000, 530)):
                ok = server.queue_click_burst_stream(app_name, x - 320, y)
                print(f'W20 NACI app click app=({x - 320},{y}) sent={ok}', flush=True)
                time.sleep(0.15)
            st['phase'] = 4
            st['t0'] = now

        elif st['phase'] == 4 and now - st['t0'] > 10:
            nb = save(server, '04-after-app-clicks')
            save_raw(server, '04-final')
            write_cmd('echo W20_HMI_LOG; grep -aE '
                      '"NAC_RT_INJECT|NAC_HMI_TRACE activate|applicationChanged|STREAM|STATUSBAR|Aborted" '
                      '/tmp/nac-combined-hmi.log | tail -30; '
                      'echo W20_APP_LOG; grep -aE '
                      '"NAC_RT_INJECT|NAC_RT_STREAM|NAC_RT_GLDIAG|Aborted|fontconfig" '
                      '/tmp/nac-combined-app-1.log | tail -25; '
                      'echo W20_PS; ps 2>/dev/null | grep -aE '
                      '"HMIInternal|MediaApp|Xvfb" | head -10; echo W20_DONE')
            # The serial console is busy under TCG; give the dump time to arrive.
            time.sleep(float(os.environ.get('NAC_WITNESS_DUMP_WAIT', '15')))
            dump_console('final')
            con2 = console()
            hmi_log = con2.rsplit('W20_HMI_LOG', 1)[-1].split('W20_APP_LOG')[0] \
                if 'W20_HMI_LOG' in con2 else ''
            app_log = con2.rsplit('W20_APP_LOG', 1)[-1].split('W20_PS')[0] \
                if 'W20_APP_LOG' in con2 else ''
            app_ok = st['app_pixels'] > 2000
            sidebar_ok = st['sidebar_pixels'] > 1000
            both_connected = ('NAC_RT_STREAM_CONNECTED=10.0.2.2:5555' in con2 and
                              'NAC_RT_STREAM_CONNECTED=10.0.2.2:5556' in con2)
            hmi_ready = 'NAC_RT_COMBINED_HMI_READY=1' in con2
            app_env = 'NAC_RT_COMBINED_APP_ENV' in con2
            no_abort = ('Aborted' not in hmi_log and 'Aborted' not in app_log and
                        'Segmentation fault' not in hmi_log and
                        'Segmentation fault' not in app_log)
            hmi_inject = 'NAC_RT_INJECT' in hmi_log
            app_inject = 'NAC_RT_INJECT' in app_log
            st['pass'] = bool(app_ok and sidebar_ok and both_connected and hmi_ready
                              and app_env and no_abort and st['hmi_clicked']
                              and hmi_inject and app_inject)
            print(f'W20 04-after-app-clicks nonblack={nb}', flush=True)
            print('W20 FINAL markers:', flush=True)
            for line in con2.splitlines():
                if any(k in line for k in (
                        'NAC_RT_COMBINED', 'NAC_RT_STREAM_CONNECTED',
                        'NAC_RT_FONT_PREWARM', 'NAC_RT_GLDIAG',
                        'NAC_RT_STATUSBAR', 'NAC_RT_WHD_ASSETS',
                        'NAC_RT_INJECT', 'NAC_HMI_TRACE activate',
                        'applicationChanged', 'REGREPLY SENT', 'Aborted', 'W20_')):
                    print('  ' + line.strip()[:300], flush=True)
            print(f'W20 DONE pass={st["pass"]} hmi_pixels={st["hmi_pixels"]} '
                  f'app_pixels={st["app_pixels"]} app_ok={app_ok} '
                  f'sidebar_pixels={st["sidebar_pixels"]} sidebar_ok={sidebar_ok} '
                  f'connected={both_connected} hmi_ready={hmi_ready} '
                  f'app_env={app_env} no_abort={no_abort} inject={hmi_inject}/{app_inject}', flush=True)
            return 'pass' if st['pass'] else 'fail'

        if elapsed > DEADLINE:
            dump_console('timeout')
            save(server, 'timeout')
            print(f'W20 TIMEOUT phase={st["phase"]} app_pixels={st["app_pixels"]}', flush=True)
            return 'fail'
        return None

    def observe():
        value = step(time.monotonic(), console())
        if value is not None:
            return 0 if value == 'pass' else 1
        return poll_child()

    rc = ORIGINAL_RUNNER(server, binary, scale=scale, snapshot_path=snapshot_path,
                         poll_child=observe)
    dump_console('end')
    print(f'W20 done rc={rc} pass={st["pass"]}', flush=True)
    return 0 if (rc == 0 and st['pass']) else 1


def spy(cmd, *a, **k):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except (ValueError, TypeError):
        pass
    return REAL_POPEN(cmd, *a, **k)


def main() -> int:
    # Real stock HMI lane flags: WHD carousel + stock status-bar windows.
    os.environ.update({
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_DBUS_TRACE': '1', 'NAC_RT_AEC_DEBUG': '1',
        'NAC_RT_APPS': '/usr/bin/ovip/Media/MediaApp',
    })
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    sys.argv = ['combined-witness', '--mode', 'combined', '--skip-build',
                '--console-commands', '--snapshot', str(EV / 'live.ppm'),
                '--scale', os.environ.get('NAC_WITNESS_SCALE', '2')]
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
