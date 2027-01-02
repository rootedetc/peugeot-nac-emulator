#!/usr/bin/env python3
"""Offline checks for the W64 multitouch touchscreen lane.

The static RE in `notes/re/w64-winston-input-caps-2026-12-13.md` proves that the
shipped compositor (`winston`) classifies an evdev device from EVIOCGBIT(0)
alone (FUN_000123a4 @ winston+0x123a4):

    EV_REL (bit 2) -> WL_SEAT_CAPABILITY_POINTER (1)
    EV_KEY (bit 1) -> KEYBOARD (2)   [only for key codes 0..255]
    EV_ABS (bit 3) -> TOUCH (4) via mtdev, i.e. protocol-B MT slots

and that its read/dispatch callback (FUN_00011e38 @ winston+0x11e38) consumes
only ABS_MT_SLOT / ABS_MT_POSITION_X / ABS_MT_POSITION_Y / ABS_MT_TRACKING_ID in
that TOUCH branch. QEMU's `usb-tablet` has EV_ABS ABS_X/ABS_Y + BTN_LEFT and no
ABS_MT_* axis, so it is classified TOUCH and then carries no touch point at all
(the observed `delta_px = 0`).

`NAC_STOCK_MT_TOUCH=1` closes that gap at the kernel input boundary: the shipped
`uinput.ko` (CONFIG_INPUT_UINPUT=m, kernel.config:1455) creates the protocol-B
touchscreen the LVDS panel provides on real hardware, fed from the emulated HID
pointer by `emulator-rt/guest-src/nac_mt_touch_bridge.c`.

These tests pin, offline and without QEMU:
  * the bridge's device plan (the exact capability bits Winston tests) and its
    protocol-B event stream, by executing the same source built for the host and
    replaying a fixture that mirrors the real tablet's event shape;
  * coordinate mapping to the frame extent;
  * the guest helper's fail-open behaviour, rule installation and role-node
    resolution against a throwaway tree;
  * that `nac-input-seat.sh` prefers the MT node when it exists and is
    byte-for-byte unchanged in behaviour when it does not;
  * the launcher wiring: strict flags, `--stock-os`/`NAC_STOCK_INPUT=1`
    prerequisites, unchanged default assembly, exactly eight extra cpio
    members, and the dedicated-unit ordering that makes the node exist
    before the seat script runs.

W66 additions pin the Wave 65 failures: absolute-path module loaders with
per-attempt stderr logging (BusyBox ash `command -v` cannot see external
commands), the /sys/class/misc/uinput/dev mknod fallback, the in-loop sysfs
role link, the dedicated nac-mt-touch.service (wayland.service's shipped
restrict.conf drops CAP_SYS_MODULE), and the seat script's marker-gated
MT poll.

W67 additions pin the Wave 66 live-run failures: the ARM bridge is a
statically linked musl binary (the dynamic glibc-2.18 build segfaulted
inside the shipped Continental eglibc), the USB HID source lookup polls
for up to $WAIT seconds instead of one race-prone check, and the unit is
Type=simple with the mt-touch-active marker created by ExecStartPre
(the shipped systemd v204 readiness path cannot find the sender unit).

Offline only: no QEMU run, no firmware byte read or written beyond the
read-only shipped tree, no host-side input injection.
"""
import os
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRIDGE_SRC = ROOT / 'emulator-rt/guest-src/nac_mt_touch_bridge.c'
BRIDGE_BUILD = ROOT / 'emulator-rt/guest-src/build_nac_mt_touch_bridge.sh'
MT_SCRIPT = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.sh'
MT_RULES = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.rules'
MT_CONF = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.conf'
MT_UNIT = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.service'
SEAT_SCRIPT = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-input-seat.sh'
INPUT_CONF = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/wayland-input.conf'
LAUNCHER = ROOT / 'run-native-qemu.sh'
FIXTURE = ROOT / 'tests/fixtures/nac_mt_touch_replay.txt'

SHIPPED_CONF_TEXT = """fb = /dev/fb0
xkbmap=/usr/share/wayland/evdev-pc105-de.xkm
pointer = /usr/share/wayland/blackpie.png, 3,15
input[1] = /dev/input/localgestures0
input[2] = /dev/input/handwriting0
ignore-evdev = /dev/input/globalgestures0, /dev/input/keys0
plugin = ivi, viv-output, xkb, screenshooter, notify
"""


def _cc():
    for candidate in (os.environ.get('NAC_HOST_CC'), 'cc', 'clang'):
        if candidate and shutil.which(candidate):
            return candidate
    return None


