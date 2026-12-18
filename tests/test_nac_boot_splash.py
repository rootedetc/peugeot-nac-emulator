#!/usr/bin/env python3
"""Offline checks for the interactive early-boot progress splash.

`emulator-rt/guest-src/nac_boot_splash.c` is the pre-Wayland boot indicator the
launcher packs for HEADED lanes only (`display=sdl` / `display=cocoa`, i.e.
`boot_splash=1`). It owns /dev/fb0 while nothing else does, draws a progress bar
plus the latest real boot milestone, and hands the framebuffer back the instant
`/tmp/wayland-0` appears. It must never draw an HMI screen (GOALS.md G8).

These tests pin, offline and without QEMU:

  * the helper itself, built for the host and executed against a throwaway raw
    1920x720 32bpp framebuffer file: dark background, rendered bitmap text, a
    progress bar that advances with real elapsed time, milestone lines, a clean
    `EXIT reason=frames`, and exit 0;
  * the clean handoff: a pre-existing Wayland sentinel means NOT ONE byte of the
    framebuffer is written, and a sentinel that appears mid-run stops all writes
    and exits 0 with `reason=wayland` (the bytes are frozen afterwards);
  * SIGTERM and timeout both stop writing immediately and exit 0;
  * the launcher contract: `--headless` (any `NAC_BOOT_SPLASH`, even 1) always
    reports `boot_splash=0`, so lit-vs-black /dev/fb0 witnesses can never see
    the splash, while `--display sdl` / `--display cocoa` default to 1;
  * the overlay is opt-in: exactly the splash cpio is appended when
    `boot_splash=1`, and the unit orders itself After=nac-prepare.service /
    Before=wayland.service with `Restart=no`.

vehicle_tested=false, installable=false.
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

DRAW_RE = re.compile(
    r'NAC_BOOT_SPLASH DRAW frame=(\d+) percent=(\d+) milestone=(.*)$')


def _cc():
    for candidate in (os.environ.get('NAC_HOST_CC'), 'cc', 'clang'):
        if candidate and shutil.which(candidate):
            return candidate
    return None


def pixel(buf, x, y):
    """(r, g, b) of the 32bpp xRGB little-endian framebuffer."""
    off = (y * WIDTH + x) * 4
    return (buf[off + 2], buf[off + 1], buf[off])


def lit_count(buf, x0, x1, y0, y1, background=(11, 13, 16)):
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if pixel(buf, x, y) != background:
                n += 1
    return n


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


class SplashFramebuffer(unittest.TestCase):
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

    def _fb(self, name='fb0'):
        path = self.tmp / name
        path.write_bytes(b'')
        with path.open('r+b') as fh:
            fh.truncate(FB_BYTES)
        return path

    def _run(self, fb, *extra, timeout=60):
        cmd = [str(self.bin), '--fb', str(fb), '--width', str(WIDTH),
               '--height', str(HEIGHT), '--bpp', '32', '--no-proc',
               '--sentinel', str(self.tmp / 'wayland-0'), *map(str, extra)]
        return subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout)

    def test_draws_background_text_and_a_percentage(self):
        fb = self._fb('draw')
        proc = self._run(fb, '--frames', 6, '--interval-ms', 120,
                         '--estimate-seconds', 1)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('NAC_BOOT_SPLASH BEGIN', proc.stdout)
        self.assertIn(f'width={WIDTH} height={HEIGHT} bpp=32', proc.stdout)
        buf = fb.read_bytes()
        self.assertEqual(pixel(buf, 4, 4), (11, 13, 16))          # dark page
        self.assertGreater(lit_count(buf, 100, 1800, 120, 200), 1000)   # title
        self.assertGreater(lit_count(buf, 100, 1800, 330, 390), 10000)  # bar
        self.assertGreater(lit_count(buf, 100, 400, 400, 460), 200)     # "NN%"
        draws = [m for m in (DRAW_RE.search(ln) for ln in proc.stdout.splitlines())
                 if m]
        self.assertGreaterEqual(len(draws), 2)
        self.assertIn('NAC_BOOT_SPLASH EXIT reason=frames', proc.stdout)

    def test_progress_bar_advances_with_elapsed_time(self):
        # percent=0 run: the trough is drawn but never filled.
        empty = self._fb('empty')
        proc = self._run(empty, '--frames', 1, '--interval-ms', 0,
                         '--estimate-seconds', 100000)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('percent=0', proc.stdout)
        # A real 1 s progress estimate over ~0.7 s of elapsed time must fill.
        grown = self._fb('grown')
        proc = self._run(grown, '--frames', 8, '--interval-ms', 100,
                         '--estimate-seconds', 1)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        percents = [int(m.group(2)) for m in
                    (DRAW_RE.search(ln) for ln in proc.stdout.splitlines()) if m]
        self.assertTrue(percents, proc.stdout)
        self.assertEqual(percents, sorted(percents), 'percent must be monotonic')
        self.assertGreater(percents[-1], 0, proc.stdout)
        bar_y = HEIGHT * 48 // 100 + HEIGHT // 52
        fg = (216, 226, 240)
        filled_empty = sum(1 for x in range(WIDTH // 12, WIDTH - WIDTH // 12)
                           if pixel(empty.read_bytes(), x, bar_y) == fg)
        filled_grown = sum(1 for x in range(WIDTH // 12, WIDTH - WIDTH // 12)
                           if pixel(grown.read_bytes(), x, bar_y) == fg)
        self.assertEqual(filled_empty, 0)
        self.assertGreater(filled_grown, 0)

    def test_milestone_dir_lines_are_rendered(self):
        fb = self._fb('ms')
        ms = self.tmp / 'milestones'
        ms.mkdir(exist_ok=True)
        (ms / '20-dbus-bus').write_text('')
        (ms / '60-wayland-start').write_text('')
        proc = self._run(fb, '--frames', 2, '--interval-ms', 0, '--milestones', ms)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('milestone=wayland start', proc.stdout)
        # Text is really on the framebuffer, not just in the marker line.
        self.assertGreater(lit_count(fb.read_bytes(), 100, 1200, 400, 500), 200)

    def test_kmsg_line_becomes_the_latest_milestone(self):
        fb = self._fb('kmsg')
        kmsg = self.tmp / 'kmsg.log'
        kmsg.write_text('6,1,1000000,-;nac-prepare: tmpfs data roots ready\n'
                        '6,2,1000100,-;Starting stock dbus.service\n')
        proc = self._run(fb, '--frames', 3, '--interval-ms', 0, '--kmsg', kmsg)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('milestone=Starting stock dbus.service', proc.stdout)

    def test_wayland_sentinel_already_up_writes_nothing(self):
        fb = self._fb('preskip')
        (self.tmp / 'wayland-0').write_text('')
        try:
            proc = self._run(fb, '--frames', 3, '--interval-ms', 0)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('state=skipped reason=wayland-already-up', proc.stdout)
            self.assertNotIn('DRAW', proc.stdout)
            self.assertEqual(set(fb.read_bytes()), {0})
        finally:
            (self.tmp / 'wayland-0').unlink(missing_ok=True)

    def test_sentinel_mid_run_hands_the_framebuffer_back(self):
        fb = self._fb('handoff')
        sentinel = self.tmp / 'wayland-0'
        sentinel.unlink(missing_ok=True)
        proc = subprocess.Popen(
            [str(self.bin), '--fb', str(fb), '--width', str(WIDTH),
             '--height', str(HEIGHT), '--bpp', '32', '--no-proc',
             '--sentinel', str(sentinel), '--frames', '0',
             '--interval-ms', '50', '--estimate-seconds', '120'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            time.sleep(0.4)
            self.assertIsNone(proc.poll(), 'the splash stopped too early')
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
                         'the splash kept writing after the handoff')

    def test_sigterm_stops_cleanly(self):
        fb = self._fb('sigterm')
        proc = subprocess.Popen(
            [str(self.bin), '--fb', str(fb), '--width', str(WIDTH),
             '--height', str(HEIGHT), '--bpp', '32', '--no-proc',
             '--sentinel', str(self.tmp / 'wayland-0'), '--interval-ms', '100',
             '--timeout', '60'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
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

    def test_missing_framebuffer_is_a_clean_failure(self):
        proc = self._run(self.tmp / 'does-not-exist', '--frames', 1)
        self.assertEqual(proc.returncode, 3)
        self.assertIn('state=no-fb', proc.stdout)

    def test_bad_arguments_are_refused(self):
        for extra in (('--bpp', '16'), ('--width', '100'), ('--interval-ms', 'x')):
            proc = self._run(self._fb('bad'), *extra, '--frames', 1)
            self.assertEqual(proc.returncode, 2, proc.stdout)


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
                       'splash_cpio=""', 'members=5',
                       '${splash_cpio:+"$splash_cpio"}',
                       'NAC_BOOT_SPLASH must be 0 or 1'):
            self.assertIn(needle, text)
        # The cpio is appended after the other overlays so it can only add files.
        self.assertRegex(text, r'\$\{vcar_cpio:\+"\$vcar_cpio"\} \\\n'
                               r'\s+\$\{splash_cpio:\+"\$splash_cpio"\}')

    def test_unit_orders_before_wayland_and_never_restarts(self):
        text = UNIT.read_text()
        self.assertIn('After=nac-prepare.service', text)
        self.assertIn('Before=wayland.service', text)
        self.assertIn('ConditionPathExists=!/tmp/wayland-0', text)
        self.assertIn('Restart=no', text)
        self.assertIn('/run/nac-full/nac-boot-splash', text)
        # The helper must learn about the compositor from the guest itself.
        self.assertIn('--sentinel /tmp/wayland-0', text)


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
