#!/usr/bin/env python3
"""Automated witness for the upcoming WHD shell mode (NAC_RT_WHDSHELL=1).

Wraps run_visible_emu (real AppKit viewer, real guest) and drives paced NACI
clicks from the viewer loop thread, exactly like a host mouse click after the
viewer has forwarded it. It proves the opt-in bridge shell mode:

  1. the streamed frame is the full WHD composite: the factory content (the
     carousel item, 1280x720) is centred at x=320 in a 1920x720 frame and the
     left/right 320 px strips are emulator-rendered sidebars. The bridge logs
     the layout once:
       `NAC_RT_WHDSHELL=1 frame=1920x720 content=1280x720 origin=320,0 ...`
     and the frame is only accepted if both sampled sidebar strips have
     non-black pixels (`NAC_HMI_TRACE carousel_capture_window` must be present
     too, i.e. the genuine factory carousel was captured, not the welcome
     image).
  2. a click on each of the music / phone / navigation / applications / vehicle
     carousel tiles opens a visible in-guest page and logs
       `NAC_MENU_APP id=<id> open=1 page=<n>`   (page = tile index 0,1,2,3,5)
     the page BACK button logs `NAC_MENU_APP_BACK id=<id>` and the composited
     factory carousel comes back before the next tile is clicked.
  3. the bottom-left Climate tile still opens the payload page
     (`NAC_MENU_OPEN`), its first row still runs the guest payload
     (`NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0`) and BACK returns
     (`NAC_MENU_BACK`).
  4. no `NAC_RT_HMI_EXIT` / `NAC_RT_CRASH` appears.

FAIL if any page marker is missing within the per-click wait, if a page frame
never changes / the carousel never comes back, if either shell sidebar strip
stays entirely black, if the HMI crashes, or if the 900 s deadline expires.

Geometry (mirrors the bridge's own content rule; see nac_stream_bridge.c
`layout_for_frame()` / `carousel_tile_at()` and `run-carousel.sh` defaults):

  * the factory content area is the rectangle (320, 0, 1280, 720) inside the
    1920x720 WHD frame; at SD 800x480 the content is the whole frame;
  * every click is authored in the SD 800x480 layout (same convention as all
    the other witnesses) and mapped onto the content rectangle:
        x = content_x0 + sx * content_w / 800    (WHD: 320 + sx*1280/800)
        y = content_y0 + sy * content_h / 480    (WHD: sy*720/480)
    At SD 800x480 that is the identity. Tile centres are therefore
        music (155,80) -> (568,120)      phone (645,80) -> (1352,120)
        navigation (155,240) -> (568,360) applications (645,240) -> (1352,360)
        vehicle (645,400) -> (1352,600)   climate (155,400) -> (568,600)
    The page BACK button is the usual SD (740,30) inside the bridge's
    `back_x = w - 120*w/800`, `back_w = 96*w/800`, `back_y = 14*h/480`,
    `back_h = 36*h/480` rectangle, i.e. content (1088..1241, 21..75) at WHD
    -> frame (1504,45); payload row 1 is SD (155,95) -> content (248,142)
    -> frame (568,142).

Evidence PPMs (1920x720):
  /tmp/nac-shell-carousel.ppm        factory carousel inside the shell
  /tmp/nac-shell-music.ppm           in-guest page for tile 0 (page 0)
  /tmp/nac-shell-phone.ppm           tile 1 / page 1
  /tmp/nac-shell-navigation.ppm      tile 2 / page 2
  /tmp/nac-shell-applications.ppm    tile 3 / page 3
  /tmp/nac-shell-vehicle.ppm         tile 5 / page 5
  /tmp/nac-shell-payload.ppm         SETTINGS / PATCHES & PAYLOADS page
  /tmp/nac-shell-back.ppm            carousel restored after the payload round trip
Plus the run directory's console.log and the viewer snapshot
/tmp/nac-shell-live.ppm (from --snapshot).

Exit 0 prints SHELL WITNESS PASS. TCG is slow: 30 s per click
(`NAC_WITNESS_APP_WAIT`, seconds) and a 900 s overall deadline.
"""
from pathlib import Path
import os
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_visible_emu  # noqa: E402
from rt_viewer import save_ppm  # noqa: E402

