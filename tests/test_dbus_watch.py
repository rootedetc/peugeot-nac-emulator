#!/usr/bin/env python3
"""Contract tests for the passive D-Bus watcher (no QEMU, no guest).

The watcher is the only view of the ClientBroker conversation in this lane
(no dbus-monitor in the image). HOME depends on matching the client id and the
input line the HMI actually registered, so the watcher must:
  * decode one level into variants/structs (ClientId travels as `v`);
  * subscribe to clientbroker METHOD CALLS (allocateBroker, sltStartSession,
    sltRegisterInputCommand), not only signals;
  * stay read-only (match + filter only, no send).
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_dbus_watch.c"
BUILD = ROOT / "emulator-rt/guest-src/build_dbus_watch.sh"
SERVICE = ROOT / "emulator-rt/guest/services.d/93-dbus-watch.sh"


class DbusWatchSourceTest(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_variant_and_struct_are_decoded(self):
        self.assertIn("dbus_message_iter_recurse", self.src)
        self.assertIn("TYPE_VARIANT 'v'", self.src)
        self.assertIn("print_value(&sub, depth + 1)", self.src)

    def test_clientbroker_method_calls_are_matched(self):
        self.assertIn(
            "\"type='method_call',interface='org.ovip.uifwk.clientbroker'\"",
            self.src,
        )
        self.assertIn(
            "\"type='signal',interface='org.ovip.uifwk.clientbroker'\"", self.src
        )

    def test_watcher_stays_read_only(self):
        for forbidden in (
            "dbus_message_new_method_call",
            "dbus_connection_send",
            "dbus_connection_flush",
        ):
            self.assertNotIn(forbidden, self.src)

    def test_build_and_service_exist(self):
        self.assertIn("libNacDbusWatch.so", BUILD.read_text())
        svc = SERVICE.read_text()
        self.assertIn("NAC_RT_DBUS_WATCH", svc)
        self.assertIn("/tmp/nac/libNacDbusWatch.so", svc)


if __name__ == "__main__":
    unittest.main()
