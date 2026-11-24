#!/usr/bin/env python3
"""Automated witness for native carousel tile navigation (NAC_RT_NAVIGATE=1).

Wraps run_visible_emu (real AppKit viewer, real guest) and drives paced NACI
clicks from the viewer loop thread, exactly like host mouse clicks after the
viewer has forwarded them. It proves that a click on a factory carousel tile
ends up in the STOCK navigation/activation path:

  click tile -> NAC_MENU_NAV_REQUEST          (socket thread queued the tile)
             -> NAC_MENU_NAV_DELIVER          (GUI thread took it, inside TTL)
             -> NAC_MENU_NAV_RESULT ok=1      (focus + activation succeeded)
             -> NAC_HMI_TRACE activate tile=N (BaseScreen::setFocusIndex /
                activateCurrentFocusItem ran for that tile)
             -> QTimer activation evidence    (NAC_HMI_TRACE BaseButton or
                NAC_QT_TIMER_START, or a smaller signal ladder) and/or the
                applicationChanged counter grew (count=N).
  click on the bottom-left tile -> NAC_MENU_OPEN (payload page still works),
  its first row runs the payload script (NAC_MENU_TOGGLE rc=0), BACK restores
  the carousel (NAC_MENU_BACK) and navigation still works after the round trip.

FAIL if an injected click produces no navigation request, if any NAV_FAIL
appears, if the HMI crashes (NAC_RT_HMI_EXIT=139 / NAC_RT_CRASH), if the
payload page regressed, or if nothing navigated inside the deadline.

Tile coordinates are the factory tile centres expressed in the SD 800x480
layout and mapped onto the live frame (`x*W/800`, `y*H/480`), i.e. the same
frame-derived mapping every other witness uses (WHD 1920x720 is the default).

Evidence: /tmp/nac-nav-{carousel,menu,toggled,back}.ppm, the run directory's
console.log, and a printed PASS/FAIL summary. Exit 0 prints NAV WITNESS PASS.
TCG is slow: waits between clicks are generous (a click is only judged after
NAV_CLICK_WAIT seconds, the whole run has a 900 s deadline).
"""
from pathlib import Path
import inspect
import os
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_visible_emu  # noqa: E402
from rt_viewer import save_ppm  # noqa: E402

# SD 800x480 source coordinates (tile centres of MenuPopup_GeneralMenuLogic.qml;
# focusableItems order is [Media, Phone, Nav, Internet, Settings, Drive]).
S_TILES = (
    ('media', 0, (155, 80)),        # left column, top row
    ('navigation', 2, (155, 240)),  # left column, middle row
    ('phone', 1, (645, 80)),        # right column, top row
)
S_SETTINGS_TILE = (155, 400)        # bottom-left tile -> payload page (level 1)
S_PAYLOAD_ROW = (155, 95)           # first payload row
S_BACK_BUTTON = (740, 30)           # page header, right side

EVIDENCE = {name: Path(f'/tmp/nac-nav-{name}.ppm')
            for name in ('carousel', 'menu', 'toggled', 'back')}
DEADLINE_SECONDS = 900.0
CLICK_WAIT = float(os.environ.get('NAC_WITNESS_NAV_WAIT', '30'))   # per click
BURST_GAP_MS = float(os.environ.get('NAC_WITNESS_NAV_GAP', '35'))
# The payload page covers every pixel; the factory carousel leaves large black
# areas around the tiles. Same fractions the menu witness uses.
MENU_FRACTION = 300000 / (800 * 480)
FACTORY_FRACTION = 100000 / (800 * 480)

ORIGINAL_RUNNER = run_visible_emu.run_native_viewer
REAL_POPEN = run_visible_emu.subprocess.Popen
STATE = {}


# ---------------------------------------------------------------- console ----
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


def application_changed_count(console):
    """Highest CCarouselHandler::applicationChanged counter seen (trace header)."""
    best = 0
    marker = 'applicationChanged native body reached count='
    for line in console.splitlines():
        if marker in line:
            try:
                best = max(best, int(line.rsplit(marker, 1)[1].split()[0]))
            except (IndexError, ValueError):
                pass
    return best


def nav_events(console):
    """Parse the NAC_MENU_NAV_* stream into per-sequence observations."""
    events = []
    for line in console.splitlines():
        for kind in ('REQUEST', 'DELIVER', 'RESULT', 'STALE'):
            marker = f'NAC_MENU_NAV_{kind} '
            if marker not in line:
                continue
            fields = {}
            for token in line.split(marker, 1)[1].split():
                if '=' in token:
                    key, _, value = token.partition('=')
                    fields[key] = value
            events.append((kind, fields))
            break
    return events


