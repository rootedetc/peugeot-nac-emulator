#!/usr/bin/env python3
"""Runtime witness for the native savevm/loadvm snapshot lane.

Gate-only tool. Run it exactly like this (the gate env is mandatory; the tool
refuses to start without NAC_QEMU_GATE_HELD=1):

    NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> sh tools/qemu_gate.sh \
        python3 tools/native_snapshot_witness.py --out /tmp/<lane>/snapshot-witness

It drives the three real steps and records only what happened:

1. **save lane** -- `run-native-qemu.sh --stock-ui --headless --savevm DIR`
   boots the shipped stock OS, waits for the readiness marker
   (`NAC_FULLOS_REPORT_DONE` by default), captures pre-save QMP screendumps of
   the LCDIF scanout, and optionally checks for a repaint after a separate
   `--pre-save-click X,Y`. Use a target that leaves the resume click meaningful.
   When enabled, the witness refuses to save if the panel does not react; a lit
   loading dialog alone cannot establish liveness. It then calls
   `tools/native_snapshot.py save DIR/qmp` (HMP `savevm nac-ready`). The launcher
   must exit cleanly and `DIR/<name>.saved` must be a qcow2 carrying `nac-ready`.
2. **resume lane** -- `run-native-qemu.sh --stock-ui --headless --loadvm DIR`
   resumes that state. It records the wall time to the first lit scanout
   frame, the guest console bytes that arrive *after* resume (guest liveness),
   QMP `query-status`, and post-resume frames.
3. **touch** -- a QMP usb-tablet click at a requested target, with the same
   controlled no-click comparison window the P0 witness uses. A persistent
   end-state repaint above the causal floor must survive the final post-click
   frames (`sustained_tail_causal`); a transient or localized reaction is
   recorded as such and fails. The delayed stock Qt transition is measured
   (first_repaint_frame/first_repaint_s) rather than assumed synchronous.
   The HOME-carousel save point auto-closes after 7 s, so the 20 s resume
   liveness wait dismisses it. Before the click window the witness re-opens
   the six-tile popup with a real VUC HOME pulse unless an explicit `--click`
   was given and the carousel is still lit. The default carousel click is
   the Music/Media tile `(565, 120)`; `(1070, 670)` stays the Settings-only
   footer target.

The witness defaults the guest lane to the unified full-app stock UI
(`NAC_STOCK_HMI_APPS=1`, `NAC_STOCK_VCAR=1`, `NAC_GAL2D=1`,
`NAC_STOCK_NSM_ADVANCE=1`, `NAC_STOCK_HOME_SKIP=0`). After
`NAC_FULLOS_REPORT_DONE` it fires a real VUC HOME, waits for a lit six-tile
carousel, and saves that interactive frame. The older Settings-only save
point (`HMI_APPS=0`, `HOME_SKIP=1`) is kept only when the caller sets those
values explicitly. Slot 3 W4c (`/tmp/nac-w4c-snap-slot3`) reached REPORT_DONE
with wayland and display-manager still running, but the scanout stayed
`lit=0` because that lane never mapped GAL2D, never packed WHD art, and
hoped Settings-only would paint. Any explicit host env value overrides the
defaults. When `--pre-save-click` is enabled it first waits (bounded) for a
lit centre surface beyond the always-lit sidebars, then gates on the guest's
own reaction to the click.

The rootfs SHA-256 is recorded before and after both lanes (the SD image is
never written), QEMU is always killed on exit, and the run verifies that no
QEMU process is left behind. Nothing here claims a vehicle or install test:
vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import native_snapshot  # noqa: E402
from native_p0_witness import (  # noqa: E402
    CAUSAL_ANIM_FACTOR, CAUSAL_MIN_PX, Qmp, _find_rootfs_path, build_click,
    build_spawn_env, classify_reaction, diff_pixels, record_hash)
from native_qemu_smoke import ppm_stats  # noqa: E402
from native_vuc_rtp import increment_home_counter, trigger_vuc_home  # noqa: E402
from w91_carousel_probe import (  # noqa: E402
    capture_png, has_six_carousel_tiles, resolve_assets, resolve_vuc_qemu,
    whd_carousel_ready)

DEFAULT_READY = 'NAC_FULLOS_REPORT_DONE'
FRAME_SIZE = (1920, 720)
POST_FRAMES = 10
POST_FRAME_INTERVAL_S = 0.8
SUSTAINED_TAIL_FRAMES = 2
# Default witness lane: unified full-app stock UI. W4c saved a fully black
# scanout on the old Settings-only / HOME_SKIP lane even though REPORT_DONE
# arrived and wayland.service stayed active. HOME carousel is the lit
# interactive frame the all-apps witness already proves on this host.
# Explicit host env overrides. The stock carousel popup auto-closes after
# 7000 ms, so the save settle after HOME stays well below that window.
DEFAULT_LANE_ENV = {
    'NAC_STOCK_HMI_APPS': '1',
    'NAC_STOCK_VCAR': '1',
    'NAC_GAL2D': '1',
    'NAC_GAL2D_STATS': '1',
    'NAC_NATIVE_VUC_SYNC': '1',
    'NAC_STOCK_NSM_ADVANCE': '1',
    'NAC_STOCK_HOME_SKIP': '0',
    'NAC_STOCK_VUC_AUDIO_OFFLINE': '1',
    # Unset keeps the default 100% GAL2D offload path. Connectivity/radio
    # mocks stay opt-in: the caller sets NAC_STOCK_CONNECTIVITY_MOCKS=1 and
    # NAC_STOCK_RADIO_MOCK=1 (the --full-equivalent interactive stack).
    'NAC_STOCK_GAL_LAYER_ALPHA': '0',
}
RADIO_APP_ACTIVE_RE = re.compile(
    r'NAC_FULLOS_RADIO_APP unit=ovip-sys-radio-app\.service active=(\S+)')
RADIO_APP_PROP_RE = re.compile(
    r'NAC_FULLOS_RADIO_APP prop=ActiveState value=(\S+)')
GAL2D_STATS_RE = re.compile(
    r'NAC_GAL2D_STATS hit=(\d+) copy=(\d+) blend=(\d+) sw=(\d+) '
    r'premult=(\d+) format-conv=(\d+) scale=(\d+) overlap=(\d+) '
    r'gva-miss=(\d+) status-err=(\d+) dst-miss=(\d+) mmio-absent=(\d+) '
    r'mmio-cache-skip=(\d+)'
    r'(?: format-copy=(?P<format_copy>\d+)'
    r' format-composite=(?P<format_composite>\d+))?')
CAROUSEL_SAVE_SETTLE_S = 1.5
CAROUSEL_WAIT_S = 25.0
# Stock MenuPopup_GeneralMenuLogic auto-closes after 7000 ms. The resume
# liveness window is 20 s, so a carousel saved open is gone before the click.
STOCK_CAROUSEL_AUTO_CLOSE_S = 7.0
CAROUSEL_REOPEN_ATTEMPTS = 3
# Settings-only footer target used by the historical HOME_SKIP=1 lane.
DEFAULT_CLICK = '1070,670'
# Music/Media carousel tile from tools/native_all_apps_witness.py TILES.
# Wave 6 Slot 3 resume-rehome-carousel.png: (565, 120) sits in the filled
# Music tile (21x21 neighbourhood fully lit). Climate (565, 600) and Phone
# (1355, 120) catalog centres fall on black fill between label and icon on
# that re-opened frame; (1070, 670) is empty margin below the last lit row.
DEFAULT_CAROUSEL_CLICK = '565,120'
# Wait for the centre UI (a shipped app screen, not just the always-lit
# sidebars) before sampling/clicking the save point.
UI_CENTER_MIN_PX = 300  # centre_px() samples a 4x4 grid (~16x fewer px)
UI_READY_MAX_S = 300
PRE_SAVE_FINAL_SETTLE_S = 2.0
GUEST_UPTIME_RE = re.compile(r'NAC_STOCK_FB t=([0-9.]+)')
MT_EMIT_RE = re.compile(r'NAC_MT_TOUCH_EMIT (press|release)')
# The generated LCDIF sits at the unmodelled IPU1 address (fsl-imx6.c).
LCDIF_BASE = 0x02400000
HMP_WORD_RE = re.compile(r'0x([0-9a-fA-F]{8})')
# Console lines that mean the guest stopped making progress after a resume.
FAILURE_TOKENS = ('Kernel panic', 'Unable to mount root fs',
                  'NAC_FULLOS_RESCUE_SHELL', 'NAC_FULLOS_STAGE_FAIL',
                  'NAC_STOCK_SETTINGS=start_failed',
                  'NAC_STOCK_SETTINGS=missing_hmi',
                  'NAC_FULLOS_BROKER_MASTER owner=0',
                  'NAC_FULLOS_BROKER_HMI hmi=0')


def require_gate():
    if os.environ.get('NAC_QEMU_GATE_HELD') != '1':
        sys.exit('native_snapshot_witness: run me through tools/qemu_gate.sh '
                 '(NAC_QEMU_GATE_HELD=1 is mandatory)')


def console_text(path):
    try:
        return Path(path).read_bytes().decode('utf-8', 'replace')
    except OSError:
        return ''


def wait_for_marker(console, marker, proc, budget):
    """Wait for one guest marker line; return (seen, seconds, stage)."""
    start = time.monotonic()
    while time.monotonic() - start < budget:
        text = console_text(console)
        if marker in text:
            return True, round(time.monotonic() - start, 1), marker
        for token in FAILURE_TOKENS:
            if token in text:
                return False, round(time.monotonic() - start, 1), token
        if proc.poll() is not None:
            return False, round(time.monotonic() - start, 1), 'launcher-exited'
        time.sleep(2)
    return False, round(time.monotonic() - start, 1), 'timeout'


def parse_panel_click(value):
    """Parse an 'X,Y' panel-pixel click; ValueError if malformed or off-panel.

    Both --click and --pre-save-click go through this: previously --click
    was unpacked inline with no range check, so '99999,99999' silently
    clamped to a corner tap in build_click/to_abs instead of failing fast.
    """
    parts = str(value).split(',')
    if len(parts) != 2:
        raise ValueError(f'expected X,Y in panel pixels (got {value!r})')
    try:
        x, y = int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(
            f'expected X,Y in panel pixels (got {value!r})') from None
    if not (0 <= x < FRAME_SIZE[0] and 0 <= y < FRAME_SIZE[1]):
        raise ValueError(
            f'click {value!r} falls outside the panel '
            f'{FRAME_SIZE[0]}x{FRAME_SIZE[1]}')
    return x, y


def wait_for_qmp(path, proc, budget=60):
    start = time.monotonic()
    while time.monotonic() - start < budget:
        if Path(path).exists():
            try:
                # 120 s matches native_snapshot.save's own owned-client
                # timeout: the HMP savevm reply only returns once migration
                # completes, and a slow host must not abort the save at 30 s.
                return Qmp(path, timeout=120), round(time.monotonic() - start, 1)
            except OSError:
                pass
        if proc.poll() is not None:
            raise RuntimeError('launcher exited before the QMP socket appeared')
        time.sleep(0.5)
    raise RuntimeError(f'no QMP socket at {path} after {budget}s')


def frame(qmp, path, tag):
    reply = qmp.screendump(path)
    if 'error' in reply:
        return {'tag': tag, 'error': reply['error'], 'path': str(path)}
    data = path.read_bytes()
    w, h, lit = ppm_stats(data)
    return {'tag': tag, 'path': str(path), 'w': w, 'h': h, 'lit': lit,
            'ppm_bytes': len(data)}


def guest_uptime(text):
    """Guest-side sample times of the stock display watcher.

    The guest's own monotonic seconds are the cheapest honest proof that the
    migrated VM state (not a fresh boot) is running: after a resume they must
    continue from the saved value instead of restarting at 0.
    """
    values = [float(v) for v in GUEST_UPTIME_RE.findall(text)]
    return values


def input_delivery(text):
    """Guest-side evidence that injected pointer events reached the kernel."""
    return {'mt_touch_emit': len(MT_EMIT_RE.findall(text)),
            'press': text.count('NAC_MT_TOUCH_EMIT press'),
            'release': text.count('NAC_MT_TOUCH_EMIT release')}


def hmp(qmp, line):
    """One HMP command through QMP; the monitor text comes back as a string."""
    reply = qmp.cmd({'execute': 'human-monitor-command',
                     'arguments': {'command-line': line}})
    return reply.get('return', '')


def read_words(qmp, addr, count):
    """Read `count` 32-bit words at a physical address (RAM or MMIO).

    HMP `xp` prints "<16-hex-digit address>: 0xWORD ...", so the address token
    carries no 0x prefix and only the data words match HMP_WORD_RE.
    """
    text = hmp(qmp, f'xp /{count}wx 0x{addr:x}')
    return [int(v, 16) for v in HMP_WORD_RE.findall(text)]


# Register windows the model decodes as (offset & ~0xf) >> 4, so read each
# register at its own aligned address instead of a linear word sweep.
LCDIF_REG = {'ctrl': 0x00, 'ctrl1': 0x10, 'transfer_count': 0x30,
             'cur_buf': 0x40, 'next_buf': 0x50, 'as_next_buf': 0x230}


def lcdif_regs_raw(qmp):
    return {name: hmp(qmp, f'xp /1wx 0x{LCDIF_BASE + off:x}')
            for name, off in LCDIF_REG.items()}


def lcdif_state(qmp):
    """The scanout controller's own idea of what it is displaying."""
    out = {}
    for name, off in LCDIF_REG.items():
        words = read_words(qmp, LCDIF_BASE + off, 1)
        if not words:
            return {'error': 'LCDIF register ' + name + ' unreadable'}
        out[name] = words[0]
    out['running'] = bool(out['ctrl'] & 1)
    return out


