#!/usr/bin/env python3
"""Automated mouse-as-touch witness for the opt-in factory carousel mode.

Wraps run_visible_emu so the native AppKit viewer still shows the real guest,
while scripted NACI clicks are queued from the viewer loop thread at the
stock tile coordinates of MenuPopup_GeneralMenuLogic.qml. The QML tile map is
authored on the SD 800x480 layout:

    left column  x 0..310   -> Media y 0..160, Nav y 160..320, Settings y 320..480
    right column x 490..800 -> Phone y 0..160, Apps/Internet y 160..320,
                              Drive y 320..480

and is mapped onto whatever frame the guest actually sends: x is scaled by
width/800 and y by height/480 (the same SD-relative rule the bridge uses for
its own hit tests), so the witness runs at WHD 1920x720 (default) and at SD.

Evidence produced (PPM, plus a printed PASS/FAIL summary):
  /tmp/nac-carousel-before.ppm   frame before the first press
  /tmp/nac-carousel-press.ppm    frame captured while the Media tile is held
  /tmp/nac-carousel-after.ppm    frame after the last click
The guest console must show NAC_RT_INJECT delivery lines, the native
applicationChanged witness line, and no HMI segfault.
"""
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_visible_emu  # noqa: E402
from rt_viewer import save_ppm  # noqa: E402

CAPTURE_TOOL = Path('/tmp/nac-capture-carousel')
CAPTURE_OUT = Path('/tmp/nac-carousel-macos-window.png')
CLICK_DELAY = float(__import__('os').environ.get('NAC_WITNESS_CLICK_DELAY', '1.5'))

# SD-layout tile centres (800x480); mapped to the live frame by tile_point().
S_TILES = {
    'media': (155, 80),
    'drive': (645, 400),
    'phone': (645, 80),
}


