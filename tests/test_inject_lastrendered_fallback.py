#!/usr/bin/env python3
"""Slot 8 wave 47: the nav tile tap must not be dropped when focus is NULL.

Evidence: evidence/nav-mapupdate-2026-12-12-slot8. The shipped WHD master
received the witness's nav tile tap (NAC_RT_NACI_RX type=0 x=568 y=360 -
exactly whd_center('nav')) but delivered nothing:
NAC_RT_TOPLIST data=... begin=0 end=1 want=0x1b5f140 found=0 (only the
background window was in topLevelWindows()) and focusWindow() returned NULL,
so live_input_window() returned NULL and all three events of the burst were
dropped (NAC_RT_INJECT_NO_WINDOW type=0/1/2, NAC_RT_INJECT type= count 0).
The correctly-hidden NavigationApp therefore never swapped, the witness hit
its app timeout and killed it (SIX_WATCH_TIMEOUT_nav -> NAC_TILE_APP_KILLED
pid=4265) - the clean sltStopSession/onUnregisterApplication unregister in
nav.log is the graceful SIGTERM path, zero crashes (0x38f8b2cc=0,
0x3823a168=0).

The fix: on the GUI thread (inside eglSwapBuffers / the sendPostedEvents
tick), after the topLevelWindows check and focusWindow() both fail, fall back
to hmi_last_rendered - the window QQuickWindow::afterRendering set and the
render loop is presenting right now, alive by construction. On the socket
thread no such liveness argument exists, so that path must stay unchanged.

No QEMU: source assertions + cc -fsyntax-only on every bridge build variant
(host toolchain), same pattern as tests/test_hit_probe.py.
"""
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUEST_SRC = ROOT / "emulator-rt/guest-src"
BRIDGE = GUEST_SRC / "nac_stream_bridge.c"

BRIDGE_VARIANTS = (
    ("default", ()),
    ("minimal", ("-DNAC_RT_MINIMAL",)),
    ("diag", ("-DNAC_BRIDGE_DIAG_MENU",)),
    ("minimal+diag", ("-DNAC_RT_MINIMAL", "-DNAC_BRIDGE_DIAG_MENU")),
)

C_COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)


def source() -> str:
    return BRIDGE.read_text()


def body_after(text: str, marker: str) -> str:
    start = text.index(marker)
    return text[start:]


class LastRenderedFallbackTest(unittest.TestCase):
    def setUp(self):
        self.src = source()

    def test_fallback_exists_and_labels_itself(self):
        self.assertIn("NAC_RT_INJECT_LASTRENDERED", self.src)
        self.assertIn('how = "rendered"', self.src)

    def test_fallback_is_gui_thread_only(self):
        """The hmi_last_rendered pointer is only provably alive inside the
        swap hook / sendPostedEvents tick (GUI thread). The socket-thread
        path (interactive mode) must keep the old behaviour."""
        block = body_after(self.src, "static void *live_input_window(")
        block = block[:block.index("\n}\n")]
        block = C_COMMENT.sub("", block)
        self.assertIn("int gui_thread", block)
        self.assertRegex(block, r"if \(!win && gui_thread\) \{")

    def test_fallback_comes_after_toplist_and_focus(self):
        """Order matters: the validated paths keep priority; the fallback only
        covers the both-failed case that dropped the slot 8 tap."""
        block = body_after(self.src, "static void *live_input_window(")
        block = block[:block.index("\n}\n")]
        toplist = block.index("window_in_top_level_list(hmi_carousel_window)")
        focus = block.index("FOCUS_WINDOW_SYM")
        fallback = block.index("hmi_last_rendered")
        self.assertLess(toplist, fallback)
        self.assertLess(focus, fallback)

    def test_call_site_passes_the_thread_flag(self):
        self.assertIn("live_input_window(gui_thread, &via)", self.src)
        # exactly one call site, carrying the flag
        self.assertEqual(self.src.count("live_input_window("), 2)  # def + call

    def test_no_dereference_of_the_fallback_window(self):
        """The fallback only hands the pointer to the existing deliver path
        (which already logs vis/exp through Qt accessors); it must not
        dereference fields itself."""
        block = body_after(self.src, "NAC_RT_INJECT_LASTRENDERED")
        block = block[:block.index("\n}\n")]
        self.assertNotIn("win->", block)
        self.assertNotIn("*((", block)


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


if __name__ == "__main__":
    unittest.main()
