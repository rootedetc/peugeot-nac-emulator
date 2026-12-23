#!/usr/bin/env python3
"""Gated live witness for FMUX VUC quick buttons and stateful Climate feedback.

Gate-only tool (NAC_QEMU_GATE_HELD=1 is mandatory). Run through the gate:

    NAC_ASSETS=<populated checkout> NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \
        sh tools/qemu_gate.sh \
        python3 tools/native_quick_climate_witness.py --out /tmp/<lane>/witness

It boots the stock-UI headless lane (`--stock-ui --headless`) with the
ECSPI1 VUC peer, the generalized inject queue and the HOME counter armed, then:

1. Sends every verified faceplate FMUX key through the same helpers the quick
   button window uses (`tools/nac_quick_buttons.py` -> `tools/native_vuc_rtp.py`):
   Climate, Settings, Media, Driving functions, Volume up and HOME. For each
   key it records the QEMU `NAC_VUC_INJECT` / `NAC_VUC_HOME_TRIGGER` log, the
   guest `ntw: vuc_key` delivery line, and QMP screendump frames (PPM + PNG)
   with full-frame pixel diffs.
2. Opens Climate, taps the A/C control (800,675) twice and optionally the
   bottom-left control candidate (480,675). It records the mock vehicle's
   order/status events (`NAC_MOCK_CLIMATE*`), the status notification ids and
   the Climate frame pixel diffs.

Only observed facts are written; frames are raw QMP screendumps. No vehicle
or installability claim is made: vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:  # optional fast diff; Pillow is the supported dependency
    import numpy as _np
except ImportError:  # pragma: no cover - exercised only without numpy
    _np = None

from native_p0_witness import (  # noqa: E402
    Qmp, build_click, build_spawn_env, inspect_rootfs_drive,
    qemu_descendants, verify_run_cleanup,
)
from nac_quick_buttons import send_button  # noqa: E402
from w91_carousel_probe import (  # noqa: E402
    REQUIRED_ASSETS, ROOT, ROOTFS_IMAGE, STOCK_INITRD, WHD_ARCHIVE,
    _asset_error, climate_controls_visible, has_six_carousel_tiles,
    resolve_assets, resolve_vuc_qemu, sha256,
)

FRAME_SIZE = (1920, 720)
CHANGE_MIN_PX = 5000
STABLE_DIFF_MAX_PX = 5000
AC_TAP = (800, 675)
AC_REGION = (735, 635, 865, 710)
CLIMATE_LEFT_TAP = (480, 675)
CAROUSEL_TAP = (565, 600)  # ambiguous only if the carousel is known visible

VUC_INJECT_RE = re.compile(
    r'NAC_VUC_INJECT frames=(\d+) dropped=(\d+) rtp_seq=(\d+) crc=(\d+)')
VUC_HOME_RE = re.compile(
    r'NAC_VUC_HOME_TRIGGER seq=(\d+) rtp_seq=(\d+) ch=5 frame=([0-9a-fA-F]+)')
NTW_KEY_RE = re.compile(r'ntw: vuc_key[^\r\n]*')
CLIMATE_ORDER_RE = re.compile(
    r'NAC_MOCK_CLIMATE order=(\d+) value=(-?\d+) ac=(\d+) ac_max=(\d+) '
    r'auto=(\d+) recirc=(\d+) fan=(\d+) temp_l=(\d+) temp_r=(\d+)')
CLIMATE_STATUS_RE = re.compile(
    r'NAC_MOCK_CLIMATE_STATUS order=(\d+) id=(\d+) value=(-?\d+) changed=(\d+)')
MOCK_SET_RE = re.compile(r'NAC_MOCK_VEHICLE_SET call=(\d+) n=(\d+) total=(\d+)')
MOCK_VALUE_CHANGE_RE = re.compile(
    r'NAC_MOCK_VALUE_CHANGE pid=(\d+) call=(\d+) id=(-?\d+) old=(-?\d+) new=(-?\d+)')
NAC_SENSOR_NOTIFY_RE = re.compile(
    r'NAC_SENSOR_NOTIFY conn=(\d+) pid=(\d+) n=(\d+).*?ids=([0-9,]*)')
NAC_SENSOR_NOTIFY_SENT_RE = re.compile(
    r'NAC_SENSOR_NOTIFY_SENT conn=(\d+) pid=(\d+) round=(\d+) path=(\S+) rc=(\d+)')
GATE_SLOT_RE = re.compile(r'^[0-9]+$')

# (step name, quick-button label, injected command/kind, timeout s, accept)
QUICK_STEPS = (
    ('climate', 'Climate', 'fmux climate', 60.0, 'climate'),
    ('settings', 'Settings', 'fmux config', 60.0, None),
    ('media', 'Media', 'fmux media', 60.0, None),
    ('driving', 'Driving functions', 'fmux drive', 60.0, None),
    ('volume_up', 'Volume up', 'fmux volume_up', 20.0, None),
    ('home', 'HOME', 'home', 12.0, 'carousel'),
)


def gate_slot(env=None):
    """Return the held gate slot or fail closed outside the gate."""
    env = os.environ if env is None else env
    slot = env.get('NAC_QEMU_SLOT', '')
    if (env.get('NAC_QEMU_GATE_HELD') != '1'
            or not GATE_SLOT_RE.match(str(slot)) or int(slot) < 1):
        raise SystemExit('qemu gate slot required (run through tools/qemu_gate.sh)')
    return str(slot)


def launcher_command(root=None):
    root = ROOT if root is None else Path(root)
    launcher = root / 'run-native-qemu.sh'
    if not launcher.is_file():
        raise SystemExit(f'Missing native launcher: {launcher}')
    return ['sh', str(launcher), '--stock-ui', '--headless']


def whd_source(assets):
    """Where the WHD carousel art will come from: W4 archive or bundled PNGs."""
    if (Path(assets) / WHD_ARCHIVE).is_file():
        return 'w4-archive'
    bundled = (ROOT / 'emulator-rt/guest/assets/pixel-ambiance' /
               'FOND_Utilitaires.png')
    if bundled.is_file():
        return 'bundled'
    return None


def preflight(environ=None, root=None):
    env = os.environ if environ is None else environ
    root = ROOT if root is None else Path(root)
    assets = resolve_assets(env, root)
    for path, minimum, note in REQUIRED_ASSETS:
        if path == WHD_ARCHIVE:
            continue  # checked below (bundled artwork is a valid fallback)
        target = assets / path
        if path == STOCK_INITRD and env.get('NAC_STOCK_INITRD'):
            target = Path(env['NAC_STOCK_INITRD']).absolute()
            note += '; selected by NAC_STOCK_INITRD'
        if not target.is_file() or target.stat().st_size < minimum:
            raise _asset_error(path, assets, minimum, note)
    source = whd_source(assets)
    if source is None:
        raise _asset_error(WHD_ARCHIVE, assets, 1,
                           'Pixel_hd WHD art (archive or bundled assets)')
    return {'assets': assets, 'qemu': resolve_vuc_qemu(env),
            'launcher': launcher_command(root), 'whd_source': source}


def build_witness_env(base_env, *, sock, queue, counter, persist,
                      assets=None, qemu=None):
    """Environment for the gated `--stock-ui --headless` launcher (pure)."""
    env = build_spawn_env(base_env, sock)
    assets = Path(assets) if assets is not None else resolve_assets(env)
    qemu = Path(qemu) if qemu is not None else resolve_vuc_qemu(env)
    env['NAC_ASSETS'] = str(assets.absolute())
    env['NAC_NATIVE_VUC_SYNC'] = '1'
    env['NAC_VUC_QEMU'] = str(qemu.absolute())
    env['NAC_QEMU'] = str(qemu.absolute())
    env['NAC_MOCK_VEHICLE_OBSERVE'] = '1'
    env['NAC_VUC_INJECT_PATH'] = str(queue)
    env['NAC_VUC_HOME_TRIGGER_PATH'] = str(counter)
    env['NAC_VUC_PERSIST_DIR'] = str(persist)
    env.setdefault('NAC_RT_STREAM_PARK', '0')
    # The stock 10 s wayland watchdog can expire during slow TCG startup; the
    # same 60 s grace the verified apps-on combined runs use.
    env.setdefault('NAC_TCG_WAYLAND_GRACE', '1')
    return env


def read_text(path):
    try:
        return Path(path).read_bytes().decode('utf-8', 'replace')
    except OSError:
        return ''


def read_delta(path, offset):
    try:
        with Path(path).open('rb') as handle:
            handle.seek(offset)
            return handle.read().decode('utf-8', 'replace')
    except OSError:
        return ''


def console_size(path):
    try:
        return Path(path).stat().st_size
    except OSError:
        return 0


def marker_snapshot(text):
    """Readiness markers present in the guest console (pure)."""
    return {
        'report_done': 'NAC_FULLOS_REPORT_DONE' in text,
        'report_begin': 'NAC_FULLOS_REPORT_BEGIN' in text,
        'broker_done': 'NAC_FULLOS_BROKER_DONE' in text,
        'master_owner': bool(re.search(r'NAC_FULLOS_BROKER_MASTER owner=1\b', text)),
        'master_hmi': bool(re.search(
            r'NAC_FULLOS_HMIAFKW_PIDS master=[1-9][0-9]* hmi=[1-9][0-9]*', text)),
        'hmi_apps': re.findall(
            r'NAC_STOCK_HMI_APP unit=(\S+) bus=(\S+) state=(\S+)', text),
        'hmi_exits': len(re.findall(
            r'ovip-sys-hmi-uifwkappprocess\.service: main process exited',
            text)),
        'carousel_assets': 'NAC_WHD_CAROUSEL icons=' in text,
        'failed': re.findall(r'NAC_FULLOS_FAILED_COUNT n=(\d+)', text),
        'ready': re.findall(r'NAC_FULLOS_READY verdict=(\S+)', text),
        'span': re.findall(r'NAC_FULLOS_REPORT_SPAN ([^\r\n]*)', text),
        'vuc_inject_path': re.findall(
            r'NAC_VUC_INJECT path=(\S+)', text),
        'vuc_home_path': re.findall(r'NAC_VUC_HOME path=(\S+)', text),
    }


def parse_vuc_delta(delta):
    """Parse QEMU VUC queue/HOME records and guest ntw key deliveries."""
    inject = [dict(frames=int(a), dropped=int(b), rtp_seq=int(c), crc=int(d))
              for a, b, c, d in VUC_INJECT_RE.findall(delta)]
    home = [dict(seq=int(a), rtp_seq=int(b), frame=c.lower())
            for a, b, c in VUC_HOME_RE.findall(delta)]
    ntw = NTW_KEY_RE.findall(delta)
    return {
        'inject': inject,
        'home_trigger': home,
        'ntw_key': ntw,
        'qemu_logged': bool(inject or home),
        'guest_delivered': bool(ntw),
        'delivered': bool((inject or home) and ntw),
    }


def parse_climate_delta(delta):
    """Parse Climate order/status/model events written by the mock vehicle."""
    orders = [dict(order=int(a), value=int(b), ac=int(c), ac_max=int(d),
                   auto=int(e), recirc=int(f), fan=int(g),
                   temp_l=int(h), temp_r=int(i))
              for a, b, c, d, e, f, g, h, i in CLIMATE_ORDER_RE.findall(delta)]
    statuses = [dict(order=int(a), id=int(b), value=int(c), changed=int(d))
                for a, b, c, d in CLIMATE_STATUS_RE.findall(delta)]
    sets = [dict(call=int(a), n=int(b), total=int(c))
            for a, b, c in MOCK_SET_RE.findall(delta)]
    value_changes = [dict(pid=int(a), call=int(b), id=int(c), old=int(d),
                          new=int(e))
                     for a, b, c, d, e in MOCK_VALUE_CHANGE_RE.findall(delta)]
    notify = [dict(conn=int(a), pid=int(b), n=int(c),
                   ids=[int(v) for v in d.split(',') if v])
              for a, b, c, d in NAC_SENSOR_NOTIFY_RE.findall(delta)]
    notify_sent = [dict(conn=int(a), pid=int(b), round=int(c), path=d, rc=int(e))
                   for a, b, c, d, e in NAC_SENSOR_NOTIFY_SENT_RE.findall(delta)]
    return {
        'orders': orders,
        'statuses': statuses,
        'sets': sets,
        'value_changes': value_changes,
        'notify': notify,
        'notify_sent': notify_sent,
    }


def climate_ac_feedback(orders, statuses):
    """Validate the observed A/C toggle feedback chain (pure)."""
    ac_orders = [o for o in orders if o['order'] == 265 and o['value'] == 1]
    ac_status = [s for s in statuses
                 if s['order'] == 265 and s['id'] == 641 and s['changed'] == 1]
    on = any(o['ac'] == 1 for o in ac_orders) and any(
        s['value'] == 0 for s in ac_status)
    off = any(o['ac'] == 0 for o in ac_orders) and any(
        s['value'] == 2 for s in ac_status)
    return {
        'orders': [o['ac'] for o in ac_orders],
        'statuses': [s['value'] for s in ac_status],
        'turned_on': on,
        'turned_off': off,
        'verified': on and off,
    }


def diff_pixels(a_path, b_path):
    """Count differing RGB pixels; -1 when frame sizes differ."""
    with Image.open(a_path) as a, Image.open(b_path) as b:
        if a.size != b.size:
            return -1
        if _np is not None:
            x = _np.asarray(a.convert('RGB'))
            y = _np.asarray(b.convert('RGB'))
            return int(_np.any(x != y, axis=2).sum())
        diff = ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
        return sum(1 for px in diff.getdata() if px != (0, 0, 0))


def diff_region(a_path, b_path, box):
    """Count differing pixels inside one box; -1 when frames are incompatible."""
    with Image.open(a_path) as a, Image.open(b_path) as b:
        if a.size != b.size:
            return -1
        if _np is not None:
            x = _np.asarray(a.convert('RGB').crop(box))
            y = _np.asarray(b.convert('RGB').crop(box))
            return int(_np.any(x != y, axis=2).sum())
        diff = ImageChops.difference(a.convert('RGB').crop(box),
                                     b.convert('RGB').crop(box))
        return sum(1 for px in diff.getdata() if px != (0, 0, 0))


def frame_info(png_path):
    return {
        'six_tiles': has_six_carousel_tiles(png_path),
        'climate_controls': climate_controls_visible(png_path),
    }


def capture_frame(qmp, stem):
    """Save one raw QMP screendump as both .ppm and .png; return the .png."""
    stem = Path(stem)
    ppm = stem.with_suffix('.ppm')
    png = stem.with_suffix('.png')
    reply = qmp.screendump(ppm)
    if 'error' in reply:
        raise RuntimeError(f'QMP screendump failed for {ppm}: {reply}')
    with Image.open(ppm) as image:
        image.save(png, compress_level=1)
    return png


def settle_copy(poll_stem, final_stem):
    """Move the polling frame pair into its step-named evidence files."""
    final_stem = Path(final_stem)
    for ext in ('.ppm', '.png'):
        src = Path(poll_stem).with_suffix(ext)
        if src.exists():
            shutil.copyfile(src, final_stem.with_suffix(ext))
    return final_stem.with_suffix('.png')


def wait_delivery(console, offset, kind, timeout_s=10.0):
    """Wait for the QEMU VUC log and guest ntw delivery line after an inject."""
    t0 = time.monotonic()
    delta = ''
    parsed = parse_vuc_delta('')
    while time.monotonic() - t0 < timeout_s:
        delta = read_delta(console, offset)
        parsed = parse_vuc_delta(delta)
        qemu_ok = (bool(parsed['home_trigger']) if kind == 'home'
                   else any(i['frames'] >= 1 for i in parsed['inject']))
        if qemu_ok and parsed['guest_delivered']:
            break
        time.sleep(0.2)
    parsed['delta'] = delta
    parsed['waited_s'] = round(time.monotonic() - t0, 2)
    return parsed


def poll_transition(qmp, out_dir, base_png, *, timeout_s, interval_s=2.0,
                    accept=None):
    """Poll QMP frames until the screen changes and settles (or `accept`)."""
    poll_stem = out_dir / '_poll'
    t0 = time.monotonic()
    timeline = []
    prev_png = None
    last_png = None
    info = {}
    settled = False
    kind = None
    while True:
        time.sleep(interval_s)
        last_png = capture_frame(qmp, poll_stem)
        diff_base = diff_pixels(base_png, last_png)
        info = frame_info(last_png)
        diff_prev = diff_pixels(prev_png, last_png) if prev_png else None
        stable = diff_prev is not None and 0 <= diff_prev <= STABLE_DIFF_MAX_PX
        accepted = False
        if accept == 'climate':
            accepted = info['climate_controls']
        elif accept == 'carousel':
            accepted = info['six_tiles']
        else:
            accepted = diff_base >= CHANGE_MIN_PX
        timeline.append({
            'poll': len(timeline) + 1,
            'elapsed_s': round(time.monotonic() - t0, 2),
            'diff_vs_base': diff_base,
            'diff_vs_prev': diff_prev,
            **info,
        })
        if accept in ('climate', 'carousel'):
            # Strong screen predicates are captured the moment they appear.
            if accepted:
                settled = True
                kind = accept
                break
        elif accepted and stable:
            settled = True
            kind = 'changed-ui'
            break
        prev_png = out_dir / '_prev.png'
        shutil.copyfile(last_png, prev_png)
        if time.monotonic() - t0 >= timeout_s:
            break
    return {
        'settled': settled,
        'settle_kind': kind,
        'timeline': timeline,
        'diff_vs_base': timeline[-1]['diff_vs_base'] if timeline else -1,
        **info,
    }, last_png


def save_event_excerpt(delta, names=('NAC_VUC_', 'ntw: vuc_key', 'NAC_MOCK_CLIMATE',
                                     'NAC_MOCK_VEHICLE_SET',
                                     'NAC_MOCK_VALUE_CHANGE',
                                     'NAC_MOCK_BYTE_CHANGE',
                                     'NAC_SENSOR_', 'CLAP', 'CLAP ')):
    lines = []
    for line in delta.splitlines():
        if any(token in line for token in names):
            if len(line) > 400:
                line = line[:400] + '...'
            lines.append(line)
    return lines[:250]


def run_quick_step(qmp, console, out_dir, cur_png, *, index, name, label,
                   command, timeout_s, accept, queue, counter):
    stem = out_dir / f'{index:02d}-{name}'
    console_offset = console_size(console)
    if command == 'home':
        sent = send_button(queue, label, home_counter=counter)
        kind = 'home'
        frame_hex = '0501240501'
    else:
        sent = send_button(queue, label)
        kind = 'queue'
        frame_hex = sent.hex() if isinstance(sent, (bytes, bytearray)) else str(sent)
    step = {
        'kind': 'quick_button',
        'name': name,
        'label': label,
        'command': command,
        'frame_hex': frame_hex,
        't_s': round(time.monotonic() - T0, 2),
        'console_offset': console_offset,
        'tap_xy': None,
    }
    delivery = wait_delivery(console, console_offset, kind)
    step['delivery'] = {k: v for k, v in delivery.items() if k != 'delta'}
    step['event_excerpt'] = save_event_excerpt(delivery['delta'])
    info, _last = poll_transition(
        qmp, out_dir, cur_png, timeout_s=timeout_s,
        interval_s=1.0 if accept == 'carousel' else 2.0, accept=accept)
    step.update({
        'png': str(Path(stem.name).with_suffix('.png')),
        'ppm': str(Path(stem.name).with_suffix('.ppm')),
    })
    settle_copy(out_dir / '_poll', stem)
    step['frame'] = info
    step['changed'] = info['diff_vs_base'] >= CHANGE_MIN_PX or info['six_tiles'] \
        or info['climate_controls']
    step['settled'] = info['settled']
    return step, stem.with_suffix('.png')


def run_tap_step(qmp, console, out_dir, *, index, name, command, xy, base_png,
                 timeout_s=8.0, region=None):
    stem = out_dir / f'{index:02d}-{name}'
    console_offset = console_size(console)
    for events in build_click(xy[0], xy[1], FRAME_SIZE[0], FRAME_SIZE[1]):
        reply = qmp.send(events)
        if 'error' in reply:
            raise RuntimeError(f'QMP tap failed: {reply}')
        time.sleep(0.1)
    # Wait for the mock vehicle's climate order/status records to arrive.
    t0 = time.monotonic()
    delta = ''
    climate = parse_climate_delta('')
    while time.monotonic() - t0 < timeout_s:
        delta = read_delta(console, console_offset)
        climate = parse_climate_delta(delta)
        if climate['statuses']:
            break
        time.sleep(0.5)
    time.sleep(max(0.0, timeout_s + 1.0 - (time.monotonic() - t0)))
    delta = read_delta(console, console_offset)
    climate = parse_climate_delta(delta)
    after_png = capture_frame(qmp, stem)
    step = {
        'kind': 'tap',
        'name': name,
        'command': command,
        'tap_xy': list(xy),
        't_s': round(time.monotonic() - T0, 2),
        'console_offset': console_offset,
        'wait_s': round(time.monotonic() - t0, 2),
        'png': str(Path(stem.name).with_suffix('.png')),
        'ppm': str(Path(stem.name).with_suffix('.ppm')),
        'diff_vs_before': diff_pixels(base_png, after_png),
        'climate': climate,
        'event_excerpt': save_event_excerpt(delta),
    }
    if region is not None:
        step['region_diff'] = diff_region(base_png, after_png, region)
    return step, after_png


def write_summary(out_dir, result):
    (out_dir / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')


T0 = time.monotonic()


def main(argv=None):
    global T0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, help='evidence output directory')
    args = parser.parse_args(argv)
    slot = gate_slot()
    T0 = time.monotonic()
    plan = preflight()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    assets = plan['assets']
    root = assets / ROOTFS_IMAGE
    console = out / 'console.log'
    initrd = Path(os.environ['NAC_STOCK_INITRD']).absolute() \
        if os.environ.get('NAC_STOCK_INITRD') else assets / STOCK_INITRD
    result = {
        'before': sha256(root),
        'gate_slot': slot,
        'qemu_sha256': sha256(plan['qemu']),
        'assets': str(assets),
        'initrd': str(initrd),
        'initrd_sha256': sha256(initrd),
        'whd_source': plan.get('whd_source'),
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
        'steps': [],
    }

    def add_step(step):
        step['t_s'] = round(time.monotonic() - T0, 2)
        result['steps'].append(step)
        return step

    with tempfile.TemporaryDirectory(dir='/tmp',
                                     prefix=f'quick-climate-slot{slot}-') as tmp:
        tmp_p = Path(tmp)
        sock = tmp_p / 'qmp'
        queue = tmp_p / 'nac-vuc-inject.hex'
        counter = tmp_p / 'nac-vuc-home.count'
        counter.write_text('0\n')
        persist = tmp_p / 'vuc-persist'
        persist.mkdir()
        env = build_witness_env(os.environ, sock=sock, queue=queue,
                                counter=counter, persist=persist,
                                assets=assets, qemu=plan['qemu'])
        proc = None
        qmp = None
        try:
            with console.open('wb') as log:
                proc = subprocess.Popen(
                    plan['launcher'], env=env, stdin=subprocess.DEVNULL,
                    stdout=log, stderr=subprocess.STDOUT,
                    start_new_session=True)
            result['pid'] = None
            ready_timeout = float(os.environ.get(
                'NAC_QUICK_READY_TIMEOUT_S', '1200'))
            t_ready = time.monotonic()
            ready = None
            while proc.poll() is None and time.monotonic() - t_ready < ready_timeout:
                text = read_text(console)
                markers = marker_snapshot(text)
                # Interact once the broker app queue has finished (well before
                # the slow report unit finishes); fall back to report_done for
                # lanes without the broker marker.
                if (markers['master_owner'] and markers['master_hmi']
                        and (markers['broker_done'] or markers['report_done'])):
                    ready = markers
                    break
                time.sleep(1.0)
            if ready is None:
                raise RuntimeError('timed out waiting for stock UI readiness '
                                   f'({ready_timeout:.0f}s)')
            result['ready_at_s'] = round(time.monotonic() - T0, 2)
            result['markers'] = ready
            (pid, argv), = qemu_descendants(proc.pid)
            result['pid'] = pid
            result['drive'] = inspect_rootfs_drive(argv, root)
            if not result['drive']['verified']:
                raise RuntimeError('Snapshot identity not verified')

            # Wait for QMP and capture the initial frame.
            t_qmp = time.monotonic()
            while not sock.exists() and time.monotonic() - t_qmp < 60:
                time.sleep(0.5)
            qmp = Qmp(sock, timeout=30)
            time.sleep(3.0)
            cur = capture_frame(qmp, out / '00-initial')
            result['initial'] = {
                'png': cur.name, 'ppm': cur.with_suffix('.ppm').name,
                **frame_info(cur),
            }

            # --- HOME quick button first: it proves the HMI is interactive and
            # opens the stock carousel before the app keys are exercised. ---
            index = 1
            carousel_png = None
            for attempt in range(1, 4):
                name = f'home-attempt{attempt}'
                home_step, home_png = run_quick_step(
                    qmp, console, out, cur, index=index, name=name,
                    label='HOME', command='home', timeout_s=30.0,
                    accept='carousel', queue=queue, counter=counter)
                add_step(home_step)
                cur = home_png
                index += 1
                if has_six_carousel_tiles(cur):
                    carousel_png = cur
                    break

            # --- Climate quick button -> Climate app ---
            climate_step, climate_png = run_quick_step(
                qmp, console, out, cur, index=index,
                name='climate', label='Climate', command='fmux climate',
                timeout_s=90.0, accept='climate', queue=queue,
                counter=counter)
            add_step(climate_step)
            index += 1
            cur = climate_png
            climate_visible = climate_controls_visible(cur)
            fallback = None
            if not climate_visible and has_six_carousel_tiles(cur):
                # Fallback: tap the Climate tile on the stock carousel.
                tap_stem = out / f'{index:02d}-climate-tile-tap'
                for events in build_click(CAROUSEL_TAP[0], CAROUSEL_TAP[1],
                                          FRAME_SIZE[0], FRAME_SIZE[1]):
                    qmp.send(events)
                    time.sleep(0.1)
                fallback_info, fallback_png = poll_transition(
                    qmp, out, cur, timeout_s=120.0,
                    interval_s=2.0, accept='climate')
                settle_copy(out / '_poll', tap_stem)
                fallback = {
                    'tap_xy': list(CAROUSEL_TAP),
                    'result': fallback_info,
                    'png': tap_stem.with_suffix('.png').name,
                    'ppm': tap_stem.with_suffix('.ppm').name,
                }
                add_step({
                    'kind': 'tap',
                    'name': 'climate-tile-tap',
                    'command': 'tap_climate_tile',
                    'tap_xy': list(CAROUSEL_TAP),
                    'png': tap_stem.with_suffix('.png').name,
                    'ppm': tap_stem.with_suffix('.ppm').name,
                    **fallback_info,
                })
                index += 1
                if fallback_info['climate_controls']:
                    cur = fallback_png
                    climate_visible = True
            result['climate_fallback'] = fallback

            # --- Stateful Climate feedback ---

            ac_verified = False
            if climate_visible:
                before_ac = cur
                ac_on_step, after_on = run_tap_step(
                    qmp, console, out, index=index, name='climate-ac-on',
                    command='tap_ac_on', xy=AC_TAP, base_png=before_ac,
                    timeout_s=8.0, region=AC_REGION)
                index += 1
                ac_off_step, after_off = run_tap_step(
                    qmp, console, out, index=index, name='climate-ac-off',
                    command='tap_ac_off', xy=AC_TAP, base_png=after_on,
                    timeout_s=8.0, region=AC_REGION)
                index += 1
                feedback = climate_ac_feedback(
                    ac_on_step['climate']['orders']
                    + ac_off_step['climate']['orders'],
                    ac_on_step['climate']['statuses']
                    + ac_off_step['climate']['statuses'])
                ac_verified = feedback['verified']
                add_step(ac_on_step)
                add_step(ac_off_step)
                result['climate_feedback'] = feedback
                cur = after_off
                # Best-effort second bottom-bar control (AUTO at 480,675).
                if climate_controls_visible(cur):
                    left_step, after_left = run_tap_step(
                        qmp, console, out, index=index,
                        name='climate-left-control',
                        command='tap_bottom_left_candidate',
                        xy=CLIMATE_LEFT_TAP, base_png=cur, timeout_s=8.0)
                    add_step(left_step)
                    index += 1
                    cur = after_left
            else:
                result['climate_feedback'] = {
                    'verified': False,
                    'reason': 'climate controls not visible',
                }

            # --- Remaining quick buttons ---
            for name, label, command, timeout_s, accept in QUICK_STEPS[1:]:
                if name == 'home':
                    continue
                step, cur_new = run_quick_step(
                    qmp, console, out, cur, index=index, name=name,
                    label=label, command=command, timeout_s=timeout_s,
                    accept=accept, queue=queue, counter=counter)
                add_step(step)
                cur = cur_new
                index += 1

            # A final HOME from the app/loading state proves the counter path
            # still returns to the carousel after the app keys.
            final_home_step, cur = run_quick_step(
                qmp, console, out, cur, index=index, name='home',
                label='HOME', command='home', timeout_s=30.0,
                accept='carousel', queue=queue, counter=counter)
            add_step(final_home_step)

            # Final frame for reference.
            final_png = capture_frame(qmp, out / '99-final')
            result['final'] = {'png': final_png.name,
                               'ppm': final_png.with_suffix('.ppm').name,
                               **frame_info(final_png)}
            result['home_counter'] = counter.read_text().strip()
            result['console_bytes'] = console_size(console)
            result['ok'] = bool(ac_verified)
        finally:
            if qmp is not None:
                qmp.close()
            if proc is not None and proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                except OSError:
                    pass
                try:
                    proc.wait(25)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except OSError:
                        pass
                    proc.wait()
            result['after'] = sha256(root)
            result['sha_match'] = result['before'] == result['after']
            if proc is not None:
                result['cleanup'] = verify_run_cleanup(
                    proc, sock, result if result.get('pid') else None)
            write_summary(out, result)
    print(json.dumps(result, indent=2))
    if not result.get('sha_match') or not \
            result.get('cleanup', {}).get('verified_no_descendants'):
        return 1
    return 0 if result.get('ok') else 1


if __name__ == '__main__':
    raise SystemExit(main())
