#!/usr/bin/env python3
"""Climate (AC) witness: open the shipped ClimateApplication through its stock
service entry point and capture the real frame + the D-Bus/sensor call list.

One QEMU boot through tools/qemu_gate.sh. No host-drawn UI: the only pixels are
the shipped ClimateApplication's own QML streamed by libNacStreamBridge.so.

Usage (repo root, one QEMU at a time):
  sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
      --out evidence/climate-2026-11-28/run1 --secs 420

What it does in the guest (console commands, data/control only):
  1. wait for NAC_RT_COMBINED_CAROUSEL_READY
  2. sh /tmp/nac/nac-tile-apps.sh start climate
     -> launches /usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication on
        port 5562 and calls the stock
        com.ovip.hmi.ClimateHMIService /OClimateHMIService
        sltShowClimateScreen(0) entry point
  3. snapshot the 5562 stream, the console, the app log, and every
     NAC_MOCK_VEHICLE_REGISTER / NAC_MOCK_VEHICLE_CALL / NAC_DBUS_CALL line
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402

# Non-default ports so the witness does not collide with a parallel lane's
# fixed 5555..5561 listeners. The launcher reads the climate port from
# NAC_RT_TILE_CLIMATE_PORT; the HMI port comes from --ports.
HMI_PORT = 5655
CLIMATE_PORT = 5662


def nonblack(frame):
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--secs', type=float, default=420,
                    help='total budget after the viewer starts')
    ap.add_argument('--settle', type=float, default=8)
    ap.add_argument('--mode', choices=('combined', 'app'), default='combined',
                    help='combined: HMI + tile launcher (stock show path); '
                         'app: the ClimateApplication binary alone (HMI start '
                         'gating experiment)')
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    run_dir = Path('/tmp') / ('nac-climate-' + out.name.replace('/', '-'))
    if run_dir.exists():
        shutil.rmtree(run_dir)

    state = {'t0': None, 'stage': 0, 'sent_start': 0.0, 'show_retry': 0,
             'saved': 0, 'cmds': 0, 'diag_sent': False}

    def console():
        try:
            return (run_dir / 'console.log').read_text(errors='replace')
        except OSError:
            return ''

    def send_cmd(text):
        target = run_dir / 'extra.cmd'
        staged = run_dir / ('extra.cmd.new.%d' % os.getpid())
        staged.write_text(text + '\n')
        os.replace(staged, target)
        state['cmds'] += 1
        print('CLIMATE CMD ->', text, flush=True)

    def snapshot(server, frame, tag):
        if frame is not None:
            (out / f'{tag}.ppm').write_bytes(frame.ppm())
            server.save_png(out / f'{tag}.png')
        con = console()
        (out / f'console-{tag}.log').write_text(con)
        lines = con.splitlines()
        (out / f'markers-{tag}.txt').write_text('\n'.join(
            l for l in lines if (
                'NAC_MOCK_VEHICLE' in l or 'NAC_DBUS_CALL' in l or
                'NAC_TILE_' in l or 'NAC_RT_' in l or 'Climate' in l or
                'climate' in l)) + '\n')
        # Split the two evidence streams the owner asked for.
        (out / f'sensor-register-{tag}.txt').write_text('\n'.join(
            l for l in lines if 'NAC_MOCK_VEHICLE_REGISTER' in l or
            'NAC_MOCK_VEHICLE_CALL' in l) + '\n')
        (out / f'dbus-calls-{tag}.txt').write_text('\n'.join(
            l for l in lines if 'NAC_DBUS_CALL' in l) + '\n')
        print(f'CLIMATE SNAPSHOT {tag} nonblack={nonblack(frame)} '
              f'size={frame.width if frame else 0}x{frame.height if frame else 0}',
              flush=True)

    def witness(server, binary, *, scale, snapshot_path, poll_child):
        del binary
        state['t0'] = time.monotonic()
        print('CLIMATE VIEWER_START', flush=True)
        if a.mode == 'app':
            while True:
                elapsed = time.monotonic() - state['t0']
                try:
                    server.poll()
                except Exception as exc:  # noqa: BLE001
                    print('CLIMATE poll error', exc, flush=True)
                if elapsed > 20 and not state.get('dump_sent'):
                    state['dump_sent'] = True
                    send_cmd('NAC_SHMSHOW_ACTION=dump NAC_SHMSHOW_ALL=1 '
                             'LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so '
                             '/bin/busybox true')
                if elapsed > 40 and not state.get('show_sent'):
                    state['show_sent'] = True
                    send_cmd('NAC_SHMSHOW_ACTION=show NAC_SHMSHOW_NAME=CLIMATE '
                             'NAC_SHMSHOW_WAIT_SECS=30 '
                             'LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so '
                             '/bin/busybox true')
                frame = (getattr(server, 'stream_frames', {}) or {}).get('hmi')
                if frame is not None and not state['saved'] and elapsed > 5:
                    nb = nonblack(frame)
                    print(f'CLIMATE APP FRAME nb={nb}', flush=True)
                    if nb > 4000:
                        state['saved'] = 1
                        snapshot(server, frame, '01-climate-app')
                        send_cmd('grep -a "ClimateApplication" '
                                 '/tmp/nac-combined-app-1.log | tail -20')
                        time.sleep(a.settle)
                        snapshot(server, frame, '02-climate-app-final')
                        return 0
                if elapsed > a.secs:
                    snapshot(server, frame, 'timeout')
                    print('CLIMATE APP TIMEOUT', flush=True)
                    return 1
                if poll_child() is not None:
                    snapshot(server, frame, 'child-exit')
                    print('CLIMATE APP CHILD_EXIT', flush=True)
                    return 1
                time.sleep(0.05)
        while True:
            elapsed = time.monotonic() - state['t0']
            try:
                server.poll()
            except Exception as exc:  # noqa: BLE001
                print('CLIMATE poll error', exc, flush=True)
            frame = getattr(server, 'stream_frames', {}).get('climate')
            con = console()
            carousel = 'NAC_RT_COMBINED_CAROUSEL_READY' in con
            launched = 'NAC_TILE_APP_LAUNCH tile=climate' in con
            shown = 'NAC_TILE_APP_SHOW tile=climate' in con

            if state['stage'] == 0 and carousel:
                state['stage'] = 1
                state['sent_start'] = elapsed

            if state['stage'] == 1 and elapsed - state['sent_start'] >= 5:
                send_cmd('echo CLIMATE_START; '
                         'sh /tmp/nac/nac-tile-apps.sh start climate '
                         '2>&1 | /bin/busybox tee -a /tmp/nac-tile-apps.log; '
                         'echo CLIMATE_START_DONE')
                state['stage'] = 2
                state['t_app'] = elapsed

            if (state['stage'] == 2 and not state['diag_sent']
                    and launched and elapsed - state['t_app'] >= 12):
                # Dump the guest-side truth even if no frame arrives: the app
                # log says whether onStartApplication ran, and the passive
                # watcher shows the master's show signal / client ids.
                state['diag_sent'] = True
                send_cmd(
                    'echo CLIMATE_DIAG_BEGIN; '
                    'echo --- app-log; tail -200 /tmp/nac-tile-apps/climate.log 2>/dev/null; '
                    'echo --- dbus-watch; tail -120 /tmp/nac-dbus-watch.log 2>/dev/null; '
                    'echo --- procs; ps 2>/dev/null | /bin/busybox grep -a ClimateApplication; '
                    'echo --- names; dbus-send --system --print-reply --reply-timeout=2000 '
                    '--dest=org.freedesktop.DBus /org/freedesktop/DBus '
                    'org.freedesktop.DBus.ListNames 2>/dev/null | '
                    '/bin/busybox grep -aE "Climate|thermal|airq|uifwk" ; '
                    'echo CLIMATE_DIAG_END')

            if state['stage'] == 2 and elapsed - state['t_app'] >= 60:
                # The domain show is idempotent; retry once if the app is up
                # but the screen did not swap (e.g. a lost console command).
                if launched and not shown and state['show_retry'] < 2:
                    state['show_retry'] += 1
                    send_cmd('echo CLIMATE_SHOW_RETRY; '
                             'sh /tmp/nac/nac-tile-apps.sh show climate; '
                             'echo CLIMATE_SHOW_RETRY_DONE')
                state['t_app'] = elapsed

            if frame is not None and not state['saved'] and state['stage'] >= 2:
                nb = nonblack(frame)
                hmi = (getattr(server, 'stream_frames', {}) or {}).get('hmi')
                same = bool(hmi is not None and frame.pixels == hmi.pixels)
                print(f'CLIMATE FRAME nb={nb} same_as_hmi={same}', flush=True)
                if same:
                    state['saved'] = 1
                    print('CLIMATE STREAM_MIRRORS_HMI (no app frame)', flush=True)
                elif nb > 4000:
                    state['saved'] = 1
                    snapshot(server, frame, '01-climate')
                    # Short console commands: the serial console mangles long
                    # lines (REGREPLY/mock traffic interleaves the input).
                    send_cmd('grep -a STREAM_CONNECTED /tmp/nac-tile-apps/climate.log | tail -5')
                    time.sleep(a.settle)
                    snapshot(server, frame, '02-climate-final')
                    return 0

            if elapsed > a.secs:
                snapshot(server, frame, 'timeout')
                print('CLIMATE TIMEOUT', flush=True)
                return 1
            if poll_child() is not None:
                snapshot(server, frame, 'child-exit')
                print('CLIMATE CHILD_EXIT before capture', flush=True)
                return 1
            time.sleep(0.05)

    run_visible_emu.run_headless_viewer = witness
    run_visible_emu.run_native_viewer = witness

    env_backup = dict(os.environ)
    os.environ.update({
        'NAC_RT_MODE': 'combined',
        # Same combined-lane defaults as tools/six_tile_witness.py: the
        # carousel-ready marker needs the stock carousel test + compose and
        # the HMI trace; without them the lane times out before any click.
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_AEC_DEBUG': '1', 'NAC_RT_DBUS_WATCH': '1',
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal', 'NAC_RT_HMI_TAIL': '0',
        'NAC_RT_SKIP_BUILD': '1',
        'NAC_RT_SMP': '1',
        'NAC_RT_TCG_THREAD': 'multi',
        'NAC_RT_SYSTEMD_SHIM': '1',
        'NAC_RT_SEED_LUC': '1',
        'NAC_RT_LUC_SESSION': '1',
        'NAC_RT_FAKE_UNITS': '1',
        'NAC_RT_SEED_HMI_LUC': '1',
        'NAC_RT_SEED_RCT': '1',
        'NAC_RT_APP_SERVICES': '1',
        'NAC_W1_BROKER_HOOK': '1',
        'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1',
        'NAC_RT_DLT': '0',
        'NAC_RT_DBUS_TRACE': '1',
        # Data-only: every registered-but-unmodelled sensor id returns a
        # plausible byte (10 = mid climate level for 600..699, 1 otherwise).
        # Explicit NAC_MOCK_VEHICLE_SIGNALS entries override it.
        'NAC_MOCK_VEHICLE_DEFAULT': '1',
        'NAC_RT_TILE_CLIMATE_PORT': str(CLIMATE_PORT),
    })
    if a.mode == 'app':
        os.environ['NAC_RT_APP'] = ('/usr/bin/ovip/Vehicle/ClimateApplication/'
                                    'ClimateApplication')
        sys.argv = ['run_visible_emu.py', '--mode', 'app',
                    '--port', str(CLIMATE_PORT),
                    '--headless', '--skip-build', '--console-commands',
                    '--run-dir', str(run_dir)]
    else:
        sys.argv = ['run_visible_emu.py', '--mode', 'combined',
                    '--ports', f'{HMI_PORT},{CLIMATE_PORT}',
                    '--stream-names', f'{HMI_PORT}=hmi,{CLIMATE_PORT}=climate',
                    '--headless', '--skip-build', '--console-commands',
                    '--run-dir', str(run_dir)]
    try:
        rc = run_visible_emu.main()
    finally:
        (out / 'console-exit.log').write_text(console())
        os.environ.clear()
        os.environ.update(env_backup)
    print('CLIMATE RUNNER_RC', rc, 'run_dir', run_dir, flush=True)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
