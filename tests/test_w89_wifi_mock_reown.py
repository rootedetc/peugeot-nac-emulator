#!/usr/bin/env python3
"""Offline tests for the W89 WiFi mock re-own transition (no QEMU).

W88 run A (evidence/w88-apps-drive-2026-12-18-slot7/runA-apps) proved
InternetApplication runs CWifiManagerService::initializeWifiProxyService()
(libAfwWifiFrameworkService.so) while the NAC_WIFI_MOCK owner held
com.contiautomotive.WIFI.MgrService from boot, yet the mock log recorded
ZERO method calls. W89 static RE on the shipped libQt5DBus.so.5.5.0 showed
QDBusConnectionPrivate::watchService() only connectSignal()s a
NameOwnerChanged match - it never queries the current owner - so a name
owned BEFORE the app's CWifiManagerService ctor ran never produces
serviceRegistered, sltServiceRegistered never runs, and the app never
issues GetStatus. On the car wifimgr starts after the HMI, so the
transition exists there.

The fix under test is the opt-in NAC_WIFI_MOCK_REOWN=1 block in
emulator-rt/guest/services.d/41-wifi-mock.sh: wait until the Internet app
owns its export name (HMI core up, watcher installed), then kill + relaunch
the mock once so the bus sees a real NameOwnerChanged transition.

These tests source the real script on the host with shimmed dbus-send /
busybox / sleep so the whole flow (launch, wait-for-app gate, kill,
relaunch, markers, pidfile) runs for real.

Run: python3 -m unittest tests.test_w89_wifi_mock_reown -v
"""
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "emulator-rt/guest/services.d/41-wifi-mock.sh"

MOCK_NAME = "com.contiautomotive.WIFI.MgrService"
APP_NAME = "com.ovip.hmi.internet.InternetDataService"


