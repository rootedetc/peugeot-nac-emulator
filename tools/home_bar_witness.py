#!/usr/bin/env python3
"""One gated acceptance run for the host physical-button bar (one tile).

This drives the SAME records the window writes (tools/home_bar.py -> BarState):
a tile press queued into the guest's real launcher, then the stock HOME input
command (ClientBroker sltForceInputNotification 0x20). It is not a fake: the
tile frame is the shipped app's own pixels, and the HOME verdict is the guest
HMI's own carousel request, not host focus.

HOME never goes in as a screen click: (120,150) is the notification/settings
icon on 44.07, a different control. The guest agent sends the broker call
(`sh /tmp/nac/nac-home-bar.sh home`), which must reply ok, and the proof is a
strictly larger COUNT of `MenuPopup_GeneralMenuLogic` requestShow lines in the
shipped HMI log after the command.

Run it only under the QEMU gate, with no other QEMU alive:

    sh tools/qemu_gate.sh /usr/bin/python3 tools/home_bar_witness.py \
        --out evidence/home-bar-2026-11-28/run1 --tile media

Checks (fail-closed):
  1. boot: NAC_RT_COMBINED_CAROUSEL_READY appears.
  2. tile: the guest acked the press (NAC_HOME_BAR_ACK) AND the tile's own
     stream produced a non-black frame AND the viewer focused that stream.
  3. HOME: the guest acked the stock command, the injector's broker reply was
     ok, and the shipped HMI log's counted
     `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` total is
     strictly larger than before the command
     (home_proof=guest-hmi-carousel-show). Host focus is recorded, never
     required. If no injector exists the run records the gap and fails closed.
AC is recorded, never claimed: with no ClimateApplication owner the button must
report unavailable, and this witness has no AC pass criterion.

Exit: 0 pass, 1 a check failed, 2 environment/timeout. summary.json is written
after every step, so an aborted run still leaves labelled evidence.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
import shutil
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import home_bar  # noqa: E402
import run_visible_emu  # noqa: E402
import uicontrols_ports  # noqa: E402

BOOT_MARKER = 'NAC_RT_COMBINED_CAROUSEL_READY'
HOME_SHOW_MARKER = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
HBW_BASE_RE = re.compile(r'HBW_BASE_COUNT=(\d+)')
HBW_HOME_RE = re.compile(r'HBW_HOME_COUNT=(\d+)')
# Guest-side recount of the HMI's own carousel requestShow (after the command).
HBW_HMI_CAROUSEL_RE = re.compile(r'HBW_HMI_CAROUSEL=(\d+)')
# Emulator shims, opt-in, inert by default (see lane_env): the HOME-path trace
# in the real master and the stock HK enable it can perform.
HBW_HKS_RE = re.compile(r'HBW_HKS_ENABLE=(.*)')
CALLOUTS_RE = re.compile(r'HBW_CALLOUTS=(.*)')
MASTER_LOG = '/tmp/nac-hmi-master.log'
HMI_LOG = '/tmp/nac-combined-hmi.log'
# The stock ladder `NAC_HOME_TRACE` logs on the HOME path, in order. A stage
# that never appears is recorded as absent, never assumed.
CHAIN = (
    ('broker_entry', 'NAC_HOME_TRACE broker_entry '),
    ('force_input', 'NAC_HOME_TRACE force_input '),
    ('hks_enable', 'NAC_HOME_TRACE hks_enable '),
    ('trigger_keyboard', 'NAC_HOME_TRACE trigger_keyboard '),
    ('trigger_command', 'NAC_HOME_TRACE trigger_command '),
    ('trigger_filters', 'NAC_HOME_TRACE trigger_filters '),
    ('filter_ret', 'NAC_HOME_TRACE filter_ret '),
    ('emit_words', 'NAC_HOME_TRACE emit_words '),
)
# What the stock triggerCommand logs when checkEventGuard() returned 0: the
# command is dropped BEFORE triggerFilters, so this exact string is the
# discriminator the brief asks for (HOME's remaining blocker).
GUARD_DROP = 'HKs disabled because of event guard'
TRACE_WAIT = 90.0
TILES = ('media', 'apps')
# Stream ports follow the QEMU gate slot (owner directive 2026-11-29: up to
# three QEMUs; slot n shifts every 55xx port by 100*(n-1)). The gate exports
# NAC_QEMU_SLOT; outside the gate the historic slot 1 ports are kept.
SLOT = uicontrols_ports.slot_from_env()
PORTS = uicontrols_ports.port_range(SLOT)
STREAM_NAMES = uicontrols_ports.stream_names(SLOT)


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
        # HOME evidence: the master shim must be preloaded (inert unless
        # NAC_HOME_TRACE=1) or the chain/count baseline has nothing to count,
        # and it performs the stock `CommandManager::setHksEnabled(true)` that
        # sltSetFirstTimeRunupIsDone does in the car. Both are emulator shims,
        # labelled as such in the evidence; every pixel still comes from the
        # shipped binaries.
        'NAC_HOME_TRACE': '1',
        'NAC_HOME_HKS': '1',
    }
    if tile == 'apps':
        env.update({'NAC_RT_APP_SERVICES': '1', 'NAC_W1_BROKER_HOOK': '1'})
    return env


def trace_lines(text):
    """The shim's own lines from a console copy (the shim writes stderr and
    /dev/console, so the console carries the same ladder)."""
    return [line for line in (text or '').splitlines() if 'NAC_HOME_TRACE ' in line]


def home_chain(master_log_text):
    """Which stock HOME stages ran, from the master's own trace (pure).

    Returns ``{'stages': {name: count}, 'guard_drop': bool, 'hks_after': str,
    'complete': bool}``. ``complete`` means every stage of ``CHAIN`` ran at
    least once; it is a description of the guest log, NOT the HOME verdict
    (that stays the counted `requestShow` delta plus the broker ack).
    """
    text = master_log_text or ''
    stages = {name: text.count(marker) for name, marker in CHAIN}
    match = re.search(r'NAC_HOME_TRACE hks_enable .*after=(\d+)', text)
    return {
        'stages': stages,
        'guard_drop': GUARD_DROP in text,
        'hks_after': match.group(1) if match else None,
        'complete': all(stages[name] for name, _ in CHAIN),
    }


def callouts(master_log_text):
    """The shipped master's own callouts for the command (bounded, verbatim).

    The shim only logs entry/exit of stock functions; when the command stops
    inside a stock function the reason is that function's own qWarning, so the
    run keeps those lines as evidence (they are guest output, never a claim).
    """
    text = master_log_text or ''
    keep, seen = [], set()
    for line in text.splitlines():
        if not any(word in line for word in (
                'event guard', 'HKs', 'nputCommand', 'forceInput', 'trigger_')):
            continue
        line = line.strip()
        if line in seen:
            continue
        seen.add(line)
        keep.append(line)
    return keep[-6:]


def home_plan() -> dict:
    """The HOME transport the window would use right now (pure, testable).

    HOME is the stock 0x20 input command through the guest injector
    (`nac-home-bar.sh home` -> `nac-home-cmd.sh`), so the witness always takes
    the guest branch; if the injector ever disappears the guest ack and the
    broker reply fail and the verdict fails closed.
    """
    return home_bar.button_action('HOME')


def button_verdict(*, button, ack, frame_new, focus, markers=(), record_only=False):
    """Fail-closed verdict for ONE tile button (pure).

    ``frame_new`` must be true only when the button's own stream produced a
    frame with a NEW sequence (a stale picture from an earlier press never
    proves the press). ``focus`` must be the button's own stream. The markers
    are the guest launcher's own lines for that tile. There is no host-side
    path to a pass: ack, new guest frame, focus and a launcher marker are all
    required. AC is never passed here — it is record-only until the climate
    service has an owner (``record_only`` is recorded, not counted).
    """
    checks = {
        'ack': bool(ack),
        'frame_new': bool(frame_new),
        'focus': bool(focus),
        'launcher_marker': bool(markers),
    }
    missing = [name for name, ok in checks.items() if not ok]
    result = {'button': button, 'checks': checks, 'missing': missing,
              'pass': not missing, 'record_only': bool(record_only)}
    if record_only:
        result['pass'] = False
        result['no_claim'] = 'record_only_until_climate_service_owner'
    return result


def verdict(*, tile, boot, tile_ack, tile_frame, tile_focus, home_ack,
            home_focus_hmi, guest_home_show, home_attempted=True,
            home_reply_ok=True):
    """Fail-closed pass rule (pure; covered by tests/test_home_bar_witness.py).

    ``home_attempted=False`` means HOME was never pressed (its plan is not a
    guest command), so the run must fail and its proof may not be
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
        'home_reply_ok': bool(home_reply_ok),
    }
    required = ('boot', 'tile_ack', 'tile_frame', 'tile_focus',
                'home_ack', 'home_reply_ok', 'guest_home_show')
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

        if self.args.buttons:
            return self.drive_buttons(server, tick, pump_until)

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
            # The real path: count the shipped HMI log's carousel shows, press
            # through the stock 0x20 command, then require a strictly larger
            # count - a NEW requestShow, not one that was already there.
            base_count = None
            self.send_diag('echo HBW_BASE_COUNT=$(/bin/busybox grep -ac "%s" %s '
                           '2>/dev/null)' % (HOME_SHOW_MARKER, HMI_LOG))
            if pump_until(lambda: HBW_BASE_RE.search(self.console_text()),
                          30, 'hmi_show_baseline'):
                base_count = int(HBW_BASE_RE.findall(self.console_text())[-1])
            home['base_shows'] = base_count
            self.summary['hmi_base_shows'] = base_count
            self.write()

            self.state.press('HOME')
            home['pressed'] = True
            home['attempted'] = True
            home['guest_ack'] = bool(pump_until(
                lambda: self.state.guest.last_result == 'HOME', 45,
                'HOME_guest_ack'))
            home['window_status'] = self.state.home_status()
            home['focus_after'] = getattr(server, 'focus', None)
            # The injector reports the broker's own reply. A mailbox ack only
            # means the command line ran; a failed broker call is not a press.
            home['reply_ok'] = home['window_status'].startswith('HOME: delivered')
            self.set_check('home_ack', home['guest_ack'])
            self.set_check('home_reply_ok', home['reply_ok'])
            # Host focus is recorded, never required: the carousel show is
            # proved by the guest HMI's own requestShow, not by the viewer.
            self.set_check('home_focus_hmi', home['focus_after'] == 'hmi')

            guest_show = False
            if base_count is not None:
                # Fetched in ONE mailbox command (the mailbox is single-slot):
                # the master's own counted HOME requests plus the HMI's, and
                # the shipped master's own callouts around the command.
                self.send_diag('echo HBW_HOME_COUNT=$(/bin/busybox grep -ac "%s" %s '
                               '2>/dev/null) HBW_HMI_CAROUSEL=$(/bin/busybox grep -ac '
                               '"%s" %s 2>/dev/null) HBW_HKS_ENABLE=$(/bin/busybox '
                               'grep -ac "NAC_HOME_TRACE hks_enable .*after=1" %s '
                               '2>/dev/null) HBW_CALLOUTS=$(/bin/busybox grep -aE '
                               '"event guard|event_guard|HKs|nputCommand|forceInput|'
                               'trigger_" %s '
                               '2>/dev/null | /bin/busybox tail -3 | /bin/busybox tr '
                               "'\\n' ';')"
                               % (HOME_SHOW_MARKER, HMI_LOG, HMI_CAROUSEL, HMI_LOG,
                                  MASTER_LOG, MASTER_LOG))
                if pump_until(lambda: HBW_HOME_RE.search(self.console_text()),
                              45, 'guest_home_show_count'):
                    count = int(HBW_HOME_RE.findall(self.console_text())[-1])
                    home['shows_after'] = count
                    guest_show = count > base_count
                    self.markers['home_counts'] = [base_count, count]
                text = self.console_text()
                hmi_shows = HBW_HMI_CAROUSEL_RE.findall(text)
                home['hmi_carousel_after'] = int(hmi_shows[-1]) if hmi_shows else None
                hks = HBW_HKS_RE.findall(text)
                home['hks_enable'] = hks[-1].strip() if hks else None
                callout = CALLOUTS_RE.findall(text)
                home['master_callouts'] = (callout[-1].strip() if callout else '')
            self.set_check('guest_home_show', guest_show)
            self.write()
            self.snapshot('02-home')

        # Chain: the stock stages the master's own trace shows (evidence, not
        # the verdict). The shim writes every line to stderr AND /dev/console,
        # so the console copy is the run's own record; the lane dir is deleted
        # on success, so it is copied out before that.
        console_now = self.console_text()
        try:
            master_text = (self.run_dir / 'nac-hmi-master.log').read_text(
                errors='replace')
        except OSError:
            master_text = ''
        if trace_lines(console_now):
            master_text = console_now
        if not master_text:
            # Neither the lane dir nor the console: ask the guest for the tail.
            self.send_diag('echo HBW_MASTER_BEGIN; /bin/busybox tail -n 400 %s; '
                           'echo HBW_MASTER_END' % MASTER_LOG)
            pump_until(lambda: self.console_block('HBW_MASTER_BEGIN',
                                                  'HBW_MASTER_END'), 30, 'chain')
            master_text = self.console_block('HBW_MASTER_BEGIN', 'HBW_MASTER_END')
        (self.out / 'master.log').write_text(master_text or '')
        chain = home_chain(master_text)
        home['chain'] = chain
        home['callouts'] = callouts(master_text)
        home['shims'] = ['NAC_HOME_TRACE=1 (HOME-path trace in the real master)',
                         'NAC_HOME_HKS=1 (stock CommandManager::setHksEnabled)']
        self.write()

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
            home_attempted=home['attempted'],
            home_reply_ok=home.get('reply_ok', False))
        self.summary.update(result)
        self.summary['seconds'] = round(time.monotonic() - self.start, 1)
        self.write()
        self.note('verdict pass=%s home_proof=%s missing=%s'
                  % (result['pass'], result['home_proof'], ','.join(result['missing'])))
        if self.args.dump_console:
            # The lane dir is deleted on success; the console is the run's
            # primary record, so an explicit copy keeps every marker readable.
            try:
                shutil.copy(self.console, self.out / 'console-run.log')
            except OSError:
                pass
        return 0 if result['pass'] else 1

    def drive_buttons(self, server, tick, pump_until):
        """Press each requested button once and verify it on its own terms.

        Every tile button must produce its own guest ack, a frame with a NEW
        sequence on its own stream, viewer focus on that stream, and the tile
        launcher's own marker. HOME is the stock 0x20 command and keeps the
        counted carousel proof. AC is pressed and recorded only.
        """
        results = []
        self.summary['buttons'] = results
        for button in self.args.buttons:
            action = home_bar.button_action(button)
            stream = action['stream']
            before = None
            if stream:
                frame = server.stream_frames.get(stream)
                before = frame.sequence if frame is not None else None
            record = {'button': button, 'stream': stream, 'ack': False,
                      'frame_before': before, 'frame_after': None,
                      'frame_new': False, 'focus': None,
                      'launcher_markers': [], 'record_only': button == 'AC'}
            results.append(record)
            self.note('press %s stream=%s' % (button, stream))
            self.state.press(button)
            record['ack'] = bool(pump_until(
                lambda: self.state.guest.last_result == button, 60,
                '%s_ack' % button))
            if stream:
                def fresh(name=stream, base=before):
                    frame = server.stream_frames.get(name)
                    if frame is None or frame.black:
                        return None
                    if base is not None and frame.sequence <= base:
                        return None
                    return frame
                frame = pump_until(fresh, self.args.step_timeout,
                                   '%s_new_frame' % button)
                current = server.stream_frames.get(stream)
                record['frame_after'] = current.sequence if current else None
                record['frame_new'] = frame is not None
                record['focus'] = getattr(server, 'focus', None)
                record['launcher_markers'] = self.collect_markers(
                    'NAC_TILE_APP_LAUNCH tile=' +
                    home_bar.TILE_BUTTONS[button], limit=3)
                self.snapshot('button-%s' % button.lower())
            if button == 'HOME':
                # HOME is checked by the single-tile path's counted proof;
                # here it is recorded through the bar's own status line.
                record['status'] = self.state.home_status()
                record['pass'] = False
                record['no_claim'] = 'home_proved_separately'
            else:
                record.update(button_verdict(
                    button=button, ack=record['ack'],
                    frame_new=record['frame_new'], focus=record['focus'] == stream,
                    markers=record['launcher_markers'],
                    record_only=button == 'AC'))
            self.write()
        # End state: what the window would now show for every button.
        self.state._refresh_button_states()
        self.summary['button_states'] = dict(self.state.button_state)
        self.summary['ac_state'] = self.state.guest.ac_state
        self.summary['ac_markers'] = self.collect_markers('NAC_HOME_BAR_AC_')
        self.markers['home_bar'] = self.collect_markers('NAC_HOME_BAR_ACK')
        self.summary['markers'] = self.markers
        tile_rows = [r for r in results if r['button'] != 'HOME']
        self.summary['pass'] = all(r.get('pass') for r in tile_rows)
        self.summary['missing'] = [r['button'] for r in tile_rows
                                   if not r.get('pass')]
        self.summary['home_proof'] = 'not_attempted_in_button_mode'
        self.summary['seconds'] = round(time.monotonic() - self.start, 1)
        self.write()
        self.note('buttons pass=%s missing=%s'
                  % (self.summary['pass'], ','.join(self.summary['missing'])))
        if self.args.dump_console:
            try:
                shutil.copy(self.console, self.out / 'console-run.log')
            except OSError:
                pass
        return 0 if self.summary['pass'] else 1

    def console_block(self, start, end):
        """Newest COMPLETE `<start> ... <end>` block, else '' (fail closed)."""
        text = self.console_text()
        if start not in text:
            return ''
        tail = text.rsplit(start, 1)[-1]
        if end not in tail:
            return ''
        return tail.split(end, 1)[0]


