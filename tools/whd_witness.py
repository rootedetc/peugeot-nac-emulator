#!/usr/bin/env python3
"""Automated WHD (1920x720) witness for the emulated NAC HMI.

Wraps run_visible_emu (real AppKit viewer, real guest) and drives scripted NACI
clicks from the viewer loop thread, exactly like a host mouse click after the
viewer has forwarded it. Verifies that the *default* display geometry is the
car's real WHD 1920x720 and that everything downstream scales to it:

  1. bridge creates its pbuffer at 1920x720   -> NAC_RT_PBUFFER_CREATED=1920x720
  2. the presented EGL surface is 1920x720    -> NAC_RT_SCREEN_INFO ... swap=1920x720
     (or per-QScreen geometry= when the platform reports screens) and UiKit
     resolves the WHD category                 -> NAC_RT_SCREENINFO category=WHD(2)
     (required: the screenResolutions enum is SD=0, HD=1, WHD=2, HD9=3 -- decoded
     from libdeclarative_uikitplugin, see NAC_RT_SCREENINFO in the trace header)
  3. the genuine factory carousel is rendered at 1920x720 and saved
  4. clicking the bottom-left carousel tile (scaled x*1920/800, y*720/480)
     opens the scaled SETTINGS / PATCHES & PAYLOADS page (NAC_MENU_OPEN)
  5. the first payload row (scaled menu geometry) toggles aa-fullscreen rc=0
  6. BACK returns to the factory carousel
  7. sidebar evidence is reported honestly: registrations and class-verified
     attachments are printed, and the left/right 320px strips of the single
     carousel-window surface snapshot are sampled as a diagnostic only. No
     separate status-bar window renders in this diagnostic boot, so factory WHD
     sidebar *pixels* stay unproven (milestone 2) and the witness says so.

Evidence PPMs:
  /tmp/nac-whd-carousel.ppm   factory carousel at 1920x720
  /tmp/nac-whd-settings.ppm   scaled payload page at 1920x720
  /tmp/nac-whd-toggled.ppm    page after the payload toggle
  /tmp/nac-whd-back.ppm       carousel restored
Exit 0 prints "WHD WITNESS PASS".
"""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_visible_emu  # noqa: E402
from rt_viewer import save_ppm  # noqa: E402

WHD_W, WHD_H = 1920, 720
SIDEBAR_W = 320                 # ScreenAreas.ini [WHD]: both bars are 320 wide
EVIDENCE = {name: Path(f'/tmp/nac-whd-{name}.ppm')
            for name in ('carousel', 'settings', 'toggled', 'back')}
ORIGINAL_RUNNER = run_visible_emu.run_native_viewer
REAL_POPEN = run_visible_emu.subprocess.Popen
STATE = {}
DEADLINE_SECONDS = 900.0
# SD-layout coordinates, mapped onto the live frame by point_for().
S_SETTINGS_TILE = (155, 400)
S_BACK_BUTTON = (740, 30)
S_PAYLOAD_ROW = (155, 95)
# Same fractions menu_witness.py uses on SD 800x480.
MENU_FRACTION = 300000 / (800 * 480)
FACTORY_FRACTION = 100000 / (800 * 480)


def read_console():
    run_dir = STATE.get('run_dir')
    if not run_dir:
        return ''
    try:
        return (Path(run_dir) / 'console.log').read_text(errors='replace')
    except OSError:
        return ''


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