# --------------------------------------------------------------- geometry ----
WHD_W, WHD_H = 1920, 720
SD_W, SD_H = 800, 480
# Factory content rectangle inside the 1920x720 WHD shell frame (centred).
WHD_CONTENT = (320, 0, 1280, 720)

# SD 800x480 source coordinates (same convention as every other witness).
S_MUSIC = (155, 80)             # left column, top row
S_PHONE = (645, 80)             # right column, top row
S_NAVIGATION = (155, 240)       # left column, middle row
S_APPLICATIONS = (645, 240)     # right column, middle row
S_VEHICLE = (645, 400)          # right column, bottom row
S_CLIMATE = (155, 400)          # bottom-left tile -> payload page
S_PAYLOAD_ROW = (155, 95)       # first payload row
S_BACK_BUTTON = (740, 30)       # page header, right side (usual SD point)

# Tile order required by the shell witness; the page index is the tile index
# in the stock focusableItems order [Media, Phone, Nav, Internet, Settings,
# Drive], i.e. music=0, phone=1, navigation=2, applications=3, vehicle=5
# (tile 4 = bottom-left Climate = the payload page).
APPS = (
    ('music', 0, S_MUSIC),
    ('phone', 1, S_PHONE),
    ('navigation', 2, S_NAVIGATION),
    ('applications', 3, S_APPLICATIONS),
    ('vehicle', 5, S_VEHICLE),
)

EVIDENCE = {name: Path(f'/tmp/nac-shell-{name}.ppm')
            for name in ('carousel', 'music', 'phone', 'navigation',
                         'applications', 'vehicle', 'payload', 'back')}

# Markers (guest console, stderr -> console.log).
SHELL_MARKER = 'NAC_RT_WHDSHELL=1'
CAROUSEL_CAPTURE_MARKER = 'NAC_HMI_TRACE carousel_capture_window'
APP_MARKER = 'NAC_MENU_APP id={app_id} open=1'
APP_BACK_MARKER = 'NAC_MENU_APP_BACK id={app_id}'
PAYLOAD_OPEN_MARKER = 'NAC_MENU_OPEN'
TOGGLE_MARKER = 'NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0'
PAYLOAD_BACK_MARKER = 'NAC_MENU_BACK'
CRASH_MARKERS = ('NAC_RT_HMI_EXIT', 'NAC_RT_CRASH')

# The bridge's page renderer paints every content pixel (dark page background),
# so a page frame is (almost) fully non-black; the factory carousel keeps the
# item's large black areas, so the composited carousel is well below the page
# fraction. The sidebar strips are emulator chrome and must be non-black.
PAGE_FRACTION = 0.90
FACTORY_MAX_FRACTION = 0.80
FACTORY_MIN_PIXELS = 20000
CAROUSEL_TOLERANCE = 0.15       # non-black count tolerance vs last carousel

DEADLINE_SECONDS = 900.0
APP_WAIT = float(os.environ.get('NAC_WITNESS_APP_WAIT', '30'))   # per click
BURST_GAP_MS = float(os.environ.get('NAC_WITNESS_SHELL_GAP', '35'))
STRIP_SAMPLE_STEP = 8           # sampled columns/rows in the 320 px strips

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


def app_marker_seen(console, app_id):
    """Has the bridge announced the page for this tile at least once?"""
    return APP_MARKER.format(app_id=app_id) in console


def app_back_marker_seen(console, app_id):
    """Has the bridge announced that BACK left the page for this tile?"""
    return APP_BACK_MARKER.format(app_id=app_id) in console


def observed_pages(console, app_id):
    """All `page=<n>` values logged for this tile's NAC_MENU_APP marker."""
    prefix = APP_MARKER.format(app_id=app_id)
    pages = []
    for line in console.splitlines():
        if prefix not in line:
            continue
        for token in line.split():
            if token.startswith('page='):
                try:
                    pages.append(int(token[len('page='):]))
                except ValueError:
                    pass
    return pages


