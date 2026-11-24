#!/usr/bin/env python3
"""Automated witness for the OPT-IN S3 restart lane (NAC_RT_PAYLOAD_RESTART=1).

This is the only witness that is allowed to see the HMI go away, and it is the
only one that proves the supervised relaunch works:

  1. boot with the payload lane enabled (``NAC_RT_PAYLOAD_RESTART=1``),
     WHD 1920x720, the AA candidate staged (``tools/stage_aa_candidate.py``),
  2. payload page -> row 8 ``aa-fullscreen-real`` apply (verified in-guest),
  3. row 9 ``hmi-restart`` apply -> the guest script writes
     ``/run/nac-menu/hmi-restart.request`` (it refuses with rc!=0 when the lane
     is off, so its rc is part of the evidence),
  4. the HMI is restarted once by its own supervisor and the viewer receives a
     second ``NAC_RT_STREAM_CONNECTED`` (and later its factory carousel frame
     again), i.e. the page is usable after the relaunch,
  5. ``aa-fullscreen-real`` is reverted in the relaunched HMI and the stock sha
     is restored; with ``NAC_RT_NAVIGATE=1`` a carousel tile still navigates.

Markers required: ``NAC_HMI_RESTART_REQUEST``, ``NAC_RT_HMI_RELAUNCH``, two
``NAC_RT_STREAM_CONNECTED``. Any second relaunch or HMI crash fails the run.

Evidence: /tmp/nac-restart-{carousel,menu,applied,requested,relaunched,reverted}.ppm
plus the run console log. Exit 0 prints "RESTART WITNESS PASS".

If no second connection and no relaunch line appear inside the deadline the
witness fails honestly: the S3 lane stays opt-in and is descoped until a real
run proves it (see notes/PAYLOAD-MENU-EMU.md).
"""
from pathlib import Path
import os
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_visible_emu  # noqa: E402
from rt_viewer import save_ppm  # noqa: E402

S_SETTINGS_TILE = (155, 400)
S_BACK_BUTTON = (740, 30)
S_ROW_AA = (155, 95 + 7 * 44)         # row 8: aa-fullscreen-real
S_ROW_RESTART = (155, 95 + 8 * 44)    # row 9: hmi-restart
S_TILE_MEDIA = (155, 80)              # factory nav tile (only with NAC_RT_NAVIGATE=1)
EVIDENCE = {name: Path(f'/tmp/nac-restart-{name}.ppm')
            for name in ('carousel', 'menu', 'applied', 'requested', 'relaunched', 'reverted')}
DEADLINE_SECONDS = float(os.environ.get('NAC_WITNESS_RESTART_DEADLINE', '900'))
BURST_GAP_MS = 35.0
MENU_FRACTION = 300000 / (800 * 480)
FACTORY_FRACTION = 100000 / (800 * 480)
CAND_SHA = '416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f'
STOCK_SHA = '729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585'
TARGET = '/usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0'

ORIGINAL_RUNNER = run_visible_emu.run_native_viewer
REAL_POPEN = run_visible_emu.subprocess.Popen
STATE = {}


def read_console():
    run_dir = STATE.get('run_dir')
    if not run_dir:
        return ''
    try:
        return (Path(run_dir) / 'console.log').read_text(errors='replace')
    except OSError:
        return ''


def write_guest_command(text):
    run_dir = STATE.get('run_dir')
    if not run_dir:
        return
    try:
        (Path(run_dir) / 'extra.cmd').write_text(text + '\n')
    except OSError:
        pass