def parse_buttons(spec: str) -> list:
    """`--buttons` value -> validated button names (pure; raises ValueError)."""
    buttons = [b.strip().upper() for b in (spec or '').split(',') if b.strip()]
    for button in buttons:
        home_bar.button_action(button)   # raises ValueError for unknown names
    return buttons



def build_argv(witness: Witness, args, *, slot=None):
    """Viewer argv with the slot's ports (NAC_QEMU_SLOT from the gate)."""
    slot = uicontrols_ports.slot_from_env() if slot is None else slot
    argv = ['home-bar-witness', '--mode', 'combined', '--console-commands',
            '--tile-router', '--ports', uicontrols_ports.port_range(slot),
            '--stream-names', uicontrols_ports.stream_names(slot),
            '--scale', str(args.scale),
            '--skip-build', '--headless', '--run-dir', str(witness.run_dir)]
    return argv


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='Gated HOME + one-tile acceptance run for tools/home_bar.py')
    ap.add_argument('--out', type=Path, required=True,
                    help='evidence directory (summary.json + PNGs)')
    ap.add_argument('--tile', choices=TILES, default='media')
    ap.add_argument('--buttons', default='',
                    help='comma list of bar buttons to press once each and '
                         'verify on their own stream (HOME/MEDIA/PHONE/...). '
                         'Replaces the single-tile flow; AC is record-only')
    ap.add_argument('--step-timeout', type=float, default=240.0,
                    help='seconds to wait for one button\'s own new frame')
    ap.add_argument('--run-dir', type=Path,
                    help='lane run directory (default: fresh /tmp/nac-visible-*)')
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--deadline', type=float, default=420.0,
                    help='wall-clock seconds before the run fails closed')
    ap.add_argument('--keep-run-dir', action='store_true',
                    help='do not delete the lane directory on success')
    ap.add_argument('--dump-console', action='store_true',
                    help='copy the run console into the evidence dir before '
                         'the lane directory is removed')
    args = ap.parse_args(argv)
    try:
        args.buttons = parse_buttons(args.buttons)
    except ValueError as exc:
        ap.error(str(exc))
    if args.run_dir and (args.run_dir / 'qmp.sock').exists():
        ap.error('%s already contains qmp.sock; use a fresh run directory'
                 % args.run_dir)

    payload = ROOT / 'emulator-rt/images/rt.cpio.gz'
    if not payload.is_file():
        ap.error('%s is missing; build the guest payload first: '
                 'NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py' % payload)
    # Order: the expensive host build happens right before the granted slot.
    print('HBW preflight payload=%s guest-bundle=present' % payload, flush=True)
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