def shell_layout_line(console):
    """The one-shot shell geometry line, if the bridge has printed it."""
    for line in console.splitlines():
        if SHELL_MARKER in line and 'frame=' in line:
            return line.strip()
    return ''


# ---------------------------------------------------------------- frames -----
def content_rect(frame):
    """The factory content rectangle inside a received frame.

    The bridge composites the factory content (the carousel QQuickItem) into the
    1920x720 WHD frame at (320, 0, 1280, 720); at SD 800x480 the content is the
    whole frame. The generic fallback keeps the 16:9 content centred at two
    thirds of the width (not used by the launcher's WHD default; documented so a
    future geometry never silently maps clicks through a wrong rule).
    """
    w, h = frame.width, frame.height
    if (w, h) == (WHD_W, WHD_H):
        return WHD_CONTENT
    if (w, h) == (SD_W, SD_H):
        return (0, 0, SD_W, SD_H)
    cw = (w * 2) // 3
    if cw < 1:
        cw = w
    return ((w - cw) // 2, 0, cw, h)


def point_for(frame, sd_point):
    """Map an SD 800x480 source coordinate onto the frame's content rectangle."""
    if frame is None:
        return sd_point
    sx, sy = sd_point
    x0, y0, cw, ch = content_rect(frame)
    return (x0 + sx * cw // SD_W, y0 + sy * ch // SD_H)


def click(server, sd_point):
    """One paced click (move, press, release in separate guest reads).

    Same transport note as nav_witness: the bridge's socket thread parses every
    complete NACI record in one buffer, so a coalesced move+press+release could
    lose the press while the 30 Hz pacing holds it in usleep(). queue_click_burst
    separates the three packets; older rt_viewer builds fall back to queue_input.
    """
    frame = server.latest_frame
    if frame is None:
        return False
    x, y = point_for(frame, sd_point)
    if hasattr(server, 'queue_click_burst'):
        return bool(server.queue_click_burst(x, y, gap_ms=BURST_GAP_MS))
    ok = server.queue_input(0, x, y)
    ok = server.queue_input(1, x, y) and ok
    ok = server.queue_input(2, x, y) and ok
    return bool(ok)


_STRIP_CACHE = {}   # frame object -> (left, right) sampled non-black counts
_NONBLACK_CACHE = {}  # frame object -> non-black pixel count
_DIFF_CACHE = {}    # (left frame, right frame) -> changed pixel count


def _sample_strip(frame, x0, x1):
    """Count non-black pixels on a sparse grid inside columns [x0, x1).

    The shell sidebars are 320 px of emulator chrome; sampling every
    STRIP_SAMPLE_STEP-th column and row proves they are painted without scanning
    another 460k pixels per frame.
    """
    total = 0
    x1 = min(x1, frame.width)
    pixels = frame.pixels
    width = frame.width
    for x in range(max(0, x0), x1, STRIP_SAMPLE_STEP):
        for y in range(0, frame.height, STRIP_SAMPLE_STEP):
            i = (y * width + x) * 3
            if pixels[i:i + 3] != b'\x00\x00\x00':
                total += 1
    return total


def strip_counts(frame):
    """Sampled non-black pixel count in the left and right shell strips.

    Memoised per Frame object (the viewer keeps one Frame until the next complete
    frame arrives and the witness loop calls this on every iteration; re-scanning
    a 1920x720 frame every 15 ms starved the TCP poll under TCG).
    """
    if frame is None:
        return (0, 0)
    key = id(frame)
    hit = _STRIP_CACHE.get(key)
    if hit is not None and hit[0] is frame:
        return hit[1]
    x0, _y0, cw, _ch = content_rect(frame)
    value = (_sample_strip(frame, 0, x0), _sample_strip(frame, x0 + cw, frame.width))
    if len(_STRIP_CACHE) > 8:
        _STRIP_CACHE.clear()
    _STRIP_CACHE[key] = (frame, value)
    return value


def nonblack(frame):
    """Non-black pixel count, memoised per Frame object (see nav_witness)."""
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
    """Pixel diff count between two frames, memoised for the frame pair."""
    if a is None or b is None or (a.width, a.height) != (b.width, b.height):
        return -1
    key = (id(a), id(b))
    hit = _DIFF_CACHE.get(key)
    if hit is not None and hit[0] is a and hit[1] is b:
        return hit[2]
    value = sum(1 for i in range(0, len(a.pixels), 3)
                if a.pixels[i:i + 3] != b.pixels[i:i + 3])
    if len(_DIFF_CACHE) > 8:
        _DIFF_CACHE.clear()
    _DIFF_CACHE[key] = (a, b, value)
    return value


def frame_changed(a, b):
    """Cheap "is this a different frame?" check (bytes compare, no per-pixel loop)."""
    if a is None or b is None or (a.width, a.height) != (b.width, b.height):
        return False
    return a is not b and a.pixels != b.pixels


def page_like(frame):
    """A bridge page paints every content pixel (dark themed background)."""
    if frame is None:
        return False
    return nonblack(frame) >= PAGE_FRACTION * frame.width * frame.height


def factory_like(frame):
    """The factory carousel content keeps large black areas around its tiles."""
    if frame is None:
        return False
    area = frame.width * frame.height
    count = nonblack(frame)
    return FACTORY_MIN_PIXELS < count < FACTORY_MAX_FRACTION * area


def carousel_like(frame, reference):
    """Is `frame` the composited factory carousel again (not a page)?"""
    if frame is None or reference is None:
        return False
    if (frame.width, frame.height) != (reference.width, reference.height):
        return False
    if not factory_like(frame):
        return False
    area = frame.width * frame.height
    return abs(nonblack(frame) - nonblack(reference)) <= CAROUSEL_TOLERANCE * area


# ------------------------------------------------------------- witness state --
def new_state():
    """The witness state; a module-level builder so the verdict can be tested."""
    return {
        'phase': 'shell',
        'started': None,
        'until': 0.0,
        'fail': None,
        'carousel': None,
        'frame_size': None,
        'strips': (0, 0),
        'apps': [
            {'app_id': app_id, 'page': page, 'point': point,
             'app_ok': False, 'back_ok': False, 'changed': 0,
             'baseline': 0, 'back_baseline': 0,
             'frame_before': None, 'page_frame': None}
            for app_id, page, point in APPS
        ],
        'app_index': 0,
        'payload': {'open': False, 'toggle': False, 'back': False,
                    'open_baseline': 0, 'toggle_baseline': 0,
                    'back_baseline': 0, 'frame_before': None, 'page_frame': None},
    }


# ---------------------------------------------------------------- witness ----
def witness(server, binary, *, scale, snapshot_path, poll_child):
    child = poll_child
    state = new_state()

    def save_evidence(frame, name):
        try:
            save_ppm(frame, EVIDENCE[name])
        except OSError as exc:
            state['fail'] = f'could not save {EVIDENCE[name]}: {exc}'
            return False
        return True

    def crash(console):
        return any(marker in console for marker in CRASH_MARKERS)

    def fail(console, reason):
        state['fail'] = reason
        return program_verdict(state, console)

    def start_app(index, now, console):
        """Click tile `index` and wait for its page."""
        app = state['apps'][index]
        click(server, app['point'])
        app['baseline'] = console.count(APP_MARKER.format(app_id=app['app_id']))
        app['frame_before'] = server.latest_frame
        state['until'] = now + APP_WAIT
        state['phase'] = 'await-app'

    def start_payload(now, console):
        """Click the bottom-left Climate tile and wait for the payload page."""
        payload = state['payload']
        click(server, S_CLIMATE)
        payload['open_baseline'] = console.count(PAYLOAD_OPEN_MARKER)
        payload['frame_before'] = server.latest_frame
        state['until'] = now + APP_WAIT
        state['phase'] = 'await-payload'

    def step(now, console):
        if state['started'] is None:
            state['started'] = now
        if state['fail'] is not None:
            return program_verdict(state, console)
        if now - state['started'] > DEADLINE_SECONDS:
            return fail(console, f'deadline {DEADLINE_SECONDS:.0f}s exceeded')
        if crash(console):
            return fail(console, 'HMI crashed (NAC_RT_HMI_EXIT / NAC_RT_CRASH)')
        frame = server.latest_frame
        phase = state['phase']

        # ---- (a) WHD shell frame: 1920x720 + painted sidebars + markers ------
        if phase == 'shell':
            markers = (SHELL_MARKER in console
                       and CAROUSEL_CAPTURE_MARKER in console)
            if not markers or frame is None:
                return None
            if (frame.width, frame.height) != (WHD_W, WHD_H):
                if state['until'] == 0.0:
                    state['until'] = now + APP_WAIT
                if now > state['until']:
                    return fail(console, f'expected a {WHD_W}x{WHD_H} WHD shell '
                                         f'frame, got {frame.width}x{frame.height}')
                return None
            left, right = strip_counts(frame)
            state['strips'] = (left, right)
            state['frame_size'] = (frame.width, frame.height)
            if left > 0 and right > 0 and factory_like(frame):
                state['carousel'] = frame
                if not save_evidence(frame, 'carousel'):
                    return program_verdict(state, console)
                print(f'WITNESS WHD shell frame {frame.width}x{frame.height}: '
                      f'sidebar samples left={left} right={right} non-black px, '
                      f'carousel non-black={nonblack(frame)}; clicking music tile',
                      flush=True)
                start_app(0, now, console)
                return None
            if state['until'] == 0.0:
                state['until'] = now + APP_WAIT
            if now > state['until']:
                if left == 0 or right == 0:
                    return fail(console,
                                f'shell sidebar strip entirely black '
                                f'(sampled left={left} right={right} non-black px)')
                return fail(console, 'composited WHD shell frame does not carry '
                                     'factory carousel content '
                                     f'(non-black={nonblack(frame)})')
            return None

        # ---- (b) one in-guest page opened, then its BACK ---------------------
        if phase == 'await-app':
            app = state['apps'][state['app_index']]
            marker = APP_MARKER.format(app_id=app['app_id'])
            opened = console.count(marker) > app['baseline']
            if (opened and frame is not None
                    and frame is not app['frame_before']
                    and frame_changed(frame, app['frame_before'])
                    and page_like(frame)):
                app['app_ok'] = True
                app['changed'] = changed_pixels(frame, app['frame_before'])
                app['page_frame'] = frame
                if not save_evidence(frame, app['app_id']):
                    return program_verdict(state, console)
                print(f'WITNESS {app["app_id"]} page open '
                      f'({app["changed"]} px changed vs the carousel, '
                      f'{nonblack(frame)} non-black); clicking page BACK',
                      flush=True)
                click(server, S_BACK_BUTTON)
                app['back_baseline'] = console.count(
                    APP_BACK_MARKER.format(app_id=app['app_id']))
                state['until'] = now + APP_WAIT
                state['phase'] = 'await-app-back'
                return None
            if now > state['until']:
                if opened:
                    return fail(console, f'{app["app_id"]} page frame did not '
                                         f'change to a painted page within '
                                         f'{APP_WAIT:.0f}s')
                return fail(console, f'no NAC_MENU_APP id={app["app_id"]} '
                                     f'open=1 within {APP_WAIT:.0f}s '
                                     f'(page did not open)')
            return None

        if phase == 'await-app-back':
            app = state['apps'][state['app_index']]
            back = console.count(APP_BACK_MARKER.format(app_id=app['app_id'])) \
                > app['back_baseline']
            if (back and frame is not None
                    and frame is not app['page_frame']
                    and frame_changed(frame, app['page_frame'])
                    and carousel_like(frame, state['carousel'])):
                app['back_ok'] = True
                state['carousel'] = frame
                print(f'WITNESS {app["app_id"]} BACK -> carousel '
                      f'({nonblack(frame)} non-black px)', flush=True)
                state['app_index'] += 1
                if state['app_index'] >= len(state['apps']):
                    start_payload(now, console)
                else:
                    start_app(state['app_index'], now, console)
                return None
            if now > state['until']:
                if back:
                    return fail(console, f'{app["app_id"]} BACK did not restore '
                                         f'the carousel frame within '
                                         f'{APP_WAIT:.0f}s')
                return fail(console, f'no NAC_MENU_APP_BACK id={app["app_id"]} '
                                     f'within {APP_WAIT:.0f}s')
            return None

        # ---- (c) payload page round trip ------------------------------------
        if phase == 'await-payload':
            payload = state['payload']
            opened = console.count(PAYLOAD_OPEN_MARKER) > payload['open_baseline']
            if (opened and frame is not None
                    and frame is not payload['frame_before']
                    and frame_changed(frame, payload['frame_before'])
                    and page_like(frame)):
                payload['open'] = True
                payload['page_frame'] = frame
                if not save_evidence(frame, 'payload'):
                    return program_verdict(state, console)
                print(f'WITNESS payload page open '
                      f'({changed_pixels(frame, payload["frame_before"])} px '
                      f'changed, {nonblack(frame)} non-black); clicking row 1',
                      flush=True)
                click(server, S_PAYLOAD_ROW)
                payload['toggle_baseline'] = console.count(TOGGLE_MARKER)
                state['until'] = now + APP_WAIT
                state['phase'] = 'await-toggle'
                return None
            if now > state['until']:
                if opened:
                    return fail(console, 'payload page frame did not change to a '
                                         'painted page within '
                                         f'{APP_WAIT:.0f}s')
                return fail(console, f'no {PAYLOAD_OPEN_MARKER} within '
                                     f'{APP_WAIT:.0f}s (payload page did not open)')
            return None

        if phase == 'await-toggle':
            payload = state['payload']
            if console.count(TOGGLE_MARKER) > payload['toggle_baseline']:
                payload['toggle'] = True
                print('WITNESS payload row 1 applied '
                      '(NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0); '
                      'clicking page BACK', flush=True)
                click(server, S_BACK_BUTTON)
                payload['back_baseline'] = console.count(PAYLOAD_BACK_MARKER)
                state['until'] = now + APP_WAIT
                state['phase'] = 'await-payload-back'
                return None
            if now > state['until']:
                return fail(console, f'no {TOGGLE_MARKER} within '
                                     f'{APP_WAIT:.0f}s (payload row 1 did not '
                                     f'run the guest script)')
            return None

        if phase == 'await-payload-back':
            payload = state['payload']
            back = console.count(PAYLOAD_BACK_MARKER) > payload['back_baseline']
            if (back and frame is not None
                    and frame is not payload['page_frame']
                    and frame_changed(frame, payload['page_frame'])
                    and carousel_like(frame, state['carousel'])):
                payload['back'] = True
                state['carousel'] = frame
                if not save_evidence(frame, 'back'):
                    return program_verdict(state, console)
                print(f'WITNESS payload BACK -> carousel '
                      f'({nonblack(frame)} non-black px)', flush=True)
                return program_verdict(state, console)
            if now > state['until']:
                if back:
                    return fail(console, f'payload BACK did not restore the '
                                         f'carousel frame within {APP_WAIT:.0f}s')
                return fail(console, f'no {PAYLOAD_BACK_MARKER} within '
                                     f'{APP_WAIT:.0f}s (payload BACK did not run)')
            return None

        return None

    def observe():
        verdict = step(time.monotonic(), read_console())
        if verdict is not None:
            return 0 if verdict == 'pass' else 1
        return child()

    return ORIGINAL_RUNNER(server, binary, scale=scale, snapshot_path=snapshot_path,
                           poll_child=observe)


# ---------------------------------------------------------------- verdict ----
def program_verdict(state, console):
    """Turn the collected console markers + frame observations into PASS/FAIL."""
    apps = state['apps']
    payload = state['payload']
    left, right = state['strips']
    pages = {app['app_id']: observed_pages(console, app['app_id']) for app in apps}
    page_index_ok = all(app['page'] in pages[app['app_id']] for app in apps)

    print('SHELL WITNESS shell: ' + (shell_layout_line(console) or
                                     'NAC_RT_WHDSHELL=1 marker not seen'), flush=True)
    print(f'SHELL WITNESS frame: {state["frame_size"]} (content '
          f'{WHD_CONTENT[2]}x{WHD_CONTENT[3]} at x={WHD_CONTENT[0]}); sidebar '
          f'samples left={left} right={right} non-black px', flush=True)
    for app in apps:
        print(f'SHELL WITNESS page {app["app_id"]}: '
              f'open={"ok" if app["app_ok"] else "MISSING"} '
              f'back={"ok" if app["back_ok"] else "MISSING"} '
              f'page={app["page"]} seen={pages[app["app_id"]] or "-"} '
              f'frame_changed={app["changed"]} px', flush=True)
    print(f'SHELL WITNESS payload: open={"ok" if payload["open"] else "MISSING"} '
          f'toggle={"ok" if payload["toggle"] else "MISSING"} '
          f'back={"ok" if payload["back"] else "MISSING"}', flush=True)
    print(f'SHELL WITNESS console: app={console.count("NAC_MENU_APP id=")} '
          f'app_back={console.count("NAC_MENU_APP_BACK")} '
          f'payload_open={console.count(PAYLOAD_OPEN_MARKER)} '
          f'toggle={console.count(TOGGLE_MARKER)} '
          f'menu_back={console.count(PAYLOAD_BACK_MARKER)} '
          f'nav_fail={console.count("NAC_MENU_NAV_FAIL")}', flush=True)

    checks = {
        'shell layout': SHELL_MARKER in console,
        'carousel captured': CAROUSEL_CAPTURE_MARKER in console,
        'frame 1920x720': tuple(state['frame_size'] or ()) == (WHD_W, WHD_H),
        'left sidebar painted': left > 0,
        'right sidebar painted': right > 0,
        'app markers': all(app_marker_seen(console, app['app_id']) for app in apps),
        'app back markers': all(app_back_marker_seen(console, app['app_id'])
                                for app in apps),
        'pages opened': all(app['app_ok'] for app in apps),
        'page indexes': page_index_ok,
        'page frames changed': all(app['changed'] > 0 for app in apps),
        'pages returned': all(app['back_ok'] for app in apps),
        'payload opened': (payload['open']
                           and PAYLOAD_OPEN_MARKER in console),
        'payload applied': (payload['toggle'] and TOGGLE_MARKER in console),
        'payload back': (payload['back']
                         and PAYLOAD_BACK_MARKER in console),
        'no crash': not any(marker in console for marker in CRASH_MARKERS),
    }
    print('SHELL WITNESS checks: ' + ', '.join(f'{k}={"ok" if v else "MISSING"}'
                                               for k, v in checks.items()), flush=True)
    if state['fail']:
        print(f'SHELL WITNESS FAIL: {state["fail"]}', flush=True)
        return 'fail'
    missing = [k for k, v in checks.items() if not v]
    if missing:
        print('SHELL WITNESS FAIL: ' + '; '.join(missing), flush=True)
        return 'fail'
    print('SHELL WITNESS PASS: WHD 1920x720 shell composite (centred 1280x720 '
          'factory content + painted 320 px sidebars) with the five in-guest '
          'tile pages (music/phone/navigation/applications/vehicle, page BACK '
          'returns to the carousel) and the payload page '
          '(open/apply/BACK) verified', flush=True)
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
    sys.argv = ['run-shell-test.sh', '--mode', 'hmi', '--console-commands',
                '--snapshot', '/tmp/nac-shell-live.ppm']
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
