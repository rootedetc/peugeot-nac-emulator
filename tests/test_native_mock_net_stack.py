"""Offline unit tests for the native connection-stack port (G6).

The combined lane's ``emulator-rt/guest/services.d/40-nav-internet.sh`` has
started the shipped connection stack (``/usr/sbin/connmand`` -> ``net.connman``)
since W4. The native systemd launcher runs only
``emulator-rt/guest/stock-overlay/scripts/mocks/40-nav-internet.sh``, which had
no connectivity provider at all, so ``net.connman`` had no owner in that lane
and ``report.sh`` could not observe either name. These tests pin the port.

No guest, no QEMU: the hook is sourced with NAC_MOCK_NAV_NET_WORKER=0 and a stub
``dbus-send`` stands in for the system bus.
"""
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOOK = REPO / "emulator-rt/guest/stock-overlay/scripts/mocks/40-nav-internet.sh"
COMBINED = REPO / "emulator-rt/guest/services.d/40-nav-internet.sh"
REPORT = REPO / "emulator-rt/guest/stock-overlay/report.sh"

READY = "NAC_MOCK_NET_CONNMAN=ready"
FAIL = "NAC_MOCK_NET_CONNMAN=fail"
SKIPPED = "NAC_MOCK_NET_CONNMAN=skipped"


class TestNativeMockNetStack(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.bin = self.dir / "bin"
        self.bin.mkdir()

    def _source(self, owner=True, **env):
        """Source the hook with a stub dbus-send; return (rc, stdout)."""
        stub = self.bin / "dbus-send"
        stub.write_text(
            "#!/bin/sh\n"
            + ("echo 'method return\n boolean true'\n" if owner
               else "echo 'method return\n boolean false'\n"))
        stub.chmod(0o755)
        full = {
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "NAC_MOCK_NAV_NET": "1",
            "NAC_MOCK_NAV_NET_WORKER": "0",
            "NAC_MOCK_W4_DIR": str(self.dir / "w4"),
            "NAC_MOCK_W4_LOG": str(self.dir / "w4.log"),
            "NAC_MOCK_CONNMAN_ROOT": str(self.dir / "root"),
            "NAC_MOCK_CONNMAN_CONF": str(self.dir / "etc/connman/main.conf"),
            # Neither shipped binary is present on a host; the markers below
            # are what the ported block emits either way.
            "NAC_MOCK_CONNMAN_BIN": str(self.dir / "no-connmand"),
            "NAC_MOCK_CONNMAN_AUTH_BIN": str(self.dir / "no-auth-agent"),
        }
        full.update(env)
        proc = subprocess.run(
            ["/bin/sh", "-c",
             f'. "{HOOK}"\nnac_mock_w4_net_stack\nprintf "RC=%s\\n" "$?"'],
            capture_output=True, text=True, env=full, timeout=60)
        return proc.returncode, proc.stdout + proc.stderr

    def test_provider_present_and_runs_before_the_app_wait(self):
        """Structural: the ported function exists and is called first."""
        text = HOOK.read_text()
        self.assertIn("nac_mock_w4_net_stack() {", text)
        worker = text.split("nac_mock_w4_worker() {", 1)[1]
        stack = worker.index("nac_mock_w4_net_stack")
        # The broker starts the HMI apps with no ordering against this unit, so
        # the connection stack must precede the display/key wait, not follow it.
        self.assertLess(stack, worker.index("nac_mock_w4_env_wait\n"))
        self.assertIn("NAC_MOCK_NET_STACK=begin", worker)
        self.assertIn("NAC_MOCK_NET_STACK=end", worker)

    def test_combined_lane_keeps_the_same_binaries(self):
        """The two hooks must start the same shipped services."""
        for name in ("/usr/sbin/connmand", "/usr/bin/ovip/Conn/ConnmanAuthAgent"):
            self.assertIn(name, HOOK.read_text(), name)
            self.assertIn(name, COMBINED.read_text(), name)

    def test_ready_marker_when_the_name_appears(self):
        rc, out = self._source()
        self.assertEqual(rc, 0, out)
        self.assertIn(READY, out)
        self.assertNotIn(FAIL, out)
        self.assertNotIn("NAC_MOCK_NET_WORKER_PID=", out)

    def test_fail_marker_when_the_name_never_appears(self):
        rc, out = self._source(owner=False, NAC_MOCK_NET_CONNMAN_WAIT="2")
        self.assertEqual(rc, 0, out)
        self.assertIn(FAIL, out)
        self.assertNotIn(READY, out)

    def test_knob_disables_the_stack_without_touching_the_bus(self):
        rc, out = self._source(NAC_MOCK_NET_CONNMAN="0")
        self.assertEqual(rc, 0, out)
        self.assertIn(SKIPPED, out)
        self.assertNotIn(READY, out)
        self.assertNotIn(FAIL, out)

    def test_report_observes_the_connection_names(self):
        """A live run must be able to tell "no provider" from "app rejected it"."""
        text = REPORT.read_text()
        for name in ("bus_check net.connman",
                     "bus_check com.ovip.hmi.internet.InternetDataService"):
            self.assertEqual(text.count(name), 1, name)
        self.assertIn("mock_line nac-mock-net.service NAC_MOCK_NET_CONNMAN", text)

    def test_hook_parses(self):
        for script in (HOOK, REPORT):
            proc = subprocess.run(["/bin/sh", "-n", str(script)],
                                 capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main()
