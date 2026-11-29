#!/usr/bin/env python3
"""Contract tests for the guest stream bridge's connect lifecycle (no QEMU).

apps-m6/m9 showed open=false with no stream connect while the app was alive.
The bridge's input/stream thread (the only caller of connect()) used to be
started from the first eglSwapBuffers, so "no connect" could only ever mean
"no swap" and a listener that came up late had nothing to retry. The thread
now starts at library load and the connect loop is bounded, logged per attempt
with the errno reason, and backed off.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_stream_bridge.c"


class BridgeConnectTest(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_per_attempt_marker_with_reason(self):
        self.assertIn('"NAC_BRIDGE_CONNECT attempt=%d rc=-1 errno=%d reason=%s "',
                      self.src)
        self.assertIn('"NAC_BRIDGE_CONNECT attempt=%d rc=0 target=%s:%d\\n"',
                      self.src)
        for reason in ("ECONNREFUSED", "ETIMEDOUT", "ENETUNREACH",
                       "EHOSTUNREACH", "ECONNRESET"):
            self.assertIn('why = "%s"' % reason, self.src)

    def test_retry_is_bounded_and_backed_off(self):
        self.assertIn("connect_fail_streak", self.src)
        self.assertIn("ms <<= shift", self.src)
        self.assertIn("if (ms > 2000) ms = 2000;", self.src)
        self.assertIn("shift > 4", self.src)
        # log cadence stays bounded on a long TCG retry
        self.assertIn("connect_fail_streak <= 10 || connect_fail_streak % 10 == 0",
                      self.src)

    def test_thread_starts_at_load_not_on_first_swap(self):
        ctor = self.src.index("init_stream_thread")
        swap = self.src.index('fprintf(stderr, "NAC_RT_HOOK_eglSwapBuffers')
        self.assertLess(ctor, swap)
        self.assertIn('getenv("NAC_RT_STREAM") && !getenv("NAC_RT_NO_INPUT")',
                      self.src)
        self.assertIn("input_thread_started = 1;", self.src)
        # still idempotent with the swap-hook fallback
        self.assertGreaterEqual(self.src.count("!input_thread_started"), 2)


if __name__ == "__main__":
    unittest.main()
