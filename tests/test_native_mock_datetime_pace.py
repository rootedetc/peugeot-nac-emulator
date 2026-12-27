"""Offline checks for the CarInfo DateTime push pacing.

``/tmp/nac-headed-best.log`` (2026-12-18, dev 2ccb67c5) carried 521
``NAC_MOCK_CARINFO_SIGNAL`` lines and 192 kernel ``Time has been changed``
prints in ~4 minutes of a headed boot:

    member=SystemTimeUpdated   270
    member=TimeFormatUpdated   124
    member=DisplayTypeUpdated  124

Every one of them is the shipped CarInfo reacting to the mock's 2 s
``newSignalNotification`` round, which pushes the clock fields 734..740
unconditionally. Any push of those ids makes CarInfo write the guest clock and
re-emit its DateTime signals, so the whole burst is pure 115200-console cost
during TCG boot. The mock now pushes them once when a client subscribes and then
on a much slower clock (NAC_MOCK_CLOCK_NOTIFY_EVERY_MS, default 45 s).

No guest, no QEMU: the helper is an ARM ``-nostdlib`` object that only the
cross build can produce, so these tests pin the source contract (the same
structural style the repo uses for the other guest helpers) and check that the
pacing knob is forwarded by the launcher.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "emulator-rt/guest-src/nac_mock_vehicle.c"
LAUNCHER = ROOT / "tools/stock_full_boot.py"


class ClockNotifyPaceTests(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_clock_id_set_is_the_datetime_group(self):
        # The definition (not the forward declaration used by register_ids).
        body = self.src.split("static int clock_notify_id(int id)\n{", 1)[1]
        body = body[:body.index("\n}")]
        # 734 time format, 735/737..740 clock frame, 736 clock display type.
        self.assertRegex(body, r"id == 734")
        self.assertRegex(body, r"id == 736")
        self.assertRegex(body, r"id >= 735 && id <= 740")

    def test_pushed_ids_are_paced(self):
        """The notify loop must skip the clock ids outside the paced window."""
        body = self.src.split("static void notify_conn(", 1)[1]
        body = body[:body.index("dbus_message_iter_close_container")]
        self.assertIn("clock_notify_id(i)", body)
        self.assertIn("g_notify_with_clock", body)
        # The skip has to happen before the id is appended to the message.
        self.assertLess(body.index("clock_notify_id(i)"),
                        body.index("append_signal_current(&arr, i)"))

    def test_default_interval_is_45s_and_off_switch_is_zero(self):
        self.assertRegex(self.src, r"g_clock_notify_every_ms = 45000;")
        # 0 restores the historical every-round push (opt-out for clock tests).
        self.assertIn("if (g_clock_notify_every_ms > 0 &&", self.src)
        self.assertRegex(
            self.src,
            r'const char \*pn = getenv\("NAC_MOCK_CLOCK_NOTIFY_EVERY_MS"\);')

    def test_new_subscription_pushes_the_clock_once(self):
        """A late subscriber (the HMI clock) must not wait a full interval."""
        body = self.src.split("static void register_ids(", 1)[1]
        body = body[:body.index("static void new_peer_connection")]
        self.assertIn("clock_notify_id(id)) clock_new = 1;", body)
        self.assertIn("if (clock_new) g_last_clock_notify_ms = 0;", body)

    def test_launcher_forwards_the_pacing_knob(self):
        launcher = LAUNCHER.read_text()
        self.assertIn("'NAC_MOCK_CLOCK_NOTIFY_EVERY_MS'", launcher)
        # Same strict grammar as the other clock knobs: digits only.
        block = launcher.split("pulse_keys = (", 1)[1]
        block = block[:block.index("for key in pulse_keys")]
        self.assertIn("NAC_MOCK_CLOCK_NOTIFY_EVERY_MS", block)


if __name__ == "__main__":
    unittest.main()