# ---------------------------------------------------------------- frames -----
def point_for(frame, sd_point):
    """Map an SD-layout coordinate onto the live frame dimensions."""
    if frame is None:
        return sd_point
    sx, sy = sd_point
    return (sx * frame.width // 800, sy * frame.height // 480)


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
    """One paced click (move, press, release in separate guest reads)."""
    x, y = point_for(server.latest_frame, sd_point)
    if hasattr(server, 'queue_click_burst'):
        server.queue_click_burst(x, y, gap_ms=BURST_GAP_MS)
        return
    # Older rt_viewer: the plain path (press/release may coalesce in the guest).
    server.queue_input(0, x, y)
    server.queue_input(1, x, y)
    server.queue_input(2, x, y)


# ---------------------------------------------------------------- witness ----
def witness(server, binary, scale, snapshot_path, poll_child):
    child = poll_child
    state = {
        'phase': 'carousel', 'started': None, 'until': 0.0, 'fail': None,
        'click_at': 0, 'click_index': 0, 'clicked': [], 'navigated': [],
        'carousel': None, 'menu': None, 'toggled': None, 'back': None,
        'changed_before': 0, 'menu_clicks': 0,
    }

    def nav_ok_count(console):
        return sum(1 for line in console.splitlines()
                   if 'NAC_MENU_NAV_RESULT' in line and 'ok=1' in line)

    def nav_fail_count(console):
        return console.count('NAC_MENU_NAV_FAIL')

    def judge_click(console, label):
        """Did the click currently pending resolve into a delivery that worked?"""
        del label
        before_ok = state['navigated'][-1]['ok_before'] if state['navigated'] else 0
        return nav_ok_count(console) > before_ok

    def step(now, console):
        if state['started'] is None:
            state['started'] = now
            state['changed_before'] = application_changed_count(console)
        if now - state['started'] > DEADLINE_SECONDS and not state['fail']:
            state['fail'] = f'deadline {DEADLINE_SECONDS:.0f}s exceeded'
            return 'fail'
        if 'NAC_RT_HMI_EXIT=139' in console or 'NAC_RT_CRASH' in console:
            state['fail'] = 'HMI crashed during navigation'
            return 'fail'
        phase = state['phase']

        if phase == 'carousel':
            # The nav driver announces itself first; then wait for a real frame.
            frame = server.latest_frame
            if ('NAC_MENU_NAV_ENABLED' in console and frame is not None
                    and nonblack(frame) > 20000):
                state['carousel'] = frame
                save_ppm(frame, EVIDENCE['carousel'])
                print(f'WITNESS carousel visible ({nonblack(frame)} nonblack px); '
                      f'first nav click on the Media tile', flush=True)
                click(server, S_TILES[0][2])
                state['navigated'].append({'label': S_TILES[0][0],
                                           'ok_before': nav_ok_count(console),
                                           'at': now})
                state['until'] = now + CLICK_WAIT
                state['phase'] = 'await-nav'
            return None

        if phase == 'await-nav':
            if judge_click(console, state['navigated'][-1]['label']):
                state['navigated'][-1]['ok'] = True
                print(f'WITNESS navigation delivered: '
                      f'{state["navigated"][-1]["label"]}', flush=True)
                state['phase'] = 'next-nav'
                state['until'] = now
            elif now > state['until']:
                state['navigated'][-1]['ok'] = False
                state['fail'] = f'no NAC_MENU_NAV_RESULT ok=1 for tile ' \
                                f'{state["navigated"][-1]["label"]}'
                return 'fail'
            return None

        if phase == 'next-nav':
            if state['click_index'] + 1 >= len(S_TILES):
                state['phase'] = 'payload'
                state['until'] = now
                return None
            state['click_index'] += 1
            label, _index, point = S_TILES[state['click_index']]
            if now < state['until']:
                return None
            click(server, point)
            state['navigated'].append({'label': label,
                                       'ok_before': nav_ok_count(console),
                                       'at': now})
            state['until'] = now + CLICK_WAIT
            state['phase'] = 'await-nav'
            return None

        if phase == 'payload':
            # The bottom-left tile must still open the payload page, and it must
            # do so whether or not a navigation has already happened.
            if now < state['until']:
                return None
            if state['menu_clicks'] >= 3:
                state['fail'] = 'payload page did not open after 3 attempts'
                return 'fail'
            state['menu_clicks'] += 1
            click(server, S_SETTINGS_TILE)
            state['until'] = now + CLICK_WAIT
            state['phase'] = 'await-menu'
            return None

        if phase == 'await-menu':
            frame = server.latest_frame
            if 'NAC_MENU_OPEN' in console and 'NAC_MENU_FRAME mode=1' in console:
                state['menu'] = frame
                if frame is not None:
                    save_ppm(frame, EVIDENCE['menu'])
                print('WITNESS payload page opened from the bottom-left tile'
                      f' ({nonblack(frame) if frame else 0} nonblack px)', flush=True)
                click(server, S_PAYLOAD_ROW)
                state['until'] = now + CLICK_WAIT
                state['phase'] = 'await-toggle'
            elif now > state['until']:
                state['phase'] = 'payload'
            return None

        if phase == 'await-toggle':
            if 'NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0' in console:
                state['toggled'] = server.latest_frame
                if state['toggled'] is not None:
                    save_ppm(state['toggled'], EVIDENCE['toggled'])
                print('WITNESS payload applied', flush=True)
                click(server, S_BACK_BUTTON)
                state['until'] = now + CLICK_WAIT
                state['phase'] = 'await-back'
            elif now > state['until']:
                state['fail'] = 'payload row did not run the guest script'
                return 'fail'
            return None

        if phase == 'await-back':
            frame = server.latest_frame
            if 'NAC_MENU_BACK' in console and frame is not None:
                state['back'] = frame
                save_ppm(frame, EVIDENCE['back'])
                print('WITNESS back on the carousel', flush=True)
                # Navigation must keep working after the payload round trip.
                click(server, S_TILES[2][2])
                state['navigated'].append({'label': 'phone-after-payload',
                                           'ok_before': nav_ok_count(console),
                                           'at': now})
                state['until'] = now + CLICK_WAIT
                state['phase'] = 'await-nav-final'
            elif now > state['until']:
                state['fail'] = 'BACK did not return to the carousel'
                return 'fail'
            return None

        if phase == 'await-nav-final':
            if judge_click(console, 'phone-after-payload'):
                state['navigated'][-1]['ok'] = True
                state['phase'] = 'verdict'
                state['until'] = now + 5.0
            elif now > state['until']:
                state['navigated'][-1]['ok'] = False
                state['fail'] = 'navigation stopped working after the payload page'
                return 'fail'
            return None

        if phase == 'verdict':
            if now < state['until']:
                return None
            return program_verdict(state, read_console())
        return None

    def observe():
        verdict = step(time.monotonic(), read_console())
        if verdict is not None:
            return 0 if verdict == 'pass' else 1
        return child()

    return _run(server, binary, scale=scale, snapshot_path=snapshot_path,
                poll_child=observe)


def program_verdict(state, console):
    """Turn the collected console markers into a PASS/FAIL verdict."""
    events = nav_events(console)
    requests = [f for k, f in events if k == 'REQUEST']
    delivers = [f for k, f in events if k == 'DELIVER']
    results = [f for k, f in events if k == 'RESULT']
    stale = [f for k, f in events if k == 'STALE']
    oks = [f for f in results if f.get('ok') == '1']
    fails = [f for f in results if f.get('ok') == '0']
    nav_fail = console.count('NAC_MENU_NAV_FAIL')
    changed_now = application_changed_count(console)
    timer = ('NAC_HMI_TRACE BaseButton::activate' in console
             or 'NAC_QT_TIMER_START' in console
             or console.count('NAC_QT_SIGNAL') >= 2)
    tiles = sorted({f.get('tile') for f in oks if f.get('tile') is not None})
    print(f'WITNESS requests={len(requests)} deliver={len(delivers)} '
          f'ok={len(oks)} failed={len(fails)} stale={len(stale)} '
          f'nav_fail={nav_fail} tiles={",".join(tiles)} '
          f'applicationChanged {state["changed_before"]}->{changed_now} '
          f'timer_evidence={timer}', flush=True)
    if delivers:
        print('WITNESS delivery chain: ' + '; '.join(
            f'seq={d.get("seq")} tile={d.get("tile")} age={d.get("age_ms")}ms'
            for d in delivers[:8]), flush=True)
    checks = {
        'navigation enabled': 'NAC_MENU_NAV_ENABLED' in console,
        'request published': bool(requests),
        'delivered on GUI thread': bool(delivers),
        'activation ok': bool(oks),
        'stock activate trace': 'NAC_HMI_TRACE activate tile=' in console,
        'qml timer activation': timer,
        'applicationChanged grew': changed_now > state['changed_before'],
        'payload page still works': ('NAC_MENU_OPEN' in console
                                     and 'NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0' in console
                                     and 'NAC_MENU_BACK' in console),
        'no NAV_FAIL': nav_fail == 0,
        'no crash': not ('NAC_RT_HMI_EXIT=139' in console or 'NAC_RT_CRASH' in console),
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
    print('NAV WITNESS PASS: carousel clicks drive the stock navigation path on the '
          'Qt GUI thread (request -> GUI-thread delivery -> focus/activate -> '
          'applicationChanged) with the payload page still reachable', flush=True)
    return 'pass'


def _run(server, binary, **options):
    """Call run_native_viewer with whatever signature this tree ships."""
    names = inspect.signature(ORIGINAL_RUNNER).parameters
    if 'poll_child' in names and options.get('poll_child') is not None:
        return ORIGINAL_RUNNER(server, binary, **options)
    # Older runner without the poll hook: fall back to a one-shot call.
    return ORIGINAL_RUNNER(server, binary, scale=options['scale'],
                           snapshot_path=options['snapshot_path'])


def spy_popen(cmd, *args, **kwargs):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except ValueError:
        pass
    return REAL_POPEN(cmd, *args, **kwargs)


def main():
    run_visible_emu.run_native_viewer = witness
    run_visible_emu.subprocess.Popen = spy_popen
    sys.argv = ['run-nav-test.sh', '--mode', 'hmi', '--console-commands',
                '--snapshot', '/tmp/nac-nav-live.ppm']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
