"""Offline tests for the host pointer-grab guard on SDL lanes.

No QEMU boot, no guest, no firmware bytes: every case goes through
``run-native-qemu.sh``'s two offline exits only -- ``--print-config`` (no gate,
no asset scan, no boot) and ``NAC_NATIVE_PRINT_ARGV=1`` (assembles the argv and
stops, with the launcher's inputs as stubs in a temp dir).

What is pinned here, and why (ui/sdl2.c of the pinned QEMU 11.1.4):

* QEMU grabs the host pointer on *hover*, not on click:
  ``SDL_WINDOWEVENT_ENTER``/``FOCUS_GAINED`` -> ``absolute_mouse_grab()`` ->
  ``sdl_grab_start()`` -> ``SDL_SetWindowGrab(SDL_TRUE)``, and
  ``sdl_hide_cursor()`` then disables the host cursor (and turns on
  ``SDL_SetRelativeMouseMode`` for a relative device). SDL2's Wayland driver
  implements ``SDL_SetWindowGrab`` with ``zwp_pointer_constraints_v1``, so the
  pointer is confined to the window the moment it enters it.
* So an SDL lane must carry ``show-cursor=on`` (visible host cursor, both cursor
  helpers become no-ops), the preload guard must be armed, and the resolved
  backend name must stay ``sdl`` so ``--print-config`` and the
  ``NAC_NATIVE_CONFIG`` lane line keep their existing contract.
* ``-display cocoa`` (macOS) carries ``show-cursor=on`` (without the SDL
  preload guard or SDL env hints); ``-display none`` (headless) stays untouched.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LAUNCHER = REPO / "run-native-qemu.sh"
SHIM = REPO / "tools/nac_sdl_nograb.c"


def launcher_env(**extra):
    """The launcher's environment without inherited lane knobs."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("NAC_NATIVE_", "NAC_STOCK_"))
           and k not in ("NAC_QEMU", "NAC_ASSETS", "NAC_QEMU_GATE_HELD",
                         "NAC_SDL_POINTER_GRAB", "NAC_HOST_CC",
                         "SDL_GRAB_KEYBOARD", "SDL_MOUSE_FOCUS_CLICKTHROUGH")}
    env.update(extra)
    return env


def config(*args, **extra):
    """`--print-config` (no gate, no asset scan, no boot) as a dict."""
    res = subprocess.run(["sh", str(LAUNCHER), *args, "--print-config"],
                         cwd=str(REPO), env=launcher_env(**extra),
                         capture_output=True, text=True, timeout=120)
    if res.returncode != 0:
        raise AssertionError("rc=%s stderr=%s" % (res.returncode, res.stderr))
    line = [l for l in res.stdout.splitlines()
            if l.startswith("NAC_NATIVE_CONFIG ")]
    assert len(line) == 1, res.stdout
    return dict(part.split("=", 1) for part in line[0].split()[1:])


