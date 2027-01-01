#!/usr/bin/env python3
"""Offline checks for the interactive early-boot verbose console.

`emulator-rt/guest-src/nac_boot_splash.c` is the pre-Wayland boot indicator the
launcher packs for HEADED lanes only (`display=sdl` / `display=cocoa`, i.e.
`boot_splash=1`). It owns /dev/fb0 while nothing else does, clears the page
exactly once, and then behaves like a classic Linux verbose console: a black
terminal, green `[  OK  ]` badges, red `[FAILED]` badges, indented in-progress
lines, raw kernel records at the left margin, and a slim progress bar that only
grows. It hands the framebuffer back the instant `/tmp/wayland-0` appears. It
must never draw an HMI screen (GOALS.md G8).

These tests pin, offline and without QEMU:

  * the console itself, built for the host and executed against a throwaway raw
    1920x720 32bpp framebuffer file: a pure black page, real green `[  OK  ]`
    and red `[FAILED]` badge pixels, `[  OK  ]`/`[FAILED]`/indented/raw line
    shapes, and a clean `EXIT reason=frames` with exit 0;
  * append-only rendering: each new line costs exactly one row, the text block
    scrolls up by one line height when it fills (a scrolled screen is
    byte-identical to a fresh screen showing the same last N lines), and a tick
    that brings no new line and no new percentage writes ZERO framebuffer bytes;
  * the clean handoff: a pre-existing Wayland sentinel means NOT ONE byte of the
    framebuffer is written, and a sentinel that appears mid-run stops all writes
    and exits 0 with `reason=wayland` (the bytes are frozen afterwards);
  * SIGTERM and timeout both stop writing immediately and exit 0;
  * the launcher contract: `--headless` (any `NAC_BOOT_SPLASH`, even 1) always
    reports `boot_splash=0`, so lit-vs-black /dev/fb0 witnesses can never see
    the console, while `--display sdl` / `--display cocoa` default to 1;
  * the overlay is opt-in: exactly the splash cpio is appended when
    `boot_splash=1`, and the unit starts as early as systemd allows
    (no `After=nac-prepare.service`, Before=wayland.service, wanted by both
    sysinit.target and nac-full-os.target) with `Restart=no`;
  * the late-framebuffer poll: a /dev/fb0 that only appears after the helper
    started is picked up (`state=fb-ready`), the wait is bounded, and a
    compositor that comes up during the wait still wins with zero writes;
  * the guest milestone writers only fire on interactive lanes (each one is
    guarded by `/run/nac-boot/milestones` existing).

"""

from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'emulator-rt' / 'guest-src' / 'nac_boot_splash.c'
BUILD = ROOT / 'emulator-rt' / 'guest-src' / 'build_nac_boot_splash.sh'
UNIT = (ROOT / 'emulator-rt' / 'guest' / 'stock-overlay' / 'boot-splash' /
        'nac-boot-splash.service')
LAUNCHER = ROOT / 'run-native-qemu.sh'

WIDTH, HEIGHT = 1920, 720
FB_BYTES = WIDTH * HEIGHT * 4