class BridgeReplay(unittest.TestCase):
    """Executes the delivered bridge source (host build) in replay mode."""

    @classmethod
    def setUpClass(cls):
        cls.cc = _cc()
        if cls.cc is None:
            raise unittest.SkipTest('no host C compiler for the replay build')
        cls.tmp = tempfile.mkdtemp(prefix='nac-mt-touch-')
        cls.bin = Path(cls.tmp) / 'nac-mt-touch-bridge'
        proc = subprocess.run(
            [cls.cc, '-O1', '-o', str(cls.bin), str(BRIDGE_SRC)],
            capture_output=True, text=True)
        if proc.returncode != 0:
            raise unittest.SkipTest('host build of the bridge failed: '
                                    + proc.stderr.strip()[:400])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _replay(self, fixture_text, extra=()):
        path = Path(self.tmp) / 'replay.txt'
        path.write_text(fixture_text)
        proc = subprocess.run([str(self.bin), '--replay', str(path), *extra],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        setup = [ln for ln in proc.stdout.splitlines() if ln.startswith('SETUP')]
        emit = [ln for ln in proc.stdout.splitlines() if ln.startswith('EMIT')]
        return setup, emit

    def _run_source_harness(self, source):
        """Compile a harness that #includes the bridge source (so the guest-
        path internals are reachable) and run it, returning its stdout."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'harness'
            proc = subprocess.run(
                [self.cc, '-O1', '-I', str(BRIDGE_SRC.parent), '-x', 'c', '-',
                 '-o', str(binary)],
                input=source, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            proc = subprocess.run([str(binary)], capture_output=True, text=True,
                                  timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return proc.stdout

    # ---------------------------------------------------------------- plan
    def test_setup_plan_is_the_capability_set_winston_tests(self):
        """EV_ABS + protocol-B MT axes + BTN_TOUCH: TOUCH cap, mtdev slots."""
        setup, _ = self._replay(
            (ROOT / 'tests/fixtures/nac_mt_touch_replay.txt').read_text())
        for expected in (
            'SETUP name=NAC MT Touch',
            'SETUP EVBIT EV_SYN',
            'SETUP EVBIT EV_KEY',
            'SETUP EVBIT EV_ABS',          # -> Winston caps bit 4 (TOUCH)
            'SETUP KEYBIT BTN_TOUCH',      # mtdev legacy/single-touch marker
            'SETUP KEYBIT BTN_TOOL_FINGER',
            'SETUP ABSBIT ABS_MT_SLOT',    # protocol B slot machine
            'SETUP ABSBIT ABS_MT_TRACKING_ID',
            'SETUP ABSBIT ABS_MT_POSITION_X',
            'SETUP ABSBIT ABS_MT_POSITION_Y',
            'SETUP PROP INPUT_PROP_DIRECT',
            'SETUP ABSINFO ABS_MT_SLOT min=0 max=9',
            'SETUP ABSINFO ABS_MT_TRACKING_ID min=-1 max=65535',
        ):
            self.assertIn(expected, setup)
        # No EV_REL: that is the only capability path to a wl_pointer in
        # Winston, and this device must not pretend to be a relative mouse.
        self.assertNotIn('SETUP EVBIT EV_REL', setup)
        # No plain ABS_X/ABS_Y: the MT axes are what the dispatcher consumes.
        self.assertFalse([ln for ln in setup if ln.startswith('SETUP ABSBIT ABS_X')])

    # ------------------------------------------------------------- streams
    def test_click_emits_protocol_b_down_move_up(self):
        _, emit = self._replay(FIXTURE.read_text())
        self.assertEqual(emit, [
            # press: slot 0, new tracking id (starts at 1, W71: winston's slot
            # ids calloc to 0 and its TID handler skips unchanged ids, so id 0
            # would make the first click a no-op), position, BTN_TOUCH
            'EMIT EV_ABS ABS_MT_SLOT 0',
            'EMIT EV_ABS ABS_MT_TRACKING_ID 1',
            'EMIT EV_ABS ABS_MT_POSITION_X 16384',
            'EMIT EV_ABS ABS_MT_POSITION_Y 16384',
            'EMIT EV_KEY BTN_TOUCH 1',
            'EMIT EV_KEY BTN_TOOL_FINGER 1',
            'EMIT EV_SYN SYN_REPORT 0',
            # drag
            'EMIT EV_ABS ABS_MT_SLOT 0',
            'EMIT EV_ABS ABS_MT_POSITION_X 16384',
            'EMIT EV_ABS ABS_MT_POSITION_Y 16384',
            'EMIT EV_SYN SYN_REPORT 0',
            'EMIT EV_ABS ABS_MT_SLOT 0',
            'EMIT EV_ABS ABS_MT_POSITION_X 8192',
            'EMIT EV_ABS ABS_MT_POSITION_Y 8192',
            'EMIT EV_SYN SYN_REPORT 0',
            # release
            'EMIT EV_ABS ABS_MT_SLOT 0',
            'EMIT EV_ABS ABS_MT_TRACKING_ID -1',
            'EMIT EV_KEY BTN_TOUCH 0',
            'EMIT EV_KEY BTN_TOOL_FINGER 0',
            'EMIT EV_SYN SYN_REPORT 0',
        ])

    def test_hover_without_button_emits_nothing(self):
        """A pointer move with no button must not create a phantom touch."""
        _, emit = self._replay(
            'EV_ABS ABS_X 4096\nEV_ABS ABS_Y 2048\nEV_SYN SYN_REPORT 0\n'
            'EV_ABS ABS_X 100\nEV_SYN SYN_REPORT 0\n')
        self.assertEqual(emit, [])

    def test_second_click_gets_a_new_tracking_id(self):
        _, emit = self._replay(
            'EV_KEY BTN_LEFT 1\nEV_SYN SYN_REPORT 0\n'
            'EV_KEY BTN_LEFT 0\nEV_SYN SYN_REPORT 0\n'
            'EV_KEY BTN_LEFT 1\nEV_SYN SYN_REPORT 0\n'
            'EV_KEY BTN_LEFT 0\nEV_SYN SYN_REPORT 0\n')
        # every press gets a fresh tracking id (first is 1, W71); every release is -1
        ids = [ln for ln in emit if ln.startswith('EMIT EV_ABS ABS_MT_TRACKING_ID')]
        self.assertEqual(ids, [
            'EMIT EV_ABS ABS_MT_TRACKING_ID 1',
            'EMIT EV_ABS ABS_MT_TRACKING_ID -1',
            'EMIT EV_ABS ABS_MT_TRACKING_ID 2',
            'EMIT EV_ABS ABS_MT_TRACKING_ID -1',
        ])

    def test_duplicate_press_is_not_a_second_touch(self):
        _, emit = self._replay(
            'EV_KEY BTN_LEFT 1\nEV_SYN SYN_REPORT 0\n'
            'EV_KEY BTN_LEFT 1\nEV_SYN SYN_REPORT 0\n')
        self.assertEqual(len([ln for ln in emit if 'BTN_TOUCH 1' in ln]), 1)

    def test_release_without_press_is_ignored(self):
        _, emit = self._replay('EV_KEY BTN_LEFT 0\nEV_SYN SYN_REPORT 0\n')
        self.assertEqual(emit, [])

    def test_coordinates_scale_to_the_frame_extent(self):
        setup, emit = self._replay(
            'EV_ABS ABS_X 16384\nEV_ABS ABS_Y 8192\nEV_KEY BTN_LEFT 1\n'
            'EV_SYN SYN_REPORT 0\n',
            extra=('--dst-max-x', '1919', '--dst-max-y', '719'))
        self.assertIn('SETUP ABSINFO ABS_MT_POSITION_X min=0 max=1919', setup)
        self.assertIn('SETUP ABSINFO ABS_MT_POSITION_Y min=0 max=719', setup)
        self.assertIn('SETUP MAP src_x=0,32767 src_y=0,32767 dst_x=1919 dst_y=719',
                      setup)
        # 16384/32767 -> 959,  8192/32767 -> 179
        self.assertIn('EMIT EV_ABS ABS_MT_POSITION_X 959', emit)
        self.assertIn('EMIT EV_ABS ABS_MT_POSITION_Y 179', emit)

    def test_corner_samples_hit_the_extent_ends(self):
        _, emit = self._replay(
            'EV_ABS ABS_X 32767\nEV_ABS ABS_Y 32767\nEV_KEY BTN_LEFT 1\n'
            'EV_SYN SYN_REPORT 0\nEV_ABS ABS_X 0\nEV_ABS ABS_Y 0\n'
            'EV_SYN SYN_REPORT 0\n',
            extra=('--dst-max-x', '1919', '--dst-max-y', '719'))
        self.assertIn('EMIT EV_ABS ABS_MT_POSITION_X 1919', emit)
        self.assertIn('EMIT EV_ABS ABS_MT_POSITION_Y 719', emit)
        # the drag back to (0,0) maps to the origin, in a report of its own
        tail = emit[-4:]
        self.assertEqual(tail, [
            'EMIT EV_ABS ABS_MT_SLOT 0',
            'EMIT EV_ABS ABS_MT_POSITION_X 0',
            'EMIT EV_ABS ABS_MT_POSITION_Y 0',
            'EMIT EV_SYN SYN_REPORT 0',
        ])

    def test_bad_arguments_are_refused(self):
        proc = subprocess.run([str(self.bin), '--nope'], capture_output=True,
                              text=True)
        self.assertEqual(proc.returncode, 2)
        proc = subprocess.run([str(self.bin)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        proc = subprocess.run([str(self.bin), '--replay', '/nonexistent'],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 3)

    def test_missing_source_device_is_a_clean_failure(self):
        proc = subprocess.run([str(self.bin), '--source', '/nonexistent'],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 3)
        self.assertIn('source=open-failed', proc.stderr)

    def test_guest_emit_logging_bounded_payload_unbounded_counters(self):
        """W68 bounded the guest emit logging at 5 press + 5 release lines
        and then logged nothing, which froze mt-bridge.log at 12 lines and
        confounded the 2027-01 click-delivery regression evidence (clicks
        6+ were indistinguishable from clicks never arriving). The detailed
        payload (tid/coordinates) stays bounded at NAC_MT_EMIT_LOG_MAX per
        kind, but every event beyond that still logs a counter-only
        NAC_MT_TOUCH_EMIT line with the unbounded cumulative totals, to
        stderr (-> mt-bridge.log) and the /dev/console mirror; stdout is
        line-buffered so mt-bridge.log is a live trace, not a flush-at-exit
        buffer."""
        text = BRIDGE_SRC.read_text()
        self.assertIn('NAC_MT_TOUCH_EMIT press', text)
        self.assertIn('NAC_MT_TOUCH_EMIT release', text)
        self.assertIn('#define NAC_MT_EMIT_LOG_MAX 5', text)
        self.assertIn('emit_press_total', text)
        self.assertIn('emit_release_total', text)
        self.assertIn('press_total=%lu', text)
        self.assertIn('release_total=%lu', text)
        self.assertIn('setvbuf(stdout, NULL, _IOLBF, 0)', text)
        self.assertIn('open("/dev/console", O_WRONLY)', text)
        self.assertIn('bridge_console_write', text)

    def test_guest_emit_counters_continue_past_the_detailed_window(self):
        """Functional check of the guest logging path (sink->fd >= 0): seven
        press+release cycles must yield the 5 detailed payload lines per
        kind followed by counter-only lines whose cumulative totals keep
        counting, on BOTH the stderr (mt-bridge.log) path and the
        /dev/console mirror."""
        out = self._run_source_harness(r"""
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#define main bridge_main
#include "nac_mt_touch_bridge.c"
#undef main
static ssize_t read_all(int fd, char *buf, size_t cap) {
    ssize_t total = 0, n;
    while (total < (ssize_t)cap - 1 &&
           (n = read(fd, buf + total, cap - 1 - (size_t)total)) > 0)
        total += n;
    buf[total] = 0;
    return total;
}
int main(void) {
    int err_pipe[2], con_pipe[2];
    static char err_buf[8192], con_buf[8192];
    struct emit_sink sink;
    struct mt_state st;
    int i;
    sink.fd = open("/dev/null", O_WRONLY);  /* guest path needs fd >= 0 */
    sink.pending = 0;
    memset(&st, 0, sizeof(st));
    st.tracking_id = 1;  /* mirror run_guest/run_replay init (W71) */
    if (sink.fd < 0 || pipe(err_pipe) || pipe(con_pipe))
        return 1;
    dup2(err_pipe[1], 2);              /* capture stderr -> mt-bridge.log */
    bridge_console_fd = con_pipe[1];    /* capture the /dev/console mirror */
    for (i = 0; i < 7; i++) {
        handle_source_event(&sink, &st, EV_KEY, BTN_LEFT, 1);
        handle_source_event(&sink, &st, EV_SYN, SYN_REPORT, 0);
        handle_source_event(&sink, &st, EV_KEY, BTN_LEFT, 0);
        handle_source_event(&sink, &st, EV_SYN, SYN_REPORT, 0);
    }
    fflush(stderr);
    close(2);
    close(err_pipe[1]);
    close(con_pipe[1]);
    if (read_all(err_pipe[0], err_buf, sizeof(err_buf)) == 0) return 1;
    if (read_all(con_pipe[0], con_buf, sizeof(con_buf)) == 0) return 1;
    printf("===STDERR===\n%s===CONSOLE===\n%s===END===\n", err_buf, con_buf);
    return 0;
}
""")
        err_text = out.split('===STDERR===\n', 1)[1].split('===CONSOLE===', 1)[0]
        con_text = out.split('===CONSOLE===\n', 1)[1].split('===END===', 1)[0]
        press = [ln for ln in err_text.splitlines()
                 if ln.startswith('NAC_MT_TOUCH_EMIT press')]
        release = [ln for ln in err_text.splitlines()
                   if ln.startswith('NAC_MT_TOUCH_EMIT release')]
        self.assertEqual(len(press), 7, err_text)
        self.assertEqual(len(release), 7, err_text)
        # the bounded detailed payload is unchanged for the first five
        self.assertEqual(press[0],
                         'NAC_MT_TOUCH_EMIT press n=1 tid=1 src_x=0 src_y=0 '
                         'mt_x=0 mt_y=0')
        for i, ln in enumerate(press[1:5], 2):
            self.assertIn(f'press n={i} tid={i} ', ln)
            self.assertIn('src_x=', ln)
        self.assertEqual(release[0],
                         'NAC_MT_TOUCH_EMIT release n=1 src_x=0 src_y=0 '
                         'mt_x=0 mt_y=0')
        # beyond five: counter-only lines, the totals keep counting
        self.assertEqual(press[5],
                         'NAC_MT_TOUCH_EMIT press n=6 press_total=6 '
                         'release_total=5')
        self.assertEqual(press[6],
                         'NAC_MT_TOUCH_EMIT press n=7 press_total=7 '
                         'release_total=6')
        self.assertEqual(release[5],
                         'NAC_MT_TOUCH_EMIT release n=6 press_total=6 '
                         'release_total=6')
        self.assertEqual(release[6],
                         'NAC_MT_TOUCH_EMIT release n=7 press_total=7 '
                         'release_total=7')
        self.assertNotIn('tid=', press[5])
        self.assertNotIn('src_x=', press[6])
        # the console mirror carries exactly the same lines
        self.assertEqual(
            [ln for ln in con_text.splitlines() if 'NAC_MT_TOUCH_EMIT' in ln],
            [ln for ln in err_text.splitlines() if 'NAC_MT_TOUCH_EMIT' in ln])

    def test_replay_stays_silent_on_the_guest_emit_channel(self):
        """Replay mode's EMIT stdout lines are the observable stream; the
        guest-only NAC_MT_TOUCH_EMIT mirroring must not leak into the
        replay stderr (sink->fd < 0 guard)."""
        path = Path(self.tmp) / 'replay2.txt'
        path.write_text(FIXTURE.read_text())
        proc = subprocess.run([str(self.bin), '--replay', str(path)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn('NAC_MT_TOUCH_EMIT', proc.stderr)
        self.assertIn('EMIT EV_KEY BTN_TOUCH 1',
                      [ln for ln in proc.stdout.splitlines()
                       if ln.startswith('EMIT')])


class GuestScripts(unittest.TestCase):
    """Executes the delivered shell helpers against a throwaway tree."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='nac-mt-touch-sh-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def _tree(self):
        tree = self.tmp / 'root'
        (tree / 'run/nac-full').mkdir(parents=True, exist_ok=True)
        (tree / 'etc/wayland').mkdir(parents=True, exist_ok=True)
        (tree / 'etc/wayland/compositor.conf').write_text(SHIPPED_CONF_TEXT)
        (tree / 'dev/input').mkdir(parents=True, exist_ok=True)
        return tree

    def test_scripts_are_shell_clean(self):
        for script in (MT_SCRIPT, SEAT_SCRIPT):
            proc = subprocess.run(['sh', '-n', str(script)], capture_output=True,
                                  text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_helper_installs_the_udev_role_rule_into_run(self):
        tree = self._tree()
        rules_dir = tree / 'run/udev/rules.d'
        log = self.tmp / 'console.log'
        subprocess.run(
            ['sh', str(MT_SCRIPT)],
            env={**os.environ,
                 'NAC_MT_LOG': str(log),
                 'NAC_MT_RULES_SRC': str(MT_RULES),
                 'NAC_MT_RULES_DIR': str(rules_dir),
                 'NAC_MT_DIR': str(tree / 'run/nac-input'),
                 'NAC_MT_UINPUT': str(tree / 'dev/uinput'),   # absent -> fail-open
                 'NAC_MT_SOURCE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_MT_WAIT': '1',
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_MT_TOUCH_BEGIN', out)
        self.assertIn(f'NAC_MT_TOUCH rules=installed path={rules_dir}/62-nac-mt-touch.rules', out)
        self.assertTrue((rules_dir / '62-nac-mt-touch.rules').exists())
        # No uinput in the throwaway tree: fail open, no node, still exit 0.
        self.assertIn('NAC_MT_TOUCH state=no-uinput', out)
        self.assertIn('NAC_MT_TOUCH_DONE', out)

    def test_helper_fails_open_without_a_source_device(self):
        tree = self._tree()
        log = self.tmp / 'console.log'
        (tree / 'dev/uinput').write_text('')
        bridge = self.tmp / 'bridge-stub'
        bridge.write_text('#!/bin/sh\nexit 0\n')
        bridge.chmod(0o755)
        subprocess.run(
            ['sh', str(MT_SCRIPT)],
            env={**os.environ,
                 'NAC_MT_LOG': str(log),
                 'NAC_MT_RULES_SRC': str(MT_RULES),
                 'NAC_MT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_MT_UINPUT': str(tree / 'dev/uinput'),
                 'NAC_MT_SOURCE': str(tree / 'dev/input/absent'),
                 'NAC_MT_BRIDGE': str(bridge),
                 'NAC_MT_SYSFS_INPUT': str(tree / 'sys/input'),
                 'NAC_MT_DEV_INPUT': str(tree / 'dev/input'),
                 'NAC_MT_WAIT': '1',
                 'NAC_MT_DIR': str(tree / 'run/nac-input'),
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        # W67: the no-source failure is only reported once the bounded
        # poll has expired (WAIT=1 -> waited=1s), not on the first check.
        self.assertIn('NAC_MT_TOUCH state=no-source', out)
        self.assertIn('waited=1s', out)
        self.assertIn('NAC_MT_TOUCH_DONE', out)

    def test_helper_waits_for_the_delayed_sysfs_tablet_source(self):
        """W67: USB HID probing races the source lookup (Wave 66 Slot 3).

        The sysfs tablet device only appears ~2 s into the run; the
        bounded poll must resolve it (waited>=1s) and go on to start the
        bridge, instead of failing open with state=no-source on the
        first check.
        """
        tree = self._tree()
        log = self.tmp / 'console.log'
        (tree / 'dev/uinput').write_text('')
        role = tree / 'dev/input/nac-touch0'
        bridge = self.tmp / 'bridge-stub'
        bridge.write_text('#!/bin/sh\nsleep 0.3\ntouch "%s"\nsleep 2\n' % role)
        bridge.chmod(0o755)

        def appear():
            name_file = tree / 'sys/input/event3/device/name'
            name_file.parent.mkdir(parents=True, exist_ok=True)
            name_file.write_text('QEMU USB Tablet\n')
            (tree / 'dev/input/event3').write_text('')

        timer = threading.Timer(2, appear)
        timer.start()
        try:
            subprocess.run(
                ['sh', str(MT_SCRIPT)],
                env={**os.environ,
                     'NAC_MT_LOG': str(log),
                     'NAC_MT_RULES_SRC': str(MT_RULES),
                     'NAC_MT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                     'NAC_MT_UINPUT': str(tree / 'dev/uinput'),
                     'NAC_MT_SOURCE': str(tree / 'dev/input/nac-tablet0'),
                     'NAC_MT_ROLE': str(role),
                     'NAC_MT_BRIDGE': str(bridge),
                     'NAC_MT_BRIDGE_LOG': str(self.tmp / 'bridge.log'),
                     'NAC_MT_SYSFS_INPUT': str(tree / 'sys/input'),
                     'NAC_MT_DEV_INPUT': str(tree / 'dev/input'),
                     'NAC_MT_WAIT': '10',
                     'NAC_MT_DIR': str(tree / 'run/nac-input'),
                     'PATH': '/bin:/usr/bin'},
                capture_output=True, text=True, timeout=60)
        finally:
            timer.cancel()
        out = log.read_text()
        self.assertNotIn('state=no-source', out)
        resolved = re.search(
            r'source-resolved devnode=.* via=sysfs waited=(\d+)s', out)
        self.assertIsNotNone(resolved, out)
        self.assertGreaterEqual(int(resolved.group(1)), 1)
        self.assertIn('NAC_MT_TOUCH bridge=started', out)
        self.assertIn('NAC_MT_TOUCH state=ready', out)
        self.assertIn('NAC_MT_TOUCH_DONE', out)

    def test_helper_wires_the_bridge_and_resolves_the_role_node(self):
        """Bridge stub creates the role node, like uinput+udev would.

        W66: the script now waits on the bridge (dedicated-unit foreground
        model), so the stub sleeps briefly. W67: the unit is Type=simple and
        sends no readiness notification; the active marker must survive the
        ready path so the seat script's marker-gated poll can bind the node.
        """
        tree = self._tree()
        log = self.tmp / 'console.log'
        (tree / 'dev/uinput').write_text('')
        (tree / 'dev/input/nac-tablet0').write_text('')
        role = tree / 'dev/input/nac-touch0'
        bridge = self.tmp / 'bridge-stub'
        bridge.write_text('#!/bin/sh\nsleep 0.3\ntouch "%s"\nsleep 2\n' % role)
        bridge.chmod(0o755)
        subprocess.run(
            ['sh', str(MT_SCRIPT)],
            env={**os.environ,
                 'NAC_MT_LOG': str(log),
                 'NAC_MT_RULES_SRC': str(MT_RULES),
                 'NAC_MT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_MT_UINPUT': str(tree / 'dev/uinput'),
                 'NAC_MT_SOURCE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_MT_ROLE': str(role),
                 'NAC_MT_BRIDGE': str(bridge),
                 'NAC_MT_BRIDGE_LOG': str(self.tmp / 'bridge.log'),
                 'NAC_MT_WAIT': '5',
                 'NAC_MT_DIR': str(tree / 'run/nac-input'),
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_MT_TOUCH uinput=present', out)
        self.assertIn('NAC_MT_TOUCH bridge=started', out)
        self.assertIn('NAC_MT_TOUCH state=ready', out)
        self.assertIn(f'NAC_MT_TOUCH node={role} source=udev', out)
        self.assertIn('NAC_MT_TOUCH_DONE', out)
        # W67 Type=simple: no readiness notification is sent any more.
        self.assertNotIn('notify=ready', out)
        self.assertTrue((tree / 'run/nac-input/mt-touch-active').exists())

    def test_helper_loads_uinput_via_absolute_loader_chain(self):
        """W66: stubbed bare `insmod` (PATH) loads the shipped .ko path.

        /sbin/insmod is absent on the host tree and must be skipped by the
        [ -x ] guard; the bare-insmod attempt logs the exact loader and the
        loader's first stderr line, then the flow reaches the no-bridge
        fail-open exit (marker removed, DONE printed).
        """
        tree = self._tree()
        log = self.tmp / 'console.log'
        ko = (tree / 'mods/3.10.53/kernel/drivers/input/misc/uinput.ko')
        ko.parent.mkdir(parents=True, exist_ok=True)
        ko.write_text('')
        stubbin = self.tmp / 'stubbin'
        stubbin.mkdir()
        insmod = stubbin / 'insmod'
        insmod.write_text(
            '#!/bin/sh\necho "stub-insmod loaded $@" >&2\ntouch "%s"\n'
            % (tree / 'dev/uinput'))
        insmod.chmod(0o755)
        subprocess.run(
            ['sh', str(MT_SCRIPT)],
            env={**os.environ,
                 'NAC_MT_LOG': str(log),
                 'NAC_MT_RULES_SRC': str(MT_RULES),
                 'NAC_MT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_MT_MODULES': str(tree / 'mods'),
                 'NAC_MT_UINPUT': str(tree / 'dev/uinput'),
                 'NAC_MT_SOURCE': str(tree / 'dev/input/absent'),
                 'NAC_MT_BRIDGE': str(self.tmp / 'no-bridge'),
                 'NAC_MT_WAIT': '1',
                 'NAC_MT_DIR': str(tree / 'run/nac-input'),
                 'NAC_MT_PATH': f'{stubbin}:/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn(f'NAC_MT_TOUCH uinput-ko path={ko}', out)
        self.assertIn('NAC_MT_TOUCH uinput=try loader=insmod', out)
        self.assertIn('NAC_MT_TOUCH uinput=loaded loader=insmod', out)
        self.assertIn('stub-insmod loaded', out)
        self.assertIn('NAC_MT_TOUCH state=no-source', out)
        self.assertIn('NAC_MT_TOUCH_DONE', out)
        self.assertFalse((tree / 'run/nac-input/mt-touch-active').exists())

    def test_helper_mknods_uinput_from_sysfs_when_devtmpfs_is_silent(self):
        """W66: module present in sysfs, /dev/uinput absent -> mknod c maj min
        read from the fake /sys/class/misc/uinput/dev (5:99, not the default)."""
        tree = self._tree()
        log = self.tmp / 'console.log'
        (tree / 'sys/module/uinput').mkdir(parents=True)
        (tree / 'uinput-dev').write_text('5:99\n')
        stubbin = self.tmp / 'stubbin'
        stubbin.mkdir()
        mknod_args = self.tmp / 'mknod.args'
        mknod = stubbin / 'mknod'
        mknod.write_text(
            '#!/bin/sh\nprintf \'%%s\' "$*" > "%s"\ntouch "$1"\n' % mknod_args)
        mknod.chmod(0o755)
        subprocess.run(
            ['sh', str(MT_SCRIPT)],
            env={**os.environ,
                 'NAC_MT_LOG': str(log),
                 'NAC_MT_RULES_SRC': str(MT_RULES),
                 'NAC_MT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_MT_MODULES': str(tree / 'no-modules'),
                 'NAC_MT_MODULE_SYSFS': str(tree / 'sys/module'),
                 'NAC_MT_UINPUT_SYSFS': str(tree / 'uinput-dev'),
                 'NAC_MT_UINPUT': str(tree / 'dev/uinput'),
                 'NAC_MT_SOURCE': str(tree / 'dev/input/absent'),
                 'NAC_MT_BRIDGE': str(self.tmp / 'no-bridge'),
                 'NAC_MT_WAIT': '1',
                 'NAC_MT_DIR': str(tree / 'run/nac-input'),
                 'NAC_MT_PATH': f'{stubbin}:/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_MT_TOUCH uinput=mknod ', out)
        self.assertIn('dev=5:99', out)
        self.assertIn('c 5 99', mknod_args.read_text())
        self.assertTrue((tree / 'dev/uinput').exists())
        self.assertIn('NAC_MT_TOUCH state=no-source', out)

    def test_helper_links_the_role_node_from_sysfs_inside_the_wait(self):
        """W66: no udev role node; the in-loop sysfs scan links it at once."""
        tree = self._tree()
        log = self.tmp / 'console.log'
        (tree / 'dev/uinput').write_text('')
        (tree / 'dev/input/nac-tablet0').write_text('')
        (tree / 'dev/input/event7').write_text('')
        name_file = tree / 'sys/input/event7/device/name'
        name_file.parent.mkdir(parents=True, exist_ok=True)
        name_file.write_text('NAC MT Touch\n')
        bridge = self.tmp / 'bridge-stub'
        bridge.write_text('#!/bin/sh\nsleep 2\n')
        bridge.chmod(0o755)
        role = tree / 'dev/input/nac-touch0'
        subprocess.run(
            ['sh', str(MT_SCRIPT)],
            env={**os.environ,
                 'NAC_MT_LOG': str(log),
                 'NAC_MT_RULES_SRC': str(MT_RULES),
                 'NAC_MT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_MT_UINPUT': str(tree / 'dev/uinput'),
                 'NAC_MT_SOURCE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_MT_ROLE': str(role),
                 'NAC_MT_BRIDGE': str(bridge),
                 'NAC_MT_SYSFS_INPUT': str(tree / 'sys/input'),
                 'NAC_MT_DEV_INPUT': str(tree / 'dev/input'),
                 'NAC_MT_WAIT': '5',
                 'NAC_MT_DIR': str(tree / 'run/nac-input'),
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn(f'NAC_MT_TOUCH node={role} source=sysfs', out)
        self.assertIn('waited=0s', out)
        self.assertEqual(os.readlink(role), str(tree / 'dev/input/event7'))
        self.assertIn('NAC_MT_TOUCH state=ready', out)

    def test_bridge_log_is_dumped_bounded_on_bridge_exit(self):
        """W68: when the bridge exits, the script surfaces the first 30
        mt-bridge.log lines on the console as NAC_MT_TOUCH_LOG (the witness
        has no guest shell access, so this dump is the only path by which
        setup/emit proof reaches a preserved console.log)."""
        tree = self._tree()
        log = self.tmp / 'console.log'
        (tree / 'dev/uinput').write_text('')
        (tree / 'dev/input/nac-tablet0').write_text('')
        role = tree / 'dev/input/nac-touch0'
        bridge = self.tmp / 'bridge-stub'
        bridge.write_text(
            '#!/bin/sh\n'
            'echo "NAC_MT_TOUCH_EMIT press n=1 tid=0 src_x=1861 src_y=6471 '
            'mt_x=1861 mt_y=6471"\n'
            'i=0\n'
            'while [ $i -lt 39 ]; do echo "stub-line-$i"; i=$((i + 1)); done\n'
            'touch "%s"\n'
            'sleep 1\n' % role)
        bridge.chmod(0o755)
        subprocess.run(
            ['sh', str(MT_SCRIPT)],
            env={**os.environ,
                 'NAC_MT_LOG': str(log),
                 'NAC_MT_RULES_SRC': str(MT_RULES),
                 'NAC_MT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_MT_UINPUT': str(tree / 'dev/uinput'),
                 'NAC_MT_SOURCE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_MT_ROLE': str(role),
                 'NAC_MT_BRIDGE': str(bridge),
                 'NAC_MT_BRIDGE_LOG': str(self.tmp / 'bridge.log'),
                 'NAC_MT_WAIT': '5',
                 'NAC_MT_DIR': str(tree / 'run/nac-input'),
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_MT_TOUCH bridge=exited', out)
        dumped = [ln for ln in out.splitlines()
                  if ln.startswith('NAC_MT_TOUCH_LOG ')]
        # bounded: exactly the first 30 bridge-log lines, first = emit proof
        self.assertEqual(len(dumped), 30, out)
        self.assertIn('NAC_MT_TOUCH_EMIT press n=1', dumped[0])
        self.assertNotIn('stub-line-38', out)

    def test_seat_script_prefers_the_mt_node_when_it_exists(self):
        tree = self._tree()
        (tree / 'dev/input/nac-touch0').write_text('')
        (tree / 'dev/input/nac-tablet0').write_text('')
        log = self.tmp / 'seat.log'
        subprocess.run(
            ['sh', str(SEAT_SCRIPT)],
            env={**os.environ,
                 'NAC_INPUT_LOG': str(log),
                 'NAC_INPUT_RULES_SRC': str(
                     ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-input-tablet.rules'),
                 'NAC_INPUT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_INPUT_SRC': str(tree / 'etc/wayland/compositor.conf'),
                 'NAC_INPUT_DIR': str(tree / 'run/nac-input'),
                 'NAC_INPUT_ROLE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_INPUT_MT_ROLE': str(tree / 'dev/input/nac-touch0'),
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_INPUT_SEAT node=%s source=mt-bridge' %
                      (tree / 'dev/input/nac-touch0'), out)
        generated = (tree / 'run/nac-input/compositor.conf').read_text()
        self.assertIn('input[1] = %s' % (tree / 'dev/input/nac-touch0'), generated)
        # the shipped file is never the write target
        self.assertEqual((tree / 'etc/wayland/compositor.conf').read_text(),
                         SHIPPED_CONF_TEXT)

    def test_seat_script_keeps_the_w63_tablet_behaviour_without_mt_node(self):
        tree = self._tree()
        (tree / 'dev/input/nac-tablet0').write_text('')
        log = self.tmp / 'seat.log'
        subprocess.run(
            ['sh', str(SEAT_SCRIPT)],
            env={**os.environ,
                 'NAC_INPUT_LOG': str(log),
                 'NAC_INPUT_RULES_SRC': str(
                     ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-input-tablet.rules'),
                 'NAC_INPUT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_INPUT_SRC': str(tree / 'etc/wayland/compositor.conf'),
                 'NAC_INPUT_DIR': str(tree / 'run/nac-input'),
                 'NAC_INPUT_ROLE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_INPUT_MT_ROLE': str(tree / 'dev/input/nac-touch0'),
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_INPUT_SEAT node=%s source=udev' %
                      (tree / 'dev/input/nac-tablet0'), out)
        self.assertNotIn('source=mt-bridge', out)
        generated = (tree / 'run/nac-input/compositor.conf').read_text()
        self.assertIn('input[1] = %s' % (tree / 'dev/input/nac-tablet0'), generated)

    def test_seat_script_polls_for_the_mt_node_behind_the_marker(self):
        """W66: marker present, node not yet linked -> bounded poll links it
        via the sysfs name scan and binds seat 1 to the MT node."""
        tree = self._tree()
        (tree / 'dev/input/nac-tablet0').write_text('')
        (tree / 'dev/input/event9').write_text('')
        name_file = tree / 'sys/input/event9/device/name'
        name_file.parent.mkdir(parents=True, exist_ok=True)
        name_file.write_text('NAC MT Touch\n')
        (tree / 'run/nac-input').mkdir(parents=True, exist_ok=True)
        (tree / 'run/nac-input/mt-touch-active').write_text('')
        log = self.tmp / 'seat.log'
        role_mt = tree / 'dev/input/nac-touch0'
        subprocess.run(
            ['sh', str(SEAT_SCRIPT)],
            env={**os.environ,
                 'NAC_INPUT_LOG': str(log),
                 'NAC_INPUT_RULES_SRC': str(
                     ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-input-tablet.rules'),
                 'NAC_INPUT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_INPUT_SRC': str(tree / 'etc/wayland/compositor.conf'),
                 'NAC_INPUT_DIR': str(tree / 'run/nac-input'),
                 'NAC_INPUT_ROLE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_INPUT_MT_ROLE': str(role_mt),
                 'NAC_INPUT_SYSFS_INPUT': str(tree / 'sys/input'),
                 'NAC_INPUT_DEV_INPUT': str(tree / 'dev/input'),
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_INPUT_SEAT mt-wait=ready', out)
        self.assertIn('NAC_INPUT_SEAT node=%s source=mt-bridge' % role_mt, out)
        self.assertEqual(os.readlink(role_mt), str(tree / 'dev/input/event9'))
        generated = (tree / 'run/nac-input/compositor.conf').read_text()
        self.assertIn('input[1] = %s' % role_mt, generated)

    def test_seat_script_mt_wait_times_out_to_the_tablet_node(self):
        """W66: marker present but no MT device ever appears -> bounded wait,
        then the unchanged W63 tablet behaviour."""
        tree = self._tree()
        (tree / 'dev/input/nac-tablet0').write_text('')
        (tree / 'run/nac-input').mkdir(parents=True, exist_ok=True)
        (tree / 'run/nac-input/mt-touch-active').write_text('')
        log = self.tmp / 'seat.log'
        subprocess.run(
            ['sh', str(SEAT_SCRIPT)],
            env={**os.environ,
                 'NAC_INPUT_LOG': str(log),
                 'NAC_INPUT_RULES_SRC': str(
                     ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-input-tablet.rules'),
                 'NAC_INPUT_RULES_DIR': str(tree / 'run/udev/rules.d'),
                 'NAC_INPUT_SRC': str(tree / 'etc/wayland/compositor.conf'),
                 'NAC_INPUT_DIR': str(tree / 'run/nac-input'),
                 'NAC_INPUT_ROLE': str(tree / 'dev/input/nac-tablet0'),
                 'NAC_INPUT_MT_ROLE': str(tree / 'dev/input/nac-touch0'),
                 'NAC_INPUT_SYSFS_INPUT': str(tree / 'sys/input'),
                 'NAC_INPUT_MT_WAIT': '1',
                 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True, timeout=60)
        out = log.read_text()
        self.assertIn('NAC_INPUT_SEAT mt-wait=timeout', out)
        self.assertIn('NAC_INPUT_SEAT node=%s source=udev' %
                      (tree / 'dev/input/nac-tablet0'), out)
        generated = (tree / 'run/nac-input/compositor.conf').read_text()
        self.assertIn('input[1] = %s' % (tree / 'dev/input/nac-tablet0'),
                      generated)

    def test_mt_dedicated_unit_orders_before_wayland(self):
        """W66/W67: bridge in its own Type=simple unit (CAP_SYS_MODULE);
        the wayland drop-in only pulls+orders it. W67 dropped Type=notify:
        the shipped systemd v204 readiness path cannot find the sender
        unit, so the unit instead creates the mt-touch-active marker in
        ExecStartPre (run synchronously before the After= edge to
        wayland.service is released) and the script sends no notification.
        """
        conf = MT_CONF.read_text()
        self.assertIn('Wants=nac-mt-touch.service', conf)
        self.assertIn('After=nac-mt-touch.service', conf)
        self.assertNotIn('ExecStartPre=', conf)
        unit = MT_UNIT.read_text()
        # functional (non-comment) lines only: the header comment still
        # explains why the old Type=notify design was dropped
        unit_code = '\n'.join(
            ln for ln in unit.splitlines() if not ln.lstrip().startswith('#'))
        self.assertIn('Type=simple', unit_code)
        self.assertNotIn('Type=notify', unit_code)
        self.assertNotIn('NotifyAccess', unit_code)
        self.assertNotIn('systemd-notify', unit_code)
        self.assertIn(
            "ExecStartPre=/bin/sh -c 'mkdir -p /run/nac-input && "
            ": > /run/nac-input/mt-touch-active'", unit_code)
        self.assertIn('Before=wayland.service', unit)
        self.assertIn('ExecStart=/bin/sh /run/nac-full/nac-mt-touch.sh', unit)
        self.assertIn('KillMode=control-group', unit)
        self.assertIn('Restart=on-failure', unit)
        self.assertIn('RestartSec=2s', unit)
        # and the script itself carries no readiness-notification call
        script = MT_SCRIPT.read_text()
        self.assertNotIn('systemd-notify', script)
        self.assertNotIn('NAC_MT_NOTIFY', script)
        self.assertNotIn('notify_ready', script)
        # the seat binding stays wayland.service's ExecStartPre
        self.assertIn('ExecStartPre=/bin/sh /run/nac-full/nac-input-seat.sh',
                      INPUT_CONF.read_text())
        # staging names are fixed by the launcher
        launcher = LAUNCHER.read_text()
        self.assertIn('zz-nac-0mt-touch.conf', launcher)
        self.assertIn('nac-full/run/systemd/system/nac-mt-touch.service',
                      launcher)


class LauncherWiring(unittest.TestCase):
    def test_launcher_is_shell_clean(self):
        proc = subprocess.run(['sh', '-n', str(LAUNCHER)], capture_output=True,
                              text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def _run(self, env):
        return subprocess.run(['sh', str(LAUNCHER), '--stock-os',
                               '--prepare-only'],
                              env={**os.environ, **env}, capture_output=True,
                              text=True, cwd=str(ROOT), timeout=600)

    def test_flag_validation(self):
        proc = self._run({'NAC_STOCK_MT_TOUCH': '2'})
        self.assertEqual(proc.returncode, 2)
        self.assertIn('NAC_STOCK_MT_TOUCH must be 0 or 1', proc.stderr)
        proc = self._run({'NAC_STOCK_MT_TOUCH': '1'})
        self.assertEqual(proc.returncode, 2)
        self.assertIn('requires NAC_STOCK_INPUT=1', proc.stderr)

    def test_requires_stock_os(self):
        # The bare command is the full stock lane, so the MT lane resolves
        # there; the stock-only gates stay in the launcher as defence in depth.
        proc = subprocess.run(
            ['sh', str(LAUNCHER), '--print-config'],
            env={**os.environ, 'NAC_STOCK_INPUT': '1', 'NAC_STOCK_MT_TOUCH': '1'},
            capture_output=True, text=True, cwd=str(ROOT), timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('mt_touch=1', proc.stdout)
        for gate in ('NAC_STOCK_INPUT=1 requires --stock-os',
                     'NAC_STOCK_MT_TOUCH=1 requires --stock-os'):
            self.assertIn(gate, LAUNCHER.read_text())

    def test_launcher_packs_the_bridge_and_its_drop_in(self):
        text = LAUNCHER.read_text()
        for needle in (
            'NAC_STOCK_MT_TOUCH',
            'build_nac_mt_touch_bridge.sh',
            'nac-full/scripts/nac-mt-touch-bridge',
            'nac-full/scripts/nac-mt-touch.sh',
            'nac-full/scripts/nac-mt-touch.rules',
            'nac-full/run/systemd/system/nac-mt-touch.service',
            'nac-full/run/systemd/system/wayland.service.d/zz-nac-0mt-touch.conf',
            'members=8 mt_touch=1',
        ):
            self.assertIn(needle, text)

    def test_default_assembly_has_no_mt_members(self):
        text = LAUNCHER.read_text()
        # the mt members are only appended through the $mt_members variable, and
        # that is filled only under the flag
        self.assertIn('mt_members=""', text)
        self.assertIn('if [ "$mt_touch" = 1 ]; then', text)


class BuildScript(unittest.TestCase):
    def test_build_script_is_shell_clean_and_targets_static_musl(self):
        """W67: the ARM bridge is statically linked musl, not a dynamic
        glibc-2.18 binary bound to the shipped Continental libc (that
        build segfaulted inside the shipped eglibc in Wave 66 Slot 4)."""
        proc = subprocess.run(['sh', '-n', str(BRIDGE_BUILD)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = BRIDGE_BUILD.read_text()
        self.assertIn('-target arm-linux-musleabihf', text)
        self.assertIn('-static', text)
        self.assertIn('-mcpu=cortex_a9', text)
        self.assertNotIn('arm-linux.3.10.0-gnueabihf.2.18', text)
        self.assertIn('NAC_MT_OUT', text)
        self.assertIn('NAC_MT_HOST_OUT', text)

    def test_source_never_writes_shipped_bytes_or_host_input(self):
        text = BRIDGE_SRC.read_text()
        # the bridge only ever reads the source device and writes /dev/uinput
        self.assertIn('UI_DEV_CREATE', text)
        self.assertNotIn('/usr/lib', text)
        self.assertNotIn('/mnt/root', text)
        self.assertNotIn('system(', text)
        self.assertNotIn('popen(', text)

    def test_rule_shape_matches_the_shipped_touchscreen_idiom(self):
        text = MT_RULES.read_text()
        self.assertIn('ACTION=="add|change"', text)
        self.assertIn('SUBSYSTEM=="input"', text)
        self.assertIn('KERNEL=="event*"', text)
        self.assertIn('ATTRS{name}=="NAC MT Touch"', text)
        self.assertIn('SYMLINK+="input/nac-touch0"', text)
        # exactly one rule line (the rest is comment)
        rules = [ln for ln in text.splitlines()
                 if ln.strip() and not ln.strip().startswith('#')]
        self.assertEqual(len(rules), 1)


if __name__ == '__main__':
    unittest.main()
