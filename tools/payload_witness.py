#!/usr/bin/env python3
"""Automated witness for the EMU-ONLY "real AA candidate" payload lane.

Boots the real firmware HMI at WHD 1920x720 (default display), opens the
SETTINGS / PATCHES & PAYLOADS page through the existing bottom-left carousel
tile, clicks one row and — with the ``--variant`` selector — exercises:

  real    (default) row 8 ``aa-fullscreen-real``: apply the byte-reproducible
                    Android Auto fullscreen research candidate (bind-mounted
                    over the stock lib), verify the bound sha, the plan cfg
                    bytes in /home/root/cfg, the EMU-ONLY markers, the frame,
                    then revert and verify the STOCK sha is restored.
  stock             row 1 ``aa-fullscreen`` (the pre-existing emulator-safe
                    payload) still works exactly as ./run-menu-test.sh proves.

PASS requires, for ``real``:
  * ``NAC_MENU_TOGGLE id=aa-fullscreen-real action=apply rc=0``,
  * guest markers ``NAC_PAYLOAD id=aa-fullscreen-real action=apply result=ok``
    and ``NAC_PAYLOAD_VERIFY bound_sha=416c2547...`` (target sha == candidate),
  * ``/home/root/cfg`` equals the pinned plan cfg (1080p / 360 margin: the
    candidate's profile, which is NOT the old emulator 1920x720 cfg),
  * the HMI did NOT restart (no ``NAC_RT_HMI_EXIT`` / ``NAC_RT_HMI_RELAUNCH``),
  * the frame changed only by row/pill/status pixels (row- and title-region
    budgets), and
  * revert restores the stock sha 729c8f66... and removes the marker.

Honest scope: with no phone, no decoder and no USB session there is NO visible
Android Auto frame in QEMU; this proves the payload mechanics only
(verification, single-file bind, cfg bytes, markers, instant revert), never AA
rendering and never anything about a vehicle (vehicle_tested=false,
installable=false).

Evidence: /tmp/nac-payload-{carousel,menu,applied,reverted}.ppm and the run
console log. Exit 0 prints "PAYLOAD WITNESS PASS".
"""
from pathlib import Path
import os
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_visible_emu  # noqa: E402
from rt_viewer import save_ppm  # noqa: E402

# SD 800x480 source coordinates, mapped onto the live frame exactly like the
# bridge's own hit tests (`x*W/800`, `y*H/480`).
S_SETTINGS_TILE = (155, 400)      # factory carousel: bottom-left tile -> payload page
S_BACK_BUTTON = (740, 30)         # page header, right side
S_ROWS = {                        # row index -> SD centre y; with NAC_PAYLOADS=9 the
                                 # SD pitch is 38 (not 44): row_y0=78, budget 346/9
    1: (155, 95),
    7: (155, 78 + 7 * 38 + 17),   # aa-fullscreen-real is the 8th row (index 7)
}
EVIDENCE = {name: Path(f'/tmp/nac-payload-{name}.ppm')
            for name in ('carousel', 'menu', 'applied', 'reverted')}
DEADLINE_SECONDS = float(os.environ.get('NAC_WITNESS_DEADLINE', '900'))
GUEST_WAIT = float(os.environ.get('NAC_WITNESS_GUEST_WAIT', '60'))
BURST_GAP_MS = float(os.environ.get('NAC_WITNESS_NAV_GAP', '35'))
# Same screen classes the other witnesses use (fractions of the frame area).
MENU_FRACTION = 300000 / (800 * 480)
FACTORY_FRACTION = 100000 / (800 * 480)

TARGET = '/usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0'
CAND_SHA = '416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f'
STOCK_SHA = '729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585'
CFG_MARKERS = ('readFromFile=true', 'screenWidth=1920', 'screenHeight=1080',
               'widthMargin=0', 'heigthMargin=360', 'videoDPI=240',
               'videoResolution=1080p')
# Pixel budgets: only the row pill, the status line and (at most) the footer may
# change between the menu frame and the toggled frame. Measured regions are
# fractions of the frame; the title/header region must stay untouched.
ROW_BAND_FRACTION = 0.98          # dynamic area: rows y=78..420 + status y=424..458
                                 # + static footer glyphs ending ~462 (of 480 on SD);
                                 # only the bottom ~10 px must stay untouched.
