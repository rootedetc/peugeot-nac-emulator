#!/usr/bin/env python3
"""Focused P0-B probe: drive InternetApplication/Nav to a real frame.

Boots the combined diagnostic lane (same wiring as six_tile_witness.py), waits
for carousel + master, starts the requested tile via the stock launcher, then:

  1. dumps the shm.screens.uifwk.ovip slot count via libNacShmShow.so,
  2. sends the master->app show signal variants on the app's own bus name
     (org.ovip.uifwk.clientbroker.sgnShowMainScreen (su) at /Public/Broker,
     per notes/RE-REGDONE.md §0: ClientBroker::notifyShowMainScreen),
  3. sweeps org.ovip.uifwk /ScreenManagerServer
     org.ovip.uifwk.screenmanagerserver.requestShow(int32 id) for id 0..15,
  4. re-dumps shm + app wchan and watches the tile's stream port for frames.

PASS = a non-black app frame above threshold on the tile stream + PNG saved.

Env: SIX_EVIDENCE, PROBE_TILE (default apps), PROBE_DEADLINE (default 3600),
     PROBE_APP_WAIT (default 420).
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402
from headless_witness import run_headless_viewer as HEADLESS_LOOP  # noqa: E402

REAL_POPEN = run_visible_emu.subprocess.Popen

EV = Path(os.environ.get('SIX_EVIDENCE', ROOT / 'evidence' / 'apps-probe'))
EV.mkdir(parents=True, exist_ok=True)
STATE: dict = {}
TILE = os.environ.get('PROBE_TILE', 'apps')
DEADLINE = float(os.environ.get('PROBE_DEADLINE', '3600'))
APP_WAIT = float(os.environ.get('PROBE_APP_WAIT', '420'))
THRESHOLD = int(os.environ.get('PROBE_THRESHOLD', '2000'))

PORTS = {'media': 5556, 'nav': 5557, 'settings': 5558,
         'phone': 5559, 'apps': 5560, 'drive': 5561}
APPS = {'media': 'MediaApp', 'nav': 'NavigationApp', 'settings': 'SettingsApp',
        'phone': 'PhoneApplication', 'apps': 'InternetApplication',
        'drive': 'DriveApplication'}
APPBUS = {
    'media': 'com.ovip.interHMI.Communication.MediaHMI',
    'nav': 'com.ovip.hmi.NaviService',
    'settings': 'com.ovip.interHMI.Communication.SettingsHMI',
    'phone': 'com.ovip.hmi.PhoneService',
    'apps': 'com.ovip.hmi.internet.InternetDataService',
    'drive': 'com.ovip.hmi.DriveService',
}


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
            import shutil
            shutil.copy(Path(d) / 'console.log', EV / f'console-{tag}.log')
        except OSError:
            pass


def nonblack(frame) -> int:
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def save(server, name: str) -> dict:
    f = server.latest_frame
    if f is None:
        return {'nonblack': 0}
    server.save_png(EV / f'{name}.png')
    (EV / f'{name}.ppm').write_bytes(f.ppm())
    return {'nonblack': nonblack(f), 'w': f.width, 'h': f.height}


SHM_DUMP = ('echo P_SHM; keyfile=$(ls /tmp/qipc_sharedmemory_shmscreensuifwkovip* 2>/dev/null | head -1); '
            'NAC_SHMSHOW_ACTION=dump NAC_SHMSHOW_KEYFILE="$keyfile" NAC_SHMSHOW_ALL=1 '
            'NAC_SHMSHOW_MAX_SLOTS=40 LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so /bin/busybox true 2>&1 | '
            'grep -a "NAC_SHMSHOW" | head -45; echo P_SHM_END')
APP_DIAG = ('echo P_DIAG; p=$(/bin/busybox pidof %s 2>/dev/null); echo "app_pid=$p"; '
            'if [ -n "$p" ]; then cat /proc/$p/wchan; echo; '
            'for t in /proc/$p/task/*; do printf "task %s " "${t##*/}"; cat "$t/wchan" 2>/dev/null; echo; done; fi; '
            'tail -30 /tmp/nac-tile-apps/%s.log 2>/dev/null; echo P_DIAG_END')


def witness(server, binary, *, scale, snapshot_path, poll_child):
    del binary, scale, snapshot_path, poll_child
    app = APPS[TILE]
    appbus = APPBUS[TILE]
    port = PORTS[TILE]
    st = {'start': None, 'stage': 0, 't0': 0.0, 'shown': False, 'done': False}

    def finish(tag: str, ok: bool) -> int:
        dump_console(tag)
        send_cmd(f'echo P_FINAL; tail -60 /tmp/nac-tile-apps/{TILE}.log 2>/dev/null; {SHM_DUMP}')
        time.sleep(float(os.environ.get('SIX_DUMP_WAIT', '12')))
        dump_console(tag + '-end')
        info = save(server, 'zz-final')
        summary = {'tile': TILE, 'app': app, 'pass': bool(ok), 'final': info,
                   'evidence': str(EV), 'vehicle_tested': False, 'installable': False,
                   'finished': time.strftime('%Y-%m-%dT%H:%M:%S')}
        (EV / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        print('PROBE SUMMARY ' + json.dumps(summary), flush=True)
        print(f'PROBE DONE pass={ok}', flush=True)
        return 0 if ok else 1

    def step(now: float, con: str):
        if st['start'] is None:
            st['start'] = now
        elapsed = now - st['start']
        frames = getattr(server, 'stream_frames', {}) or {}
        frame = frames.get(TILE)
        px = nonblack(frame)

        if st['stage'] == 0:
            # wait for carousel + master + hmi frame
            if frames.get('hmi') is not None and 'NAC_RT_COMBINED_CAROUSEL_READY' in con \
                    and 'NAC_RT_MASTER_READY_FOR_COMBINED' in con:
                print('PROBE carousel+master ready', flush=True)
                save(server, '00-carousel')
                st['stage'] = 1
                st['t0'] = now
            elif elapsed > DEADLINE:
                print('PROBE TIMEOUT before carousel', flush=True)
                return finish('timeout-carousel', False)

        elif st['stage'] == 1:
            if now - st['t0'] >= 5:
                send_cmd(f'sh /tmp/nac/nac-tile-apps.sh start {TILE} 2>&1 | '
                         f'/bin/busybox tee -a /tmp/nac-tile-apps.log')
                print(f'PROBE start {TILE} sent', flush=True)
                st['stage'] = 2
                st['t0'] = now

        elif st['stage'] == 2:
            # watch the app stream; after APP_WAIT, try the show paths once
            if frame is not None and px >= THRESHOLD:
                server.set_focus(TILE)
                info = save(server, f'01-{TILE}-open')
                print(f'PROBE {TILE} FRAME pixels={px} {info}', flush=True)
                st['stage'] = 4
                st['t0'] = now
            elif now - st['t0'] > APP_WAIT and not st['shown']:
                st['shown'] = True
                print(f'PROBE {TILE} no frame after {APP_WAIT}s; driving show paths', flush=True)
                send_cmd(APP_DIAG % (app, TILE))
                send_cmd(SHM_DUMP)
                # 2) master->app show signal variants on the app's own bus
                for arg in (app, appbus, str(port)):
                    send_cmd(f'DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket '
                             f'dbus-send --system --dest={appbus} --type=signal /Public/Broker '
                             f'org.ovip.uifwk.clientbroker.sgnShowMainScreen string:{arg} uint32:0 '
                             f'2>&1; echo "P_BROKER_SENT arg={arg}"')
                # 3) requestShow sweep on the master's ScreenManagerServer
                for i in range(0, 16):
                    send_cmd(f'DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket '
                             f'dbus-send --system --dest=org.ovip.uifwk --type=method_call '
                             f'/ScreenManagerServer org.ovip.uifwk.screenmanagerserver.requestShow '
                             f'int32:{i} 2>&1 | head -2; echo "P_REQSHOW id={i}"')
                st['stage'] = 3
                st['t0'] = now
            elif elapsed > DEADLINE:
                return finish('timeout-app', False)

        elif st['stage'] == 3:
            # after driving show paths, keep watching for a frame
            if frame is not None and px >= THRESHOLD:
                server.set_focus(TILE)
                info = save(server, f'01-{TILE}-open')
                print(f'PROBE {TILE} FRAME after show paths pixels={px} {info}', flush=True)
                st['stage'] = 4
                st['t0'] = now
            elif now - st['t0'] > 90:
                send_cmd(APP_DIAG % (app, TILE))
                send_cmd(SHM_DUMP)
                st['stage'] = 5
                st['t0'] = now
            elif elapsed > DEADLINE:
                return finish('timeout-show', False)

        elif st['stage'] == 5:
            if frame is not None and px >= THRESHOLD:
                server.set_focus(TILE)
                info = save(server, f'01-{TILE}-open')
                print(f'PROBE {TILE} FRAME late pixels={px} {info}', flush=True)
                st['stage'] = 4
                st['t0'] = now
            elif now - st['t0'] > 60:
                return finish('no-frame', False)
            elif elapsed > DEADLINE:
                return finish('timeout-late', False)

        elif st['stage'] == 4:
            if now - st['t0'] > 6:
                return finish('final', True)

        if elapsed > DEADLINE and not st['done']:
            st['done'] = True
            print(f'PROBE TIMEOUT stage={st["stage"]}', flush=True)
            return finish('timeout', False)
        return None

    def observe():
        try:
            v = step(time.monotonic(), console())
        except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
            print(f'PROBE witness exception: {exc!r}', flush=True)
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
    for key, value in {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_DBUS_TRACE': '0', 'NAC_RT_AEC_DEBUG': '0',
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal',
        'NAC_RT_HMI_TAIL': '0', 'NAC_RT_DLT': '0',
        'NAC_TILE_MAX_APPS': '2',
    }.items():
        os.environ.setdefault(key, value)
    run_visible_emu.build_native_viewer = lambda *a, **k: 'witness-headless'
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    sys.argv = ['apps-show-probe', '--mode', 'combined', '--skip-build',
                '--console-commands', '--tile-router', '--ports', '5555-5561',
                '--stream-names',
                '5555=hmi,5556=media,5557=nav,5558=settings,5559=phone,5560=apps,5561=drive',
                '--scale', '1']
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
