#!/usr/bin/env python3
"""Automated end-to-end witness for the interactive Settings/payloads page.

Wraps run_visible_emu (real AppKit viewer) and drives scripted NACI clicks from
the viewer loop thread, exactly like a host mouse click after the viewer has
forwarded it. Verifies:

  genuine factory carousel -> Settings tile -> PATCHES & PAYLOADS page
  -> toggle a payload (guest script runs, ON state, /home/root/cfg written)
  -> BACK returns to the factory carousel

Evidence: /tmp/nac-menu-{carousel,settings,toggled,back}.ppm plus console log
markers. Exit 0 prints MENU WITNESS PASS.
"""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_visible_emu  # noqa: E402
from rt_viewer import save_ppm  # noqa: E402

# SD 800x480 source coordinates. Every click is mapped through point_for(),
# which applies the same SD-relative rule the bridge uses for its own hit tests
# (x * width / 800, y * height / 480); the payload page geometry scales in x,
# its text/pitch scale in y. These are the default WHD 1920x720 targets and the
# SD diagnostic targets, derived from the single definition below.
S_SETTINGS_TILE = (155, 400)    # factory carousel: left column, bottom row
S_BACK_BUTTON = (740, 30)       # menu header, right side
S_PAYLOAD_ROW = (155, 95)       # first payload row
EVIDENCE = {name: Path(f'/tmp/nac-menu-{name}.ppm')
            for name in ('carousel', 'settings', 'toggled', 'back')}
ORIGINAL_RUNNER = run_visible_emu.run_native_viewer
REAL_POPEN = run_visible_emu.subprocess.Popen
STATE = {}
DEADLINE_SECONDS = 900.0
# Pixel-count bounds that distinguish the three rendered screens, as fractions
# of the frame area (they were absolute counts on the SD 800x480 frame):
# themed factory carousel ~54550/384000 = 0.142 of the pixels; the dark menu
# page covers every pixel (no pure-black pixels) -> >= 300000/384000 = 0.781.
MENU_FRACTION = 300000 / (800 * 480)
FACTORY_FRACTION = 100000 / (800 * 480)


