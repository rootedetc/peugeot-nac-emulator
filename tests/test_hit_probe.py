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
- GUI-thread only: the probe runs in deliver_input_events(1), never on the
  NACI socket thread;
- read-only: everything resolves through dlsym(RTLD_DEFAULT) —
  (void *)0, the same RTLD_DEFAULT spelling the bridge already uses for
  QScreen/QWindow/QQuickItem symbols — and nothing is written;
- fail-closed: any missing symbol degrades that datum (-1 / "-") instead of
  dereferencing or guessing, the walk is bounded (16), and the one-line
  format comes from the shared nac_hit_probe.h so the host harness
  (test_hit_probe.c) exercises the exact bytes the guest logs;
- no shipped firmware/QML/binary bytes are touched by this change.
"""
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

C_COMMENT = re.compile(r"/\*.*?\*/", re.S)

# dlsym(RTLD_DEFAULT) spellings the probe must use: (void *)0 is RTLD_DEFAULT,
# the pattern already established in this bridge for QScreen/QWindow/QQuickItem.
DLSYM_DEFAULT = "dlsym((void *)0, "

HIT_SYMBOLS = (
    # QQuickWindow::contentItem() const
    ("contentItem", "_ZNK12QQuickWindow11contentItemEv"),
    # QQuickItem::childAt(qreal, qreal) const
    ("childAt", "_ZNK10QQuickItem8childAtEdd"),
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

    def test_probe_call_site_is_gui_thread_release_only(self):
        # The socket thread (interactive payload menu) calls
        # deliver_input_events(0); the GUI thread calls it with 1. The probe
        # must sit behind both the gui_thread and the release gates.
        self.assertIn(
            "if (gui_thread && e.type == 2 && hit_probe_enabled())\n"
            "            hit_probe_log(win, (double)e.x, (double)e.y);",
            self.code,
        )

    def test_probe_resolves_qt_symbols_via_rtld_default(self):
        for name, symbol in HIT_SYMBOLS:
            self.assertIn(DLSYM_DEFAULT + f'"{symbol}"', self.src, name)

    def test_walk_is_bounded_by_the_shared_constant(self):
        self.assertIn("depth < NAC_HIT_PROBE_MAX_DEPTH", self.code)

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


if __name__ == "__main__":
    unittest.main()