def point_for(frame, sd_point):
    if frame is None:
        return sd_point
    sx, sy = sd_point
    return (sx * frame.width // 800, sy * frame.height // 480)


def nonblack(frame):
    if frame is None:
        return 0
    return sum(1 for i in range(0, len(frame.pixels), 3)
               if frame.pixels[i:i + 3] != b'\x00\x00\x00')


def changed_pixels(a, b):
    if a is None or b is None or (a.width, a.height) != (b.width, b.height):
        return -1
    return sum(1 for i in range(0, len(a.pixels), 3)
               if a.pixels[i:i + 3] != b.pixels[i:i + 3])


def click(server, sd_point):
    x, y = point_for(server.latest_frame, sd_point)
    if hasattr(server, 'queue_click_burst'):
        server.queue_click_burst(x, y, gap_ms=BURST_GAP_MS)
        return
    server.queue_input(0, x, y)
    server.queue_input(1, x, y)
    server.queue_input(2, x, y)


def indent(text):
    return '\n'.join('    ' + line for line in text.strip().splitlines())


def witness(server, binary, *, scale, snapshot_path, poll_child):
    child = poll_child
    state = {
        'phase': 0, 'until': 0.0, 'started': None, 'fail': None,
        'carousel': None, 'menu': None, 'applied': None, 'requested': None,
        'relaunched': None, 'reverted': None, 'connections_at_restart': None,
    }

    def fail(reason):
        state['fail'] = reason
        return 'fail'

    def connections(console):
        return console.count('NAC_RT_STREAM_CONNECTED')

    def step(now, console):
        if state['started'] is None:
            state['started'] = now
        if now - state['started'] > DEADLINE_SECONDS and not state['fail']:
            return fail(f'deadline {DEADLINE_SECONDS:.0f}s exceeded')
        if 'NAC_RT_HMI_EXIT=139' in console or 'NAC_RT_CRASH' in console:
            return fail('HMI crashed in the restart lane')
        frame = server.latest_frame
        phase = state['phase']
        lane_on = 'NAC_RT_PAYLOAD_RESTART_ENABLED' in console

        if phase == 0:
            if (lane_on and 'NAC_PAYLOAD_MENU_ENABLED' in console
                    and 'NAC_HMI_TRACE carousel_capture_window' in console
                    and frame is not None
                    and 20000 < nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height):
                state['carousel'] = frame
                save_ppm(frame, EVIDENCE['carousel'])
                print(f'WITNESS restart lane enabled; carousel visible '
                      f'({nonblack(frame)} nonblack px)', flush=True)
                click(server, S_SETTINGS_TILE)
                state['until'] = now + 30.0
                state['phase'] = 1
        elif phase == 1:
            if ('NAC_MENU_OPEN' in console and frame is not None
                    and nonblack(frame) >= MENU_FRACTION * frame.width * frame.height):
                state['menu'] = frame
                save_ppm(frame, EVIDENCE['menu'])
                print('WITNESS payload page; applying aa-fullscreen-real', flush=True)
                click(server, S_ROW_AA)
                state['until'] = now + 45.0
                state['phase'] = 2
            elif now > state['until']:
                return fail('payload page did not open')
        elif phase == 2:
            if 'NAC_MENU_TOGGLE id=aa-fullscreen-real action=apply rc=0' in console:
                write_guest_command(
                    'echo NAC_APPLY_BEGIN; '
                    f'echo TARGET_SHA=$(sha256sum {TARGET} 2>/dev/null | cut -d" " -f1); '
                    'echo NAC_APPLY_END')
                state['until'] = now + 60.0
                state['phase'] = 3
            elif now > state['until']:
                return fail('aa-fullscreen-real apply was not acknowledged')
        elif phase == 3:
            if console.rfind('NAC_APPLY_END') > console.rfind('NAC_APPLY_BEGIN') >= 0:
                block = console[console.rfind('NAC_APPLY_BEGIN'):console.rfind('NAC_APPLY_END')]
                STATE['apply_block'] = block
                print('WITNESS apply evidence:\n' + indent(block), flush=True)
                if f'TARGET_SHA={CAND_SHA}' not in block:
                    return fail('candidate is not the bound library before the restart')
                if frame is not None:
                    state['applied'] = frame
                    save_ppm(frame, EVIDENCE['applied'])
                state['connections_at_restart'] = connections(console)
                print('WITNESS requesting the supervised HMI restart (row 9)', flush=True)
                click(server, S_ROW_RESTART)
                state['until'] = now + 45.0
                state['phase'] = 4
            elif now > state['until']:
                return fail('apply verification did not arrive')
        elif phase == 4:
            if 'NAC_MENU_TOGGLE id=hmi-restart action=apply rc=0' in console:
                print('WITNESS restart request accepted by the guest script', flush=True)
                state['until'] = now + DEADLINE_SECONDS
                state['phase'] = 5
            elif 'NAC_MENU_TOGGLE id=hmi-restart action=apply rc=1' in console:
                return fail('hmi-restart refused (rc=1): restart lane not enabled in the guest')
            elif now > state['until']:
                return fail('hmi-restart row click was not acknowledged')
        elif phase == 5:
            relaunched = 'NAC_RT_HMI_RELAUNCH' in console
            requested = 'NAC_HMI_RESTART_REQUEST' in console
            reconnected = connections(console) > (state['connections_at_restart'] or 0)
            if requested and relaunched and reconnected and frame is not None:
                state['requested'] = frame
                save_ppm(frame, EVIDENCE['requested'])
                state['until'] = now + 5.0
                state['phase'] = 6
                print(f'WITNESS request+relaunch+second connection seen '
                      f'(connections={connections(console)})', flush=True)
            elif now > state['until']:
                missing = [name for name, value in (
                    ('NAC_HMI_RESTART_REQUEST', requested),
                    ('NAC_RT_HMI_RELAUNCH', relaunched),
                    ('second NAC_RT_STREAM_CONNECTED', reconnected)) if not value]
                return fail('restart lane did not complete: missing ' + ', '.join(missing))
        elif phase == 6:
            carousel_back = (frame is not None
                             and nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height)
            if carousel_back:
                state['relaunched'] = frame
                save_ppm(frame, EVIDENCE['relaunched'])
                print('WITNESS factory carousel is back after the relaunch', flush=True)
                click(server, S_SETTINGS_TILE)
                state['until'] = now + 40.0
                state['phase'] = 7
            elif now > state['until']:
                return fail('no factory carousel frame after the relaunch')
        elif phase == 7:
            if 'NAC_MENU_FRAME mode=1' in console[console.rfind('NAC_RT_HMI_RELAUNCH'):]:
                click(server, S_ROW_AA)      # revert the candidate
                state['until'] = now + 60.0
                state['phase'] = 8
            elif now > state['until']:
                return fail('payload page did not reopen after the relaunch')
        elif phase == 8:
            if 'NAC_MENU_TOGGLE id=aa-fullscreen-real action=revert rc=0' in console:
                write_guest_command(
                    'echo NAC_REVERT_BEGIN; '
                    f'echo TARGET_SHA=$(sha256sum {TARGET} 2>/dev/null | cut -d" " -f1); '
                    'echo MARKER=$(ls /run/nac-menu/aa-fullscreen-real.on 2>/dev/null); '
                    'echo NAC_REVERT_END')
                state['until'] = now + 60.0
                state['phase'] = 9
            elif now > state['until']:
                return fail('revert after the relaunch was not acknowledged')
        elif phase == 9:
            if console.rfind('NAC_REVERT_END') > console.rfind('NAC_REVERT_BEGIN') >= 0:
                block = console[console.rfind('NAC_REVERT_BEGIN'):console.rfind('NAC_REVERT_END')]
                STATE['revert_block'] = block
                print('WITNESS post-relaunch revert evidence:\n' + indent(block), flush=True)
                if frame is not None:
                    state['reverted'] = frame
                    save_ppm(frame, EVIDENCE['reverted'])
                if os.environ.get('NAC_RT_NAVIGATE') == '1':
                    click(server, S_BACK_BUTTON)
                    state['until'] = now + 30.0
                    state['phase'] = 10
                else:
                    state['until'] = now + 2.0
                    state['phase'] = 11
            elif now > state['until']:
                return fail('post-relaunch revert verification did not arrive')
        elif phase == 10:   # nav must still work after the relaunch
            after = console[console.rfind('NAC_RT_HMI_RELAUNCH'):]
            if 'NAC_MENU_NAV_RESULT' in after and 'ok=1' in after:
                state['until'] = now + 2.0
                state['phase'] = 11
            elif now > state['until']:
                return fail('navigation no longer works after the relaunch')
            elif now - state.get('nav_clicked_at', 0.0) > 5.0:
                # A click is judged only after several seconds (TCG), so the
                # tile click is paced instead of repeated on every poll.
                state['nav_clicked_at'] = now
                click(server, S_TILE_MEDIA)
        elif phase == 11:
            if now > state['until']:
                return judge()
        return None

    def judge():
        console = read_console()
        apply_block = STATE.get('apply_block', '')
        revert_block = STATE.get('revert_block', '')
        after_relaunch = console[console.rfind('NAC_RT_HMI_RELAUNCH'):] if 'NAC_RT_HMI_RELAUNCH' in console else ''
        checks = {
            'restart lane enabled at boot': 'NAC_RT_PAYLOAD_RESTART_ENABLED' in console,
            'candidate bound before restart': f'TARGET_SHA={CAND_SHA}' in apply_block,
            'hmi-restart row rc=0': 'NAC_MENU_TOGGLE id=hmi-restart action=apply rc=0' in console,
            'NAC_HMI_RESTART_REQUEST': 'NAC_HMI_RESTART_REQUEST' in console,
            'NAC_RT_HMI_RELAUNCH': 'NAC_RT_HMI_RELAUNCH' in console,
            'exactly one relaunch': console.count('NAC_RT_HMI_RELAUNCH') == 1,
            'second NAC_RT_STREAM_CONNECTED': console.count('NAC_RT_STREAM_CONNECTED') >= 2,
            'no HMI crash': 'NAC_RT_HMI_EXIT=139' not in console and 'NAC_RT_CRASH' not in console,
            'no bridgeless fallback in the payload lane': 'NAC_RT_RETRY_NOBRIDGE' not in console,
            'payload page reopened after relaunch': 'NAC_MENU_FRAME mode=1' in after_relaunch,
            'revert after relaunch restores stock sha': f'TARGET_SHA={STOCK_SHA}' in revert_block,
            'marker removed after relaunch': 'MARKER=\n' in revert_block + '\n',
        }
        if os.environ.get('NAC_RT_NAVIGATE') == '1':
            checks['navigation works after relaunch'] = (
                'NAC_MENU_NAV_RESULT' in after_relaunch and 'ok=1' in after_relaunch)
        print('WITNESS checks: ' + ', '.join(f'{key}={"ok" if value else "MISSING"}'
                                            for key, value in checks.items()), flush=True)
        print('RESTART WITNESS SCOPE: EMU-ONLY, opt-in S3 lane (NAC_RT_PAYLOAD_RESTART=1). '
              'A supervised relaunch of the diagnostic HMI is not an on-car procedure; '
              'vehicle_tested=false, installable=false. No Android Auto frame is expected '
              'without a phone.', flush=True)
        if state['fail']:
            print('RESTART WITNESS FAIL: ' + state['fail'], flush=True)
            return 'fail'
        missing = [key for key, value in checks.items() if not value]
        if missing:
            print('RESTART WITNESS FAIL: ' + '; '.join(missing), flush=True)
            print('RESTART WITNESS HINT: the S3 lane stays opt-in; if it keeps failing it is '
                  'descoped until a real run proves it.', flush=True)
            return 'fail'
        print('RESTART WITNESS PASS: apply candidate -> request -> supervised relaunch -> '
              'second stream -> revert', flush=True)
        return 'pass'

    def observe():
        verdict = step(time.monotonic(), read_console())
        if verdict is not None:
            return 0 if verdict == 'pass' else 1
        return child()

    return ORIGINAL_RUNNER(server, binary, scale=scale, snapshot_path=snapshot_path,
                           poll_child=observe)


def spy_popen(cmd, *args, **kwargs):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except ValueError:
        pass
    return REAL_POPEN(cmd, *args, **kwargs)


def main():
    run_visible_emu.run_native_viewer = witness
    run_visible_emu.subprocess.Popen = spy_popen
    sys.argv = ['run-emu.sh', '--mode', 'hmi', '--console-commands',
                '--snapshot', '/tmp/nac-restart-live.ppm']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