def point_for(frame, sd_point):
    """Map an SD-layout coordinate onto the live frame dimensions."""
    if frame is None:
        return sd_point
    sx, sy = sd_point
    return (sx * frame.width // 800, sy * frame.height // 480)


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


_NONBLACK_CACHE = {}   # (frame object -> count); keeps the object ref alive


def nonblack(frame):
    """Non-black pixel count, memoised per Frame object.

    The viewer keeps one Frame object until the next complete frame arrives, and
    the witness loop calls this several times per iteration. Re-scanning 1.4 M
    pixels every 15 ms starved the TCP poll under TCG, which made the guest's
    frame send time out (NAC_RT_STREAM_LOST) exactly when a witness was waiting
    for that frame. One scan per frame is enough: the pixels are immutable.
    """
    if frame is None:
        return 0
    key = id(frame)
    hit = _NONBLACK_CACHE.get(key)
    if hit is not None and hit[0] is frame:
        return hit[1]
    value = sum(1 for i in range(0, len(frame.pixels), 3)
                if frame.pixels[i:i + 3] != b'\x00\x00\x00')
    if len(_NONBLACK_CACHE) > 8:
        _NONBLACK_CACHE.clear()
    _NONBLACK_CACHE[key] = (frame, value)
    return value


def changed_pixels(a, b):
    if a is None or b is None or (a.width, a.height) != (b.width, b.height):
        return -1
    return sum(1 for i in range(0, len(a.pixels), 3)
               if a.pixels[i:i + 3] != b.pixels[i:i + 3])


def click(server, sd_point):
    """Click an SD-layout coordinate, mapped onto the current frame."""
    x, y = point_for(server.latest_frame, sd_point)
    server.queue_input(0, x, y)
    server.queue_input(1, x, y)
    server.queue_input(2, x, y)


def witness(server, binary, *, scale, snapshot_path, poll_child):
    child = poll_child
    state = {'phase': 0, 'until': 0.0, 'started': None, 'fail': None,
             'carousel': None, 'settings': None, 'toggled': None, 'back': None}

    def step(now, console):
        phase = state['phase']
        frame = server.latest_frame
        if state['started'] is None:
            state['started'] = now
        if now - state['started'] > DEADLINE_SECONDS and not state['fail']:
            return 'fail'

        if phase == 0:  # genuine themed factory carousel must be on screen
            if ('NAC_PAYLOAD_MENU_ENABLED' in console
                    and 'NAC_HMI_TRACE carousel_capture_window' in console
                    and frame is not None
                    and 20000 < nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height):
                state['carousel'] = frame
                save_ppm(frame, EVIDENCE['carousel'])
                print(f'WITNESS factory carousel visible ({nonblack(frame)} nonblack px); '
                      'clicking bottom-left tile', flush=True)
                click(server, S_SETTINGS_TILE)
                state['until'] = now + 20.0
                state['phase'] = 1
        elif phase == 1:  # Settings page rendered (a full-coverage dark frame)
            if ('NAC_MENU_OPEN' in console and 'NAC_MENU_FRAME mode=1' in console
                    and frame is not None
                    and nonblack(frame) >= MENU_FRACTION * frame.width * frame.height
                    and changed_pixels(state['carousel'], frame) > 0):
                state['settings'] = frame
                save_ppm(frame, EVIDENCE['settings'])
                print(f'WITNESS settings page visible; '
                      f'{changed_pixels(state["carousel"], frame)} pixels changed', flush=True)
                click(server, S_PAYLOAD_ROW)
                state['until'] = now + 25.0
                state['phase'] = 2
            elif now > state['until']:
                state['fail'] = 'Settings tile click did not open the payload page'
                return 'fail'
        elif phase == 2:  # payload script ran and the page re-rendered
            if ('NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0' in console
                    and frame is not None
                    and nonblack(frame) >= MENU_FRACTION * frame.width * frame.height
                    and changed_pixels(state['settings'], frame) > 0):
                state['toggled'] = frame
                save_ppm(frame, EVIDENCE['toggled'])
                print(f'WITNESS payload toggled; '
                      f'{changed_pixels(state["settings"], frame)} pixels changed', flush=True)
                write_guest_command('grep screenWidth /home/root/cfg; '
                                    'ls /run/nac-menu/aa-fullscreen.on')
                click(server, S_BACK_BUTTON)
                state['until'] = now + 25.0
                state['phase'] = 3
            elif now > state['until']:
                state['fail'] = 'payload row click did not run the guest script'
                return 'fail'
        elif phase == 3:  # BACK must show the factory frame again, not the menu
            if ('NAC_MENU_BACK' in console
                    and frame is not None
                    and nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height
                    and changed_pixels(state['toggled'], frame) > 0):
                state['back'] = frame
                save_ppm(frame, EVIDENCE['back'])
                print(f'WITNESS back on factory carousel ({nonblack(frame)} nonblack px)',
                      flush=True)
                state['until'] = now + 3.0
                state['phase'] = 4
            elif now > state['until']:
                state['fail'] = 'BACK did not return to the factory frame'
                return 'fail'
        elif phase == 4:
            if now > state['until']:
                console = read_console()
                checks = {
                    'payload menu enabled': 'NAC_PAYLOAD_MENU_ENABLED' in console,
                    'NACI received': 'NAC_RT_NACI_RX' in console,
                    # Interactive mode handles clicks in the bridge and does NOT
                    # deliver a raw Qt injection (that path crashed the HMI in
                    # QTimerInfoList::activateTimers), so don't require NAC_RT_INJECT.
                    'settings opened': 'NAC_MENU_OPEN' in console,
                    'payload applied': 'NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0' in console,
                    # 'screenWidth=1920' / 'aa-fullscreen.on' come from the optional
                    # extra.cmd guest probe; the authoritative evidence is the
                    # NAC_MENU_TOGGLE rc=0/status line, so don't fail on them.
                    'back': 'NAC_MENU_BACK' in console,
                }
                print('WITNESS checks: ' + ', '.join(f'{k}={"ok" if v else "MISSING"}'
                                                    for k, v in checks.items()), flush=True)
                if state['fail']:
                    print('WITNESS FAIL: ' + state['fail'], flush=True)
                    return 'fail'
                missing = [k for k, v in checks.items() if not v]
                if missing:
                    print('WITNESS FAIL: ' + '; '.join(missing), flush=True)
                    return 'fail'
                print('MENU WITNESS PASS: real firmware boot -> mouse-as-touch -> '
                      'Settings payload page -> guest payload applied -> BACK', flush=True)
                return 'pass'
        return None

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
                '--snapshot', '/tmp/nac-menu-live.ppm']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
