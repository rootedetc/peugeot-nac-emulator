#!/usr/bin/env python3
"""Contract tests for the status-bar crop/placement fix (no QEMU).

`emulator-rt/guest-src/nac_stream_bridge.c` cropped nothing on the GL swap
path: under NAC_RT_COMPOSE=1 every QQuickWindow is stored as a FULL-width
shared-pbuffer snapshot (comp_store), so comp_recompose_and_send placed the
role-4 (right status bar) surface at `fw - srf->w` == 0 — the shipped RW bar's
settings gear landed over the left sidebar next to the LW notification icon
("double gear", notes/re/sidebar-double-gear-2026-12-10.md).

Pinned contract:
- the crop/placement decision lives in the shared pure header
  nac_statusbar_crop.h (320 px strip, measured left/right content side,
  fail-safe fallbacks), the same pattern as nac_hit_probe.h;
- comp_store crops only wide (> 320 px) role-3/role-4 surfaces; narrow
  (<= 320 px) role-4 surfaces and role-3 surfaces keep the legacy placement
  byte-identically, and comp_recompose_and_send keeps its single
  `fw - srf->w` role-4 decision point;
- the host harness (test_statusbar_crop.c) exercises the exact geometry the
  guest uses: role-4 full-width 1920x720 must land its strip at x = 1600
  (fw - 320), narrow 320x720 must keep place = fw - 320, and the measured
  snapshot (gear at x=184..235 in the left strip) must survive with the strip
  placed on the right sidebar;
- all bridge build variants still compile (cc -fsyntax-only): default,
  NAC_RT_MINIMAL, NAC_BRIDGE_DIAG_MENU and both flags together;
- the Wave 12 diagnostic (first 8 calls per function, no env knob) pins
  NAC_RT_COMP_TRACE lines in comp_store, comp_store_qimage and
  comp_recompose_and_send, each reporting fn/role/w/h/dst_x, so a single
  gated run shows which path draws the RW status bar (double gear);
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
HEADER = GUEST_SRC / "nac_statusbar_crop.h"
HARNESS = GUEST_SRC / "test_statusbar_crop.c"
HMI = GUEST_SRC / "nac_hmi_trace.h"

C_COMMENT = re.compile(r"/\*.*?\*/", re.S)

# Bridge build variants from tools/prepare_rt.py build_bridge(): the default
# 1:1 artifact, the NAC_RT_MINIMAL diagnostic variant, and the opt-in
# NAC_BRIDGE_DIAG_MENU research artifact (both flags are orthogonal).
BRIDGE_VARIANTS = (
    ("default", ()),
    ("minimal", ("-DNAC_RT_MINIMAL",)),
    ("diag", ("-DNAC_BRIDGE_DIAG_MENU",)),
    ("minimal+diag", ("-DNAC_RT_MINIMAL", "-DNAC_BRIDGE_DIAG_MENU")),
)


class HeaderContractTest(unittest.TestCase):
    def setUp(self):
        self.header = HEADER.read_text()

    def test_sidebar_width_is_the_shipped_320(self):
        self.assertIn("#define NAC_RT_WHD_SIDEBAR 320", self.header)
        self.assertIn("#ifndef NAC_RT_WHD_SIDEBAR", self.header)

    def test_roles_are_the_compositor_bar_roles(self):
        self.assertIn("#define NAC_ROLE_BAR_LW 3", self.header)
        self.assertIn("#define NAC_ROLE_BAR_RW 4", self.header)

    def test_crop_result_carries_strip_and_destination(self):
        body = C_COMMENT.sub("", self.header)
        for field in ("src_x", "src_w", "place_x"):
            self.assertIn(f"out->{field}", body)

    def test_narrow_surfaces_are_never_cropped(self):
        self.assertIn("if (srf_w <= NAC_RT_WHD_SIDEBAR) {", self.header)

    def test_fail_safe_fallbacks(self):
        body = C_COMMENT.sub("", self.header)
        # degenerate input -> legacy full blit, never a guessed crop
        self.assertIn("if (!out || srf_w <= 0 || fw <= 0) return 0;", body)
        self.assertIn("if (srf_w > fw) return 0;", body)
        # counting rejects invalid arguments instead of guessing
        self.assertIn("return -1;", body)
        # right strip wins only when strictly richer (comp_store_qimage rule)
        self.assertIn("return right_px > left_px;", body)


class BridgeCropTest(unittest.TestCase):
    def setUp(self):
        self.src = BRIDGE.read_text()
        self.code = C_COMMENT.sub("", self.src)

    def test_bridge_includes_the_shared_header(self):
        self.assertIn('#include "nac_statusbar_crop.h"', self.src)

    def test_comp_store_decides_the_crop(self):
        # Only wide status-bar snapshots are cropped; the side comes from the
        # measured strips, the placement from the shared helper.
        self.assertIn(
            "(srf->role == NAC_ROLE_BAR_LW || srf->role == NAC_ROLE_BAR_RW) &&",
            self.code,
        )
        self.assertIn("w > NAC_RT_WHD_SIDEBAR", self.code)
        self.assertIn("nac_statusbar_count_visible(rgba, w, h, 0,", self.code)
        self.assertIn("nac_statusbar_side_is_right(left, right)", self.code)
        self.assertIn("nac_statusbar_crop_role(srf->role, w, rt_width(),", self.code)

    def test_store_writes_only_the_kept_strip(self):
        self.assertIn("store_w = crop.src_w; store_x = crop.src_x;", self.code)
        self.assertIn(
            "rgba + (__SIZE_TYPE__)(h - 1 - y) * w * 4 + (__SIZE_TYPE__)store_x * 4",
            self.code,
        )

    def test_crop_is_logged_for_the_evidence(self):
        self.assertIn("NAC_RT_STATUSBAR_CROP role=", self.code)
        self.assertIn("place_x=%d side=%s", self.code)

    def test_recompose_keeps_its_single_role4_decision_point(self):
        # The fix must stay in comp_store: the existing placement line keeps
        # full-width role-2/3 behaviour byte-identical and lands the cropped
        # role-4 strip at fw - 320.
        self.assertIn(
            "comp_blit(srf, comp_canvas, fw, fh, fw - srf->w, 0);",
            self.code,
        )

    def test_no_firmware_or_qml_paths_touched(self):
        # The change is emulator-shim-only: no decomp/ path may appear in the
        # bridge diff surface this test pins.
        self.assertNotIn("decomp/", self.code)


class BridgeTraceTest(unittest.TestCase):
    """Wave 12 diagnostic: bounded NAC_RT_COMP_TRACE lines.

    In Wave 12 slot 6 NAC_RT_STATUSBAR_ATTACH attached both
    LWHDScreenUILogicZ5 and RWHDScreenUILogicZ5 yet NAC_RT_STATUSBAR_CROP
    never fired and the double gear survived. The trace must therefore fire
    on EVERY comp_store / comp_store_qimage / comp_recompose_and_send call
    (first 8 per function, no env knob) and report the post-crop dst_x, so
    one gated run shows which fn/role/w/h/dst_x draws the RW bar.
    """

    def setUp(self):
        self.code = C_COMMENT.sub("", BRIDGE.read_text())

    def trace_line(self, fn):
        needle = f'"NAC_RT_COMP_TRACE fn={fn} role=%d w=%d h=%d dst_x=%d\\n"'
        self.assertIn(needle, self.code, f"trace line for fn={fn} missing")
        return self.code.index(needle)

    def test_store_trace_is_bounded_and_post_crop(self):
        guard = self.code.index("if (!srf || w <= 0 || h <= 0 || w > 4096")
        crop = self.code.index("store_w = crop.src_w; store_x = crop.src_x;")
        trace = self.trace_line("store")
        self.assertIn("static unsigned comp_trace_store;", self.code)
        self.assertIn("if (comp_trace_store < 8) {", self.code)
        # only real stores are counted, and dst_x is the post-crop strip x
        self.assertLess(guard, trace)
        self.assertLess(crop, trace)

    def test_qimage_trace_is_bounded_and_post_crop(self):
        guard = self.code.index(
            "if (!srf || !topdown || w <= 0 || h <= 0 || w > 4096")
        side = self.code.index("if (right_px > left_px) x0 = w - cw;")
        trace = self.trace_line("qimage")
        self.assertIn("static unsigned comp_trace_qimage;", self.code)
        self.assertIn("if (comp_trace_qimage < 8) {", self.code)
        self.assertLess(guard, trace)
        self.assertLess(side, trace)

    def test_recompose_trace_reports_the_rw_placement(self):
        trace = self.trace_line("recompose")
        self.assertIn("static unsigned comp_trace_recompose;", self.code)
        self.assertIn("if (comp_trace_recompose < 8) {", self.code)
        # the logged dst_x is the placement the blit loop actually uses
        self.assertIn("rw ? fw - rw->w : -1", self.code)
        self.assertIn("comp_surfaces[i].role == 4 && comp_surfaces[i].has",
                      self.code)
        # inside comp_recompose_and_send, before the frame is cached
        self.assertLess(trace, self.code.index("cache_frame(comp_canvas, fw, fh);"))


class HostHarnessTest(unittest.TestCase):
    """Compiles and runs the SAME header the guest bridge includes."""

    def test_host_harness_passes(self):
        cc = shutil.which("cc") or shutil.which("clang")
        if not cc:
            self.skipTest("no host cc")
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "t_statusbar_crop"
            build = subprocess.run(
                [cc, "-std=c99", "-Wall", "-Wextra", "-Werror",
                 "-I", str(GUEST_SRC), "-o", str(binary), str(HARNESS)],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(binary)], capture_output=True, text=True,
                                 timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("RESULT PASS", run.stdout)
            self.assertIn("rw full-width, content at origin (src=0+320 place=1600)",
                          run.stdout)
            self.assertIn("rw narrow 320, right-anchored (src=0+320 place=1600)",
                          run.stdout)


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


class StatusbarRwPosTest(unittest.TestCase):
    def test_real_attach_precedes_placement_without_shared_mode(self):
        code = (GUEST_SRC / "nac_hmi_trace.h").read_text()
        attach = code.split("unsigned WINDOW_ATTACH(")[1].split("#undef HMI_STR")[0]
        self.assertEqual(attach.count("hmi_statusbar_rw_pos("), 1)
        hook = attach.index("hmi_statusbar_rw_pos(item, window, hmi_item_class_name(item))")
        self.assertLess(attach.index("result = real("), hook)
        self.assertLess(hook, attach.index("hmi_reparent_statusbar("))
        self.assertNotIn("hmi_shared_statusbar_mode", attach[:hook])

    def test_both_arm_payloads_have_placement_and_readback(self):
        guest = GUEST_SRC.parent / "guest"
        lib = "libNacStreamBridge.so"
        data = (guest / lib).read_bytes()
        self.assertEqual(data, (guest / "stock-overlay/helpers" / lib).read_bytes())
        self.assertTrue(b"NAC_RT_STATUSBAR_RW_POS item=%p x=%.0f before=%.0f observed=" in data)

    def test_live_attach_geometry(self):
        # Compile the actual placement routine with stand-ins for Qt's ABI.
        code = BRIDGE.read_text()
        start = code.index("static void hmi_statusbar_rw_pos(", code.index("static int rt_height("))
        body = code[start:code.index("\n}", start) + 2]
        harness = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "nac_rt_resolution.h"
static int calls, missing, ok = 1;
static int hmi_window_rect(void *win, int *out) {
    memcpy(out, win, 4*sizeof(int));
    return ok;
}
static void set(void *item, double x) { calls++; *(double *)item = x; }
static double get(const void *item) { return *(const double *)item; }
static void *dlsym(void *handle, const char *name) {
    if (!strcmp(name, "_ZN10QQuickItem4setXEd")) return missing == 1 ? NULL : set;
    if (!strcmp(name, "_ZNK10QQuickItem1xEv")) return missing == 2 ? NULL : get;
    return NULL;
}
""" + body + r"""
int main(void) {
    double x = 0;
    int full[] = {0,0,1920,720}, local[] = {0,0,320,720};
    const char *rw = "RWHDScreenUILogicZ5_QMLTYPE_26";
    hmi_statusbar_rw_pos(NULL, full, rw);
    hmi_statusbar_rw_pos(&x, NULL, rw);
    hmi_statusbar_rw_pos(&x, full, NULL);
    hmi_statusbar_rw_pos(&x, full, "LWHDScreenUILogicZ5_QMLTYPE_7");
    hmi_statusbar_rw_pos(&x, full, "RWHDScreenUILogicZ50");
    hmi_statusbar_rw_pos(&x, local, rw);
    full[0] = 1600;
    hmi_statusbar_rw_pos(&x, full, rw);
    full[0] = 0;
    ok = 0;
    hmi_statusbar_rw_pos(&x, full, rw);
    ok = 1;
    missing = 1;
    hmi_statusbar_rw_pos(&x, full, rw);
    assert(!calls && x == 0);
    missing = 0;
    hmi_statusbar_rw_pos(&x, full, rw);
    assert(calls == 1 && x == 1600 && x+184 == 1784 && x+235 == 1835);
    hmi_statusbar_rw_pos(&x, full, rw);
    assert(calls == 1);
    x = 0;
    hmi_statusbar_rw_pos(&x, full, "RWHDScreenUILogicZ5");
    assert(calls == 2 && x == 1600);
    missing = 2;
    x = 0;
    hmi_statusbar_rw_pos(&x, full, rw);
    assert(calls == 3 && x == 1600);
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "placement"
            subprocess.run(["cc", "-I", str(GUEST_SRC), "-x", "c", "-", "-o", str(exe)],
                           input=harness, text=True, check=True)
            result = subprocess.run([str(exe)], capture_output=True, text=True, check=True)
            self.assertIn("before=0 observed=1600", result.stderr)
            self.assertIn("RW_POS_MISSING", result.stderr)


if __name__ == "__main__":
    unittest.main()