class WifiMockReownTest(unittest.TestCase):
    """Source the real 41-wifi-mock.sh against shimmed bus + process tools."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bin = self.d / "bin"
        self.bin.mkdir()
        self.state = self.d / "state"
        self.state.mkdir()
        self.out = self.d / "out.log"
        self.queries = self.d / "queries.log"
        self.mock_log = self.d / "mock.log"
        self.pidfile = self.d / "mock.pid"
        self.so = self.d / "libNacWifiMock.so"
        self.so.write_bytes(b"\x7fELF-dummy")
        # Name-owner state files (the shims read/write these).
        (self.state / "mock_owned").write_text("false")
        (self.state / "app_owned").write_text("false")

        # dbus-send shim: answer NameHasOwner from the state files and log
        # every query so tests can assert the wait gate really polled.
        ds = self.bin / "dbus-send"
        ds.write_text(
            "#!/bin/sh\n"
            "state=\"$NAC_TEST_STATE\"\n"
            "name=\"\"\n"
            "for a in \"$@\"; do\n"
            "  case \"$a\" in string:*) name=${a#string:} ;; esac\n"
            "done\n"
            "echo \"query name=$name\" >> \"$NAC_TEST_QUERIES\"\n"
            "case \"$name\" in\n"
            f"  {MOCK_NAME}) f=mock_owned ;;\n"
            f"  {APP_NAME}) f=app_owned ;;\n"
            "  *) f= ;;\n"
            "esac\n"
            "v=false\n"
            "[ -n \"$f\" ] && v=$(cat \"$state/$f\" 2>/dev/null)\n"
            "echo \"method return sender=:1.0\"\n"
            "echo \"   boolean $v\"\n")
        ds.chmod(0o755)

        # busybox shim: models the mock process lifecycle - on start the
        # constructor owns the name (state=true), on TERM/EXIT it releases
        # it (state=false), exactly like the real LD_PRELOAD constructor.
        bb = self.bin / "busybox"
        bb.write_text(
            "#!/bin/sh\n"
            "state=\"$NAC_TEST_STATE\"\n"
            "echo true > \"$state/mock_owned\"\n"
            "trap 'echo false > \"$state/mock_owned\"' EXIT\n"
            "trap 'exit 0' TERM INT\n"
            "while :; do /bin/sleep 1; done\n")
        bb.chmod(0o755)

        self.procs = []

    def tearDown(self):
        # Kill anything the sourced script left running (mock shims, tail -f).
        subprocess.run(["pkill", "-f", str(self.d)], capture_output=True)
        try:
            pid = int(self.pidfile.read_text().strip())
            os.kill(pid, 15)
        except Exception:
            pass
        for p in self.procs:
            try:
                p.wait(timeout=5)
            except Exception:
                p.kill()
        self.tmp.cleanup()

    def run_hook(self, extra_env=None, wait_markers=(), timeout=20.0):
        """Source the hook with the sandbox env; optionally wait for markers."""
        env = {
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "NAC_TEST_STATE": str(self.state),
            "NAC_TEST_QUERIES": str(self.queries),
            "NAC_WIFI_MOCK": "1",
            "NAC_WIFI_MOCK_SO": str(self.so),
            "NAC_WIFI_MOCK_LOG": str(self.mock_log),
            "NAC_WIFI_MOCK_PIDFILE": str(self.pidfile),
            "NAC_WIFI_MOCK_BUSYBOX": str(self.bin / "busybox"),
            "NAC_WIFI_MOCK_WAIT": "1",
            "nac_dbussend": str(self.bin / "dbus-send"),
        }
        if extra_env:
            env.update(extra_env)
        with open(self.out, "w") as fh:
            p = subprocess.Popen(
                ["sh", "-c", f". '{HOOK}'"],
                env=env, stdout=fh, stderr=subprocess.STDOUT)
        # fh is duplicated into the child; close our copy so no ResourceWarning.
        self.procs.append(p)
        deadline = time.time() + timeout
        while time.time() < deadline:
            text = self.out.read_text() if self.out.exists() else ""
            if all(m in text for m in wait_markers):
                return text
            time.sleep(0.2)
        return self.out.read_text() if self.out.exists() else ""

    def read_pid(self):
        try:
            return int(self.pidfile.read_text().strip())
        except Exception:
            return None

    def alive(self, pid):
        try:
            os.kill(pid, 0)
            return True
        except Exception:
            return False

    # ---- tests ------------------------------------------------------------

    def test_reown_kills_and_relaunches_after_app_comes_up(self):
        text = self.run_hook(
            extra_env={
                "NAC_WIFI_MOCK_REOWN": "1",
                "NAC_WIFI_MOCK_REOWN_WAIT": "10",
                "NAC_WIFI_MOCK_REOWN_POLL": "1",
                "NAC_WIFI_MOCK_REOWN_SETTLE": "1",
                "NAC_WIFI_MOCK_REOWN_APP_NAME": APP_NAME,
            },
            wait_markers=("NAC_WIFI_MOCK_HOOK=launch",))
        self.assertIn("NAC_WIFI_MOCK_HOOK=launch", text)
        old_pid = self.read_pid()
        self.assertIsNotNone(old_pid)
        self.assertTrue(self.alive(old_pid))
        # The mock now owns the name (shim constructor), the app does not yet.
        self.assertEqual((self.state / "mock_owned").read_text().strip(), "true")
        self.assertEqual((self.state / "app_owned").read_text().strip(), "false")
        # No re-own may fire while the app name is unowned.
        time.sleep(2)
        self.assertNotIn("NAC_WIFI_MOCK_REOWN=kill",
                         self.out.read_text())
        # App comes up -> the gate opens -> kill + relaunch.
        (self.state / "app_owned").write_text("true")
        text = self.run_hook_wait("NAC_WIFI_MOCK_REOWN=done", timeout=15)
        self.assertIn("NAC_WIFI_MOCK_REOWN=waiting", text)
        self.assertIn(f"NAC_WIFI_MOCK_REOWN=kill pid={old_pid}", text)
        self.assertIn("NAC_WIFI_MOCK_REOWN=relaunch", text)
        new_pid = self.read_pid()
        self.assertIsNotNone(new_pid)
        self.assertNotEqual(new_pid, old_pid)
        # macOS sh (bash) runs the TERM trap only after the shim's current
        # /bin/sleep 1 returns, so poll briefly for the old pid to die.
        deadline = time.time() + 5
        while self.alive(old_pid) and time.time() < deadline:
            time.sleep(0.2)
        self.assertFalse(self.alive(old_pid))
        self.assertTrue(self.alive(new_pid))
        # Name released by the kill, re-acquired by the relaunch.
        self.assertEqual((self.state / "mock_owned").read_text().strip(), "true")
        # The wait gate really polled the APP name via NameHasOwner.
        q = self.queries.read_text()
        self.assertIn(f"query name={APP_NAME}", q)

    def run_hook_wait(self, marker, timeout=15.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            text = self.out.read_text() if self.out.exists() else ""
            if marker in text:
                return text
            time.sleep(0.2)
        return self.out.read_text() if self.out.exists() else ""

    def test_knob_off_never_reowns(self):
        text = self.run_hook(wait_markers=("NAC_WIFI_MOCK_HOOK=launch",))
        self.assertIn("NAC_WIFI_MOCK_HOOK=launch", text)
        (self.state / "app_owned").write_text("true")
        time.sleep(3)
        text = self.out.read_text()
        self.assertNotIn("NAC_WIFI_MOCK_REOWN", text)
        pid = self.read_pid()
        self.assertTrue(self.alive(pid))

    def test_reown_timeout_leaves_mock_running(self):
        text = self.run_hook(
            extra_env={
                "NAC_WIFI_MOCK_REOWN": "1",
                "NAC_WIFI_MOCK_REOWN_WAIT": "2",
                "NAC_WIFI_MOCK_REOWN_POLL": "1",
                "NAC_WIFI_MOCK_REOWN_SETTLE": "1",
                "NAC_WIFI_MOCK_REOWN_APP_NAME": APP_NAME,
            },
            wait_markers=("NAC_WIFI_MOCK_REOWN=timeout",), timeout=15)
        self.assertIn("NAC_WIFI_MOCK_REOWN=timeout", text)
        self.assertNotIn("NAC_WIFI_MOCK_REOWN=kill", text)
        pid = self.read_pid()
        self.assertTrue(self.alive(pid))

    def test_reown_no_pidfile_reports_and_stops(self):
        # Point the pidfile into a nonexistent directory: the launch cannot
        # record its pid, so the re-own must report no_pid and not kill
        # anything (deterministic no_pid path).
        text = self.run_hook(
            extra_env={
                "NAC_WIFI_MOCK_PIDFILE": str(self.d / "no-such-dir" / "mock.pid"),
                "NAC_WIFI_MOCK_REOWN": "1",
                "NAC_WIFI_MOCK_REOWN_WAIT": "10",
                "NAC_WIFI_MOCK_REOWN_POLL": "1",
                "NAC_WIFI_MOCK_REOWN_SETTLE": "1",
                "NAC_WIFI_MOCK_REOWN_APP_NAME": APP_NAME,
            })
        (self.state / "app_owned").write_text("true")
        text = self.run_hook_wait("NAC_WIFI_MOCK_REOWN=no_pid", timeout=15)
        self.assertIn("NAC_WIFI_MOCK_REOWN=no_pid", text)
        self.assertNotIn("NAC_WIFI_MOCK_REOWN=kill", text)

    def test_real_owner_stands_down_hook(self):
        # If something real already owns the mock name, the hook must not
        # launch (and therefore never re-own) - it stands down.
        (self.state / "mock_owned").write_text("true")
        text = self.run_hook(
            extra_env={"NAC_WIFI_MOCK_REOWN": "1"},
            wait_markers=("NAC_WIFI_MOCK_HOOK=already",))
        self.assertIn("NAC_WIFI_MOCK_HOOK=already", text)
        self.assertNotIn("NAC_WIFI_MOCK_HOOK=launch", text)
        self.assertIsNone(self.read_pid())

    def test_knob_off_by_default(self):
        text = self.run_hook(extra_env={"NAC_WIFI_MOCK": "0"},
                             wait_markers=("NAC_WIFI_MOCK_HOOK=skipped",))
        self.assertIn("NAC_WIFI_MOCK_HOOK=skipped reason=knob_off", text)


if __name__ == "__main__":
    unittest.main()
