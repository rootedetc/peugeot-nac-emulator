#!/usr/bin/env python3
"""Contract tests for the opt-in run-up timing shim (no QEMU, no guest).

HMIMaster::notifyAlive only shows an app while master[+0x1c9] == 0; the HMI's
CHMIInternalApplicationMain::setRunupComplete() sets it to 1 at startup. The
passing apps runs (m5/m8/m10) had the app sltAlive before that call; the
failing ones (m11/m13/m14) after. The shim defers the first runup call so the
show window stays open. Inert unless NAC_RT_RUNUP_HOLD=1.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_runup_hold.c"
PREPARE = ROOT / "tools/prepare_rt.py"
RT_START = ROOT / "emulator-rt/guest/rt-start.sh"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"

SYM = "_ZN27CHMIInternalApplicationMain16setRunupCompleteEv"


class RunupHoldTest(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_interposes_the_shipped_symbol(self):
        self.assertIn("__asm__(RUNUP_SYM)", self.src)
        self.assertIn('dlsym(RTLD_NEXT, RUNUP_SYM)', self.src)
        self.assertIn('#define RUNUP_SYM "%s"' % SYM, self.src)

    def test_markers(self):
        for m in ("NAC_RUNUP_HOLD loaded=1",
                  "NAC_RUNUP_HOLD defer_s=%d self=%p",
                  "NAC_RUNUP_HOLD swallowed self=%p",
                  "NAC_RUNUP_HOLD fired self=%p",
                  "NAC_RUNUP_HOLD missing_symbol"):
            self.assertIn(m, self.src, m)

    def test_inert_by_default(self):
        self.assertIn('getenv("NAC_RT_RUNUP_HOLD")', self.src)
        self.assertIn("e[0] == '1' && e[1] == '\\0'", self.src)
        # the not-enabled path calls the original immediately
        self.assertIn("if (!hold_enabled()) {\n        call_real(self);", self.src)

    def test_one_deferral_one_original_call(self):
        self.assertIn("static int hold_state;", self.src)
        self.assertIn("if (hold_state == 0) {", self.src)
        self.assertIn("if (hold_state == 1) {", self.src)
        # the deferred thread is the only place that calls it while held
        body = self.src.split("hold_thread", 1)[1]
        self.assertIn("call_real(h->self);", body)
        # repeated calls while held are swallowed, not forwarded
        swallow = self.src.split("hold_state == 1", 1)[1].split("call_real(self);", 1)[0]
        self.assertNotIn("call_real(self)", swallow)

    def test_default_delay_is_bounded(self):
        self.assertIn("NAC_RT_RUNUP_HOLD_SECS", self.src)
        self.assertIn("if (v <= 0) v = 20;", self.src)
        self.assertIn("if (v > 300) v = 300;", self.src)

    def test_build_and_wiring(self):
        prep = PREPARE.read_text()
        self.assertIn("def build_runup_hold():", prep)
        self.assertIn("nac_runup_hold.c", prep)
        self.assertIn("libpthread.so.0", prep)
        self.assertIn("    build_runup_hold()", prep)
        rt = RT_START.read_text()
        self.assertIn("NAC_RT_RUNUP_HOLD", rt)
        self.assertIn("libNacRunupHold.so", rt)
        self.assertIn('echo "NAC_RUNUP_HOLD_PRELOAD=1" >&2', rt)
        # markers must not leak into the captured LD_PRELOAD value
        self.assertNotIn('echo "NAC_RUNUP_HOLD_PRELOAD=1"\n', rt)
        q = QEMU_RT3.read_text()
        self.assertIn("'NAC_RT_RUNUP_HOLD'", q)
        self.assertIn("'NAC_RT_RUNUP_HOLD_SECS'", q)

    def test_honest_label_in_source(self):
        for phrase in ("TIMING ACCOMMODATION", "not the real",
                       "HK enable stays the explicit"):
            self.assertIn(phrase, self.src)

    def test_posix_c_only(self):
        self.assertNotRegex(self.src, r"#include\s*<")
        self.assertNotIn("std::", self.src)


if __name__ == "__main__":
    unittest.main()


class StockLaneWiringTest(unittest.TestCase):
    def test_stock_sidecar_preloads_the_shim_opt_in(self):
        text = (ROOT / "emulator-rt/guest/stock-sidecar.sh").read_text()
        self.assertIn("stock_hmi_preload=$NAC/libNacStreamBridge.so", text)
        self.assertIn('"${NAC_RT_RUNUP_HOLD:-0}" = "1"', text)
        self.assertIn("$NAC/libNacRunupHold.so:$stock_hmi_preload", text)
        self.assertIn("LD_PRELOAD=$stock_hmi_preload", text)
        self.assertIn('echo "NAC_RUNUP_HOLD_PRELOAD=1" >&2', text)

    def test_stock_initrd_ships_the_shim(self):
        prep = PREPARE.read_text()
        self.assertIn('("nac-stock/libNacRunupHold.so", GUEST / "libNacRunupHold.so"',
                      prep)


class ConsoleEvidenceTest(unittest.TestCase):
    def test_shim_writes_to_console_too(self):
        text = (ROOT / "emulator-rt/guest-src/nac_runup_hold.c").read_text()
        self.assertIn('open("/dev/console", 1 /* O_WRONLY */)', text)
        self.assertIn("(void)write(con, b, (unsigned long)n);", text)

    def test_evidence_dumps_hmi_ld_preload(self):
        text = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertIn("SIX_HMI_PRELOAD", text)
        self.assertIn("/proc/$hp/environ", text)
        self.assertIn("^LD_PRELOAD=", text)