class PointerGuardConfigTests(unittest.TestCase):
    """The resolved lane reports the pointer guard without changing `display`."""

    def test_sdl_lane_reports_show_cursor_and_keeps_backend_name(self):
        cfg = config("--stock-ui", "--display", "sdl", WAYLAND_DISPLAY="")
        # existing contract: the backend name is still plain `sdl`
        self.assertEqual(cfg["display"], "sdl")
        self.assertEqual(cfg["sdl_pointer"], "show-cursor")

    def test_explicit_show_cursor_is_never_overridden(self):
        # SDL suboptions reach the launcher through NAC_NATIVE_DISPLAY (the
        # --display flag is backend-name only), and are never rewritten.
        cfg = config("--stock-ui", NAC_NATIVE_DISPLAY="sdl,show-cursor=off")
        self.assertEqual(cfg["display"], "sdl,show-cursor=off")
        self.assertEqual(cfg["sdl_pointer"], "user")

    def test_cocoa_and_headless_are_untouched(self):
        for display in ("cocoa", "none"):
            cfg = config("--stock-ui", "--display", display)
            self.assertEqual(cfg["display"], display)
            self.assertEqual(cfg["sdl_pointer"], "off", display)

    def test_bad_pointer_guard_value_fails_closed(self):
        res = subprocess.run(["sh", str(LAUNCHER), "--stock-ui", "--display",
                              "sdl", "--print-config"],
                             cwd=str(REPO),
                             env=launcher_env(NAC_SDL_POINTER_GRAB="2"),
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(res.returncode, 2)
        self.assertIn("NAC_SDL_POINTER_GRAB must be 0 or 1", res.stderr)


class PointerGuardArgvTests(unittest.TestCase):
    """The assembled command line, via the offline NAC_NATIVE_PRINT_ARGV exit."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.assets = self.dir / "assets"
        self.stub = self.dir / "stub"
        img = self.assets / "firmware/w4-44.07.33.32/emulator/images"
        for path in (img, self.assets / "emulator-rt/images",
                     self.assets / "tools/zig", self.stub):
            path.mkdir(parents=True, exist_ok=True)
        for name in ("board-rt.dtb", "zImage", "rootfs-sd.img"):
            (img / name).write_text("x")
        (self.assets / "emulator-rt/images/rt-stock-full.cpio.gz").write_text("x")
        zig = self.assets / "tools/zig/zig"
        # zig writes whatever -o names (the fb0 bridge object/library).
        zig.write_text(textwrap.dedent("""\
            #!/bin/sh
            out=
            prev=
            for a in "$@"; do
                if [ "$prev" = -o ]; then out=$a; fi
                prev=$a
            done
            [ -n "$out" ] && printf ELF > "$out"
            exit 0
            """))
        zig.chmod(0o755)
        for name, body in (("dtc", "#!/bin/sh\nexit 0\n"),
                           ("cpio", "#!/bin/sh\ncat >/dev/null\n"),
                           ("gzip", '#!/bin/sh\nfor a in "$@"; do case "$a" in -*) ;; *) cat "$a"; exit 0 ;; esac; done\ncat\n')):
            (self.stub / name).write_text(body)
            (self.stub / name).chmod(0o755)
        # A QEMU stub: `-display help` answers the backend list, nothing boots.
        self.qemu = self.dir / "qemu-system-arm"
        self.qemu.write_text(textwrap.dedent("""\
            #!/bin/sh
            prev=
            for a in "$@"; do
                if [ "$prev" = -display ] && [ "$a" = help ]; then
                    printf '%s\\n' cocoa sdl none
                    exit 0
                fi
                if [ "$a" = sdl ] && [ "$prev" = -display ]; then exit 0; fi
                prev=$a
            done
            exit 0
            """))
        self.qemu.chmod(0o755)

    def _run(self, display, **extra):
        env = launcher_env(
            PATH=f"{self.stub}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            NAC_ASSETS=str(self.assets),
            NAC_QEMU=str(self.qemu),
            NAC_QEMU_GATE_HELD="1",
            NAC_NATIVE_PRINT_ARGV="1",
            NAC_BOOT_SPLASH="0",   # headed splash is not this test's subject
            NAC_NATIVE_DISPLAY=display)
        env.update(extra)
        return subprocess.run(["sh", str(LAUNCHER), "--stock-os"],
                              cwd=str(REPO), env=env, capture_output=True,
                              text=True, timeout=300)

    def test_sdl_lane_carries_show_cursor_and_the_preload_guard(self):
        res = self._run("sdl")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NAC_NATIVE_ARGV_DISPLAY -display sdl,show-cursor=on",
                      res.stdout)
        self.assertIn("NAC_NATIVE_ARGV_POINTER show_cursor=show-cursor cursor_arg=show-cursor nograb=1",
                      res.stdout)

    def test_preload_guard_can_be_opted_out(self):
        res = self._run("sdl", NAC_SDL_POINTER_GRAB="0")
        self.assertEqual(res.returncode, 0, res.stderr)
        # show-cursor=on alone still keeps the cursor visible / relative mode off
        self.assertIn("NAC_NATIVE_ARGV_DISPLAY -display sdl,show-cursor=on",
                      res.stdout)
        self.assertIn("NAC_NATIVE_ARGV_POINTER show_cursor=show-cursor cursor_arg=show-cursor nograb=0",
                      res.stdout)

    def test_explicit_show_cursor_reaches_the_command_line_verbatim(self):
        res = self._run("sdl,show-cursor=off,window-close=on")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NAC_NATIVE_ARGV_DISPLAY -display "
                      "sdl,show-cursor=off,window-close=on", res.stdout)

    def test_headless_argv_is_untouched(self):
        res = self._run("none")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NAC_NATIVE_ARGV_DISPLAY -display none", res.stdout)
        self.assertIn("NAC_NATIVE_ARGV_POINTER show_cursor=off cursor_arg=off nograb=0",
                      res.stdout)
        self.assertNotIn("show-cursor=on", res.stdout)

    @unittest.skipUnless(sys.platform == "darwin",
                         "cocoa display is macOS-only")
    def test_cocoa_lane_carries_show_cursor_without_sdl_nograb(self):
        res = self._run("cocoa")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NAC_NATIVE_ARGV_DISPLAY -display cocoa,show-cursor=on",
                      res.stdout)
        self.assertIn(
            "NAC_NATIVE_ARGV_POINTER show_cursor=off cursor_arg=show-cursor nograb=0",
            res.stdout)
        res_zoom = self._run("cocoa,zoom-to-fit=on")
        self.assertEqual(res_zoom.returncode, 0, res_zoom.stderr)
        self.assertIn(
            "NAC_NATIVE_ARGV_DISPLAY -display cocoa,zoom-to-fit=on,show-cursor=on",
            res_zoom.stdout)
        res_override = self._run("cocoa,show-cursor=off")
        self.assertEqual(res_override.returncode, 0, res_override.stderr)
        self.assertIn("NAC_NATIVE_ARGV_DISPLAY -display cocoa,show-cursor=off",
                      res_override.stdout)
        self.assertIn(
            "NAC_NATIVE_ARGV_POINTER show_cursor=off cursor_arg=user nograb=0",
            res_override.stdout)
        self.assertNotIn("show-cursor=on", res_override.stdout)


class PointerShimTests(unittest.TestCase):
    """The shim really interposes the SDL grab entry points."""

    def test_shim_exports_the_sdl_grab_entry_points(self):
        cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if not cc:
            self.skipTest("no host C compiler")
        with tempfile.TemporaryDirectory() as tmp:
            so = Path(tmp) / "nac-sdl-nograb.so"
            subprocess.run([cc, "-shared", "-fPIC", "-O2", "-o", str(so),
                            str(SHIM)], check=True, capture_output=True)
            nm_cmd = (["nm", "-gU", str(so)] if sys.platform == "darwin"
                      else ["nm", "-D", "--defined-only", str(so)])
            nm = subprocess.run(nm_cmd, check=True, capture_output=True, text=True)
            for symbol in ("SDL_SetWindowGrab", "SDL_SetWindowMouseGrab",
                           "SDL_SetWindowKeyboardGrab",
                           "SDL_SetRelativeMouseMode"):
                self.assertIn(symbol, nm.stdout)


if __name__ == "__main__":
    unittest.main()