def fb_pixels(qmp, base, x, y, width=1920):
    """Guest-RAM pixels around a target: did the guest actually render?

    Comparing guest RAM with the QMP scanout separates "the guest never
    repainted" from "QEMU stopped scanning out". Neither is assumed.
    """
    if not base:
        return {'error': 'no frame buffer address'}
    addr = base + (y * width + x) * 4
    words = read_words(qmp, addr, 8)
    return {'base': base, 'addr': addr, 'words': words}


def ppm_rgb(path):
    """P6 PPM -> (w, h, list of (r,g,b))."""
    data = Path(path).read_bytes()
    parts = data.split(b'\n', 3)
    if len(parts) < 4 or parts[0] != b'P6':
        raise ValueError('not a P6 PPM')
    w, h = (int(v) for v in parts[1].split())
    body = parts[3]
    return w, h, [tuple(body[i:i + 3]) for i in range(0, w * h * 3, 3)]


def fb_dump(qmp, base, size, path):
    """pmemsave the guest frame buffer: exactly the pixels the guest wrote."""
    reply = qmp.cmd({'execute': 'pmemsave',
                     'arguments': {'val': base, 'size': size,
                                   'filename': str(path)}})
    if 'error' in reply:
        return None
    return Path(path).read_bytes()


def fb_compare(ppm_path, raw, w, h):
    """How much of the guest frame buffer matches the scanout on a grid.

    The guest buffer is 32bpp with the alpha byte high in the word; a scanout
    that matches means QEMU is showing what the guest rendered. A low ratio is
    reported as an unknown format, never as a pass or a failure.
    """
    _w, _h, pixels = ppm_rgb(ppm_path)
    step = max(1, min(w, h) // 36)
    same = total = 0
    for y in range(0, h, step):
        for x in range(0, w, step):
            off = (y * w + x) * 4
            if off + 4 > len(raw):
                continue
            b, g, r = raw[off], raw[off + 1], raw[off + 2]
            total += 1
            if (r, g, b) == pixels[y * w + x]:
                same += 1
    return {'samples': total, 'matching': same,
            'ratio': round(same / total, 3) if total else None}


def fb_lit(raw):
    """Non-black 32bpp pixels in a guest frame buffer dump."""
    lit = 0
    for off in range(0, len(raw) - 3, 4):
        if raw[off] or raw[off + 1] or raw[off + 2]:
            lit += 1
    return lit


def probe_stalled_display(qmp, directory, tag):
    """Sample both sides of LCDIF when startup never reaches the click probe."""
    path = Path(directory) / f'{tag}-stalled.ppm'
    evidence = {}
    try:
        evidence['scanout'] = frame(qmp, path, tag + '-stalled')
        state = lcdif_state(qmp)
        evidence['lcdif'] = state
        w, h = FRAME_SIZE
        base = state.get('cur_buf')
        if not base or state.get('transfer_count') != (h << 16 | w):
            return evidence
        raw = fb_dump(qmp, base, w * h * 4, path.with_suffix('.bin'))
        if raw is None or len(raw) != w * h * 4:
            evidence['error'] = 'missing or incomplete LCDIF buffer'
        else:
            evidence['guest_lit_px'] = fb_lit(raw)
            evidence['cur_buf_after'] = lcdif_state(qmp).get('cur_buf')
    except (OSError, EOFError, ValueError) as exc:
        evidence['error'] = str(exc)
    return evidence


def lit_and_sized(rec):
    return (rec.get('w'), rec.get('h')) == FRAME_SIZE and rec.get('lit', 0) > 0


def scanout_reacted(post_px, anim_floor_px):
    """Did the panel react to a click at all?

    A real stock tap need not paint from the first post-click frame: the W70
    "Profile 2" tap painted 0 / 34144 / 61221 px and then settled, and the
    resumed Settings screen repainted ~4 s after the click. For the *pre-save*
    probe the only question is whether the guest's HMI is live at the moment
    the snapshot is taken, so any single visible repaint above the no-click
    floor counts. A panel that ignores the click is a guest that is still
    loading, blanked or dead (both observed on this lane), and saving it cannot
    tell a resume defect apart from the lane's own state.
    """
    return bool(post_px) and max(post_px) > max(
        CAUSAL_MIN_PX, CAUSAL_ANIM_FACTOR * max(0, anim_floor_px or 0))


def sustained_tail_causal(post_click_px, anim_floor_px,
                          tail_frames=SUSTAINED_TAIL_FRAMES):
    """Pure: did a visible click-caused repaint persist at the end of the window?

    The P0 witness requires the change from the first post-click frame. A
    stock Settings screen can take several seconds to transition after a tap
    (the 2026-12-22 slot-1 resume repainted at post-5 and stayed changed), so
    the snapshot witness checks the final `tail_frames` samples instead. A
    one-frame transient that reverts still fails.
    """
    if len(post_click_px) < tail_frames:
        return False
    floor = max(CAUSAL_MIN_PX, CAUSAL_ANIM_FACTOR * max(0, anim_floor_px or 0))
    return all(px > floor for px in post_click_px[-tail_frames:])


def apply_lane_defaults(env):
    """Fill the unified full-app lane defaults without overriding env."""
    out = dict(env)
    applied = {}
    for key, value in DEFAULT_LANE_ENV.items():
        if not out.get(key):
            out[key] = value
            applied[key] = value
    return out, applied


def flag01(env, key, default='0'):
    """Return '0' or '1' for an opt-in env flag; anything else fails closed."""
    value = env.get(key)
    if value in (None, ''):
        return default
    if value in ('0', '1'):
        return value
    raise ValueError('%s must be 0 or 1 (got %r)' % (key, value))


def _argv_has(argv, flag):
    for item in argv or ():
        if item == flag or str(item).startswith(flag + '='):
            return True
    return False


def _argv_value(argv, flag):
    args = list(argv or ())
    for index, item in enumerate(args):
        if item == flag and index + 1 < len(args):
            return args[index + 1]
        prefix = flag + '='
        if str(item).startswith(prefix):
            return str(item)[len(prefix):]
    return None


def lane_topology(env, launcher_args=None):
    """Exact full-stack topology the snapshot manifest must record.

    The launcher writes the same keys on macOS and Linux from its resolved
    --full/--usb-mp3/--nav-map/--audio-live/--radio-mock flags. The witness
    records that set too, so savevm metadata stays comparable across hosts.
    """
    args = list(launcher_args or ())
    radio = flag01(env, 'NAC_STOCK_RADIO_MOCK', '0')
    connectivity = flag01(env, 'NAC_STOCK_CONNECTIVITY_MOCKS', '0')
    if _argv_has(args, '--full') or _argv_has(args, '--radio-mock'):
        radio = '1'
    if _argv_has(args, '--full') or _argv_has(args, '--connectivity-mocks'):
        connectivity = '1'
    usb_mp3 = '1' if _argv_has(args, '--usb-mp3') else '0'
    nav_map = '1' if (
        _argv_has(args, '--nav-map') or env.get('NAC_NAV_MAP_IMG')) else '0'
    audio_serial = (
        _argv_has(args, '--audio-serial')
        or env.get('NAC_AUDIO_SERIAL') == '1')
    audio_live = '1' if (
        _argv_has(args, '--audio-live') or audio_serial) else '0'
    if audio_serial:
        audio_device = 'serial'
    elif audio_live == '1':
        audio_device = 'usb'
    else:
        audio_device = 'none'
    mem = _argv_value(args, '--mem') or env.get('NAC_RT_MEM') or '2G'
    smp = env.get('NAC_RT_SMP') or '4'
    return {
        'gal2d': flag01(env, 'NAC_GAL2D', '1'),
        'audio_live': audio_live,
        'audio_device': audio_device,
        'nav_map': nav_map,
        'usb_mp3': usb_mp3,
        'radio_mock': radio,
        'connectivity_mocks': connectivity,
        'gal_layer_alpha': flag01(env, 'NAC_STOCK_GAL_LAYER_ALPHA', '0'),
        'mem': str(mem),
        'smp': str(smp),
    }


def parse_radio_app(console_text):
    """Last RadioApp ActiveState from the stock report markers."""
    text = console_text or ''
    active = None
    for match in RADIO_APP_ACTIVE_RE.finditer(text):
        active = match.group(1)
    prop = None
    for match in RADIO_APP_PROP_RE.finditer(text):
        prop = match.group(1)
    if active is None and prop is None:
        return None
    return {
        'unit': 'ovip-sys-radio-app.service',
        'active': active,
        'ActiveState': prop or active,
    }


def parse_gal2d_stats(console_text):
    """Last NAC_GAL2D_STATS sample plus hardware-offload percent."""
    last = None
    for match in GAL2D_STATS_RE.finditer(console_text or ''):
        last = {
            'hit': int(match.group(1)),
            'copy': int(match.group(2)),
            'blend': int(match.group(3)),
            'sw': int(match.group(4)),
            'premult': int(match.group(5)),
            'format_conv': int(match.group(6)),
            'scale': int(match.group(7)),
            'overlap': int(match.group(8)),
            'gva_miss': int(match.group(9)),
            'status_err': int(match.group(10)),
            'dst_miss': int(match.group(11)),
            'mmio_absent': int(match.group(12)),
            'mmio_cache_skip': int(match.group(13)),
            'line': match.group(0),
        }
        last.update({key: int(value) for key, value in match.groupdict().items()
                     if value is not None})
    if last is None:
        return None
    total = last['hit'] + last['sw']
    last['hardware_offload_pct'] = (
        round(100.0 * last['hit'] / total, 2) if total else None)
    return last


def snapshot_topology_record(directory):
    """Read snapshot.json topology; None when the manifest is absent."""
    try:
        manifest = native_snapshot.read_manifest(directory)
    except native_snapshot.SnapshotError:
        return {'error': 'corrupt snapshot.json'}
    if not manifest:
        return None
    nested = manifest.get('topology') if isinstance(manifest.get('topology'), dict) else {}
    recorded = {}
    for key in native_snapshot.TOPOLOGY_KEYS:
        if key in nested:
            recorded[key] = str(nested[key])
        elif key in manifest:
            recorded[key] = str(manifest[key])
    return {
        'schema': manifest.get('schema'),
        'state': manifest.get('state'),
        'topology': recorded,
        'radio_mock': recorded.get('radio_mock', manifest.get('radio_mock')),
        'connectivity_mocks': recorded.get(
            'connectivity_mocks', manifest.get('connectivity_mocks')),
        'gal_layer_alpha': recorded.get(
            'gal_layer_alpha', manifest.get('gal_layer_alpha')),
        'gal2d': recorded.get('gal2d', manifest.get('gal2d')),
        'usb_mp3': recorded.get('usb_mp3', manifest.get('usb_mp3')),
        'nav_map': recorded.get('nav_map', manifest.get('nav_map')),
        'audio_live': recorded.get('audio_live', manifest.get('audio_live')),
        'audio_device': recorded.get(
            'audio_device', manifest.get('audio_device')),
        'mem': recorded.get('mem', manifest.get('mem')),
        'smp': recorded.get('smp', manifest.get('smp')),
        'host_os': manifest.get('host_os'),
        'host_arch': manifest.get('host_arch'),
        'vehicle_tested': manifest.get('vehicle_tested'),
        'installable': manifest.get('installable'),
        'installability_verified': manifest.get('installability_verified'),
    }


def build_snapshot_env(base_env, *, assets, qemu, home_trigger, qmp_path=None):
    """Env for the gated snapshot launcher (pure)."""
    env = build_spawn_env(base_env, qmp_path)
    env, _applied = apply_lane_defaults(env)
    env['NAC_ASSETS'] = str(Path(assets).absolute())
    env['NAC_VUC_QEMU'] = str(Path(qemu).absolute())
    env['NAC_QEMU'] = env['NAC_VUC_QEMU']
    env['NAC_NATIVE_DISPLAY'] = 'none'
    env['NAC_NATIVE_VUC_SYNC'] = env.get('NAC_NATIVE_VUC_SYNC') or '1'
    env['NAC_VUC_HOME_TRIGGER_PATH'] = str(Path(home_trigger).absolute())
    env.setdefault('NAC_RT_STREAM_PARK', '0')
    env.setdefault('NAC_TCG_WAYLAND_GRACE', '1')
    env.setdefault('NAC_RT_SMP', '4')
    if env.get('NAC_STOCK_INITRD'):
        env['NAC_STOCK_INITRD'] = str(Path(env['NAC_STOCK_INITRD']).absolute())
    return env


def home_carousel_save_point(env):
    """True when the save point is the HOME carousel rather than Settings-only."""
    return env.get('NAC_STOCK_HOME_SKIP') != '1'


def click_flag_explicit(argv):
    """True when the caller passed --click rather than taking the default."""
    return _argv_has(argv, '--click')


def default_click_for_lane(env):
    """Lane default click: Music tile on the HOME carousel, else Settings footer."""
    if home_carousel_save_point(env):
        return DEFAULT_CAROUSEL_CLICK
    return DEFAULT_CLICK


def resolve_click(env, click_value=None):
    """Return (x, y) for --click, or the lane default when the flag is omitted."""
    if click_value is None:
        click_value = default_click_for_lane(env)
    return parse_panel_click(click_value)


def should_reopen_carousel_before_click(env, *, click_explicit, carousel_lit):
    """Re-HOME before the click window when the carousel save point needs it.

    The default carousel click is the Music tile (565, 120). After the 20 s
    liveness wait the stock 7 s popup timer has already dismissed the six
    tiles, so that click would miss the carousel. An explicit --click keeps
    the caller's target, but a dismissed carousel still has to be restored
    before a default-lane comparison can be judged.
    """
    if not home_carousel_save_point(env):
        return False
    if not click_explicit:
        return True
    return not carousel_lit


def carousel_scanout_lit(qmp, png_path):
    """True when the current QMP scanout is a six-tile HOME carousel."""
    png_path = Path(png_path)
    try:
        capture_png(qmp, png_path)
        return bool(has_six_carousel_tiles(png_path))
    except (OSError, RuntimeError, ValueError):
        return False


def reopen_home_carousel(qmp, env, proc, frames_dir, tag,
                         attempts=CAROUSEL_REOPEN_ATTEMPTS):
    """Pulse VUC HOME until the six-tile carousel is lit again.

    loadvm restores vuc_home_seen, and a resume-only run rewrites the trigger
    file to 0, so the first increment may not exceed the restored count. Retry
    the real HOME pulse rather than assuming one bump is enough.
    """
    trigger = env.get('NAC_VUC_HOME_TRIGGER_PATH')
    info = {'attempts': [], 'ok': False}
    if not trigger:
        info['error'] = 'missing NAC_VUC_HOME_TRIGGER_PATH'
        return False, info
    png_path = Path(frames_dir) / f'{tag}-rehome-carousel.png'
    for _ in range(max(1, int(attempts))):
        seq = increment_home_counter(trigger)
        ok, wait_info = wait_for_lit_carousel(qmp, png_path, proc)
        attempt = {'seq': seq, 'ok': ok}
        attempt.update(wait_info)
        info['attempts'].append(attempt)
        info.update(wait_info)
        info['home_seq'] = seq
        if ok:
            info['ok'] = True
            return True, info
        if proc.poll() is not None:
            info['error'] = 'launcher-exited'
            break
    return False, info


def wait_for_lit_carousel(qmp, png_path, proc, budget=CAROUSEL_WAIT_S):
    """Poll QMP until the scanout is a lit 1920x720 six-tile carousel."""
    start = time.monotonic()
    last = {'lit': 0, 'six_tiles': False}
    png_path = Path(png_path)
    while time.monotonic() - start < budget:
        try:
            capture_png(qmp, png_path)
            six = has_six_carousel_tiles(png_path)
        except (OSError, RuntimeError, ValueError):
            last = {'lit': 0, 'six_tiles': False, 'error': 'screendump'}
        else:
            last = {
                'path': str(png_path),
                'six_tiles': six,
                'lit': 1 if six else 0,
                'wait_s': round(time.monotonic() - start, 2),
            }
            if six:
                return True, last
        if proc.poll() is not None:
            last['error'] = 'launcher-exited'
            break
        time.sleep(0.5)
    last['wait_s'] = round(time.monotonic() - start, 2)
    return False, last


def center_lit_px(path):
    """Sampled non-black pixels in the 1280x720 centre of a P6 PPM.

    The stock sidebars always light the outer 320 px columns, so total lit
    pixels cannot distinguish a rendered app screen from sidebars-only. A 4x4
    grid keeps the poll cheap on contended hosts; counts are ~1/16 of real.
    """
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    parts = data.split(b'\n', 3)
    if len(parts) < 4 or parts[0] != b'P6':
        return None
    try:
        w, h = (int(v) for v in parts[1].split())
    except ValueError:
        return None
    if (w, h) != FRAME_SIZE:
        return None
    body = parts[3]
    stride = w * 3
    count = 0
    for y in range(0, h, 4):
        row = body[y * stride + 320 * 3:y * stride + 1600 * 3]
        for i in range(0, len(row), 12):
            if row[i] or row[i + 1] or row[i + 2]:
                count += 1
    return count


def spawn_lane(console_path, env, extra):
    """Start the launcher in its own session, serial console to a file."""
    log = Path(console_path).open('wb')
    argv = [str(ROOT / 'run-native-qemu.sh'), '--stock-ui', '--headless']
    argv += extra
    proc = subprocess.Popen(argv, cwd=str(ROOT), stdout=log, stderr=log,
                            stdin=subprocess.DEVNULL, env=env,
                            start_new_session=True)
    return proc, log


def stop(proc, log):
    cleanup = {'sigterm_sent': False, 'sigkill_sent': False}
    try:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            cleanup['sigterm_sent'] = True
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                cleanup['sigkill_sent'] = True
                proc.wait(10)
    except ProcessLookupError:
        pass
    log.close()
    return cleanup


def saved_artifacts(directory):
    """The qcow2 pair the save lane must leave behind."""
    out = {}
    for name in ('root', 'vuc'):
        disk = directory / f'{name}.saved'
        if not disk.exists():
            out[name] = {'present': False}
            continue
        info = subprocess.run(['qemu-img', 'info', '--output=json', str(disk)],
                              capture_output=True, text=True)
        entry = {'present': True, 'bytes': disk.stat().st_size}
        if info.returncode == 0:
            try:
                parsed = json.loads(info.stdout)
            except json.JSONDecodeError:
                parsed = {}
            entry['format'] = parsed.get('format')
            entry['snapshots'] = [s.get('name')
                                  for s in parsed.get('snapshots', [])]
        else:
            entry['error'] = info.stderr.strip()
        out[name] = entry
    return out


def save_lane(directory, env, out, ready, budget, frames_dir, lane, settle,
              pre_save_click=None, probe_fb=False):
    """Boot, wait for ready, screendump, prove the UI is live, save, verify."""
    result = {'phase': 'save-boot', 'lane_args': lane}
    console = Path(out) / 'save-console.log'
    proc, log = spawn_lane(console, env, lane + ['--savevm', str(directory)])
    qmp = None
    t0 = time.monotonic()
    try:
        seen, wait_s, stage = wait_for_marker(console, ready, proc, budget)
        result.update(ready_seen=seen, ready_wait_s=wait_s, ready_stage=stage,
                      boot_wall_s=round(time.monotonic() - t0, 1))
        if not seen:
            return result, 'save lane never reached ' + stage
        qmp, qmp_s = wait_for_qmp(directory / 'qmp', proc)
        result['qmp_wait_s'] = qmp_s
        if home_carousel_save_point(env):
            trigger = env.get('NAC_VUC_HOME_TRIGGER_PATH')
            if not trigger:
                return result, 'HOME carousel save point needs NAC_VUC_HOME_TRIGGER_PATH'
            ready_text = console_text(console)
            result['whd_carousel_ready'] = whd_carousel_ready(ready_text)
            trigger_vuc_home(trigger, 1)
            carousel_png = Path(frames_dir) / 'save-home-carousel.png'
            carousel_ok, carousel_info = wait_for_lit_carousel(
                qmp, carousel_png, proc)
            result['home_carousel'] = carousel_info
            if not carousel_ok:
                return result, 'HOME carousel save point never reached a lit six-tile frame'
            settle = min(float(settle), CAROUSEL_SAVE_SETTLE_S)
        save_settle = float(settle)
        if pre_save_click is not None:
            # In the default Settings-only lane a prestart failure can never
            # produce an interactive screen; fail fast instead of burning the
            # centre wait.
            ready_text = console_text(console)
            if (env.get('NAC_STOCK_SETTINGS_START') == '1' and
                    env.get('NAC_STOCK_HMI_APPS') == '0' and
                    any(t in ready_text for t in (
                        'NAC_STOCK_SETTINGS=unresponsive_hmi',
                        'NAC_STOCK_SETTINGS=start_failed',
                        'NAC_STOCK_SETTINGS=missing_hmi',
                        'NAC_STOCK_SETTINGS=queued owner=0'))):
                return result, 'Settings prestart failed in the save lane'
            # Sidebars alone are lit even when no app screen is shown. Wait
            # for a centre app surface before choosing the save point; bounded
            # so a genuinely black-centre lane still records its evidence.
            result['phase'] = 'save-ui-ready'
            ui_tmp = Path(frames_dir) / 'save-ui-wait.ppm'
            ui_start = time.monotonic()
            ui_center = None
            while time.monotonic() - ui_start < UI_READY_MAX_S:
                rec = frame(qmp, ui_tmp, 'save-ui-wait')
                if rec.get('w') == FRAME_SIZE[0] and rec.get('h') == FRAME_SIZE[1]:
                    ui_center = center_lit_px(ui_tmp)
                    if lit_and_sized(rec) and (ui_center or 0) >= UI_CENTER_MIN_PX:
                        break
                if proc.poll() is not None:
                    break
                time.sleep(2)
            result['ui_center_lit_px'] = ui_center
            result['ui_ready_wait_s'] = round(time.monotonic() - ui_start, 1)
            if ui_tmp.exists():
                ui_tmp.unlink()
            result['phase'] = 'save-boot'
        time.sleep(save_settle)
        pre = [frame(qmp, Path(frames_dir) / f'save-pre-{i}.ppm',
                     f'save-pre-{i}') for i in (1, 2, 3)]
        result['pre_save_frames'] = pre
        result['guest_uptime_s'] = guest_uptime(console_text(console))
        if not any(lit_and_sized(f) for f in pre):
            if probe_fb and proc.poll() is None:
                result['stalled_display'] = probe_stalled_display(
                    qmp, frames_dir, 'save')
            return result, 'no lit 1920x720 scanout before save'
        if pre_save_click is not None:
            # A lit frame is not a live UI: this lane's Settings module spends
            # minutes on a LOADING dialog and later blanks the panel, and an
            # ignored click looks exactly like a "post-resume stall". Only the
            # guest's own reaction proves the HMI is up at the save point.
            result['phase'] = 'save-liveness'
            time.sleep(3)
            gap = frame(qmp, Path(frames_dir) / 'save-pre-gap.ppm',
                        'save-pre-gap')
            if not lit_and_sized(pre[-1]) or not lit_and_sized(gap):
                return result, 'no lit baseline for the pre-save click'
            anim_floor = diff_pixels(pre[-1]['path'], gap['path'])
            w, h = FRAME_SIZE
            x, y = pre_save_click
            for batch in build_click(x, y, w, h):
                reply = qmp.send(batch)
                if 'error' in reply:
                    return result, ('pre-save input-send-event rejected: '
                                    + str(reply))
                time.sleep(0.05)
            probe = []
            for i in range(1, 5):
                time.sleep(0.8)
                probe.append(frame(qmp, Path(frames_dir) / f'save-probe-{i}.ppm',
                                   f'save-probe-{i}'))
            px = [diff_pixels(gap['path'], p['path']) for p in probe
                  if lit_and_sized(p)]
            pre_save_touch_result = {
                'target_px': [x, y], 'anim_floor_px': anim_floor,
                'post_click_px': px,
                'reacted': scanout_reacted(px, anim_floor),
            }
            result['pre_save_click'] = pre_save_touch_result
            if not pre_save_touch_result['reacted']:
                if probe_fb and proc.poll() is None:
                    result['display_probe'] = probe_stalled_display(
                        qmp, frames_dir, 'save')
                return result, ('pre-save scanout ignored the click (guest UI '
                                'is loading/blank, not live); refusing to save '
                                'a state whose resume could not be judged')
            if not lit_and_sized(probe[-1]):
                return result, 'scanout went dark after the pre-save click'
            result['pre_save_frames'].extend(probe)
            # Let the tap transition settle and keep that final frame as the
            # pre-save scanout the resume first frame must match.
            time.sleep(PRE_SAVE_FINAL_SETTLE_S)
            final = frame(qmp, Path(frames_dir) / 'save-pre-final.ppm',
                          'save-pre-final')
            if not lit_and_sized(final):
                return result, 'scanout went dark after the pre-save settle'
            result['pre_save_frames'].append(final)
        result['phase'] = 'save-request'
        save_t0 = time.monotonic()
        native_snapshot.save(directory / 'qmp', client=qmp,
                             topology=lane_topology(env, lane))
        result['save_call_s'] = round(time.monotonic() - save_t0, 1)
        try:
            proc.wait(120)
        except subprocess.TimeoutExpired:
            return result, 'launcher did not exit after savevm/quit'
        result['launcher_returncode'] = proc.returncode
        result['artifacts'] = saved_artifacts(directory)
        if result['launcher_returncode'] != 0:
            return result, 'save launcher exit ' + str(proc.returncode)
        if not all(a.get('snapshots') == ['nac-ready']
                   for a in result['artifacts'].values() if a.get('present')):
            return result, 'nac-ready snapshot missing from the saved qcow2'
        return result, None
    finally:
        if qmp is not None:
            qmp.close()
        result['cleanup'] = stop(proc, log)


OBSERVE_MODES = {
    # mode -> (result phase, console name, extra launcher argv, QMP path owner)
    'resume': ('resume-boot', 'resume-console.log', '--loadvm'),
    'control': ('control-boot', 'control-console.log', None),
}


def resume_lane(directory, env, out, ready, budget, frames_dir, click, lane,
                settle, mode='resume', qmp_path=None, probe_fb=False,
                click_explicit=False):
    """Observe a lane and prove liveness, frames and touch.

    mode='resume' resumes the saved state (`--loadvm DIR`); mode='control'
    boots the identical configuration cold, so a click that fails after a
    resume can be attributed to the snapshot instead of to the stock lane.
    """
    phase, console_name, flag = OBSERVE_MODES[mode]
    tag = mode
    result = {'phase': phase, 'lane_args': lane, 'mode': mode}
    console = Path(out) / console_name
    t0 = time.monotonic()
    extra = lane + (['--loadvm', str(directory)] if flag else ['--cold-boot'])
    if qmp_path is None:
        qmp_path = directory / 'qmp'
    if not flag:
        env = dict(env, NAC_NATIVE_QMP=str(qmp_path))
    result['qmp'] = str(qmp_path)
    proc, log = spawn_lane(console, env, extra)
    qmp = None
    try:
        qmp, qmp_s = wait_for_qmp(qmp_path, proc)
        result['qmp_wait_s'] = qmp_s
        if mode == 'control':
            # Compare like with like: the cold lane waits for the SAME guest
            # readiness marker the snapshot was taken at, not for the first
            # lit scanout (a splash would pass that but not be the stock UI).
            seen, wait_s, stage = wait_for_marker(console, ready, proc, budget)
            result.update(ready_seen=seen, ready_wait_s=wait_s,
                          ready_stage=stage)
            if not seen:
                if probe_fb and proc.poll() is None:
                    result['stalled_display'] = probe_stalled_display(
                        qmp, frames_dir, tag)
                return result, 'control lane never reached ' + stage
        first = None
        while time.monotonic() - t0 < budget:
            rec = frame(qmp, Path(frames_dir) / f'{tag}-first.ppm',
                        f'{tag}-first')
            if lit_and_sized(rec):
                first = rec
                break
            if proc.poll() is not None:
                break
            time.sleep(1)
        if first is None:
            if probe_fb and proc.poll() is None:
                result['stalled_display'] = probe_stalled_display(
                    qmp, frames_dir, tag)
            return result, 'no lit 1920x720 scanout in the ' + mode + ' lane'
        result['first_lit_frame_s'] = round(time.monotonic() - t0, 1)
        result['first_frame'] = first
        time.sleep(settle)
        result['query_status'] = qmp.cmd({'execute': 'query-status'})
        boot_text = console_text(console)
        result['console_bytes_at_first_frame'] = len(boot_text)
        # Liveness over a real window: the guest must keep producing console
        # output and advance its own clock, not merely answer QMP.
        watch = min(budget, 20)
        n0 = len(boot_text)
        u0 = guest_uptime(boot_text)
        time.sleep(watch)
        grown_text = console_text(console)
        u1 = guest_uptime(grown_text)
        result['liveness_window_s'] = watch
        result['console_bytes_after_window'] = len(grown_text)
        result['console_growth_bytes'] = len(grown_text) - n0
        result['console_grew'] = result['console_growth_bytes'] > 0
        result['guest_uptime_samples'] = len(u1)
        result['guest_uptime_s'] = u1[-1] if u1 else None
        result['guest_uptime_advanced'] = bool(u1 and u0 and u1[-1] > u0[-1])
        result['guest_marker_seen'] = ready in grown_text
        result['failed_tokens'] = [t for t in FAILURE_TOKENS if t in grown_text]
        if not result['console_grew'] or result['failed_tokens']:
            return result, 'guest did not keep running in the ' + mode + ' lane'
        # The stock display watcher prints a bounded sample count per boot, so
        # a stopped sample series is not a stall; console growth is the gate and
        # clock progression is recorded as a diagnostic.
        if len(u1) < 2:
            return result, 'no guest clock samples in the ' + mode + ' lane'
        # The 20 s liveness wait outlasts the stock 7 s carousel timer. Re-open
        # the six-tile popup with a real VUC HOME pulse before the no-click
        # comparison, otherwise the default click lands on a dismissed centre.
        if home_carousel_save_point(env):
            probe_png = Path(frames_dir) / f'{tag}-preclick-carousel.png'
            carousel_lit = carousel_scanout_lit(qmp, probe_png)
            result['carousel_lit_after_liveness'] = carousel_lit
            result['click_explicit'] = bool(click_explicit)
            if should_reopen_carousel_before_click(
                    env, click_explicit=click_explicit,
                    carousel_lit=carousel_lit):
                reopen_ok, reopen_info = reopen_home_carousel(
                    qmp, env, proc, frames_dir, tag)
                result['carousel_reopen'] = reopen_info
                if not reopen_ok:
                    return result, ('HOME carousel was not lit before the '
                                    + mode + ' click window')
        # Controlled no-click window, then the click triple (P0 mechanics).
        pre = [frame(qmp, Path(frames_dir) / f'{tag}-pre-{i}.ppm',
                     f'{tag}-pre-{i}') for i in (1, 2, 3)]
        control = [frame(qmp, Path(frames_dir) / f'{tag}-control-{i}.ppm',
                         f'{tag}-control-{i}') for i in (1, 2, 3)]
        result['pre_frames'] = pre
        result['control_frames'] = control
        anim_floor = None
        if all(lit_and_sized(f) for f in pre + control):
            anim_floor = max([diff_pixels(pre[i]['path'], control[i]['path'])
                              for i in range(3)] +
                             [diff_pixels(pre[2]['path'], control[0]['path'])])
        result['anim_floor_px'] = anim_floor
        if anim_floor is None or anim_floor < 0:
            return result, 'scanout went dark before the click window'
        w, h = FRAME_SIZE
        x, y = click
        fb_before = None
        if probe_fb:
            state = lcdif_state(qmp)
            result['lcdif_before_click'] = state
            base = state.get('cur_buf') or 0
            fb_before = fb_dump(qmp, base, w * h * 4,
                                Path(frames_dir) / f'{tag}-fb-before.raw')
            if fb_before is not None:
                result['fb_before_click'] = {
                    'bytes': len(fb_before), 'lit_px': fb_lit(fb_before),
                    'scanout_match': fb_compare(control[2]['path'], fb_before,
                                                w, h)}
        for batch in build_click(x, y, w, h):
            reply = qmp.send(batch)
            if 'error' in reply:
                return result, 'input-send-event rejected: ' + str(reply)
            time.sleep(0.05)
        posts = []
        for i in range(1, POST_FRAMES + 1):
            time.sleep(POST_FRAME_INTERVAL_S)
            posts.append(frame(qmp, Path(frames_dir) / f'{tag}-post-{i}.ppm',
                               f'{tag}-post-{i}'))
        result['post_frames'] = posts
        if probe_fb:
            state = lcdif_state(qmp)
            result['lcdif_after_click'] = state
            base = state.get('cur_buf') or result['lcdif_before_click'].get('cur_buf') or 0
            fb_after = fb_dump(qmp, base, w * h * 4,
                               Path(frames_dir) / f'{tag}-fb-after.raw')
            if fb_after is not None:
                result['fb_after_click'] = {
                    'bytes': len(fb_after), 'lit_px': fb_lit(fb_after),
                    'scanout_match': fb_compare(posts[-1]['path'], fb_after,
                                                w, h)}
                if fb_before is not None:
                    changed = sum(1 for i in range(0, min(len(fb_before),
                                                          len(fb_after)), 4)
                                  if fb_before[i:i + 3] != fb_after[i:i + 3])
                    result['guest_fb_changed_px'] = changed
                    result['guest_repainted'] = changed > 0
            result['scanout_repainted'] = any(
                diff_pixels(control[2]['path'], p['path']) > 0 for p in posts)
        if not all(lit_and_sized(f) for f in posts):
            return result, 'scanout went dark during the post-click window'
        per_frame = [diff_pixels(control[2]['path'], p['path']) for p in posts]
        result['post_click_px'] = per_frame
        if min(per_frame) < 0:
            return result, 'post-click frames are not comparable to the control'
        minimum = min(per_frame)
        maximum = max(per_frame)
        causal = sustained_tail_causal(per_frame, anim_floor)
        floor = max(CAUSAL_MIN_PX, CAUSAL_ANIM_FACTOR * max(0, anim_floor or 0))
        first_repaint = next(
            (i + 1 for i, px in enumerate(per_frame) if px > floor), None)
        tail_px = per_frame[-SUSTAINED_TAIL_FRAMES:]
        # Layered input evidence (P0 convention): delivery is the guest-side
        # kernel/bridge markers, causality is the only pass gate.
        result['input_delivery'] = input_delivery(console_text(console))
        result['input_causality'] = {
            'target_px': [x, y], 'anim_floor_px': anim_floor,
            'post_click_min_px': minimum, 'post_click_max_px': maximum,
            'post_click_px': per_frame,
            'sustained_tail_frames': SUSTAINED_TAIL_FRAMES,
            'sustained_tail_px': min(tail_px) if tail_px else 0,
            'first_repaint_frame': first_repaint,
            'first_repaint_s': (round(first_repaint * POST_FRAME_INTERVAL_S, 1)
                                if first_repaint else None),
            'reaction_class': classify_reaction(causal, minimum,
                                                maximum, anim_floor),
            'causal': causal,
        }
        if not causal:
            return result, 'no persistent causal scanout change after the click'
        result['phase'] = phase.replace('-boot', '-done')
        return result, None
    finally:
        if qmp is not None:
            qmp.close()
        result['cleanup'] = stop(proc, log)


def leftovers(qmp_path):
    """Live qemu-system-arm processes still holding THIS run's QMP socket."""
    marker = 'unix:' + str(qmp_path)
    found = []
    ps = subprocess.run(['ps', '-ww', '-Ao', 'pid=,command='], capture_output=True,
                        text=True)
    for line in ps.stdout.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and 'qemu-system-arm' in parts[1] and marker in parts[1]:
            found.append(int(parts[0]))
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--snapshot-dir', type=Path)
    ap.add_argument('--ready-marker', default=DEFAULT_READY)
    ap.add_argument('--timeout', type=int, default=1500,
                    help='per-lane wait budget in seconds')
    ap.add_argument('--click', default=None,
                    help='usb-tablet click target in panel pixels '
                         '(default 565,120 on the HOME carousel save point, '
                         '1070,670 on the Settings-only lane; an explicit '
                         'value skips the automatic HOME carousel reopen '
                         'unless the popup already dismissed)')
    ap.add_argument('--launcher-arg', action='append', default=[],
                    help='extra run-native-qemu.sh argument for both lanes '
                         '(repeatable; --stock-ui and --headless are added)')
    ap.add_argument('--settle', type=float, default=8.0,
                    help='seconds to let the UI draw before frames/save')
    ap.add_argument('--probe-fb', action='store_true',
                    help='also record the LCDIF registers and guest-RAM pixels '
                         'on startup timeout and around the click')
    ap.add_argument('--resume-only', action='store_true',
                    help='skip the save lane and resume an existing DIR')
    ap.add_argument('--pre-save-click', metavar='X,Y',
                    help='opt-in liveness check before save; choose a target '
                         'that leaves the resume click meaningful')
    ap.add_argument('--control', action='store_true',
                    help='no snapshot: boot the same lane cold and run the '
                         'identical frames+click, so a failed click can be '
                         'attributed to the snapshot or to the stock lane')
    args = ap.parse_args()
    pre_save_click = None
    if args.pre_save_click is not None:
        try:
            pre_save_click = parse_panel_click(args.pre_save_click)
        except ValueError as exc:
            ap.error(f'--pre-save-click {exc}')
        if args.control or args.resume_only:
            ap.error('--pre-save-click requires a save lane')
    click_explicit = args.click is not None
    if click_explicit:
        try:
            parse_panel_click(args.click)
        except ValueError as exc:
            ap.error(f'--click {exc}')
    require_gate()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    frames_dir = out / 'frames'
    frames_dir.mkdir(exist_ok=True)
    directory = args.snapshot_dir or Path('/tmp/opencode/nac-snap-slot'
                                          + os.environ.get('NAC_QEMU_SLOT', '0'))
    lane = list(args.launcher_arg)
    rootfs = _find_rootfs_path()
    errors = {}
    env = dict(os.environ)
    topology = {}
    env, lane_defaults = apply_lane_defaults(env)
    try:
        click_xy = resolve_click(env, args.click if click_explicit else None)
    except ValueError as exc:
        ap.error(f'--click {exc}')
    x, y = click_xy
    result = {'schema': 'native-snapshot-witness/1',
              'snapshot_dir': str(directory), 'slot': os.environ.get('NAC_QEMU_SLOT'),
              'ready_marker': args.ready_marker, 'click': [x, y],
              'click_explicit': click_explicit,
              'launcher_args': lane, 'settle_s': args.settle,
              'rootfs': str(rootfs), 'vehicle_tested': False,
              'installable': False, 'installability_verified': False}
    before = record_hash(rootfs, 'before', errors)
    result['rootfs_sha256_before'] = before
    assets = resolve_assets(env)
    qemu = resolve_vuc_qemu(env)
    home_trigger = out / 'vuc-home.trigger'
    home_trigger.write_text('0\n')
    env = build_snapshot_env(
        env, assets=assets, qemu=qemu, home_trigger=home_trigger)
    try:
        topology = lane_topology(env, lane)
    except ValueError as exc:
        sys.exit('native_snapshot_witness: %s' % exc)
    result['lane_env_defaults'] = lane_defaults
    result['lane_topology'] = topology
    result['assets'] = str(assets)
    result['qemu'] = str(qemu)
    result['home_trigger'] = str(home_trigger)
    t0 = time.monotonic()
    failures = []
    try:
        if args.control:
            control, err = resume_lane(directory, env, out, args.ready_marker,
                                       args.timeout, frames_dir, (x, y), lane,
                                       args.settle, mode='control',
                                       qmp_path=out / 'qmp-control',
                                       click_explicit=click_explicit)
            result['control'] = control
            if err:
                failures.append('control: ' + err)
        elif args.resume_only:
            resume_result, err = resume_lane(directory, env, out,
                                             args.ready_marker, args.timeout,
                                             frames_dir, (x, y), lane,
                                             args.settle,
                                             probe_fb=args.probe_fb,
                                             click_explicit=click_explicit)
            result['resume'] = resume_result
            if err:
                failures.append('resume: ' + err)
        else:
            save_result, err = save_lane(directory, env, out,
                                         args.ready_marker, args.timeout,
                                         frames_dir, lane, args.settle,
                                         pre_save_click=pre_save_click,
                                         probe_fb=args.probe_fb)
            result['save'] = save_result
            if err:
                failures.append('save: ' + err)
            else:
                resume_result, err = resume_lane(directory, env, out,
                                                 args.ready_marker,
                                                 args.timeout, frames_dir,
                                                 (x, y), lane, args.settle,
                                                 probe_fb=args.probe_fb,
                                                 click_explicit=click_explicit)
                result['resume'] = resume_result
                if err:
                    failures.append('resume: ' + err)
    except BaseException as exc:  # durable honest state on any early exit
        failures.append('%s: %s' % (type(exc).__name__, exc))
        raise
    finally:
        after = record_hash(rootfs, 'after', errors)
        result['rootfs_sha256_after'] = after
        result['rootfs_unchanged'] = (before is not None and before == after)
        result['hash_errors'] = errors
        result['wall_s'] = round(time.monotonic() - t0, 1)
        result['qemu_left_running'] = (leftovers(directory / 'qmp') +
                                        leftovers(out / 'qmp-control'))
        if result['qemu_left_running']:
            failures.append('qemu still running: %r' % result['qemu_left_running'])
        save_console = console_text(Path(out) / 'save-console.log')
        resume_console = console_text(Path(out) / 'resume-console.log')
        result['radio_app'] = {
            'save': parse_radio_app(save_console),
            'resume': parse_radio_app(resume_console),
        }
        result['gal2d_stats'] = {
            'save': parse_gal2d_stats(save_console),
            'resume': parse_gal2d_stats(resume_console),
        }
        recorded = snapshot_topology_record(directory)
        result['snapshot_manifest'] = recorded
        if recorded and recorded.get('topology') and topology:
            mismatches = []
            saved_topo = recorded['topology']
            for key in native_snapshot.TOPOLOGY_KEYS:
                saved_val = native_snapshot.topology_value(saved_topo, key)
                current_val = native_snapshot.topology_value(topology, key)
                if saved_val != current_val:
                    mismatches.append('%s saved=%s current=%s'
                                      % (key, saved_val, current_val))
            if mismatches:
                failures.append('snapshot topology mismatch: ' +
                                '; '.join(mismatches))
        if topology.get('radio_mock') == '1':
            radio = (result['radio_app'] or {}).get('save') or {}
            if radio.get('ActiveState') != 'active':
                failures.append(
                    'RadioApp ActiveState=%s (want active)'
                    % (radio.get('ActiveState') or 'missing'))
        # Did the resumed scanout come back pixel-identical to the saved one?
        pre = (result.get('save') or {}).get('pre_save_frames') or []
        post = (result.get('resume') or {}).get('first_frame')
        if pre and post:
            diff = diff_pixels(pre[-1]['path'], post['path'])
            result['scanout_diff_pre_save_vs_resume_px'] = diff
            result['scanout_matches_pre_save'] = diff == 0
        result['failures'] = failures
        result['ok'] = (not failures and result['rootfs_unchanged']
                        and before is not None)
        (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps({k: result[k] for k in
                          ('ok', 'failures', 'wall_s', 'rootfs_unchanged')},
                         indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