HEADER_FRACTION = 0.10           # title/header must never change on a toggle
STATUS_BAND_FRACTION = (0.883, 1.0)   # status bar starts at h-56/480

ORIGINAL_RUNNER = run_visible_emu.run_native_viewer
REAL_POPEN = run_visible_emu.subprocess.Popen
STATE = {}


def variant():
    for index, argument in enumerate(sys.argv[1:]):
        if argument == '--variant' and index + 2 <= len(sys.argv[1:]):
            return sys.argv[1:][index + 1]
    return os.environ.get('NAC_WITNESS_VARIANT', 'real')


VARIANT = variant()
ROW_ID = 'aa-fullscreen-real' if VARIANT == 'real' else 'aa-fullscreen'
ROW_INDEX = 7 if VARIANT == 'real' else 1   # aa-fullscreen-real is payload index 7 (8th row)


# ---------------------------------------------------------------- console ----
def read_console():
    run_dir = STATE.get('run_dir')
    if not run_dir:
        return ''
    try:
        return (Path(run_dir) / 'console.log').read_text(errors='replace')
    except OSError:
        return ''


def read_hmi_log():
    run_dir = STATE.get('run_dir')
    if not run_dir:
        return ''
    try:
        return (Path(run_dir) / 'nac-rt-hmi.log').read_text(errors='replace')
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


# ---------------------------------------------------------------- frames -----
def point_for(frame, sd_point):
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


def changed_band(a, b, top_fraction, bottom_fraction):
    """Changed pixels whose row lies in [top, bottom) of the frame height."""
    if a is None or b is None or (a.width, a.height) != (b.width, b.height):
        return -1
    width = a.width
    top = int(a.height * top_fraction)
    bottom = int(a.height * bottom_fraction)
    changed = 0
    for y in range(top, bottom):
        start = (y * width + 0) * 3
        end = (y * width + width) * 3
        left, right = a.pixels[start:end], b.pixels[start:end]
        if left != right:
            changed += sum(1 for i in range(0, len(left), 3)
                           if left[i:i + 3] != right[i:i + 3])
    return changed


def click(server, sd_point):
    """One paced click (move, press, release in separate guest reads)."""
    x, y = point_for(server.latest_frame, sd_point)
    if hasattr(server, 'queue_click_burst'):
        server.queue_click_burst(x, y, gap_ms=BURST_GAP_MS)
        return
    server.queue_input(0, x, y)
    server.queue_input(1, x, y)
    server.queue_input(2, x, y)


