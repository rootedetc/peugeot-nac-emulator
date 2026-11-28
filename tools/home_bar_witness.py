#!/usr/bin/env python3
"""One gated acceptance run for the host physical-button bar (one tile).

This drives the SAME records the window writes (tools/home_bar.py -> BarState):
a tile press queued into the guest's real launcher. It is not a fake: the tile
frame is the shipped app's own pixels.

HOME is the vehicle input command 0x20. The stock QEMU-side entry point is
the HMI client broker's sltForceInputNotification("HMIInternalApplication", 32)
on org.ovip.uifwk /Public/Broker (signature verified in 44.07.33.32
libHMIMasterLib: introspection `v` applicationId + `i` descriptor, NoReply),
which lands in CommandManager -> CCarouselHandler::sltInputCommandReceived ->
ScreenManager::requestShow(HMI_2115). No lane provides that injector yet, so
this witness records the gap, probes the broker read-only, and fails closed
instead of pressing a screen click: (120,150) is the notification/settings
icon on 44.07, a different control.

When home_bar maps HOME to the injector, the same run switches to the full
guest proof with no edits: guest ack + a NEW
`NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml`.

Run it only under the QEMU gate, with no other QEMU alive:

    sh tools/qemu_gate.sh /usr/bin/python3 tools/home_bar_witness.py \
        --out evidence/home-bar-2026-11-28/run1 --tile media

Checks (fail-closed):
  1. boot: NAC_RT_COMBINED_CAROUSEL_READY appears.
  2. tile: the guest acked the press (NAC_HOME_BAR_ACK) AND the tile's own
     stream produced a non-black frame AND the viewer focused that stream.
  3. HOME: with no injector `home_attempted=false`, so the run cannot pass;
     the summary records why and whether the guest bus owns org.ovip.uifwk.
     With an injector: guest ack + the new carousel show above. Host focus is
     recorded, never required, and never counts as proof.
AC is recorded, never claimed: with no ClimateApplication owner the button must
report unavailable, and this witness has no AC pass criterion.

Exit: 0 pass, 1 a check failed, 2 environment/timeout. summary.json is written
after every step, so an aborted run still leaves labelled evidence.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import home_bar  # noqa: E402
import run_visible_emu  # noqa: E402

BOOT_MARKER = 'NAC_RT_COMBINED_CAROUSEL_READY'
HOME_SHOW_MARKER = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
HMI_LOG = '/tmp/nac-combined-hmi.log'
TILES = ('media', 'apps')
PORTS = '5555-5561'
STREAM_NAMES = ('5555=hmi,5556=media,5557=nav,5558=settings,5559=phone,'
                '5560=apps,5561=drive')


def lane_env(tile):
    """The combined lane's own environment (same knobs six_tile_witness uses).

    ``setdefault`` semantics: a caller can still tone down a debug switch. The
    TRACE_HMI=1 is what writes the HMI's `requestShow` lines that prove HOME
    from the guest side; HMI_TAIL/DLT stay off so the UART is not flooded and
    the extra.cmd mailbox keeps its bandwidth.
    """
    env = {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_DBUS_TRACE': '1', 'NAC_RT_AEC_DEBUG': '1',
        'NAC_RT_DBUS_WATCH': '1',
        'NAC_RT_APPS': 'auto', 'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal',
        'NAC_RT_HMI_TAIL': '0', 'NAC_RT_DLT': '0',
        'NAC_TILE_MAX_APPS': '2',
        'NAC_RT_SEED_RCT': '1', 'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1',
        'NAC_RT_HOME_BAR': '1',
    }
    if tile == 'apps':
        env.update({'NAC_RT_APP_SERVICES': '1', 'NAC_W1_BROKER_HOOK': '1'})
    return env


def home_plan() -> dict:
    """The HOME transport the window would use right now (pure, testable).

    Today that is ``kind="unavailable"`` until the apps lane's stock 0x20
    injector exists; the moment home_bar maps HOME to a guest command this
    witness switches to the full guest proof without further edits.
    """
    return home_bar.button_action('HOME')


def verdict(*, tile, boot, tile_ack, tile_frame, tile_focus, home_ack,
            home_focus_hmi, guest_home_show, home_attempted=True):
    """Fail-closed pass rule (pure; covered by tests/test_home_bar_witness.py).

    ``home_attempted=False`` means no stock 0x20 input-command injector exists,
    so HOME was never pressed: the run must fail and its proof may not be
    "host-focus-only" (nothing was delivered at all).
    """
    checks = {
        'boot': bool(boot),
        'tile_ack': bool(tile_ack),
        'tile_frame': bool(tile_frame),
        'tile_focus': bool(tile_focus),
        'home_ack': bool(home_ack),
        'home_focus_hmi': bool(home_focus_hmi),
        'guest_home_show': bool(guest_home_show),
    }
    required = ('boot', 'tile_ack', 'tile_frame', 'tile_focus',
                'home_ack', 'guest_home_show')
    missing = [name for name in required if not checks[name]]
    if not home_attempted:
        missing.append('home_not_attempted')
        home_proof = 'none'
    elif guest_home_show:
        home_proof = 'guest-hmi-carousel-show'
    elif home_ack and home_focus_hmi:
        home_proof = 'host-focus-only'
    else:
        home_proof = 'none'
    return {'pass': not missing and bool(home_attempted), 'missing': missing,
            'checks': checks, 'home_proof': home_proof,
            'home_attempted': bool(home_attempted), 'tile': tile}


class Witness:
    def __init__(self, args):
        self.args = args
        self.out = Path(args.out)
        self.out.mkdir(parents=True, exist_ok=True)
        self.run_dir = Path(args.run_dir) if args.run_dir else Path(
            tempfile.mkdtemp(prefix='nac-visible-', dir='/tmp'))
        self.console = self.run_dir / 'console.log'
        # Hex only: the guest ack regex accepts hex tokens (see GuestQueue).
        token = '%06x' % ((os.getpid() ^ int(time.time())) & 0xFFFFFF)
        self.state = home_bar.BarState(self.run_dir, token=token)
        self.summary = {'tile': args.tile, 'checks': {}, 'markers': {},
                        'frames': {}, 'ac_claim': False, 'pass': False,
                        'run_dir': str(self.run_dir)}
        self.markers = {}
        self.start = None
        self.server = None

    # -- evidence helpers --------------------------------------------------
    def write(self):
        staged = self.out / 'summary.json.new'
        staged.write_text(json.dumps(self.summary, indent=2, sort_keys=True) + '\n')
        os.replace(staged, self.out / 'summary.json')

    def note(self, message):
        print('HBW %s' % message, flush=True)

    def set_check(self, name, value):
        self.summary['checks'][name] = bool(value)
        self.note('check %s=%s' % (name, bool(value)))
        self.write()

    def console_text(self):
        try:
            return self.console.read_text(errors='replace')
        except OSError:
            return ''

    def collect_markers(self, prefix, limit=8):
        return [line.strip() for line in self.console_text().splitlines()
                if prefix in line][-limit:]

    def snapshot(self, name):
        frame = self.server.latest_frame if self.server else None
        if frame is None:
            return False
        png = self.out / ('%s.png' % name)
        self.server.save_png(png)
        (self.out / ('%s.ppm' % name)).write_bytes(frame.ppm())
        nonblack = sum(1 for i in range(0, len(frame.pixels), 3)
                       if frame.pixels[i:i + 3] != b'\x00\x00\x00')
        self.summary['frames'][name] = {
            'png': str(png), 'width': frame.width, 'height': frame.height,
            'sequence': frame.sequence, 'nonblack': nonblack,
            'focus': getattr(self.server, 'focus', None)}
        self.write()
        return nonblack > 0

    # -- guest diagnostics (own token, never the window's) ------------------
    def send_diag(self, body):
        self.diag_seq = getattr(self, 'diag_seq', 0) + 1
        command = ('%s; echo HBW_ACK %d' % (body, self.diag_seq))
        home_bar.write_mailbox(self.run_dir, command)
        return self.diag_seq

    def pump_child(self):
        return self.poll_child() if self.poll_child else None

    # -- main state machine ------------------------------------------------
    def drive(self, server, *, on_tick, poll_child, deadline):
        self.server = server
        self.poll_child = poll_child

        def tick():
            if on_tick is not None:
                on_tick()
            server.poll()
            self.state.tick(time.monotonic())

        def pump_until(predicate, timeout, label):
            end = time.monotonic() + min(timeout, max(0.0, deadline - time.monotonic()))
            while time.monotonic() < end:
                tick()
                value = predicate()
                if value:
                    self.note('ok %s' % label)
                    return value
                if poll_child() is not None:
                    self.note('qemu exited while waiting for %s' % label)
                    self.summary['reason'] = 'qemu_exited_waiting_' + label
                    self.write()
                    return 2
                time.sleep(0.02)
            self.note('timeout %s' % label)
            return None

        # 1. boot ----------------------------------------------------------
        if not pump_until(lambda: BOOT_MARKER in self.console_text(),
                          180, 'carousel'):
            self.set_check('boot', False)
            self.summary['reason'] = 'boot_timeout'
            return 2
        self.set_check('boot', True)
        self.snapshot('00-carousel')

        # 2. tile ----------------------------------------------------------
        tile = self.args.tile
        button = tile.upper()
        self.state.press(button)
        self.set_check('tile_ack', bool(pump_until(
            lambda: self.state.guest.last_result == button, 45,
            '%s_guest_ack' % tile)))
        frame = pump_until(
            lambda: (lambda f: f if f is not None and not f.black else None)(
                server.stream_frames.get(tile)), 120, '%s_frame' % tile)
        self.set_check('tile_frame', bool(frame))
        self.set_check('tile_focus', server.focus == tile)
        self.markers['tile'] = {
            'launch': self.collect_markers('NAC_TILE_APP_LAUNCH tile=' + tile),
            'show': self.collect_markers('NAC_TILE_APP_SHOW tile=' + tile),
            'press': self.collect_markers('NAC_HOME_BAR_TILE tile=' + tile),
        }
        self.snapshot('01-' + tile)

        # 3. HOME: stock 0x20 input command, proved from the guest side ------
        plan = home_plan()
        home = {'attempted': False, 'pressed': False, 'kind': plan['kind'],
                'hmi_command': plan.get('hmi_command'),
                'injector': plan.get('injector'),
                'stock_path': plan.get('stock_path'),
                'broker_probe': '', 'guest_ack': False, 'hmi_tail': []}
        self.summary['home'] = home
        self.write()

        # Read-only evidence of the stock entry point either way: who owns the
        # HMI client broker on this bus. Never a press.
        self.send_diag('echo HBW_BROKER_BEGIN; dbus-send --system --print-reply '
                       '--dest=org.freedesktop.DBus /org/freedesktop/DBus '
                       'org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk '
                       '2>&1 | /bin/busybox tail -2; echo HBW_BROKER_END')
        if pump_until(lambda: self.console_block('HBW_BROKER_BEGIN',
                                                 'HBW_BROKER_END'),
                      30, 'broker_probe'):
            block = self.console_block('HBW_BROKER_BEGIN', 'HBW_BROKER_END')
            home['broker_probe'] = ' '.join(line.strip() for line in
                                            block.splitlines() if line.strip())
        self.write()

        if plan['kind'] != 'guest':
            # No injector yet: record the gap and fail closed. A screen click
            # would press the notification/settings icon, a different control.
            self.state.press('HOME')
            home['window_status'] = self.state.home_status()
            self.set_check('home_ack', False)
            self.set_check('home_focus_hmi', False)
            self.set_check('guest_home_show', False)
            self.write()
            self.snapshot('02-after-tile-no-home')
        else:
            # The real path: baseline the shipped HMI log, press through the
            # stock 0x20 command, then require a NEW carousel show.
            self.send_diag('echo HBW_BASE_BEGIN; wc -l <%s; echo HBW_BASE_END'
                           % HMI_LOG)
            base_block = ''
            if pump_until(lambda: self.console_block('HBW_BASE_BEGIN',
                                                     'HBW_BASE_END'),
                          30, 'hmi_log_baseline'):
                base_block = self.console_block('HBW_BASE_BEGIN', 'HBW_BASE_END')
            try:
                base_lines = int(base_block.strip().splitlines()[-1].strip())
            except (ValueError, IndexError):
                base_lines = None
            self.summary['hmi_base_lines'] = base_lines

            self.state.press('HOME')
            home['pressed'] = True
            home['attempted'] = True
            home['guest_ack'] = bool(pump_until(
                lambda: self.state.guest.last_result == 'HOME', 45,
                'HOME_guest_ack'))
            home['window_status'] = self.state.home_status()
            home['focus_after'] = getattr(server, 'focus', None)
            self.set_check('home_ack', home['guest_ack'])
            # Host focus is recorded, never required: the carousel show is
            # proved by the guest HMI's own requestShow, not by the viewer.
            self.set_check('home_focus_hmi', home['focus_after'] == 'hmi')

            guest_show = False
            if base_lines is not None:
                self.send_diag(
                    'echo HBW_HMI_BEGIN; tail -n +%d %s 2>/dev/null | '
                    '/bin/busybox grep -a "NAC_HMI_TRACE requestShow" | '
                    'tail -20; echo HBW_HMI_END' % (base_lines + 1, HMI_LOG))
                if pump_until(lambda: self.console_block('HBW_HMI_BEGIN',
                                                         'HBW_HMI_END'),
                              45, 'guest_home_show_block'):
                    block = self.console_block('HBW_HMI_BEGIN', 'HBW_HMI_END')
                    home['hmi_tail'] = [line.strip() for line in
                                        block.splitlines() if line.strip()][:20]
                    guest_show = HOME_SHOW_MARKER in block
            self.set_check('guest_home_show', guest_show)
            self.write()
            self.snapshot('02-home')

        # AC: record only (no claim either way) ----------------------------
        self.state.press('AC')
        if pump_until(lambda: self.state.guest.last_result == 'AC', 45, 'AC_ack'):
            pass
        self.summary['ac_state'] = self.state.guest.ac_state
        self.summary['ac_markers'] = self.collect_markers('NAC_HOME_BAR_AC_')
        self.markers['home_bar'] = self.collect_markers('NAC_HOME_BAR_ACK')
        self.summary['markers'] = self.markers
        self.write()

        result = verdict(
            tile=tile,
            boot=True,
            tile_ack=self.summary['checks'].get('tile_ack'),
            tile_frame=self.summary['checks'].get('tile_frame'),
            tile_focus=self.summary['checks'].get('tile_focus'),
            home_ack=self.summary['checks'].get('home_ack'),
            home_focus_hmi=self.summary['checks'].get('home_focus_hmi'),
            guest_home_show=self.summary['checks'].get('guest_home_show'),
            home_attempted=home['attempted'])
        self.summary.update(result)
        self.summary['seconds'] = round(time.monotonic() - self.start, 1)
        self.write()
        self.note('verdict pass=%s home_proof=%s missing=%s'
                  % (result['pass'], result['home_proof'], ','.join(result['missing'])))
        return 0 if result['pass'] else 1

    def console_block(self, start, end):
        """Newest COMPLETE `<start> ... <end>` block, else '' (fail closed)."""
        text = self.console_text()
        if start not in text:
            return ''
        tail = text.rsplit(start, 1)[-1]
        if end not in tail:
            return ''
        return tail.split(end, 1)[0]


def build_argv(witness: Witness, args):
    argv = ['home-bar-witness', '--mode', 'combined', '--console-commands',
            '--tile-router', '--ports', PORTS,
            '--stream-names', STREAM_NAMES, '--scale', str(args.scale),
            '--skip-build', '--headless', '--run-dir', str(witness.run_dir)]
    return argv


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='Gated HOME + one-tile acceptance run for tools/home_bar.py')
    ap.add_argument('--out', type=Path, required=True,
                    help='evidence directory (summary.json + PNGs)')
    ap.add_argument('--tile', choices=TILES, default='media')
    ap.add_argument('--run-dir', type=Path,
                    help='lane run directory (default: fresh /tmp/nac-visible-*)')
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--deadline', type=float, default=420.0,
                    help='wall-clock seconds before the run fails closed')
    ap.add_argument('--keep-run-dir', action='store_true',
                    help='do not delete the lane directory on success')
    args = ap.parse_args(argv)
    if args.run_dir and (args.run_dir / 'qmp.sock').exists():
        ap.error('%s already contains qmp.sock; use a fresh run directory'
                 % args.run_dir)

    payload = ROOT / 'emulator-rt/images/rt.cpio.gz'
    if not payload.is_file():
        ap.error('%s is missing; build the guest payload first: '
                 'NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py' % payload)
    witness = Witness(args)
    witness.start = time.monotonic()
    deadline = witness.start + args.deadline
    witness.summary['ac_claim'] = False

    def loop(server, binary=None, *, scale=1, snapshot_path=None,
             poll_child=None, on_tick=None, **_kw):
        del binary, scale, snapshot_path
        return witness.drive(server, on_tick=on_tick, poll_child=poll_child,
                             deadline=deadline)

    os.environ.setdefault('NAC_RT_VEHICLE', 'ice')
    # run-real.sh resolves the profile on the host; do the same so the guest
    # sees NAC_RT_VEHICLE_KIND / NAC_RT_EV_ENABLED for the owner's ICE car.
    from vehicle_profile import resolve as resolve_vehicle
    os.environ.update(resolve_vehicle(os.environ.get('NAC_RT_VEHICLE'),
                                      os.environ.get('NAC_RT_NO_EV')).env())
    # Lane knobs exactly once, before the guest command line is built.
    for key, value in lane_env(args.tile).items():
        os.environ.setdefault(key, value)
    # The witness is meaningless without the viewer end of the control channel.
    os.environ['NAC_RT_HOME_BAR'] = '1'
    run_visible_emu.run_headless_viewer = loop
    sys.argv = build_argv(witness, args)
    code = 2
    try:
        code = run_visible_emu.main()
        if code is None:      # the viewer loop ended without a verdict
            code = 2
    except Exception as exc:  # noqa: BLE001 - the evidence must still land
        witness.summary['exception'] = repr(exc)
        code = 2
    finally:
        witness.summary.setdefault('exit', code)
        witness.summary['exit'] = code
        try:
            shutil.copy(witness.console, witness.out / 'console.log')
        except OSError:
            pass
        for name in ('control.jsonl', 'ack.jsonl', 'viewer.json'):
            src = witness.run_dir / 'home-bar' / name
            if src.exists():
                shutil.copy(src, witness.out / ('home-bar-' + name))
        witness.summary['markers'] = witness.markers or witness.summary.get('markers', {})
        witness.write()
        if code == 0 and not args.keep_run_dir:
            shutil.rmtree(witness.run_dir, ignore_errors=True)
        print('home-bar-witness: exit=%s evidence=%s' % (code, witness.out),
              flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
