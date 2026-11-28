#!/usr/bin/env python3
"""Instant-boot lane: QEMU savevm/loadvm snapshot of the combined NAC lane.

The native cold boot under TCG is ~64-80 s and no knob beat that (see
notes/boot-2026-11-28.md), so this lane implements the owner's <30 s path as a
REAL QEMU suspend/resume: an internal snapshot (savevm) of the running guest,
taken after the real carousel is up, restored later with -loadvm.

Modes:
  cold    combined lane on the stock snapshot=on base (reference timing).
  create  combined lane on a persistent qcow2 overlay whose backing file is the
          read-only firmware rootfs-sd.img (the base is never written; guest
          writes land in the overlay). Waits for NAC_RT_COMBINED_CAROUSEL_READY
          plus a real non-black HMI frame, then saves VM state with QMP
          human-monitor-command "savevm <tag>", verifies it with "info
          snapshots" / qemu-img snapshot -l, and stops.
  resume  same overlay started with -loadvm <tag>; measures QEMU start -> first
          real carousel frame, then proves the restored guest is interactive:
          a Media tile click through the real NACI path (real HMI reaction +
          host tile router starts the shipped MediaApp), a real app-stream
          frame, then a sidebar HOME click with a guest-observed carousel
          requestShow as proof.

Snapshot files live in emulator-rt/images/ (gitignored), never in firmware/.
One QEMU at a time: this tool acquires tools/qemu_gate.sh itself (like
tools/bench_boot.py) and never backgrounds QEMU.

Evidence: evidence/instant-boot-2026-11-28/instant-<mode>-<label>.json + PNGs.
vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import bench_boot  # noqa: E402  (acquire_gate / release_gate / host_snapshot)
import qemu_rt3  # noqa: E402  (ROOTFS_SD, disk_overlay, loadvm_tag)
import run_visible_emu  # noqa: E402
from nac_tile_router import whd_center  # noqa: E402
from qmp_client import QmpClient, QmpError, connect as qmp_connect  # noqa: E402

DEFAULT_OVERLAY = ROOT / 'emulator-rt/images/nac-instant.qcow2'
DEFAULT_TAG = 'nacready'
DEFAULT_EVIDENCE = ROOT / 'evidence/instant-boot-2026-11-28'
CAROUSEL_MARKER = 'NAC_RT_COMBINED_CAROUSEL_READY'
HOME_SHOW_MARKER = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
HOME_GUEST_MARKER = 'NAC_TILE_HOME_GUEST'
FRAME_NONBLACK_MIN = 10000       # carousel frame has ~466k nonblack pixels
APP_NONBLACK_MIN = 8000          # six_tile_witness media threshold
STREAM_NAMES = ('5555=hmi,5556=media,5557=nav,5558=settings,'
                '5559=phone,5560=apps,5561=drive')

STATE: dict = {}


# ---------------------------------------------------------------- overlay ---
def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    return h.hexdigest()


def ensure_overlay(overlay: Path, *, create: bool) -> None:
    """Create the qcow2 overlay over the read-only base if missing.

    qemu-img opens the backing file read-only, so the firmware image is never
    written; all guest writes (and the internal savevm snapshot) land in the
    overlay. The overlay lives under emulator-rt/images/ (gitignored).
    """
    if overlay.exists():
        return
    if not create:
        raise SystemExit(f'{overlay} does not exist; create it with:\n'
                         f'  python3 tools/instant_boot.py --mode create\n'
                         f'(or: qemu-img create -f qcow2 -b {qemu_rt3.ROOTFS_SD} '
                         f'-F raw {overlay})')
    overlay.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['qemu-img', 'create', '-f', 'qcow2', '-b', str(qemu_rt3.ROOTFS_SD),
                    '-F', 'raw', str(overlay)], check=True)
    info = subprocess.run(['qemu-img', 'info', '--backing-chain', str(overlay)],
                          capture_output=True, text=True, check=True).stdout
    if str(qemu_rt3.ROOTFS_SD) not in info:
        raise SystemExit(f'overlay {overlay} is not backed by {qemu_rt3.ROOTFS_SD}:\n{info}')


def snapshot_list(overlay: Path) -> str:
    out = subprocess.run(['qemu-img', 'snapshot', '-l', str(overlay)],
                         capture_output=True, text=True)
    return out.stdout + out.stderr


def snapshot_present(overlay: Path, tag: str) -> bool:
    return bool(re.search(rf'^\s*\d+\s+.*\s{re.escape(tag)}\s*$|\b{re.escape(tag)}\b',
                          snapshot_list(overlay), re.M))


def wait_for_ports(ports, timeout=5400.0, interval=15.0):
    """Block until all lane ports are bindable (parallel lanes share 5555-5561).

    Returns the wait seconds. The tile router and the guest nac-tile-apps.sh
    are pinned to 5555-5561, so this lane must not pick different ports.
    """
    import socket as _socket
    start = time.monotonic()
    announced = 0.0
    while True:
        busy = []
        for port in ports:
            s = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
            try:
                s.bind(('127.0.0.1', port))
            except OSError:
                busy.append(port)
            finally:
                s.close()
        if not busy:
            return time.monotonic() - start
        waited = time.monotonic() - start
        if waited - announced >= 60:
            announced = waited
            print(f'instant: waiting for lane ports {busy} to be released; '
                  f'{waited:.0f}s so far', flush=True)
        if waited > timeout:
            raise SystemExit(f'lane ports {busy} still busy after {timeout:.0f}s')
        time.sleep(interval)


# ------------------------------------------------------------------- env ----
def lane_env(mode: str, overlay: Path, tag: str) -> dict:
    """run-real.sh combined-lane env + witness fixtures; snapshot knobs per mode."""
    env = dict(os.environ)
    for key in ('NAC_RT_DISK_OVERLAY', 'NAC_RT_LOADVM'):
        env.pop(key, None)
    defaults = {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_SMP': '4',
        'NAC_RT_AEC_DEBUG': '1',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_PEUGEOT_WELCOME': '1', 'NAC_RT_SUPPRESS_ONOFF': '1',
        'NAC_RT_PAYLOAD_MENU': '0', 'NAC_RT_NAVIGATE': '0', 'NAC_RT_WHDSHELL': '0',
        'NAC_RT_SIDEBAR_SETTINGS_APP': '0', 'NAC_RT_APPS': 'auto',
        'NAC_RT_DBUS_TRACE': '0', 'NAC_RT_DLT': '0', 'NAC_RT_HMI_TAIL': '0',
        'NAC_RT_NO_TABLET': '1',  # same as the boot-bench baseline (notes/boot-2026-11-28.md)
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1', 'NAC_RT_DBUS_WATCH': '1',
        # data/control fixtures the shipped apps need (six_tile_witness lane)
        'NAC_RT_SEED_RCT': '1', 'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1', 'NAC_RT_APP_SERVICES': '1',
        'NAC_W1_BROKER_HOOK': '1', 'NAC_TILE_MAX_APPS': '2',
    }
    for key, value in defaults.items():
        env.setdefault(key, value)
    if mode in ('create', 'resume'):
        env['NAC_RT_DISK_OVERLAY'] = str(overlay)
    if mode == 'resume':
        env['NAC_RT_LOADVM'] = tag
    return env


# -------------------------------------------------------------- witness -----
def console() -> str:
    d = STATE.get('run_dir')
    try:
        return (Path(d) / 'console.log').read_text(errors='replace') if d else ''
    except OSError:
        return ''


def nonblack(frame) -> int:
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def console_block(text: str, start: str, end: str) -> str:
    if start not in text:
        return ''
    return text.rsplit(start, 1)[-1].split(end, 1)[0]


def click(server, x: int, y: int) -> bool:
    ok = True
    for kind in (0, 1, 2):
        ok = server.queue_input(kind, x, y) and ok
        time.sleep(0.06)
    return ok


def hmi_stream(server):
    return getattr(server, '_streams', {}).get('hmi')


def do_savevm(run_dir: Path, tag: str) -> dict:
    """QMP human-monitor-command savevm; the exact error text is preserved."""
    out = {'tag': tag}
    t0 = time.monotonic()
    try:
        with qmp_connect(run_dir / 'qmp.sock', timeout=600.0, retries=80) as qmp:
            out['savevm_return'] = qmp.human_monitor(f'savevm {tag}')
            out['info_snapshots'] = qmp.human_monitor('info snapshots')
            try:
                out['query_snapshots'] = qmp.query_snapshots()
            except QmpError as exc:
                out['query_snapshots_error'] = str(exc)
    except QmpError as exc:
        out['savevm_error'] = str(exc)
        out['savevm_error_raw'] = exc.error
    except (OSError, ConnectionError, TimeoutError) as exc:
        out['savevm_error'] = f'{type(exc).__name__}: {exc}'
    out['savevm_seconds'] = round(time.monotonic() - t0, 2)
    return out


def witness(server, binary, *, scale, snapshot_path, poll_child):
    """Headless viewer loop + instant-boot state machine (replaces the UI)."""
    del binary, scale, snapshot_path
    mode = STATE['mode']
    label = STATE['label']
    tag = STATE['tag']
    ev = STATE['evidence']
    deadline = STATE['deadline']
    t_qemu = STATE['t_qemu']
    st = {
        't_first_frame': None, 't_carousel_marker': None,
        'savevm': None, 'click': {}, 'home': {},
        'hmi_generations': set(), 'reconnect_markers': {},
        'done': False,
    }

    def rel() -> float:
        return time.monotonic() - t_qemu

    def finish(reason: str) -> int:
        st['done'] = True
        result = {
            'mode': mode, 'label': label, 'tag': tag,
            'overlay': str(STATE['overlay']),
            'loadvm': os.environ.get('NAC_RT_LOADVM'),
            'reason': reason,
            't_qemu_start': 0.0,
            't_first_carousel_frame_s': st['t_first_frame'],
            't_carousel_marker_s': st['t_carousel_marker'],
            'savevm': st['savevm'],
            'reconnect': st['reconnect_markers'],
            'hmi_stream_generations': sorted(st['hmi_generations']),
            'click': st['click'], 'home': st['home'],
            'env': bench_boot.env_snapshot(os.environ),
            'host': bench_boot.host_snapshot(),
            'gate_wait_seconds': round(STATE['gate_wait'], 1),
            'port_wait_seconds': round(STATE.get('port_wait', 0.0), 1),
            'evidence': str(ev),
            'vehicle_tested': False, 'installable': False,
            'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
        }
        if STATE.get('base_sha256'):
            result['rootfs_base_sha256_before'] = STATE['base_sha256']
            result['rootfs_base_sha256_after'] = STATE.get('base_sha256_after')
            result['rootfs_base_untouched'] = (
                STATE['base_sha256'] == STATE.get('base_sha256_after'))
        if mode == 'create' and STATE.get('snapshots_after') is not None:
            result['qemu_img_snapshot_l'] = STATE['snapshots_after']
        (ev / f'instant-{mode}-{label}.json').write_text(json.dumps(result, indent=2) + '\n')
        print('INSTANT DONE ' + json.dumps(
            {k: result[k] for k in ('mode', 'label', 'reason', 't_first_carousel_frame_s',
                                    't_carousel_marker_s', 'savevm', 'click', 'home')},
            sort_keys=True, default=str), flush=True)
        return 0 if reason == 'ok' else 1

    def step() -> int | None:
        now = rel()
        con = console()
        frames = getattr(server, 'stream_frames', {}) or {}
        hmi = hmi_stream(server)
        if hmi is not None:
            st['hmi_generations'].add(hmi.generation)
        # first real carousel frame on the HMI stream
        if st['t_first_frame'] is None:
            f = frames.get('hmi')
            if f is not None and f.width == 1920 and f.height == 720 and nonblack(f) >= FRAME_NONBLACK_MIN:
                st['t_first_frame'] = round(now, 2)
                try:
                    server.save_png(ev / f'{label}-carousel.png')
                except OSError as exc:
                    print(f'instant: carousel png failed: {exc}', file=sys.stderr, flush=True)
                print(f'INSTANT {mode} first carousel frame t={now:.2f}s '
                      f'nonblack={nonblack(f)} seq={f.sequence}', flush=True)
        if st['t_carousel_marker'] is None and CAROUSEL_MARKER in con:
            st['t_carousel_marker'] = round(now, 2)
            print(f'INSTANT {mode} {CAROUSEL_MARKER} t={now:.2f}s', flush=True)
        for marker in ('NAC_RT_STREAM_CONNECTED', 'NAC_RT_STREAM_LOST'):
            st['reconnect_markers'][marker] = con.count(marker)

        if mode == 'cold':
            if st['t_first_frame'] is not None and st['t_carousel_marker'] is not None:
                return finish('ok')
        elif mode == 'create':
            if (st['t_first_frame'] is not None and st['t_carousel_marker'] is not None
                    and st['savevm'] is None):
                if now - st['t_first_frame'] < 3.0:
                    return None  # let the stream settle before saving state
                print(f'INSTANT create: savevm {tag} at t={now:.2f}s', flush=True)
                st['savevm'] = do_savevm(Path(STATE['run_dir']), tag)
                print(f'INSTANT create savevm result: {st["savevm"]}', flush=True)
                return finish('ok' if 'savevm_error' not in st['savevm'] else 'savevm-failed')
        elif mode == 'resume':
            if st['t_first_frame'] is None:
                return None
            c = st['click']
            h = st['home']
            if STATE.get('no_click'):
                if not st.get('finished_no_click'):
                    st['finished_no_click'] = True
                    return finish('ok')
                return None
            # ---- interactive proof on the restored guest ----
            if 'queued' not in c:
                x, y = whd_center(STATE['tile'])
                can = getattr(server, 'can_queue', None)
                if can is not None:
                    wait_until = now + 90
                    while not can(x, y) and rel() < wait_until:
                        time.sleep(1.0)
                ok = click(server, x, y)
                c['queued'] = bool(ok)
                c['at'] = [x, y]
                c['t_s'] = round(rel(), 2)
                print(f'INSTANT resume tile click {STATE["tile"]} at ({x},{y}) queued={ok} '
                      f't={rel():.2f}s', flush=True)
                return None
            if c.get('t_app_frame') is None:
                f = frames.get(STATE['tile'])
                px = nonblack(f)
                if px:
                    c['app_pixels'] = max(c.get('app_pixels', 0), px)
                if f is not None and px >= APP_NONBLACK_MIN:
                    c['t_app_frame'] = round(rel(), 2)
                    c['app_pixels'] = px
                    c['app_seq'] = f.sequence
                    import hashlib
                    c['app_sha256'] = hashlib.sha256(f.pixels).hexdigest()
                    try:
                        server.save_png(ev / f'{label}-app.png')
                        server.dump_stream_frames(ev / f'{label}-streams')
                    except OSError:
                        pass
                    c['router_queued'] = f'NAC_TILE_ROUTER_QUEUED tile={STATE["tile"]}' in con
                    c['app_launched'] = f'NAC_TILE_APP_LAUNCH tile={STATE["tile"]}' in con
                    print(f'INSTANT resume app frame tile={STATE["tile"]} px={px} '
                          f't={rel():.2f}s', flush=True)
                return None
            if 'sent_at' not in h:
                # HOME: sidebar click (120,150) while the app is focused. The
                # guest proof is the same console delta six_tile_witness uses:
                # a NEW NAC_HMI_TRACE requestShow of the carousel QML after the
                # pre-click baseline (same pattern as notes/fidelity-2026-11-28).
                h['base_console_shows'] = console().count(HOME_SHOW_MARKER)
                h['base_guest_marker'] = console().count(HOME_GUEST_MARKER)
                was_focused = server.focus == STATE['tile']
                ok = click(server, 120, 150)
                h['queued'] = bool(ok and was_focused)
                h['t_s'] = round(rel(), 2)
                h['sent_at'] = rel()
                print(f'INSTANT resume HOME click (120,150) queued={h["queued"]} '
                      f'focus={server.focus} t={rel():.2f}s', flush=True)
                return None
            if h.get('proof') is None:
                if rel() - h['sent_at'] < 4:
                    return None
                con_now = console()
                shows = con_now.count(HOME_SHOW_MARKER)
                guest = con_now.count(HOME_GUEST_MARKER)
                if shows > h['base_console_shows']:
                    h['proof'] = 'guest-hmi-carousel-show'
                elif guest > h['base_guest_marker']:
                    h['proof'] = 'guest-marker'
                elif rel() - h['sent_at'] > float(os.environ.get('IB_HOME_WAIT', '60')):
                    h['proof'] = 'none'
                h['focus_after'] = server.focus
                h['shows_now'] = shows
            if h.get('proof') is not None:
                try:
                    server.save_png(ev / f'{label}-home.png')
                except OSError:
                    pass
                h['pass'] = bool(h.get('queued') and h.get('focus_after') in (None, 'hmi')
                                 and h.get('proof') in ('guest-hmi-carousel-show',
                                                        'guest-marker',
                                                        'console-carousel-show'))
                c['open'] = bool(c.get('app_pixels', 0) >= APP_NONBLACK_MIN
                                 and c.get('router_queued') and c.get('app_launched'))
                print(f'INSTANT resume home={h} open={c["open"]}', flush=True)
                return finish('ok' if (c['open'] and h['pass']) else 'interaction-incomplete')
        if now > deadline:
            return finish('timeout')
        return None

    try:
        while True:
            server.poll()
            result = step()
            if result is not None:
                return result
            if poll_child is not None and poll_child() is not None:
                return finish('guest-exited')
            time.sleep(0.05)
    except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
        print(f'INSTANT witness exception: {exc!r}', flush=True)
        return finish('exception')


# ------------------------------------------------------------------ main ----
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--mode', choices=('cold', 'create', 'resume'), required=True)
    ap.add_argument('--label', required=True, help='run label; JSON at evidence/instant-boot-*/instant-<mode>-<label>.json')
    ap.add_argument('--tag', default=DEFAULT_TAG, help='internal snapshot tag (default %(default)s)')
    ap.add_argument('--overlay', type=Path, default=DEFAULT_OVERLAY,
                    help='qcow2 overlay over the read-only rootfs-sd.img (default %(default)s)')
    ap.add_argument('--evidence', type=Path, default=DEFAULT_EVIDENCE)
    ap.add_argument('--deadline', type=float, default=float(os.environ.get('IB_DEADLINE', '1500')))
    ap.add_argument('--tile', default='media', choices=('media', 'phone', 'settings', 'drive', 'apps', 'nav'))
    ap.add_argument('--no-click', action='store_true', help='resume: measure restore only, skip the tile click proof')
    args = ap.parse_args()
    if not qemu_rt3.SNAPSHOT_TAG.fullmatch(args.tag):
        ap.error(f'--tag must match {qemu_rt3.SNAPSHOT_TAG.pattern}')

    overlay = args.overlay if args.overlay.is_absolute() else ROOT / args.overlay
    ev = args.evidence if args.evidence.is_absolute() else ROOT / args.evidence
    ev.mkdir(parents=True, exist_ok=True)

    if args.mode == 'create':
        ensure_overlay(overlay, create=True)
    if args.mode == 'resume':
        ensure_overlay(overlay, create=False)
        if not snapshot_present(overlay, args.tag):
            ap.exit(1, f'overlay {overlay} has no snapshot {args.tag!r}; '
                       f'create it first: python3 tools/instant_boot.py --mode create '
                       f'--label <name>\nsnapshots:\n{snapshot_list(overlay)}')

    # The combined lane's tile router + guest nac-tile-apps.sh are pinned to
    # 5555-5561, so wait for a parallel lane's viewer to release those ports
    # BEFORE taking the QEMU gate (otherwise the ViewerServer bind fails).
    port_wait = wait_for_ports([5555 + i for i in range(7)],
                               timeout=float(os.environ.get('IB_PORT_WAIT', '5400')))
    gate, gate_wait = bench_boot.acquire_gate()
    base_sha = sha256_of(qemu_rt3.ROOTFS_SD) if args.mode == 'create' else None
    STATE.update(mode=args.mode, label=args.label, tag=args.tag, overlay=overlay,
                 evidence=ev, deadline=args.deadline, no_click=args.no_click,
                 tile=args.tile, gate_wait=gate_wait, base_sha256=base_sha,
                 port_wait=port_wait)
    env = lane_env(args.mode, overlay, args.tag)
    env['NAC_QEMU_GATE_HELD'] = '1'
    os.environ.update({k: v for k, v in env.items() if k.startswith('NAC_RT_') or k == 'NAC_QEMU_GATE_HELD'})
    # lane_env must win over a stale exported knob for cold mode
    if args.mode == 'cold':
        os.environ.pop('NAC_RT_DISK_OVERLAY', None)
        os.environ.pop('NAC_RT_LOADVM', None)

    real_popen = run_visible_emu.subprocess.Popen

    def spy(cmd, *a, **k):
        try:
            STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
        except (ValueError, TypeError):
            pass
        STATE['t_qemu'] = time.monotonic()
        return real_popen(cmd, *a, **k)

    run_visible_emu.build_native_viewer = lambda *a, **k: 'instant-headless'
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    sys.argv = ['instant-boot', '--mode', 'combined', '--skip-build', '--console-commands',
                '--tile-router', '--ports', '5555-5561', '--stream-names', STREAM_NAMES,
                '--scale', '1']
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    try:
        rc = run_visible_emu.main()
    finally:
        if args.mode == 'create' and base_sha is not None:
            STATE['base_sha256_after'] = sha256_of(qemu_rt3.ROOTFS_SD)
            STATE['snapshots_after'] = snapshot_list(overlay)
            # the JSON is written by the witness; patch the extra fields in now
            p = ev / f'instant-{args.mode}-{args.label}.json'
            if p.exists():
                data = json.loads(p.read_text())
                data['rootfs_base_sha256_before'] = base_sha
                data['rootfs_base_sha256_after'] = STATE['base_sha256_after']
                data['rootfs_base_untouched'] = base_sha == STATE['base_sha256_after']
                data['qemu_img_snapshot_l'] = STATE['snapshots_after']
                p.write_text(json.dumps(data, indent=2) + '\n')
        bench_boot.release_gate(gate)
    run_dir = STATE.get('run_dir')
    if run_dir:
        try:
            shutil.copy(Path(run_dir) / 'console.log', ev / f'instant-{args.mode}-{args.label}-console.log')
        except OSError:
            pass
    return rc if isinstance(rc, int) else 1


if __name__ == '__main__':
    raise SystemExit(main())