def point_for(frame, sd_point):
    if frame is None:
        return sd_point
    sx, sy = sd_point
    return (sx * frame.width // 800, sy * frame.height // 480)


def click(server, sd_point):
    x, y = point_for(server.latest_frame, sd_point)
    server.queue_input(0, x, y)
    server.queue_input(1, x, y)
    server.queue_input(2, x, y)


def column_nonblack(frame, x0, x1):
    """Nonblack pixel count and column count in the x range [x0, x1)."""
    if frame is None:
        return 0, 0
    x1 = min(x1, frame.width)
    total = 0
    columns = 0
    for x in range(max(0, x0), x1):
        hits = 0
        for y in range(0, frame.height, 4):
            i = (y * frame.width + x) * 3
            if frame.pixels[i:i + 3] != b'\x00\x00\x00':
                hits += 1
        total += hits
        columns += 1 if hits else 0
    return total, columns


def sidebar_report(frame):
    """Per-column nonblack coverage for the two WHD sidebar strips."""
    left_total, left_cols = column_nonblack(frame, 0, SIDEBAR_W)
    right_total, right_cols = column_nonblack(frame, WHD_W - SIDEBAR_W, WHD_W)
    return left_total, left_cols, right_total, right_cols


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
            state['fail'] = f'deadline {DEADLINE_SECONDS:.0f}s exceeded'
            return 'fail'

        if phase == 0:  # genuine factory carousel at 1920x720
            if ('NAC_PAYLOAD_MENU_ENABLED' in console
                    and 'NAC_HMI_TRACE carousel_capture_window' in console
                    and frame is not None
                    and (frame.width, frame.height) == (WHD_W, WHD_H)
                    and 20000 < nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height):
                state['carousel'] = frame
                save_ppm(frame, EVIDENCE['carousel'])
                print(f'WHD WITNESS carousel {frame.width}x{frame.height} '
                      f'({nonblack(frame)} nonblack px); clicking scaled bottom-left tile',
                      flush=True)
                click(server, S_SETTINGS_TILE)
                state['until'] = now + 30.0
                state['phase'] = 1
        elif phase == 1:  # scaled payload page
            if ('NAC_MENU_OPEN' in console and 'NAC_MENU_FRAME mode=1' in console
                    and frame is not None
                    and (frame.width, frame.height) == (WHD_W, WHD_H)
                    and nonblack(frame) >= MENU_FRACTION * frame.width * frame.height
                    and changed_pixels(state['carousel'], frame) > 0):
                state['settings'] = frame
                save_ppm(frame, EVIDENCE['settings'])
                print(f'WHD WITNESS settings page {frame.width}x{frame.height}; '
                      f'{changed_pixels(state["carousel"], frame)} pixels changed', flush=True)
                click(server, S_PAYLOAD_ROW)
                state['until'] = now + 30.0
                state['phase'] = 2
            elif now > state['until']:
                state['fail'] = 'Settings tile click did not open the payload page'
                return 'fail'
        elif phase == 2:  # payload applied and page re-rendered
            if ('NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0' in console
                    and frame is not None
                    and nonblack(frame) >= MENU_FRACTION * frame.width * frame.height
                    and changed_pixels(state['settings'], frame) > 0):
                state['toggled'] = frame
                save_ppm(frame, EVIDENCE['toggled'])
                print(f'WHD WITNESS payload toggled; '
                      f'{changed_pixels(state["settings"], frame)} pixels changed', flush=True)
                click(server, S_BACK_BUTTON)
                state['until'] = now + 30.0
                state['phase'] = 3
            elif now > state['until']:
                state['fail'] = 'payload row click did not run the guest script'
                return 'fail'
        elif phase == 3:  # BACK restores the factory frame
            if ('NAC_MENU_BACK' in console
                    and frame is not None
                    and nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height
                    and changed_pixels(state['toggled'], frame) > 0):
                state['back'] = frame
                save_ppm(frame, EVIDENCE['back'])
                print(f'WHD WITNESS back on factory carousel '
                      f'({nonblack(frame)} nonblack px)', flush=True)
                state['until'] = now + 3.0
                state['phase'] = 4
            elif now > state['until']:
                state['fail'] = 'BACK did not return to the factory frame'
                return 'fail'
        elif phase == 4:
            if now > state['until']:
                return program_verdict(state, read_console())
        return None

    def observe():
        verdict = step(time.monotonic(), read_console())
        if verdict is not None:
            return 0 if verdict == 'pass' else 1
        return child()

    return ORIGINAL_RUNNER(server, binary, scale=scale, snapshot_path=snapshot_path,
                           poll_child=observe)


def program_verdict(state, console):
    checks = {
        # First surface (screen=0) must be the WHD pbuffer. With the default
        # NAC_RT_SCREEN=all every surface is 1920x720; the primary/cluster
        # experiment may give the cluster surface another size.
        'pbuffer 1920x720': f'NAC_RT_PBUFFER_CREATED={WHD_W}x{WHD_H}' in console,
        # The EGL surface actually presented is measured at swap time. With the
        # minimalegl platform QGuiApplication::screens() is empty in this boot,
        # so the bridge logs "screens=0 swap=WxH" instead of a per-QScreen
        # geometry line; both forms prove the same presented size.
        'presented surface 1920x720': (f'swap={WHD_W}x{WHD_H}' in console
                                       or f'geometry={WHD_W}x{WHD_H}' in console),
        'payload menu enabled': 'NAC_PAYLOAD_MENU_ENABLED' in console,
        'NACI received': 'NAC_RT_NACI_RX' in console,
        'settings opened': 'NAC_MENU_OPEN' in console,
        'payload applied': 'NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0' in console,
        # The guest payload script writes /home/root/cfg with screenWidth=1920
        # and reports this status line (read back by the bridge and logged in
        # NAC_MENU_TOGGLE ... status=). The menu witness additionally greps the
        # cfg over --console-commands; the WHD witness does not, so it checks
        # the script's own post-write status instead.
        'AA cfg written': 'AA CFG WRITTEN 1920X720' in console,
        'back': 'NAC_MENU_BACK' in console,
        # UiKit really resolved the WHD category at 1920x720. The enum mapping is
        # decoded from libdeclarative_uikitplugin.so.1.0.0 (SD=0, HD=1, WHD=2,
        # HD9=3; loadDefault table SD 800x480 / HD 1280x768 / WHD 1920x720 /
        # HD9 1280x720), so this line is a hard check, not an optional one.
        'UiKit category=WHD': 'NAC_RT_SCREENINFO' in console and 'category=WHD' in console,
    }
    # Sidebar evidence: registration is real; attachment is only reported when
    # the attached item's own QMetaObject class belongs to the WHD sidebar family
    # (NAC_RT_STATUSBAR_ATTACH class=...). A plain attach is reported as
    # NAC_RT_STATUSBAR_ATTACH_MISMATCH and proves nothing.
    statusbar = {
        'statusbar registered': 'NAC_RT_STATUSBAR_REGISTER' in console,
        'sidebar attach verified': 'NAC_RT_STATUSBAR_ATTACH side=' in console,
        'sidebar attach mismatch': 'NAC_RT_STATUSBAR_ATTACH_MISMATCH' in console,
        'screen area logged': 'NAC_RT_SCREENAREA' in console,
    }
    print('WHD WITNESS checks: ' + ', '.join(f'{k}={"ok" if v else "MISSING"}'
                                             for k, v in checks.items()), flush=True)
    print('WHD WITNESS sidebar evidence: ' + ', '.join(f'{k}={"yes" if v else "no"}'
                                                       for k, v in statusbar.items()),
          flush=True)

    frame = state['carousel']
    left_total, left_cols, right_total, right_cols = sidebar_report(frame)
    print(f'WHD WITNESS sidebar strip sample x<{SIDEBAR_W}: '
          f'{left_cols} non-black columns, {left_total} sampled px; '
          f'x>={WHD_W - SIDEBAR_W}: {right_cols} non-black columns, '
          f'{right_total} sampled px (single-window surface snapshot)', flush=True)
    if state['fail']:
        print(f'WHD WITNESS FAIL: {state["fail"]}', flush=True)
        return 'fail'
    missing = [k for k, v in checks.items() if not v]
    if missing:
        print('WHD WITNESS FAIL: ' + '; '.join(missing), flush=True)
        return 'fail'
    # Honest sidebar verdict. The stream is the swap frame of ONE QQuickWindow
    # (the carousel), read from the 1920x720 pbuffer; the diagnostic boot gives
    # every QQuickWindow the full surface (QWindow geometry 0,0 1920x720) and no
    # separate status-bar window was ever rendered in the captured runs, so the
    # left/right 320px strips of this snapshot are NOT a composited WHD screen and
    # cannot prove factory sidebar pixels. Registration + (class-verified)
    # attachment are reported above; milestone 2 stays unproven either way.
    print('WHD WITNESS NOTE: WHD category is proven (UiKit category=WHD at 1920x720) '
          'and the status bars are registered' +
          ('/class-verified-attached' if statusbar['sidebar attach verified'] else
           ' (attachment not class-verified)') +
          ', but this single-window stream does not composite them; factory WHD '
          'sidebar *pixels* remain unproven (milestone 2).', flush=True)
    print('WHD WITNESS PASS: 1920x720 pbuffer + presented surface + UiKit WHD category '
          '+ factory carousel + scaled payload page (open/toggle/BACK) all verified',
          flush=True)
    return 'pass'


def spy_popen(cmd, *args, **kwargs):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except ValueError:
        pass
    return REAL_POPEN(cmd, *args, **kwargs)


def main():
    run_visible_emu.run_native_viewer = witness
    run_visible_emu.subprocess.Popen = spy_popen
    sys.argv = ['run-whd-test.sh', '--mode', 'hmi', '--console-commands',
                '--snapshot', '/tmp/nac-whd-live.ppm']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