# Console geometry, mirroring console_layout() for a 1920x720 page.
SCALE = max(1, min(4, HEIGHT // 240))
CELL_W, CELL_H = 6, 8
CHAR_W = CELL_W * SCALE
LINE_H = (CELL_H + 2) * SCALE
MARGIN_X = max(4, WIDTH // 24)
HEADER_Y = max(2, HEIGHT // 32)
TUX_W, TUX_H = 20 * SCALE, 24 * SCALE
TOP = HEADER_Y + TUX_H + 4 * SCALE
BAR_H = max(3, HEIGHT // 96)
BAR_Y = HEIGHT - HEIGHT // 24
BADGE_CHARS = 9
ROWS = (BAR_Y - TOP - HEADER_Y) // LINE_H

BLACK = (0, 0, 0)
TUX_YELLOW = (0xf5, 0xb8, 0x2e)
TUX_WHITE = (0xf0, 0xf4, 0xf8)
OK_GREEN = (0x3f, 0xc4, 0x5c)
FAIL_RED = (0xdf, 0x4a, 0x4a)
MSG_TEXT = (0xd6, 0xdc, 0xe3)
RAW_TEXT = (0xa8, 0xb0, 0xb9)
TROUGH = (0x14, 0x18, 0x1c)
BAR_FILL = (0xcf, 0xd8, 0xe2)

LINE_RE = re.compile(
    r'NAC_BOOT_SPLASH LINE row=(\d+) kind=(ok|fail|start|raw) text=(.*)$')
BAR_RE = re.compile(r'NAC_BOOT_SPLASH BAR percent=(\d+)$')
BEGIN_RE = re.compile(
    r'NAC_BOOT_SPLASH BEGIN fb=(\S+) width=(\d+) height=(\d+) bpp=(\d+)')


def _cc():
    for candidate in (os.environ.get('NAC_HOST_CC'), 'cc', 'clang'):
        if candidate and shutil.which(candidate):
            return candidate
    return None


def pixel(buf, x, y):
    """(r, g, b) of the 32bpp xRGB little-endian framebuffer."""
    off = (y * WIDTH + x) * 4
    return (buf[off + 2], buf[off + 1], buf[off])


def count_color(buf, rgb, x0, x1, y0, y1):
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if pixel(buf, x, y) == rgb:
                n += 1
    return n


def count_non_black(buf, x0, x1, y0, y1):
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if pixel(buf, x, y) != BLACK:
                n += 1
    return n


def text_strip(buf, y0, y1):
    """Raw bytes of the text area rows [y0, y1)."""
    return buf[y0 * WIDTH * 4:y1 * WIDTH * 4]


def row_y(row):
    return TOP + row * LINE_H


class SplashSource(unittest.TestCase):
    def test_source_is_pre_wayland_feedback_only(self):
        text = SRC.read_text()
        # It only ever writes the framebuffer device and reads the sentinel /
        # kmsg / milestone directory. No shipped path is written, ever.
        self.assertIn('/dev/fb0', text)
        self.assertIn('/tmp/wayland-0', text)
        for forbidden in ('system(', 'popen(', 'execl(', '/usr/lib',
                          '/mnt/root', 'mtd', 'emmc', 'swl'):
            self.assertNotIn(forbidden, text)
        # The handoff is explicit: stop writing, unmap, exit 0.
        self.assertIn('munmap(', text)
        self.assertIn('EXIT reason=', text)
        self.assertIn('state=skipped reason=wayland-already-up', text)

    def test_source_never_draws_an_hmi_screen(self):
        # Only the code matters here: the header comment explains what this
        # helper deliberately never draws, so it names those screens.
        code = '\n'.join(ln for ln in SRC.read_text().splitlines()
                         if not ln.lstrip().startswith(('*', '/*', '//')))
        for ui_word in ('carousel', 'six-tile', 'sidebar', 'window.qml'):
            self.assertNotIn(ui_word, code)
        self.assertIn('percent', code.lower())

    def test_rendering_is_append_only(self):
        """One clear, then one line per event -- never a full repaint."""
        text = SRC.read_text()
        # Exactly one full-page fill, in console_clear().
        self.assertEqual(text.count('fill_rect(c, 0, 0, c->width, c->height'),
                         1)
        self.assertIn('memmove(', text)             # the scroll
        self.assertIn('static void console_put(', text)
        self.assertIn('static int console_bar(', text)
        # The bar growth is gated on a percentage change, and the main loop
        # only reports a draw when something was actually appended.
        self.assertRegex(text, r'percent <= k->percent\) return 0')
        self.assertIn('if (drew) fflush(stdout);', text)


class SplashFbAbi(unittest.TestCase):
    """The hand-written /dev/fb0 ABI must equal the kernel's 3.10 ARM32 one.

    FBIOGET_VSCREENINFO / FBIOGET_FSCREENINFO are
    copy_to_user(&info->var/fix, sizeof(kernel struct)): a struct that is too
    short overflows the caller's object, and a field at the wrong offset yields
    garbage geometry (line_length read from mmio_start = a physical address,
    i.e. writes megabytes past the mapping). That crashed the helper on the
    real mxsfb /dev/fb0 on the guest; the offline fb file cannot reproduce it
    because it has no ioctls, so pin the layout here instead.

    Reference: Linux 3.10 include/uapi/linux/fb.h, 32-bit ARM (unsigned long =
    4, xpanstep/ypanstep/ywrapstep/capabilities are __u16).
    """

    def test_struct_sizes_and_offsets_match_the_kernel(self):
        cc = _cc()
        if cc is None:
            self.skipTest('no host C compiler for the ABI probe')
        tmp = Path(tempfile.mkdtemp(prefix='nac-boot-splash-abi-'))
        try:
            probe = tmp / 'abi.c'
            probe.write_text(
                '#define main nac_boot_splash_main\n'
                f'#include "{SRC}"\n'
                '#undef main\n'
                '#include <stdio.h>\n'
                'int main(void)\n'
                '{\n'
                '    printf("%zu %zu %zu %zu %zu %zu %zu\\n",\n'
                '           sizeof(struct nac_fb_var_screeninfo),\n'
                '           sizeof(struct nac_fb_fix_screeninfo),\n'
                '           offsetof(struct nac_fb_fix_screeninfo, smem_len),\n'
                '           offsetof(struct nac_fb_fix_screeninfo, line_length),\n'
                '           offsetof(struct nac_fb_fix_screeninfo, mmio_start),\n'
                '           offsetof(struct nac_fb_fix_screeninfo, capabilities),\n'
                '           offsetof(struct nac_fb_var_screeninfo, bits_per_pixel));\n'
                '    return 0;\n'
                '}\n')
            binary = tmp / 'abi'
            build = subprocess.run(
                [cc, '-O1', '-I', str(SRC.parent), '-o', str(binary),
                 str(probe)], capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr[:800])
            out = subprocess.run([str(binary)], capture_output=True, text=True,
                                 timeout=60)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(out.stdout.split(),
                             ['160', '68', '20', '44', '48', '60', '24'],
                             'fb ABI drift from Linux 3.10 ARM32 uapi')
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class SplashConsole(unittest.TestCase):
    """Executes the delivered helper (host build) on a raw fb0 file."""

    @classmethod
    def setUpClass(cls):
        cls.cc = _cc()
        if cls.cc is None:
            raise unittest.SkipTest('no host C compiler for the splash build')
        cls.tmp = Path(tempfile.mkdtemp(prefix='nac-boot-splash-'))
        cls.bin = cls.tmp / 'nac-boot-splash'
        proc = subprocess.run([cls.cc, '-O1', '-o', str(cls.bin), str(SRC)],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            raise unittest.SkipTest('host build of the splash failed: '
                                    + proc.stderr.strip()[:400])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # -- helpers ---------------------------------------------------------
    def _fb(self, name='fb0'):
        path = self.tmp / name
        path.write_bytes(b'')
        with path.open('r+b') as fh:
            fh.truncate(FB_BYTES)
        return path

    def _ms(self, name, labels):
        """Milestone dir holding `labels` as NN-<label> in the given order."""
        d = self.tmp / name
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir()
        for i, label in enumerate(labels):
            (d / f'{10 + i:02d}-{label.replace(" ", "-")}').write_text('')
        return d

    def _cmd(self, fb, *extra):
        return [str(self.bin), '--fb', str(fb), '--width', str(WIDTH),
                '--height', str(HEIGHT), '--bpp', '32', '--no-proc',
                '--sentinel', str(self.tmp / 'wayland-0'), *map(str, extra)]

    def _run(self, fb, *extra, timeout=60):
        return subprocess.run(self._cmd(fb, *extra), capture_output=True,
                              text=True, timeout=timeout)

    def _popen(self, fb, *extra):
        return subprocess.Popen(self._cmd(fb, *extra), stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)

    @staticmethod
    def _lines(proc):
        return [(int(m.group(1)), m.group(2), m.group(3))
                for m in (LINE_RE.search(ln) for ln in proc.stdout.splitlines())
                if m]

    @staticmethod
    def _parse_lines(out):
        return [(int(m.group(1)), m.group(2), m.group(3))
                for m in (LINE_RE.search(ln) for ln in out.splitlines())
                if m]

    # -- the console itself ----------------------------------------------
    def test_clears_once_to_black_and_prints_classic_console_lines(self):
        fb = self._fb('console')
        kmsg = self.tmp / 'console-kmsg.log'
        kmsg.write_text('6,1,1000000,-;Starting stock dbus.service\n'
                        '6,2,1000100,-;Started Session 1 of user root.\n'
                        '6,3,1000200,-;Failed to start foo.service\n')
        ms = self._ms('console-ms', ['prepare'])
        proc = self._run(fb, '--frames', 3, '--interval-ms', 50,
                         '--estimate-seconds', 120, '--milestones', ms,
                         '--kmsg', kmsg)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        begin = BEGIN_RE.search(proc.stdout)
        self.assertIsNotNone(begin, proc.stdout)
        self.assertEqual((int(begin.group(2)), int(begin.group(3)),
                          int(begin.group(4))), (WIDTH, HEIGHT, 32))
        self.assertIn(f'NAC_BOOT_SPLASH CONSOLE rows={ROWS} scale={SCALE}',
                      proc.stdout)
        self.assertIn('NAC_BOOT_SPLASH EXIT reason=frames', proc.stdout)

        # A pure black page: no title band, no cartesian gradients, no page
        # fill colour -- a terminal, not a UI frame.
        buf = fb.read_bytes()
        for y in (2, 4, HEIGHT - 30, HEIGHT - 5, HEIGHT - 1):
            for x in (2, 4, WIDTH - 3, WIDTH - 1):
                self.assertEqual(pixel(buf, x, y), BLACK, (x, y))
        # Line shapes: the reported row of each line really carries its text.
        lines = self._lines(proc)
        kinds = [k for _, k, _ in lines]
        self.assertEqual(kinds, ['raw', 'ok', 'start', 'ok', 'fail'], proc.stdout)
        self.assertEqual([r for r, _, _ in lines], [0, 1, 2, 3, 4])
        self.assertEqual(lines[1][2], 'prepare')
        self.assertEqual(lines[2][2], 'Starting stock dbus.service')
        self.assertEqual(lines[3][2], 'Started Session 1 of user root.')
        self.assertEqual(lines[4][2], 'Failed to start foo.service')
        for row, _, _ in lines:
            self.assertGreater(count_non_black(buf, MARGIN_X, WIDTH - MARGIN_X,
                                               row_y(row), row_y(row) + LINE_H),
                               40, f'row {row} is empty')

    def test_tux_logo_drawn_in_header_and_never_scrolls(self):
        fb = self._fb('tux')
        ms = self._ms('tux-ms', [f'step {i:02d}' for i in range(ROWS + 5)])
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--milestones', ms)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        buf = fb.read_bytes()
        # Tux yellow beak/feet and white belly/eyes are present in the header.
        yellow = count_color(buf, TUX_YELLOW, MARGIN_X, MARGIN_X + TUX_W,
                             HEADER_Y, HEADER_Y + TUX_H)
        white = count_color(buf, TUX_WHITE, MARGIN_X, MARGIN_X + TUX_W,
                            HEADER_Y, HEADER_Y + TUX_H)
        self.assertGreater(yellow, 300, 'Tux yellow beak/feet missing')
        self.assertGreater(white, 400, 'Tux white belly/eyes missing')
        # Header title sits to the right of Tux.
        title_px = count_non_black(buf, MARGIN_X + TUX_W + 5 * SCALE,
                                   WIDTH - MARGIN_X, HEADER_Y,
                                   HEADER_Y + TUX_H)
        self.assertGreater(title_px, 200, 'header title missing')

    def test_ok_badge_is_green_and_failed_badge_is_red(self):
        fb = self._fb('badges')
        kmsg = self.tmp / 'badge-kmsg.log'
        kmsg.write_text('6,1,1000000,-;Failed to start foo.service\n')
        ms = self._ms('badge-ms', ['dbus'])
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--milestones', ms,
                         '--kmsg', kmsg)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = {k: r for r, k, _ in self._lines(proc)}
        buf = fb.read_bytes()

        ok_y = row_y(lines['ok'])
        badge_x0, badge_x1 = MARGIN_X, MARGIN_X + 8 * CHAR_W
        green = count_color(buf, OK_GREEN, badge_x0, badge_x1, ok_y,
                            ok_y + LINE_H)
        self.assertGreater(green, 200, 'the [  OK  ] badge is not green')
        # The badge is drawn only for the OK line, never for a message body.
        self.assertEqual(count_color(buf, OK_GREEN, MARGIN_X + BADGE_CHARS * CHAR_W,
                                     WIDTH - MARGIN_X, ok_y, ok_y + LINE_H), 0)
        self.assertGreater(count_color(buf, MSG_TEXT, MARGIN_X + BADGE_CHARS * CHAR_W,
                                       WIDTH - MARGIN_X, ok_y, ok_y + LINE_H), 40)

        fail_y = row_y(lines['fail'])
        self.assertGreater(count_color(buf, FAIL_RED, badge_x0, badge_x1, fail_y,
                                       fail_y + LINE_H), 200,
                           'the [FAILED] badge is not red')
        # Different lines, different rows: the OK and FAILED badges never mix.
        self.assertEqual(count_color(buf, OK_GREEN, badge_x0, badge_x1, fail_y,
                                     fail_y + LINE_H), 0)
        self.assertEqual(count_color(buf, FAIL_RED, badge_x0, badge_x1, ok_y,
                                     ok_y + LINE_H), 0)
        self.assertGreater(count_color(buf, MSG_TEXT, MARGIN_X + BADGE_CHARS * CHAR_W,
                                       WIDTH - MARGIN_X, fail_y,
                                       fail_y + LINE_H), 40)

    def test_raw_kernel_lines_sit_at_the_left_margin_in_grey(self):
        fb = self._fb('raw')
        kmsg = self.tmp / 'raw-kmsg.log'
        kmsg.write_text('6,1,1000000,-;booting the stock kernel\n')
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--kmsg', kmsg)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = self._lines(proc)
        raw_rows = [r for r, k, _ in lines if k == 'raw']
        self.assertGreaterEqual(len(raw_rows), 2, proc.stdout)
        buf = fb.read_bytes()
        row = raw_rows[-1]
        self.assertGreater(count_color(buf, RAW_TEXT, MARGIN_X,
                                       MARGIN_X + 24 * CHAR_W, row_y(row),
                                       row_y(row) + LINE_H), 40)
        # No badge and no indent: a raw record starts at the left margin.
        self.assertEqual(count_color(buf, OK_GREEN, MARGIN_X,
                                     MARGIN_X + 8 * CHAR_W, row_y(row),
                                     row_y(row) + LINE_H), 0)
        self.assertGreater(count_non_black(buf, MARGIN_X,
                                           MARGIN_X + 2 * CHAR_W, row_y(row),
                                           row_y(row) + LINE_H), 0)

    # -- append-only rendering -------------------------------------------
    def test_no_new_input_means_zero_framebuffer_writes(self):
        """An idle tick is a poll + sleep, not a repaint."""
        fb = self._fb('idle')
        ms = self._ms('idle-ms', ['dbus'])
        proc = self._popen(fb, '--frames', 60, '--interval-ms', 25,
                           '--estimate-seconds', 100000, '--milestones', ms)
        try:
            time.sleep(0.4)                    # both lines are printed by now
            frozen = fb.read_bytes()
            time.sleep(0.6)                    # ~24 idle ticks later
            self.assertIsNone(proc.poll(), 'the console exited early')
            again = fb.read_bytes()
            out, err = proc.communicate(timeout=20)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(fb.read_bytes(), frozen,
                         'an idle tick repainted the framebuffer')
        self.assertEqual(again, frozen)
        # The markers agree: one banner line, one milestone line, and exactly
        # one bar write -- the 10-dbus milestone's own prefix. No idle tick
        # produced another one (a milestone stream is a one-shot report).
        self.assertEqual(len(self._lines(_Proc(out))), 2, out)
        self.assertEqual([int(m.group(1)) for m in
                          (BAR_RE.search(ln) for ln in out.splitlines()) if m],
                         [10], out)
        self.assertIn('EXIT reason=frames', out)
        self.assertIn('percent=10', out)

    def test_new_lines_append_one_row_each_and_never_repaint(self):
        fb = self._fb('append')
        ms = self._ms('append-ms', ['dbus', 'wayland'])
        # Two ticks with no new input in between: the second tick must not
        # move anything, so the first two rows keep their exact pixels.
        proc = self._run(fb, '--frames', 2, '--interval-ms', 40,
                         '--estimate-seconds', 120, '--milestones', ms)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = [r for r, _, _ in self._lines(proc)]
        self.assertEqual(rows, [0, 1, 2], proc.stdout)
        buf = fb.read_bytes()
        # Every text row below the last one is untouched black page.
        last_y = row_y(rows[-1])
        self.assertEqual(count_non_black(buf, 0, WIDTH, last_y + LINE_H,
                                         BAR_Y - 2),
                         0, 'a row below the newest line was written')

    def test_full_page_scrolls_and_matches_a_fresh_render(self):
        """The memmove scroll leaves exactly the last ROWS lines on screen."""
        labels = [f'line {i:02d}' for i in range(30)]
        scrolled = self._fb('scrolled')
        proc = self._run(scrolled, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--milestones',
                         self._ms('scroll-ms', labels))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = self._lines(proc)
        self.assertEqual(len(lines), 1 + 30, proc.stdout)
        rows = [r for r, _, _ in lines]
        # Append-only ordering: one row per line, clamped at the last row.
        self.assertEqual(rows[:ROWS], list(range(ROWS)))
        self.assertEqual(rows[ROWS:], [ROWS - 1] * (len(rows) - ROWS))
        scrolled_bytes = scrolled.read_bytes()
        # The screen holds the last ROWS lines of that log.
        visible = [t for _, _, t in lines[-ROWS:]]
        self.assertEqual(visible, labels[-ROWS:])

        # A fresh console printing exactly those lines must be identical: the
        # scroll can only have moved rows, never smeared or skipped one.
        fresh = self._fb('fresh')
        proc = self._run(fresh, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--milestones',
                         self._ms('fresh-ms', labels[-ROWS:]))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(text_strip(fresh.read_bytes(), 0, BAR_Y - TOP),
                         text_strip(scrolled_bytes, 0, BAR_Y - TOP),
                         'scrolling did not reproduce a fresh render')
        # The banner (a raw left-margin line) has scrolled off the top: row 0
        # now carries the green badge of the oldest still-visible milestone.
        self.assertGreater(count_color(scrolled_bytes, OK_GREEN, MARGIN_X,
                                       MARGIN_X + 8 * CHAR_W, row_y(0),
                                       row_y(0) + LINE_H), 150)

    def test_progress_bar_grows_only_when_the_percentage_changes(self):
        fb = self._fb('bar')
        proc = self._run(fb, '--frames', 12, '--interval-ms', 100,
                         '--estimate-seconds', 1)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        bars = [int(m.group(1)) for m in
                (BAR_RE.search(ln) for ln in proc.stdout.splitlines()) if m]
        self.assertTrue(bars, proc.stdout)
        self.assertEqual(bars, sorted(set(bars)), 'percent must strictly grow')
        self.assertGreater(bars[-1], 0, proc.stdout)
        # BAR markers are the only ticks that wrote the bar: strictly fewer
        # writes than ticks, and the trough is drawn once.
        self.assertLess(len(bars), 12)

        buf = fb.read_bytes()
        mid = BAR_Y + BAR_H // 2
        filled = sum(1 for x in range(MARGIN_X, WIDTH - MARGIN_X)
                     if pixel(buf, x, mid) == BAR_FILL)
        self.assertGreater(filled, 0)
        self.assertLess(filled, WIDTH - 2 * MARGIN_X)
        # The bar is the page's only non-black band outside the text area.
        self.assertEqual(count_non_black(buf, 0, WIDTH, BAR_Y + BAR_H + 2, HEIGHT),
                         0)

    def test_percent_zero_draws_the_trough_but_no_fill(self):
        fb = self._fb('bar-zero')
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 100000)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('percent=0', proc.stdout)
        self.assertFalse(BAR_RE.search(proc.stdout), proc.stdout)
        buf = fb.read_bytes()
        mid = BAR_Y + BAR_H // 2
        self.assertEqual(sum(1 for x in range(MARGIN_X, WIDTH - MARGIN_X)
                             if pixel(buf, x, mid) == BAR_FILL), 0)
        self.assertGreater(sum(1 for x in range(MARGIN_X, WIDTH - MARGIN_X)
                               if pixel(buf, x, mid) == TROUGH), 100)

    def _bars(self, proc):
        return [int(m.group(1)) for m in
                (BAR_RE.search(ln) for ln in proc.stdout.splitlines()) if m]

    def test_bar_follows_the_milestone_prefix_not_only_the_clock(self):
        """Real guest milestones report their own progress: 10/30/50/70/95.

        The bar is max(clock estimate, milestone prefix), so a slow phase
        still moves it while it can never run ahead of what the boot has
        actually written down. A clock estimate far beyond the run keeps the
        time term at 0, so every percentage here is the milestone prefix.
        """
        fb = self._fb('ms-bar')
        ms = self.tmp / 'ms-bar-dir'
        shutil.rmtree(ms, ignore_errors=True)
        ms.mkdir()
        (ms / '10-prepare').write_text('')
        proc = self._popen(fb, '--interval-ms', 50, '--estimate-seconds',
                           100000, '--milestones', ms)
        try:
            time.sleep(0.3)
            for name in ('30-assets', '50-dbus', '70-wayland', '95-hmi-apps'):
                (ms / name).write_text('')
                time.sleep(0.25)
            proc.send_signal(signal.SIGTERM)
            out, err = proc.communicate(timeout=20)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(self._bars(_Proc(out)), [10, 30, 50, 70, 95], out)
        self.assertIn('percent=95', out)
        # The fill really covers the last reported fraction of the trough.
        buf = fb.read_bytes()
        mid = BAR_Y + BAR_H // 2
        trough = WIDTH - 2 * MARGIN_X
        filled = sum(1 for x in range(MARGIN_X, WIDTH - MARGIN_X)
                     if pixel(buf, x, mid) == BAR_FILL)
        self.assertLessEqual(abs(filled - trough * 95 // 100), 2,
                             f'bar fill {filled} != 95% of {trough}')

    def test_bar_never_runs_ahead_of_the_clock(self):
        """max(), not replacement: a low milestone cannot shrink the bar."""
        fb = self._fb('ms-clock')
        ms = self._ms('ms-clock-dir', ['prepare'])      # 10-prepare
        proc = self._run(fb, '--frames', 6, '--interval-ms', 100,
                         '--estimate-seconds', 1, '--milestones', ms)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        bars = self._bars(proc)
        self.assertEqual(bars[0], 10, proc.stdout)     # the milestone
        self.assertGreater(bars[-1], 10, proc.stdout)  # then the clock
        self.assertEqual(bars, sorted(set(bars)), proc.stdout)

    def test_bar_stops_at_95_until_the_wayland_handoff(self):
        fb = self._fb('ms-cap')
        ms = self.tmp / 'ms-cap-dir'
        shutil.rmtree(ms, ignore_errors=True)
        ms.mkdir()
        (ms / '95-hmi-apps').write_text('')
        proc = self._run(fb, '--frames', 4, '--interval-ms', 50,
                         '--estimate-seconds', 1, '--milestones', ms)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        bars = self._bars(proc)
        self.assertTrue(bars, proc.stdout)
        self.assertEqual(max(bars), 95, proc.stdout)
        self.assertNotIn('percent=100', proc.stdout)

    def test_kmsg_continuation_lines_never_reach_the_console(self):
        """A /dev/kmsg record's structured-dictionary lines are metadata.

        One read() returns `<prio>,<seq>,<ts>,<flags>;<msg>` and then a
        leading-space ` SUBSYSTEM=` / ` DEVICE=` continuation per dictionary
        entry. Splitting on every '\n' rendered those verbatim, so the page
        carried raw kernel metadata instead of boot progress.
        """
        fb = self._fb('kmsg-dict')
        kmsg = self.tmp / 'kmsg-dict.log'
        kmsg.write_text(
            '6,1,1000000,-;platform 20ec000.sdma: no IOMMU. No iommu mapping\n'
            ' SUBSYSTEM=platform\n'
            ' DEVICE=+platform:20ec000.sdma\n'
            '6,2,1000100,-;Started stock dbus.service\n'
            '6,3,1000200,-;Started stock wayland.service\n'
            ' DRIVER=imx-sdma\n')
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--kmsg', kmsg)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = self._lines(proc)
        texts = [t for _, _, t in lines]
        self.assertFalse([t for t in texts if 'SUBSYSTEM=' in t], proc.stdout)
        self.assertFalse([t for t in texts if 'DEVICE=' in t], proc.stdout)
        self.assertFalse([t for t in texts if 'DRIVER=' in t], proc.stdout)
        # The record headers still render, one line each, in arrival order.
        # (Row 0 is the opening banner, not a kmsg record.)
        self.assertEqual(texts[1:], [
            'platform 20ec000.sdma: no IOMMU. No iommu mapping',
            'Started stock dbus.service',
            'Started stock wayland.service'], proc.stdout)
        self.assertEqual([r for r, _, _ in lines], [0, 1, 2, 3])

    def test_imx_sdma_register_dumps_are_filtered_out(self):
        """QEMU's unemulated imx-sdma register dumps are not boot progress."""
        fb = self._fb('kmsg-sdma')
        kmsg = self.tmp / 'kmsg-sdma.log'
        kmsg.write_text(
            '4,1,1000000,-;imx-sdma 20ec000.sdma: SDMA registers dump:\n'
            '4,2,1000100,-;imx-sdma dump: ch 0 desc 0x8f000000\n'
            '4,3,1000200,-;imx-sdma 20ec000.sdma: firmware loaded\n'
            '6,4,1000300,-;Started stock dbus.service\n'
            '6,5,1000400,-;sdma: channel 3 transfer complete\n')
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--kmsg', kmsg)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        texts = [t for _, _, t in self._lines(proc)]
        self.assertFalse([t for t in texts if 'dump' in t.lower()], proc.stdout)
        self.assertFalse([t for t in texts if 'SDMA registers' in t], proc.stdout)
        # Only the dumps go: a real imx-sdma message and other sdma lines stay.
        self.assertEqual(texts[1:], [
            'imx-sdma 20ec000.sdma: firmware loaded',
            'Started stock dbus.service',
            'sdma: channel 3 transfer complete'], proc.stdout)

    # -- handoff and shutdown --------------------------------------------
    def test_wayland_handoff_appends_one_ok_line_and_fills_the_bar(self):
        fb = self._fb('handoff-line')
        sentinel = self.tmp / 'wayland-0'
        sentinel.unlink(missing_ok=True)
        proc = self._popen(fb, '--frames', 0, '--interval-ms', 50,
                           '--estimate-seconds', 120)
        try:
            time.sleep(0.4)
            sentinel.write_text('')
            out, err = proc.communicate(timeout=10)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
            sentinel.unlink(missing_ok=True)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('EXIT reason=wayland', out)

        lines = self._parse_lines(out)
        handoffs = [ln for ln in lines
                    if ln[2] == 'Handing display to Wayland compositor '
                                '(starting NAC HMI...)']
        self.assertEqual(len(handoffs), 1, out)
        row, kind, _ = handoffs[0]
        self.assertEqual(kind, 'ok')
        self.assertEqual(lines[-1], handoffs[0], 'handoff is the final line')
        self.assertIn('percent=100', out)

        buf = fb.read_bytes()
        badge_x0 = MARGIN_X
        badge_x1 = MARGIN_X + 8 * CHAR_W
        self.assertGreater(
            count_color(buf, OK_GREEN, badge_x0, badge_x1,
                        row_y(row), row_y(row) + LINE_H), 200,
            'the handoff line badge is not green')
        # 100% really is on screen: the bar is filled to its right edge.
        self.assertEqual(
            pixel(buf, WIDTH - MARGIN_X - 1, BAR_Y + BAR_H // 2), BAR_FILL)

    def test_wayland_sentinel_already_up_writes_nothing(self):
        fb = self._fb('preskip')
        (self.tmp / 'wayland-0').write_text('')
        try:
            proc = self._run(fb, '--frames', 3, '--interval-ms', 0)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('state=skipped reason=wayland-already-up', proc.stdout)
            self.assertNotIn('LINE row=', proc.stdout)
            self.assertEqual(set(fb.read_bytes()), {0})
        finally:
            (self.tmp / 'wayland-0').unlink(missing_ok=True)

    def test_sentinel_mid_run_hands_the_framebuffer_back(self):
        fb = self._fb('handoff')
        sentinel = self.tmp / 'wayland-0'
        sentinel.unlink(missing_ok=True)
        proc = self._popen(fb, '--frames', 0, '--interval-ms', 50,
                           '--estimate-seconds', 120)
        try:
            time.sleep(0.4)
            self.assertIsNone(proc.poll(), 'the console stopped too early')
            sentinel.write_text('')
            out, err = proc.communicate(timeout=10)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
            sentinel.unlink(missing_ok=True)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('EXIT reason=wayland', out)
        self.assertIn('percent=100', out)
        frozen = fb.read_bytes()
        time.sleep(0.3)
        self.assertEqual(fb.read_bytes(), frozen,
                         'the console kept writing after the handoff')

    def test_sigterm_stops_cleanly(self):
        fb = self._fb('sigterm')
        proc = self._popen(fb, '--interval-ms', 100, '--timeout', 60)
        time.sleep(0.4)
        proc.send_signal(signal.SIGTERM)
        out, err = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('EXIT reason=sigterm', out)

    def test_timeout_stops_cleanly(self):
        fb = self._fb('timeout')
        started = time.time()
        proc = self._run(fb, '--timeout', 1, '--interval-ms', 100,
                         '--estimate-seconds', 60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('EXIT reason=timeout', proc.stdout)
        self.assertLess(time.time() - started, 30)

    def test_long_lines_are_clipped_to_one_row(self):
        fb = self._fb('clip')
        kmsg = self.tmp / 'clip-kmsg.log'
        kmsg.write_text('6,1,1000000,-;' + 'kernel ' * 40 + '\n')
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0,
                         '--estimate-seconds', 120, '--kmsg', kmsg)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = self._lines(proc)
        self.assertEqual(len(lines), 2, proc.stdout)
        row = lines[-1][0]
        buf = fb.read_bytes()
        # Nothing of the wrapped tail leaks into the row below.
        self.assertEqual(count_non_black(buf, 0, WIDTH, row_y(row) + LINE_H,
                                         BAR_Y - 2), 0)

    # -- framebuffer bring-up --------------------------------------------
    def test_missing_framebuffer_is_a_clean_failure(self):
        started = time.time()
        proc = self._run(self.tmp / 'does-not-exist', '--frames', 1,
                         '--fb-wait', 0)
        self.assertEqual(proc.returncode, 3)
        self.assertIn('state=no-fb', proc.stdout)
        self.assertLess(time.time() - started, 10)

    def test_late_framebuffer_is_picked_up_after_a_short_poll(self):
        # devtmpfs / mxsfb can finish after systemd starts the unit, so the
        # helper must not give up on the first ENOENT.
        fb = self.tmp / 'late-fb0'
        fb.unlink(missing_ok=True)
        proc = self._popen(fb, '--fb-wait', 10, '--frames', 1,
                           '--interval-ms', 0, '--estimate-seconds', 1)
        time.sleep(0.5)
        fb.write_bytes(b'')
        with fb.open('r+b') as fh:
            fh.truncate(FB_BYTES)
        out, err = proc.communicate(timeout=20)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('state=fb-ready path=', out)
        self.assertIn('NAC_BOOT_SPLASH BEGIN', out)
        self.assertIn('NAC_BOOT_SPLASH EXIT reason=frames', out)
        self.assertNotEqual(set(fb.read_bytes()), {0}, 'nothing was drawn')

    def test_fb_wait_is_bounded_and_never_blocks_a_boot(self):
        started = time.time()
        proc = self._run(self.tmp / 'never-appears', '--frames', 1,
                         '--fb-wait', 1)
        self.assertEqual(proc.returncode, 3)
        self.assertIn('state=no-fb', proc.stdout)
        self.assertIn('waited_ms=', proc.stdout)
        self.assertLess(time.time() - started, 20)

    def test_compositor_during_the_fb_wait_still_wins_without_writing(self):
        fb = self.tmp / 'wait-handoff'
        fb.unlink(missing_ok=True)
        sentinel = self.tmp / 'wait-wayland-0'
        sentinel.unlink(missing_ok=True)
        proc = self._popen(fb, '--fb-wait', 20, '--frames', 0,
                           '--sentinel', sentinel)
        try:
            time.sleep(0.4)
            sentinel.write_text('')
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
            sentinel.unlink(missing_ok=True)
            fb.unlink(missing_ok=True)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('state=skipped reason=wayland-already-up', out)
        self.assertNotIn('LINE row=', out)
        self.assertFalse(fb.exists(), 'the framebuffer was opened during the wait')

    def test_bad_arguments_are_refused(self):
        for extra in (('--bpp', '16'), ('--width', '100'), ('--interval-ms', 'x'),
                      ('--hmi-min-pixels', 'abc')):
            proc = self._run(self._fb('bad'), *extra, '--frames', 1)
            self.assertEqual(proc.returncode, 2, proc.stdout)

    # -- post-Wayland first-HMI-frame handoff ----------------------------
    def _fb_double(self, name='fb0-dbl'):
        """Two-page (1920x1440) raw framebuffer matching mxsfb double-buffering."""
        path = self.tmp / name
        path.write_bytes(b'')
        with path.open('r+b') as fh:
            fh.truncate(FB_BYTES * 2)
        return path

    def _hmi_cmd(self, fb, *extra):
        return [str(self.bin), '--fb', str(fb), '--width', str(WIDTH),
                '--height', str(HEIGHT), '--bpp', '32', '--no-proc',
                '--wait-hmi-frame', *map(str, extra)]

    @staticmethod
    def _paint_rect(buf: bytearray, page_offset_bytes: int, x0: int, y0: int,
                    x1: int, y1: int, r: int, g: int, b: int, a: int = 0xff):
        px = bytes((b, g, r, a))
        row_bytes = px * (x1 - x0)
        for y in range(y0, y1):
            off = page_offset_bytes + (y * WIDTH + x0) * 4
            buf[off:off + len(row_bytes)] = row_bytes

    def test_wait_hmi_frame_survives_wayland_socket_and_tracks_post_wayland_milestones(self):
        """Wayland starting must NOT exit the splash; post-Wayland milestones keep rendering."""
        fb = self._fb('hmi-survive')
        ws = self.tmp / 'hmi-wayland-0'
        ws.unlink(missing_ok=True)
        ms = self.tmp / 'hmi-ms-dir'
        shutil.rmtree(ms, ignore_errors=True)
        ms.mkdir()
        (ms / '10-prepare').write_text('')
        (ms / '50-wayland').write_text('')

        proc = subprocess.Popen(
            self._hmi_cmd(fb, '--wayland-socket', ws, '--milestones', ms,
                          '--interval-ms', 40, '--estimate-seconds', 100000),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.25)
            # Wayland socket appears while HMI has not rendered yet.
            ws.write_text('')
            time.sleep(0.25)
            self.assertIsNone(proc.poll(), 'splash exited too early on wayland socket')
            for name in ('70-hmi-master', '75-broker', '85-hmi-internal',
                         '90-status-line', '95-hmi-apps'):
                (ms / name).write_text('')
                time.sleep(0.15)
            self.assertIsNone(proc.poll(), 'splash exited before any HMI frame appeared')
            proc.send_signal(signal.SIGTERM)
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
            ws.unlink(missing_ok=True)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('NAC_BOOT_SPLASH WAYLAND state=ready', out)
        texts = [t for _, _, t in self._parse_lines(out)]
        self.assertIn('Wayland compositor ready; waiting for NAC HMI first frame', texts)
        for want in ('prepare', 'wayland', 'hmi master', 'broker',
                     'hmi internal', 'status line', 'hmi apps'):
            self.assertIn(want, texts, out)
        bars = self._bars(_Proc(out))
        self.assertEqual(bars, [50, 60, 70, 75, 85, 90, 95], out)
        self.assertIn('EXIT reason=sigterm', out)

    def test_backing_replacement_without_pan(self):
        """A mode set swaps the allocation while yoffset and size stay fixed."""
        source = self.tmp / 'mode-set.c'
        binary = self.tmp / 'mode-set'
        source.write_text(r'''
#include <sys/ioctl.h>
static int fake_ioctl(int, unsigned long, void *);
#define ioctl fake_ioctl
#include "nac_boot_splash.c"
static int fake_ioctl(int fd, unsigned long op, void *arg) {
    static int queries;
    if (op == NAC_FBIOGET_VSCREENINFO) {
        struct nac_fb_var_screeninfo *v = arg;
        v->xres = 1920; v->yres = 720; v->bits_per_pixel = 32;
        v->red.offset = 16; v->green.offset = 8;
    } else {
        struct nac_fb_fix_screeninfo *f = arg;
        if (++queries == 3) {
            int fresh = open("replacement", O_RDWR);
            if (fresh < 0 || dup2(fresh, fd) < 0) return -1;
            close(fresh);
        }
        f->line_length = 7680; f->smem_len = 7680 * 720;
        f->smem_start = queries < 3 ? 0x72100000 : 0x73700000;
    }
    return 0;
}
''')
        subprocess.run([self.cc, '-O1', '-I', str(SRC.parent), str(source),
                        '-o', str(binary)], check=True)
        for lit in (False, True):
            fb = self._fb('early')
            replacement = self.tmp / 'replacement'
            original = (b'\x11\x22\x33\xff' if lit else b'\0\0\0\xff') * (WIDTH * HEIGHT)
            replacement.write_bytes(original)
            cmd = self._hmi_cmd(fb, '--frames', 8, '--interval-ms', 0)
            cmd[0] = str(binary)
            run = subprocess.run(cmd, cwd=self.tmp, capture_output=True,
                                 text=True, timeout=15, check=True)
            self.assertIn('SCANOUT base=0x73700000', run.stdout)
            self.assertNotEqual(fb.read_bytes(), bytes(FB_BYTES))
            if lit:
                self.assertIn('EXIT reason=hmi-frame', run.stdout)
                self.assertEqual(replacement.read_bytes(), original)
            else:
                self.assertGreater(count_non_black(replacement.read_bytes(),
                                                   0, WIDTH, TOP, BAR_Y), 200)

    def test_wait_hmi_frame_follows_black_double_buffer_pan_and_cleans_old_page(self):
        """Winston's startup flip to an opaque-black (0xFF000000) page must be followed."""
        fb = self._fb_double('hmi-pan-black')
        pan = self.tmp / 'pan-black.txt'
        pan.write_text('0\n')
        ms = self._ms('hmi-pan-ms', ['prepare'])
        proc = subprocess.Popen(
            self._hmi_cmd(fb, '--pan-file', pan, '--milestones', ms,
                          '--interval-ms', 40, '--estimate-seconds', 100000),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.25)
            # Simulate winston's initial repaint: fill page 1 with opaque black
            # (alpha=0xFF, RGB=0) and pan yoffset 0 -> 720.
            opaque_black_page = b'\x00\x00\x00\xff' * (WIDTH * HEIGHT)
            with fb.open('r+b') as fh:
                fh.seek(FB_BYTES)
                fh.write(opaque_black_page)
            pan.write_text(f'{HEIGHT}\n')
            time.sleep(0.35)
            self.assertIsNone(proc.poll(), 'splash falsely exited on opaque-black pan')
            proc.send_signal(signal.SIGTERM)
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn(f'NAC_BOOT_SPLASH PAN yoffset={HEIGHT} action=follow', out)
        raw = fb.read_bytes()
        page0, page1 = raw[:FB_BYTES], raw[FB_BYTES:]
        # Page 0 (now winston's off-screen backbuffer) was cleaned back to black.
        self.assertEqual(count_non_black(page0, 0, WIDTH, 0, HEIGHT), 0,
                         'stale splash pixels survived on off-screen page 0')
        # Page 1 (currently scanned out) now carries the live boot console.
        self.assertGreater(count_non_black(page1, MARGIN_X, WIDTH - MARGIN_X,
                                           TOP, BAR_Y), 200,
                           'console did not follow scanout onto page 1')

    def test_wait_hmi_frame_exits_cleanly_on_nonblack_hmi_pan_without_touching_hmi_page(self):
        """When winston pans to a real non-black HMI frame, splash yields & cleans old page."""
        fb = self._fb_double('hmi-pan-lit')
        pan = self.tmp / 'pan-lit.txt'
        pan.write_text('0\n')
        ms = self._ms('hmi-pan-lit-ms', ['prepare'])
        proc = subprocess.Popen(
            self._hmi_cmd(fb, '--pan-file', pan, '--milestones', ms,
                          '--interval-ms', 40, '--estimate-seconds', 100000),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.25)
            # 1) Winston flips to blank page 1 at startup.
            pan.write_text(f'{HEIGHT}\n')
            time.sleep(0.25)
            self.assertIsNone(proc.poll())
            # 2) HMI renders real sidebars onto off-screen page 0, then winston
            #    flips yoffset 720 -> 0.
            hmi_page = bytearray(FB_BYTES)
            self._paint_rect(hmi_page, 0, 0, 0, 320, HEIGHT, 0x20, 0x40, 0x80)
            self._paint_rect(hmi_page, 0, 1600, 0, WIDTH, HEIGHT, 0x20, 0x40, 0x80)
            expected_hmi = bytes(hmi_page)
            with fb.open('r+b') as fh:
                fh.seek(0)
                fh.write(expected_hmi)
            pan.write_text('0\n')
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('EXIT reason=hmi-frame', out)
        self.assertIn('percent=100', out)
        raw = fb.read_bytes()
        page0, page1 = raw[:FB_BYTES], raw[FB_BYTES:]
        # Page 0 (the real HMI frame) MUST be 100% byte-identical.
        self.assertEqual(page0, expected_hmi, 'splash modified the real HMI page')
        # Page 1 (off-screen backbuffer where splash was drawing) MUST be pure black.
        self.assertEqual(count_non_black(page1, 0, WIDTH, 0, HEIGHT), 0,
                         'stale splash pixels survived on off-screen page 1')

    def test_wait_hmi_frame_partial_damage_same_page_preserves_hmi_and_cleans_centre(self):
        """Partial-damage HMI sidebars on active page: keep sidebars intact, erase centre splash."""
        fb = self._fb('hmi-same-page')
        ms = self._ms('hmi-same-ms', ['prepare'])
        proc = subprocess.Popen(
            self._hmi_cmd(fb, '--milestones', ms, '--interval-ms', 40,
                          '--estimate-seconds', 100000),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.25)
            self.assertIsNone(proc.poll())
            # Paint left and right sidebars directly into the active page,
            # leaving the centre [320, 1600) untouched with splash text.
            buf = bytearray(fb.read_bytes())
            self._paint_rect(buf, 0, 0, 0, 320, HEIGHT, 0x18, 0x62, 0x99)
            self._paint_rect(buf, 0, 1600, 0, WIDTH, HEIGHT, 0x18, 0x62, 0x99)
            left_rows = [bytes(buf[y * WIDTH * 4:(y * WIDTH + 320) * 4])
                         for y in range(HEIGHT)]
            right_rows = [bytes(buf[(y * WIDTH + 1600) * 4:(y * WIDTH + WIDTH) * 4])
                          for y in range(HEIGHT)]
            with fb.open('r+b') as fh:
                fh.seek(0)
                fh.write(buf)
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('EXIT reason=hmi-frame', out)
        after = fb.read_bytes()
        # Every single HMI sidebar pixel must remain byte-identical.
        for y in range(0, HEIGHT, 8):
            self.assertEqual(after[y * WIDTH * 4:(y * WIDTH + 320) * 4],
                             left_rows[y], f'left sidebar modified on row {y}')
            self.assertEqual(after[(y * WIDTH + 1600) * 4:(y * WIDTH + WIDTH) * 4],
                             right_rows[y], f'right sidebar modified on row {y}')
        # Every undamaged splash pixel in the centre must have been erased to black.
        self.assertEqual(count_non_black(after, 320, 1600, 0, HEIGHT), 0,
                         'stale splash text remained in undamaged centre')

    def test_wait_hmi_frame_pan_with_few_nonblack_pixels_never_overwrites_them(self):
        """A panned-in page with a few real non-splash pixels must not be painted over."""
        fb = self._fb_double('hmi-pan-partial')
        pan = self.tmp / 'pan-partial.txt'
        pan.write_text('0\n')
        ms = self._ms('hmi-pan-partial-ms', ['prepare'])
        proc = subprocess.Popen(
            self._hmi_cmd(fb, '--pan-file', pan, '--milestones', ms,
                          '--interval-ms', 40, '--estimate-seconds', 100000),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.25)
            # Winston flips to page 1 carrying a handful of genuine pixels
            # (below the 64-pixel HMI threshold, e.g. a just-starting paint).
            tiny = bytearray(FB_BYTES)
            for i in range(5):
                off = ((400 * WIDTH) + 900 + i) * 4
                tiny[off:off + 4] = bytes((0x80, 0x40, 0x20, 0xff))
            expected_tiny = bytes(tiny)
            with fb.open('r+b') as fh:
                fh.seek(FB_BYTES)
                fh.write(expected_tiny)
            pan.write_text(f'{HEIGHT}\n')
            time.sleep(0.4)
            self.assertIsNone(proc.poll(), 'splash exited on a few non-splash pixels')
            raw = fb.read_bytes()
            page0, page1 = raw[:FB_BYTES], raw[FB_BYTES:]
            # Those five pixels are byte-identical and the console was NOT
            # painted over that page while it is being held.
            self.assertEqual(page1[((400 * WIDTH) + 900) * 4:
                                    ((400 * WIDTH) + 905) * 4],
                             expected_tiny[((400 * WIDTH) + 900) * 4:
                                           ((400 * WIDTH) + 905) * 4])
            self.assertEqual(count_non_black(page1, 0, WIDTH, 0, HEIGHT), 5,
                             'splash wrote onto the held scanout page')
            # Page 0 (the off-screen backbuffer) was still cleaned to black.
            self.assertEqual(count_non_black(page0, 0, WIDTH, 0, HEIGHT), 0)
            # The page then becomes a real HMI frame on the same scanout page:
            # the helper yields and leaves every HMI pixel byte-identical.
            hmi = bytearray(FB_BYTES)
            self._paint_rect(hmi, 0, 0, 0, 320, HEIGHT, 0x20, 0x40, 0x80)
            self._paint_rect(hmi, 0, 1600, 0, WIDTH, HEIGHT, 0x20, 0x40, 0x80)
            expected_hmi = bytes(hmi)
            with fb.open('r+b') as fh:
                fh.seek(FB_BYTES)
                fh.write(expected_hmi)
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn(f'NAC_BOOT_SPLASH PAN yoffset={HEIGHT} action=hold', out)
        self.assertIn('EXIT reason=hmi-frame', out)
        raw = fb.read_bytes()
        self.assertEqual(raw[FB_BYTES:], expected_hmi,
                         'splash modified the real HMI page')
        self.assertEqual(count_non_black(raw[:FB_BYTES], 0, WIDTH, 0, HEIGHT), 0)

    def test_wait_hmi_frame_held_page_resumes_after_blank_clear(self):
        """A held page that is later blanked to opaque black gets the console back."""
        fb = self._fb_double('hmi-pan-hold-refresh')
        pan = self.tmp / 'pan-hold.txt'
        pan.write_text('0\n')
        ms = self._ms('hmi-pan-hold-ms', ['prepare'])
        proc = subprocess.Popen(
            self._hmi_cmd(fb, '--pan-file', pan, '--milestones', ms,
                          '--interval-ms', 40, '--estimate-seconds', 100000),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.25)
            with fb.open('r+b') as fh:
                fh.seek(FB_BYTES)
                fh.write(b'\x00\x00\x00\xff' * (WIDTH * HEIGHT))
                fh.seek(FB_BYTES + ((400 * WIDTH) + 900) * 4)
                fh.write(bytes((0x80, 0x40, 0x20, 0xff)) * 3)
            pan.write_text(f'{HEIGHT}\n')
            time.sleep(0.3)
            page1_before = fb.read_bytes()[FB_BYTES:]
            self.assertEqual(count_non_black(page1_before, 0, WIDTH, 0, HEIGHT), 3,
                             'held page was drawn on')
            # Winston clears its page back to opaque black: console resumes.
            with fb.open('r+b') as fh:
                fh.seek(FB_BYTES)
                fh.write(b'\x00\x00\x00\xff' * (WIDTH * HEIGHT))
            time.sleep(0.3)
            proc.send_signal(signal.SIGTERM)
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn(f'NAC_BOOT_SPLASH PAN yoffset={HEIGHT} action=hold', out)
        self.assertIn('EXIT reason=sigterm', out)
        page1 = fb.read_bytes()[FB_BYTES:]
        self.assertGreater(count_non_black(page1, MARGIN_X, WIDTH - MARGIN_X,
                                           TOP, BAR_Y), 200,
                           'console did not resume after the held page was blanked')

    def test_wait_hmi_frame_skips_if_hmi_already_on_screen(self):
        """If /dev/fb0 already carries non-black pixels at startup, write ZERO bytes."""
        fb = self._fb('hmi-preskip')
        buf = bytearray(FB_BYTES)
        self._paint_rect(buf, 0, 100, 100, 200, 200, 0xaa, 0xbb, 0xcc)
        expected = bytes(buf)
        fb.write_bytes(expected)
        proc = subprocess.run(self._hmi_cmd(fb, '--frames', 3, '--interval-ms', 0),
                              capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('state=skipped reason=hmi-already-up', proc.stdout)
        self.assertNotIn('LINE row=', proc.stdout)
        self.assertEqual(fb.read_bytes(), expected, 'existing HMI pixels were modified')

    def test_wait_hmi_frame_restores_console_after_same_page_opaque_black_clear(self):
        """An opaque-black (0xFF000000) clear of the active page must restore the console."""
        fb = self._fb('hmi-wipe-black')
        ms = self._ms('hmi-wipe-ms', ['prepare'])
        proc = subprocess.Popen(
            self._hmi_cmd(fb, '--milestones', ms, '--interval-ms', 40,
                          '--estimate-seconds', 100000),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.25)
            with fb.open('r+b') as fh:
                fh.seek(0)
                fh.write(b'\x00\x00\x00\xff' * (WIDTH * HEIGHT))
            time.sleep(0.25)
            self.assertIsNone(proc.poll(), 'opaque-black wipe triggered false HMI exit')
            proc.send_signal(signal.SIGTERM)
            out, err = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn('EXIT reason=sigterm', out)
        self.assertGreater(count_non_black(fb.read_bytes(), MARGIN_X,
                                           WIDTH - MARGIN_X, TOP, BAR_Y), 200,
                           'console was not restored after black wipe')


class _Proc:
    """Tiny stand-in so a finished run's markers can be re-parsed."""

    def __init__(self, stdout):
        self.stdout = stdout


class LauncherWiring(unittest.TestCase):
    def test_launcher_is_shell_clean(self):
        proc = subprocess.run(['sh', '-n', str(LAUNCHER)], capture_output=True,
                              text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def _config(self, *args, **env):
        proc = subprocess.run(['sh', str(LAUNCHER), '--print-config', *args],
                              env={**os.environ, **env}, capture_output=True,
                              text=True, cwd=str(ROOT), timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        line = [ln for ln in proc.stdout.splitlines()
                if ln.startswith('NAC_NATIVE_CONFIG')]
        self.assertTrue(line, proc.stdout)
        return proc, line[0]

    def test_headless_never_enables_the_splash(self):
        # Even an explicit NAC_BOOT_SPLASH=1 must not arm a headless lane: the
        # P0 / snapshot witnesses measure lit-vs-black /dev/fb0 frames.
        for env in ({}, {'NAC_BOOT_SPLASH': '1'}):
            proc, lane = self._config('--headless', **env)
            self.assertIn('display=none', lane)
            self.assertIn('boot_splash=0', lane)
            self.assertIn('boot_splash_source=headless', lane)
            if env:
                self.assertIn('NAC_BOOT_SPLASH=1 ignored on a headless lane',
                              proc.stderr)

    def test_headed_displays_enable_it_by_default(self):
        for display in ('sdl', 'cocoa'):
            _, lane = self._config('--display', display)
            self.assertIn('boot_splash=1', lane)
            self.assertIn('boot_splash_source=default', lane)

    def test_env_override_and_validation(self):
        _, lane = self._config('--display', 'sdl', NAC_BOOT_SPLASH='0')
        self.assertIn('boot_splash=0', lane)
        self.assertIn('boot_splash_source=env', lane)
        proc = subprocess.run(['sh', str(LAUNCHER), '--print-config',
                               '--display', 'sdl'],
                              env={**os.environ, 'NAC_BOOT_SPLASH': '2'},
                              capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(proc.returncode, 2)
        self.assertIn('NAC_BOOT_SPLASH must be 0 or 1', proc.stderr)

    def test_platform_default_lane_follows_the_window(self):
        if sys.platform == 'darwin':
            _, lane = self._config()
            self.assertIn('boot_splash=1', lane)
        else:
            _, lane = self._config('--headless')
            self.assertIn('boot_splash=0', lane)

    def test_overlay_is_opt_in_and_reported(self):
        text = LAUNCHER.read_text()
        for needle in ('boot_splash=1', 'build_nac_boot_splash.sh',
                       'nac-full/scripts/nac-boot-splash',
                       'nac-full/run/systemd/system/nac-boot-splash.service',
                       'sysinit.target.wants/nac-boot-splash.service',
                       'nac-full-os.target.wants/nac-boot-splash.service',
                       'splash_cpio=""', 'members=7',
                       '${splash_cpio:+"$splash_cpio"}',
                       'NAC_BOOT_SPLASH must be 0 or 1'):
            self.assertIn(needle, text)
        # The cpio is appended after the other overlays so it can only add files.
        self.assertRegex(text, r'\$\{vcar_cpio:\+"\$vcar_cpio"\} \\\n'
                               r'\s+\$\{splash_cpio:\+"\$splash_cpio"\}')

    def test_unit_starts_immediately_and_never_restarts(self):
        text = UNIT.read_text()
        # The ~50 s nac-prepare.service phase must not hold the screen black.
        self.assertNotIn('After=nac-prepare.service', text)
        self.assertIn('DefaultDependencies=no', text)
        self.assertIn('Before=wayland.service', text)
        self.assertIn('ConditionPathExists=!/tmp/wayland-0', text)
        self.assertIn('Restart=no', text)
        self.assertIn('WantedBy=sysinit.target nac-full-os.target', text)
        self.assertIn('/run/nac-full/nac-boot-splash', text)
        # The helper must wait past wayland.service until the first real HMI
        # frame lands on /dev/fb0 instead of exiting at ~75% to a black screen.
        self.assertIn('--wait-hmi-frame', text)
        self.assertIn('--wayland-socket /tmp/wayland-0', text)
        self.assertNotIn('--sentinel /tmp/wayland-0', text)
        self.assertIn('--estimate-seconds 240', text)


class GuestMilestoneWriters(unittest.TestCase):
    """Real guest milestones feed the console; headless lanes never see the dir."""

    OVERLAY = ROOT / 'emulator-rt' / 'guest' / 'stock-overlay'

    def test_milestones_are_written_only_when_the_dir_exists(self):
        expected = {
            'prepare.sh': '10-prepare',
            'hmi-assets.sh': '40-assets',
            'gal-shim/gal-bind.sh': '50-wayland',
            'wait-master-broker.sh': '70-hmi-master',
            'broker.sh': '75-broker',
        }
        for rel, name in expected.items():
            path = self.OVERLAY / rel
            text = path.read_text()
            self.assertIn('/run/nac-boot/milestones', text, rel)
            self.assertIn(name, text, rel)
            self.assertIn('[ -d /run/nac-boot/milestones ]', text, rel)
            proc = subprocess.run(['sh', '-n', str(path)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, rel + ': ' + proc.stderr)
        # Monotonic real boot milestones from prepare through HMI apps.
        prepare = (self.OVERLAY / 'prepare.sh').read_text()
        self.assertIn('nac_milestone 10-prepare', prepare)
        self.assertIn('nac_milestone 30-dbus', prepare)
        broker = (self.OVERLAY / 'broker.sh').read_text()
        for ms in ('75-broker', '85-hmi-internal', '90-status-line', '95-hmi-apps'):
            self.assertIn(ms, broker)


class BuildScript(unittest.TestCase):
    def test_build_script_targets_static_arm_musl_with_a_host_variant(self):
        proc = subprocess.run(['sh', '-n', str(BUILD)], capture_output=True,
                              text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = BUILD.read_text()
        self.assertIn('-target arm-linux-musleabihf', text)
        self.assertIn('-static', text)
        self.assertIn('-mcpu=cortex_a9', text)
        self.assertIn('NAC_BOOT_SPLASH_OUT', text)
        self.assertIn('NAC_BOOT_SPLASH_HOST_OUT', text)
        self.assertIn('nac_menu_font.h', BUILD.read_text() + SRC.read_text())


if __name__ == '__main__':
    unittest.main()