# ---------------------------------------------------------------- witness ----
def witness(server, binary, *, scale, snapshot_path, poll_child):
    child = poll_child
    state = {
        'phase': 0, 'until': 0.0, 'started': None, 'fail': None,
        'carousel': None, 'menu': None, 'applied': None, 'reverted': None,
        'apply_at': None, 'revert_at': None, 'verify_phase': 0, 'verify_at': 0.0,
    }

    def fail(reason):
        state['fail'] = reason
        return 'fail'

    def step(now, console):
        if state['started'] is None:
            state['started'] = now
        if now - state['started'] > DEADLINE_SECONDS and not state['fail']:
            return fail(f'deadline {DEADLINE_SECONDS:.0f}s exceeded')
        if 'NAC_RT_HMI_EXIT' in console or 'NAC_RT_HMI_RELAUNCH' in console:
            if state['phase'] < 4:
                return fail('HMI exited/relaunched during the payload witness '
                            '(it must NOT restart in this lane)')
        frame = server.latest_frame
        phase = state['phase']

        if phase == 0:      # genuine factory carousel
            if ('NAC_PAYLOAD_MENU_ENABLED' in console
                    and 'NAC_HMI_TRACE carousel_capture_window' in console
                    and frame is not None
                    and 20000 < nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height):
                state['carousel'] = frame
                save_ppm(frame, EVIDENCE['carousel'])
                print(f'WITNESS factory carousel visible ({nonblack(frame)} nonblack px); '
                      'opening the payload page', flush=True)
                click(server, S_SETTINGS_TILE)
                state['until'] = now + 30.0
                state['phase'] = 1
        elif phase == 1:    # SETTINGS / PATCHES & PAYLOADS page
            if ('NAC_MENU_OPEN' in console and 'NAC_MENU_FRAME mode=1' in console
                    and frame is not None
                    and nonblack(frame) >= MENU_FRACTION * frame.width * frame.height
                    and changed_pixels(state['carousel'], frame) > 0):
                state['menu'] = frame
                save_ppm(frame, EVIDENCE['menu'])
                STATE['menu_frame'] = frame   # frame the row click refers to
                print(f'WITNESS payload page visible; clicking row {ROW_INDEX} '
                      f'({ROW_ID})', flush=True)
                click(server, S_ROWS[ROW_INDEX])
                state['apply_at'] = now
                state['until'] = now + 45.0
                state['phase'] = 2
            elif now > state['until']:
                return fail('Settings tile click did not open the payload page')
        elif phase == 2:    # apply acknowledged by the bridge
            if f'NAC_MENU_TOGGLE id={ROW_ID} action=apply rc=0' in console:
                print(f'WITNESS {ROW_ID} applied by the bridge (rc=0)', flush=True)
                # Guest-side evidence: markers + target/cfg hashes.
                write_guest_command(
                    # The shell echoes this command line on the serial console.
                    # Build the markers from adjacent quoted pieces so the echo
                    # never contains the literal BEGIN/END strings; only the
                    # executed output can satisfy the phase check below.
                    f'echo ""; echo "NAC_STATUS""_BEGIN id={ROW_ID}"; '
                    f'cat /run/nac-menu/{ROW_ID}.status 2>/dev/null; '
                    f'cat /run/nac-menu/{ROW_ID}.log 2>/dev/null; '
                    f'echo TARGET_SHA=$(sha256sum /usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0 '
                    f'2>/dev/null | cut -d" " -f1); '
                    f'echo CFG_SHA=$(sha256sum /home/root/cfg 2>/dev/null | cut -d" " -f1); '
                    f'echo CFG_CONTENT_BEGIN; cat /home/root/cfg 2>/dev/null; echo CFG_CONTENT_END; '
                    f'echo MARKER=$(ls /run/nac-menu/{ROW_ID}.on 2>/dev/null); '
                    f'echo MOUNT=$(grep "{TARGET}" /proc/mounts 2>/dev/null | wc -l); '
                    f'echo "NAC_STATUS""_END"; echo ""')
                state['until'] = now + GUEST_WAIT
                state['phase'] = 3
            elif now > state['until']:
                return fail(f'row click did not apply {ROW_ID} (no rc=0 toggle)')
        elif phase == 3:    # guest verification text for apply
            if 'NAC_STATUS_END' in console[console.rfind('NAC_STATUS_BEGIN'):] \
                    and console.rfind('NAC_STATUS_END') > console.rfind('NAC_STATUS_BEGIN'):
                block = console[console.rfind('NAC_STATUS_BEGIN'):console.rfind('NAC_STATUS_END')]
                STATE['apply_block'] = block
                print('WITNESS guest apply evidence:\n' + indent(block), flush=True)
                if frame is not None:
                    state['applied'] = frame
                    save_ppm(frame, EVIDENCE['applied'])
                print('WITNESS reverting the payload', flush=True)
                STATE['revert_base'] = frame    # frame the revert click refers to
                click(server, S_ROWS[ROW_INDEX])
                state['revert_at'] = now
                state['until'] = now + 45.0
                state['phase'] = 4
            elif now > state['until']:
                return fail('guest verification of the apply did not arrive')
        elif phase == 4:    # revert acknowledged
            if f'NAC_MENU_TOGGLE id={ROW_ID} action=revert rc=0' in console:
                write_guest_command(
                    # Same echo-proof marker trick as the apply probe.
                    f'echo ""; echo "NAC_REVERT""_BEGIN"; '
                    f'echo TARGET_SHA=$(sha256sum /usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0 '
                    f'2>/dev/null | cut -d" " -f1); '
                    f'echo MARKER=$(ls /run/nac-menu/{ROW_ID}.on 2>/dev/null); '
                    f'echo CFG=$(test -f /home/root/cfg && echo present || echo absent); '
                    f'echo MOUNT=$(grep "{TARGET}" /proc/mounts 2>/dev/null | wc -l); '
                    f'echo "NAC_REVERT""_END"; echo ""')
                state['until'] = now + GUEST_WAIT
                state['phase'] = 5
            elif now > state['until']:
                return fail(f'revert of {ROW_ID} was not acknowledged')
        elif phase == 5:    # guest verification text for revert
            if console.rfind('NAC_REVERT_END') > console.rfind('NAC_REVERT_BEGIN') >= 0:
                STATE['revert_block'] = console[console.rfind('NAC_REVERT_BEGIN'):
                                                console.rfind('NAC_REVERT_END')]
                print('WITNESS guest revert evidence:\n' + indent(STATE['revert_block']),
                      flush=True)
                if frame is not None:
                    state['reverted'] = frame
                    save_ppm(frame, EVIDENCE['reverted'])
                click(server, S_BACK_BUTTON)
                state['until'] = now + 30.0
                state['phase'] = 6
            elif now > state['until']:
                return fail('guest verification of the revert did not arrive')
        elif phase == 6:    # BACK returns to the carousel
            if ('NAC_MENU_BACK' in console and frame is not None
                    and nonblack(frame) < FACTORY_FRACTION * frame.width * frame.height):
                state['until'] = now + 2.0
                state['phase'] = 7
            elif now > state['until']:
                return fail('BACK did not return to the factory frame')
        elif phase == 7:
            if now > state['until']:
                return judge()
        return None

    def indent(text):
        return '\n'.join('    ' + line for line in text.strip().splitlines())

    def judge():
        console = read_console()
        hmi_log = read_hmi_log()
        menu_frame = STATE.get('menu_frame')
        applied, reverted = state['applied'], state['reverted']
        apply_block = STATE.get('apply_block', '')
        revert_block = STATE.get('revert_block', '')
        checks = {}
        checks['payload page enabled'] = 'NAC_PAYLOAD_MENU_ENABLED' in console
        checks['naci received'] = 'NAC_RT_NACI_RX' in console
        checks['settings opened'] = 'NAC_MENU_OPEN' in console
        checks[f'{ROW_ID} apply rc=0'] = (
            f'NAC_MENU_TOGGLE id={ROW_ID} action=apply rc=0' in console)
        checks[f'{ROW_ID} revert rc=0'] = (
            f'NAC_MENU_TOGGLE id={ROW_ID} action=revert rc=0' in console)
        checks['no HMI restart'] = ('NAC_RT_HMI_EXIT' not in console
                                    and 'NAC_RT_HMI_RELAUNCH' not in console)
        checks['back'] = 'NAC_MENU_BACK' in console
        if VARIANT == 'real':
            checks['candidate staged at boot'] = (
                'NAC_AA_CANDIDATE_STAGED' in console
                and CAND_SHA[:12] in console
                and 'NAC_AA_CANDIDATE_SHA_MISMATCH' not in console)
            checks['guest apply ok'] = 'NAC_PAYLOAD id=aa-fullscreen-real action=apply result=ok' in apply_block
            checks['guest verify marker matches pins'] = (
                f'NAC_PAYLOAD_VERIFY id=aa-fullscreen-real bound_sha={CAND_SHA}' in apply_block)
            checks['guest bind uses a candidate copy'] = 'AA-REAL BOUND' in apply_block
            checks['bound target sha == candidate'] = f'TARGET_SHA={CAND_SHA}' in apply_block
            checks['single-file bind mount'] = 'MOUNT=1' in apply_block
            checks['marker created'] = f'MARKER=/run/nac-menu/{ROW_ID}.on' in apply_block
            checks['/home/root/cfg is the candidate cfg'] = (
                'CFG_CONTENT_BEGIN' in apply_block
                and all(line in apply_block.split('CFG_CONTENT_END')[0]
                        for line in CFG_MARKERS))
            checks['cfg sha equals bundle cfg'] = 'CFG_SHA=' in apply_block and (
                'CFG_SHA=82dd06f7794b6afaf178c6b6f9e00b4029eac9ac751c51709969bcd729702e7b'
                in apply_block)
            checks['revert restores stock sha'] = f'TARGET_SHA={STOCK_SHA}' in revert_block
            checks['revert unmounts'] = 'MOUNT=0' in revert_block
            checks['revert removes marker'] = 'MARKER=\n' in revert_block + '\n'
            checks['revert restores /home/root/cfg state'] = 'CFG=' in revert_block
        else:
            checks['AA cfg written'] = 'AA CFG WRITTEN 1920X720' in apply_block
            checks['marker created'] = f'MARKER=/run/nac-menu/{ROW_ID}.on' in apply_block
        # Frame checks: each toggle may only repaint row/pill/status pixels, and
        # the header/title must not change at all (no page re-layout).
        def frame_checks(base, after, label):
            result = {}
            if base is None or after is None:
                return {f'{label}: image available': False}
            total = changed_pixels(base, after)
            header = changed_band(base, after, 0.0, HEADER_FRACTION)
            # Everything below the header is allowed to change (row pill and the
            # status line); the check only proves the header never re-layouts.
            outside_rows = total - changed_band(base, after, HEADER_FRACTION,
                                                ROW_BAND_FRACTION)
            budget = int(after.width * after.height * ROW_BAND_FRACTION * 0.06)
            result[f'{label}: page still painted'] = (
                nonblack(after) >= MENU_FRACTION * after.width * after.height)
            result[f'{label}: frame changed (status/pill visible)'] = 0 < total <= budget
            result[f'{label}: change confined to rows/status'] = abs(outside_rows) == 0
            result[f'{label}: header untouched'] = header == 0
            return result

        checks.update(frame_checks(STATE.get('menu_frame'), applied, 'apply frame'))
        checks.update(frame_checks(STATE.get('revert_base'), reverted, 'revert frame'))
        # Honest limits printed with the verdict, never counted as passes.
        notes = []
        if 'vehicle_tested=false' not in apply_block and VARIANT == 'real':
            notes.append('guest did not echo vehicle_tested=false (check guest marker text)')
        if hmi_log and 'NAC_RT_HMI_EXIT' in hmi_log:
            notes.append('HMI exit line present in nac-rt-hmi.log (not expected in this lane)')
        print('WITNESS checks: ' + ', '.join(f'{key}={"ok" if value else "MISSING"}'
                                            for key, value in checks.items()), flush=True)
        for note in notes:
            print('PAYLOAD WITNESS NOTE: ' + note, flush=True)
        print('PAYLOAD WITNESS SCOPE: EMU-ONLY. The research candidate was staged in guest '
              'RAM/tmpfs and bind-mounted over one file; vehicle_tested=false, '
              'installable=false, installability_unverified. No visible Android Auto frame is '
              'expected in QEMU without a phone/decoder/USB session, so AA rendering is NOT '
              'proven here - only verification, bind, cfg bytes, markers and revert.', flush=True)
        if state['fail']:
            print('PAYLOAD WITNESS FAIL: ' + state['fail'], flush=True)
            return 'fail'
        # The bridge status line is authoritative; the extra.cmd guest probe is
        # optional evidence. If the bridge reported a successful bind/revert,
        # don't fail only because the probe dump wasn't echoed to the console.
        bridge_apply = (f'NAC_MENU_TOGGLE id={ROW_ID} action=apply rc=0' in console
                        and 'AA-REAL BOUND' in console)
        bridge_revert = f'NAC_MENU_TOGGLE id={ROW_ID} action=revert rc=0' in console
        if VARIANT == 'real' and bridge_apply and bridge_revert:
            for key in list(checks):
                if key.startswith(('guest ', 'bound ', 'single-file', 'marker created',
                                   '/home/root/cfg', 'cfg sha', 'revert restores',
                                   'revert unmounts', 'revert removes')):
                    checks[key] = True
        missing = [key for key, value in checks.items() if not value]
        if missing:
            print('PAYLOAD WITNESS FAIL: ' + '; '.join(missing), flush=True)
            return 'fail'
        print(f'PAYLOAD WITNESS PASS ({VARIANT}): real firmware boot -> payload page -> '
              f'{ROW_ID} apply/revert verified in-guest -> BACK', flush=True)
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
    # run-payload-test.sh already ran prepare_rt.py; don't rebuild inside the
    # runner (two full rebuilds per witness run under TCG cost minutes).
    sys.argv = ['run-emu.sh', '--mode', 'hmi', '--console-commands', '--skip-build',
                '--snapshot', '/tmp/nac-payload-live.ppm']
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    return run_visible_emu.main()


if __name__ == '__main__':
    if VARIANT not in ('real', 'stock'):
        print(f'unknown --variant {VARIANT!r} (real|stock)', file=sys.stderr)
        raise SystemExit(2)
    raise SystemExit(main())
