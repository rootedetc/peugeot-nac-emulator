#!/usr/bin/env python3
"""Contract tests for the opt-in GUI-thread hit probe (no QEMU).

`emulator-rt/guest-src/nac_stream_bridge.c` gained a passive, read-only
observer (NAC_RT_HIT_PROBE=1) that answers what the shipped QQuick scene
graph has under a delivered release event, to diagnose why Settings
press/release at app-local (112, 670) reached the exposed Qt focus window
(evidence/settings-tour-timeout15-2026-12-10-slot1/app-logs/settings.log)
without opening SETTINGS_0006SkinLogic.qml.

Pinned contract:
- opt-in: NAC_RT_HIT_PROBE must be exactly "1"; default is off and the
  delivery path is untouched when it is unset (zero behavioural change);
- GUI-thread probe: hit_probe_log() only ever runs on the Qt GUI thread —
  directly from deliver_input_events(1), or drained from eglSwapBuffers
  (Wave 14 Slot 1: in interactive mode the socket thread calls
  deliver_input_events(0), so a release there latches (win, x, y) into a
  volatile-flagged pending struct — zero Qt calls on the socket thread —
  and the next swap, on the GUI thread, clears the flag and logs);
- read-only: everything resolves through dlsym(RTLD_DEFAULT) —
  (void *)0, the same RTLD_DEFAULT spelling the bridge already uses for
  QScreen/QWindow/QQuickItem symbols — and nothing is written;
- fail-closed: any missing symbol degrades that datum (-1 / "-") instead of
  dereferencing or guessing, the walk is bounded (16), and the one-line
  format comes from the shared nac_hit_probe.h so the host harness
  (test_hit_probe.c) exercises the exact bytes the guest logs;
- forwarded: qemu_rt3.py forwards NAC_RT_HIT_PROBE (NAC_RT_-prefixed list,
  0/1 toggle validated like MMS_SERVICE) and the tile-app diagnostic env
  chain (hmi-start.sh -> nac-tile-diag-env.sh -> nac-tile-apps.sh) carries
  it into SettingsApp's environment — the Wave 12 Slot 1 failure was
  exactly this gap: the probe was compiled in, the inject landed
  (NAC_RT_NACI_RX / NAC_RT_INJECT for (112, 670)), and no NAC_RT_HIT line
  ever appeared in settings.log;
- no shipped firmware/QML/binary bytes are touched by this change.
"""
import ast
import importlib.util
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUEST_SRC = ROOT / "emulator-rt/guest-src"
BRIDGE = GUEST_SRC / "nac_stream_bridge.c"
HEADER = GUEST_SRC / "nac_hit_probe.h"
HARNESS = GUEST_SRC / "test_hit_probe.c"
QEMU_RT3 = ROOT / "tools" / "qemu_rt3.py"
AUDIT_TOOL = ROOT / "tools" / "env_forwarding_audit.py"
DIAG_HELPER = ROOT / "emulator-rt" / "guest" / "nac-tile-diag-env.sh"
LAUNCHER = ROOT / "emulator-rt" / "guest" / "nac-tile-apps.sh"
HMI_START = ROOT / "emulator-rt" / "guest" / "hmi-start.sh"