def tile_point(frame, name):
    """Map an SD-layout tile centre onto the frame the guest actually sends."""
    sx, sy = S_TILES[name]
    if frame is None:
        return (sx, sy)
    return (sx * frame.width // 800, sy * frame.height // 480)
MARKER = 'NAC_HMI_TRACE activate stock carousel'
DEADLINE_SECONDS = 900.0
EVIDENCE = {name: Path(f'/tmp/nac-carousel-{name}.ppm') for name in ('before', 'press', 'after')}
ORIGINAL_RUNNER = run_visible_emu.run_native_viewer
REAL_POPEN = run_visible_emu.subprocess.Popen
STATE = {}


def capture_macos_window():
    """ScreenCaptureKit capture of the real AppKit viewer window, separate
    from the guest RGB frame evidence."""
    if not CAPTURE_TOOL.exists():
        print('WITNESS capture tool missing; skipping macOS window capture', flush=True)
        return
    try:
        result = subprocess.run([str(CAPTURE_TOOL)], capture_output=True, timeout=30)
        print(f'WITNESS macOS window capture rc={result.returncode} -> {CAPTURE_OUT}',
              flush=True)
        print((result.stdout or b'').decode(errors='replace').strip(), flush=True)
    except Exception as exc:  # noqa: BLE001
        print(f'WITNESS macOS window capture failed: {exc}', flush=True)


def read_console():
    run_dir = STATE.get('run_dir')
    if not run_dir:
        return ''
    try:
        return (Path(run_dir) / 'console.log').read_text(errors='replace')
    except OSError:
        return ''


def changed_pixels(before, after):
    if before is None or after is None or (before.width, before.height) != (after.width, after.height):
        return -1
    a, b = before.pixels, after.pixels
    return sum(1 for i in range(0, len(a), 3) if a[i:i + 3] != b[i:i + 3])


def witness(server, binary, *, scale, snapshot_path, poll_child):
    child = poll_child
    state = {'phase': 0, 'until': 0.0, 'started': None, 'clicks': 0,
             'press_base': None, 'fail': None, 'done': False}

    def step(now, console):
        if state['fail'] is None and ('NAC_RT_HMI_EXIT=139' in console or 'NAC_RT_CRASH' in console):
            state['fail'] = 'HMI crashed during input'
        phase = state['phase']
        if phase == 0:  # carousel marker seen
            if state['started'] is None:
                state['started'] = now
            if MARKER in console:
                state['until'] = now + 60.0
                state['phase'] = 1
            elif now - state['started'] > DEADLINE_SECONDS:
                state['fail'] = f'carousel not active within {DEADLINE_SECONDS:.0f}s'
                return 'fail'
        elif phase == 1:  # first nonblack frame = the carousel's own render
            frame = server.latest_frame
            if frame is not None and not frame.black:
                print(f'WITNESS carousel frame on screen; clicking in {CLICK_DELAY}s', flush=True)
                save_ppm(frame, EVIDENCE['before'])
                state['until'] = now + CLICK_DELAY
                state['phase'] = 2
            elif now > state['until']:
                state['fail'] = 'no carousel frame within 60s of activation'
                return 'fail'
        elif now < state['until']:
            pass
        elif phase == 2:  # full Media click as one burst: the carousel window
            # lives only a few seconds before the stock state machine reaps it,
            # so press and release must be delivered in the same guest pass.
            server.queue_input(0, *tile_point(server.latest_frame, 'media'))
            server.queue_input(1, *tile_point(server.latest_frame, 'media'))
            server.queue_input(2, *tile_point(server.latest_frame, 'media'))
            state['press_base'] = server.latest_frame
            state['clicks'] += 1
            state['until'] = now + 5.0
            state['phase'] = 3
        elif phase == 3:  # evidence for the completed click
            if server.latest_frame is not None:
                save_ppm(server.latest_frame, EVIDENCE['press'])
                print(f'WITNESS after Media click: {changed_pixels(state["press_base"], server.latest_frame)} '
                      f'pixels differ', flush=True)
            capture_macos_window()
            state['until'] = now + 1.0
            state['phase'] = 4
        elif phase == 4:  # Drive tile (right column, bottom)
            server.queue_input(0, *tile_point(server.latest_frame, 'drive'))
            server.queue_input(1, *tile_point(server.latest_frame, 'drive'))
            server.queue_input(2, *tile_point(server.latest_frame, 'drive'))
            state['clicks'] += 1
            state['until'] = now + 4.0
            state['phase'] = 5
        elif phase == 5:  # Phone tile (right column, top)
            server.queue_input(0, *tile_point(server.latest_frame, 'phone'))
            server.queue_input(1, *tile_point(server.latest_frame, 'phone'))
            server.queue_input(2, *tile_point(server.latest_frame, 'phone'))
            state['clicks'] += 1
            state['until'] = now + 4.0
            state['phase'] = 6
        elif phase == 6:
            state['until'] = now + 8.0
            state['phase'] = 7
        elif phase == 7:  # final evidence + verdict
            if server.latest_frame is not None:
                save_ppm(server.latest_frame, EVIDENCE['after'])
            console = read_console()
            presses = console.count('NAC_RT_INJECT type=1')
            releases = console.count('NAC_RT_INJECT type=2')
            into_carousel = console.count('via=carousel')
            native = console.count('NAC_HMI_TRACE applicationChanged native body reached')
            print(f'WITNESS clicks={state["clicks"]} inject press={presses} release={releases} '
                  f'into_carousel={into_carousel} applicationChanged_native={native}', flush=True)
            if state['fail']:
                print(f'WITNESS FAIL: {state["fail"]}', flush=True)
                return 'fail'
            problems = []
            # The stock menu closes after a tile selection, so exactly one
            # complete click is required; the extra tiles are opportunistic.
            if presses < 1:
                problems.append('mouse press not delivered (NAC_RT_INJECT type=1 missing)')
            if releases < 1:
                problems.append('mouse release not delivered (NAC_RT_INJECT type=2 missing)')
            if into_carousel < 3:
                problems.append('first click did not reach the carousel window (via=carousel missing)')
            if native < 1:
                problems.append('native applicationChanged witness not reached')
            if problems:
                print('WITNESS FAIL: ' + '; '.join(problems), flush=True)
                return 'fail'
            print('WITNESS PASS: full click delivered into the stock carousel '
                  '(move+press+release via=carousel), native applicationChanged '
                  'reached, no crash', flush=True)
            return 'pass'
        return None

    def observe():
        verdict = step(time.monotonic(), read_console())
        if verdict is not None:
            return 0 if verdict == 'pass' else 1
        return child()

    return ORIGINAL_RUNNER(server, binary, scale=scale, snapshot_path=snapshot_path, poll_child=observe)


def spy_popen(cmd, *args, **kwargs):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except ValueError:
        pass
    return REAL_POPEN(cmd, *args, **kwargs)


def main():
    run_visible_emu.run_native_viewer = witness
    run_visible_emu.subprocess.Popen = spy_popen
    sys.argv = ['run-visible-emu.sh', '--mode', 'hmi', '--console-commands',
                '--snapshot', '/tmp/nac-carousel-live.ppm']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