def _load_audit():
    spec = importlib.util.spec_from_file_location("env_forwarding_audit",
                                                  AUDIT_TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

C_COMMENT = re.compile(r"/\*.*?\*/", re.S)

# dlsym(RTLD_DEFAULT) spellings the probe must use: (void *)0 is RTLD_DEFAULT,
# the pattern already established in this bridge for QScreen/QWindow/QQuickItem.
DLSYM_DEFAULT = "dlsym((void *)0, "

HIT_SYMBOLS = (
    # QQuickWindow::contentItem() const
    ("contentItem", "_ZNK12QQuickWindow11contentItemEv"),
    # QQuickItem::childItems() const (recursive reverse-order walk)
    ("childItems", "_ZNK10QQuickItem10childItemsEv"),
    # QQuickItem::isVisible() const
    ("isVisible", "_ZNK10QQuickItem9isVisibleEv"),
    # QQuickItem::isEnabled() const
    ("isEnabled", "_ZNK10QQuickItem9isEnabledEv"),
    # QObject::objectName() const (QString returned by value, 4 bytes on ARM32)
    ("objectName", "_ZNK7QObject10objectNameEv"),
    # QObject::metaObject() const — the documented dlsym fallback only
    ("metaObject", "_ZNK7QObject10metaObjectEv"),
    # QMetaObject::className() const
    ("className", "_ZNK11QMetaObject9classNameEv"),
    # QQuickItem::x()/y() const — child-frame coordinate conversion
    ("x", "_ZNK10QQuickItem1xEv"),
    ("y", "_ZNK10QQuickItem1yEv"),
)


class ProbeHeaderTest(unittest.TestCase):
    def setUp(self):
        self.header = HEADER.read_text()

    def test_opt_in_token_is_exactly_one(self):
        self.assertIn("static int nac_hit_probe_enabled", self.header)
        self.assertIn("v[0] == '1' && !v[1]", self.header)

    def test_depth_bound_is_16(self):
        self.assertIn("#define NAC_HIT_PROBE_MAX_DEPTH 16", self.header)

    def test_log_format_is_the_one_clean_line(self):
        fmt = "".join(
            part for part in re.findall(r'"((?:[^"\\]|\\.)*)"', self.header)
        )
        self.assertIn("NAC_RT_HIT x=", fmt)
        self.assertIn(" y=", fmt)
        self.assertIn(" depth=", fmt)
        self.assertIn(" cls=", fmt)
        self.assertIn(" name=", fmt)
        self.assertIn(" vis=", fmt)
        self.assertIn(" en=", fmt)

    def test_fail_closed_dash_and_minus_one_fallbacks(self):
        body = C_COMMENT.sub("", self.header)
        self.assertIn('cls && cls[0] ? cls : "-"', body)
        self.assertIn('name && name[0] ? name : "-"', body)
        self.assertIn("if (v < 0) return -1;", body)


class BridgeProbeTest(unittest.TestCase):
    def setUp(self):
        self.src = BRIDGE.read_text()
        self.code = C_COMMENT.sub("", self.src)

    def test_bridge_includes_the_shared_header(self):
        self.assertIn('#include "nac_hit_probe.h"', self.src)

    def test_probe_is_gated_on_the_opt_in_env_var(self):
        self.assertIn('getenv("NAC_RT_HIT_PROBE")', self.code)
        self.assertIn("nac_hit_probe_enabled(getenv(\"NAC_RT_HIT_PROBE\"))", self.code)

    def test_release_gate_is_release_plus_opt_in_only(self):
        # The probe rides release events gated only by the opt-in; the
        # gui_thread value chooses direct logging vs the deferred latch.
        self.assertIn(
            "if (e.type == 2 && hit_probe_enabled()) {\n"
            "            if (gui_thread)",
            self.code,
        )

    def test_direct_log_on_the_gui_thread(self):
        self.assertIn(
            "if (gui_thread)\n"
            "                hit_probe_log(win, (double)e.x, (double)e.y);",
            self.code,
        )

    def test_socket_thread_latches_without_qt_calls(self):
        # Wave 14 Slot 1: with gui_thread == 0 the release must NOT log
        # (hit_probe_log is Qt-only); it latches (win, x, y) into the pending
        # struct, data stores first, volatile flag last.
        self.assertIn(
            "else {\n"
            "                hit_probe_deferred.win = win;\n"
            "                hit_probe_deferred.x = (double)e.x;\n"
            "                hit_probe_deferred.y = (double)e.y;\n"
            "                hit_probe_deferred.pending = 1;\n"
            "            }",
            self.code,
        )

    def test_pending_struct_uses_a_volatile_flag(self):
        # Simple volatile handoff (same idiom as the input queue), no atomics
        # machinery, no Qt types in the struct.
        m = re.search(
            r"static struct \{[^}]*\}\s*hit_probe_deferred;", self.code)
        self.assertIsNotNone(m, "hit_probe_deferred struct not found")
        self.assertIn("volatile int pending;", m.group(0))

    def test_egl_swap_buffers_drains_the_pending_probe(self):
        # The drain sits in eglSwapBuffers, at the point where
        # deliver_input_events(1) runs (interactive mode never reaches that
        # call, so this is the only GUI-thread moment the deferred release
        # gets): clear the flag FIRST, then log the latched values.
        self.assertIn(
            "if (hit_probe_deferred.pending) {\n"
            "        hit_probe_deferred.pending = 0;\n"
            "        hit_probe_log(hit_probe_deferred.win, hit_probe_deferred.x,\n"
            "                      hit_probe_deferred.y);\n"
            "    }",
            self.code,
        )
        # the drain is inside eglSwapBuffers, after the deliver point
        fn = self.code[self.code.index("unsigned eglSwapBuffers"):]
        self.assertIn("if (hit_probe_deferred.pending) {", fn)
        self.assertGreater(fn.index("if (!interactive_mode) deliver_input_events(1);"),
                           -1)
        self.assertLess(fn.index("if (!interactive_mode) deliver_input_events(1);"),
                        fn.index("if (hit_probe_deferred.pending) {"))

    def test_probe_resolves_qt_symbols_via_rtld_default(self):
        for name, symbol in HIT_SYMBOLS:
            self.assertIn(DLSYM_DEFAULT + f'"{symbol}"', self.src, name)

    def test_walk_is_bounded_by_the_shared_constant(self):
        self.assertIn("depth > NAC_HIT_PROBE_MAX_DEPTH", self.code)

    def test_no_line_when_formatting_refuses(self):
        # fail-closed: a refused format must not print
        self.assertIn("if (n > 0) fprintf(stderr, \"%s\\n\", line);", self.code)

    def test_no_writes_and_no_qt_object_mutation_in_the_probe(self):
        # The whole probe is passive: it may only read symbols and log.
        # Boundaries are found in the raw source (comments keep them); the
        # forbidden tokens are checked against the comment-stripped body.
        block_src = self.src[self.src.index("static void hit_probe_log"):]
        block_src = block_src[:block_src.index("/* gui_thread=1 when called")]
        block = C_COMMENT.sub("", block_src)
        for forbidden in ("handle_mouse", "buttons_state =", "input_head",
                          "free(", "malloc("):
            self.assertNotIn(forbidden, block,
                             f"hit_probe_log must not {forbidden}")


BRIDGE_VARIANTS = (
    ("default", ()),
    ("minimal", ("-DNAC_RT_MINIMAL",)),
    ("diag", ("-DNAC_BRIDGE_DIAG_MENU",)),
    ("minimal+diag", ("-DNAC_RT_MINIMAL", "-DNAC_BRIDGE_DIAG_MENU")),
)


class BridgeSyntaxTest(unittest.TestCase):
    """cc -fsyntax-only on every bridge build variant (host toolchain)."""

    def test_all_variants_syntax_check(self):
        cc = shutil.which("cc") or shutil.which("clang")
        if not cc:
            self.skipTest("no host cc")
        for label, defines in BRIDGE_VARIANTS:
            with self.subTest(variant=label):
                proc = subprocess.run(
                    [cc, "-fsyntax-only", *defines, str(BRIDGE)],
                    capture_output=True, text=True, timeout=120)
                self.assertEqual(proc.returncode, 0,
                                 f"{label}: {proc.stdout}{proc.stderr}")


class HostHarnessTest(unittest.TestCase):
    """Compiles and runs the SAME header the guest bridge includes."""

    def test_host_harness_passes(self):
        cc = shutil.which("cc") or shutil.which("clang")
        if not cc:
            self.skipTest("no host cc")
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "t_hit_probe"
            build = subprocess.run(
                [cc, "-std=c99", "-Wall", "-Wextra", "-Werror",
                 "-I", str(GUEST_SRC), "-o", str(binary), str(HARNESS)],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(binary)], capture_output=True, text=True,
                                 timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("RESULT PASS", run.stdout)


class GuestForwardingTest(unittest.TestCase):
    """The knob must survive the host->guest chain (the Wave 12 gap).

    NAC_RT_HIT_PROBE=1 was set on the host, SettingsApp received
    NAC_RT_NACI_RX / NAC_RT_INJECT for (112, 670), but no NAC_RT_HIT line
    appeared in settings.log: the knob was read by the bridge inside the
    tile app yet never reached the tile app's environment.
    """

    def test_audit_classifies_hit_probe_as_forwarded_prefixed(self):
        efa = _load_audit()
        prefixed, verbatim = efa.forward_lists()
        # the prefixed tuple carries the suffix; the NAC_RT_ spelling is the
        # emitted name, never a list entry
        self.assertIn("HIT_PROBE", prefixed,
                      "NAC_RT_HIT_PROBE is not forwarded: the knob would be "
                      "inert in every run (the Wave 12 Settings-lane failure)")
        self.assertNotIn("NAC_RT_HIT_PROBE", verbatim)
        got = efa.audit(["NAC_RT_HIT_PROBE"])
        self.assertEqual(got["NAC_RT_HIT_PROBE"], efa.FORWARDED_PREFIXED)

    def test_knob_is_validated_as_a_01_toggle(self):
        # Same 0/1 validation loop that carries MMS_SERVICE: the probe accepts
        # only exactly "1", so a typo (e.g. 'true') must fail here, before
        # QEMU starts, not silently in the guest.
        tree = ast.parse(QEMU_RT3.read_text())
        for node in ast.walk(tree):
            if not isinstance(node, ast.For) or not isinstance(node.iter, ast.Tuple):
                continue
            names = [e.value for e in node.iter.elts
                     if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            if "MMS_SERVICE" in names and "STATUSBAR_SHOW" in names:
                self.assertIn("HIT_PROBE", names)
                return
        self.fail("0/1 toggle validation tuple not found in qemu_rt3.py")


class TileAppPropagationTest(unittest.TestCase):
    """hmi-start.sh persists the switch; nac-tile-apps.sh loads it back.

    On-demand tile apps are launched from the extra.cmd shell, which does not
    inherit the boot environment; the shared helper
    (emulator-rt/guest/nac-tile-diag-env.sh) is the ONE switch list both
    sides source.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.diag = self.base / "nac-tile-diag.env"

    def tearDown(self):
        self.tmp.cleanup()

    def _env(self):
        return {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
                "HOME": self.base, "LC_ALL": "C",
                "NAC_TILE_DIAG_ENV": str(self.diag)}

    def _run(self, script):
        return subprocess.run(["sh", "-c", script], env=self._env(),
                              capture_output=True, text=True, timeout=30)

    def test_settings_tour_survives_clean_tile_launch(self):
        launcher = (DIAG_HELPER.parent / 'nac-tile-apps.sh').read_text()
        start = launcher.index('        settings_tour=0')
        end = launcher.index('        t_start=', start)
        setup = launcher[start:end]
        for tile, trace, expected in [('settings', '1', '1'), ('settings', '', '0'),
                                       ('phone', '1', '0')]:
            script = (f'. "{DIAG_HELPER}"\nNAC_RT_SETTINGS_TOUR=1\nnac_tile_diag_write\n'
                      'unset NAC_RT_SETTINGS_TOUR\nnac_tile_diag_load\n'
                      f't={tile}\ntour_trace={trace}\n' + setup +
                      'printf "%s" "$settings_tour"')
            result = self._run(script)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(expected, result.stdout.strip())
        clean = launcher[launcher.index('/bin/busybox env -i', end):]
        self.assertIn('NAC_RT_SETTINGS_TOUR="$settings_tour"', clean)
        self.assertIn('NAC_RT_HIT_PROBE="${NAC_RT_HIT_PROBE:-0}"', clean)

    def test_propagates_into_the_tile_app_environment(self):
        # The real chain: write with the opt-in set, then load the way
        # nac-tile-apps.sh does. The final `sh -c` child only prints 1 when
        # nac_tile_diag_load EXPORTED the switch (the bridge inside
        # SettingsApp is a separate process).
        script = ('. "%s"\nnac_tile_diag_write || exit 1\n'
                  '. "%s"\nnac_tile_diag_load || exit 1\n'
                  'sh -c \'printf "%%s" "$NAC_RT_HIT_PROBE"\'\n'
                  % (DIAG_HELPER, DIAG_HELPER))
        # run with the knob in the launcher's own environment
        r = subprocess.run(["sh", "-c", script], env={**self._env(),
                                                      "NAC_RT_HIT_PROBE": "1"},
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_RT_HIT_PROBE=1", self.diag.read_text())
        self.assertEqual(r.stdout, "1")

    def test_default_is_off(self):
        script = '. "%s"\nnac_tile_diag_write || exit 1\n' % DIAG_HELPER
        r = self._run(script)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_RT_HIT_PROBE=0", self.diag.read_text())

    def test_both_sides_share_the_one_helper(self):
        launcher = LAUNCHER.read_text()
        self.assertIn("nac-tile-diag-env.sh", launcher)
        self.assertIn("nac_tile_diag_load", launcher)
        hmi = HMI_START.read_text()
        self.assertIn("nac_tile_diag_write", hmi)


if __name__ == "__main__":
    unittest.main()
