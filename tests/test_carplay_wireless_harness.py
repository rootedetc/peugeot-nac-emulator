"""Offline tests for the wireless-CarPlay protocol harness (no QEMU).

Covers what the single gated run depends on and what must stay true while the
gate is held by another lane:

  * run-gated.sh refuses when the gate lock exists (exit 2, no QEMU touched);
  * guest-setup.sh writes only to RAM (/run) plus the runtime /etc/airplay.conf
    bind-mount — nothing under /usr, /lib, /opt or the firmware tree;
  * the opt-in systemd unit parses and runs the harness script after nac-net;
  * the unit and script are NOT part of the default stock-lane overlay, so the
    default image's observable unit set is unchanged;
  * run_harness.py --dry-run selects the opt-in env and --hold, without booting.
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "tools/carplay-wireless-harness"
sys.path.insert(0, str(ROOT / "tools"))

import stock_full_boot  # noqa: E402


class TestGateRefusal(unittest.TestCase):
    def test_refuses_with_lock_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "gate.lock"
            lock.mkdir()
            (lock / "pid").write_text("4242\n")
            run = subprocess.run(
                ["sh", str(HARNESS / "run-gated.sh")], capture_output=True,
                text=True, env=dict(os.environ, NAC_QEMU_GATE=str(lock)),
                timeout=30)
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertIn("gate HELD by pid 4242", run.stderr)
            self.assertNotIn("starting ONE harness run", run.stderr)


class TestGuestSetupRamOnly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (HARNESS / "guest-setup.sh").read_text()

    def test_shell_syntax(self):
        for shell in ("/bin/sh", "/bin/dash", "/bin/bash"):
            if Path(shell).exists():
                run = subprocess.run([shell, "-n", str(HARNESS / "guest-setup.sh")],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, f"{shell}: {run.stderr}")

    def test_busybox_ash_rules(self):
        # Same rules prepare_rt.py enforces on the stock-lane guest scripts.
        for pattern, why in ((r"^\s*local\s", "no local"),
                             (r"^\s*source\s", "no source"),
                             (r"\[\[", "no [["),
                             (r"^\s*function\s", "no function keyword")):
            self.assertIsNone(re.search(pattern, self.text, re.M), why)
        self.assertTrue(self.text.startswith("#!/bin/sh"))

    def test_no_writes_outside_ram(self):
        # Redirections and mount targets must stay in /run or be the runtime
        # /etc/airplay.conf (bind-mount over a path from the snapshot mount).
        self.assertIn("RUNDIR=/run/carplay-wireless", self.text)
        allowed = ("/run/", "/etc/airplay.conf", "/dev/null", "$RUNDIR/")
        for line in self.text.splitlines():
            code = line.strip()
            if code.startswith("#"):
                continue
            for match in re.finditer(r">\s*\"?([^\s\";]+)", code):
                target = match.group(1)
                if target.startswith("&"):
                    continue  # fd duplication (2>&1), not a file write
                if re.fullmatch(r"-?\d+", target):
                    continue  # awk "{print $1}" style field ref, not a redirect
                if target == "=":
                    continue  # awk "{ ... > 0 }" comparison, not a redirect
                self.assertTrue(
                    any(target.startswith(a) for a in allowed),
                    f"write outside RAM: {code} -> {target}")
        self.assertNotRegex(self.text, r">\s*\"?/(usr|lib|opt|firmware)/")

    def test_markers(self):
        # say() prefixes every evidence line with "CWH "; the host driver waits
        # on the literal "CWH READY" / "CWH DONE" it produces.
        self.assertIn('say() { echo "CWH $*"; }', self.text)
        self.assertIn("CWH_BEGIN", self.text)
        for emitted in ('say "STEP ', 'say "READY ', 'say "DONE"'):
            self.assertIn(emitted, self.text)


class TestHarnessUnit(unittest.TestCase):
    def test_unit_parses(self):
        unit = HARNESS / "carplay-wireless-harness.service"
        data = stock_full_boot.parse_unit(unit)
        self.assertEqual(
            data["Service.ExecStart"],
            ["/run/nac-full/scripts/carplay-wireless-harness.sh"])
        self.assertEqual(data["Service.Type"], ["oneshot"])
        self.assertEqual(data["Service.TTYPath"], ["/dev/console"])
        self.assertIn("nac-net.service", data["Unit.After"][0])

    def test_opt_in_only(self):
        # The default stock-lane overlay must not carry the harness unit: the
        # default image's unit set stays byte-identical.
        overlay = ROOT / "emulator-rt/guest/stock-overlay/run/systemd/system"
        self.assertFalse((overlay / "carplay-wireless-harness.service").exists())
        self.assertFalse((overlay / "nac-full-os.target.d").exists())


class TestDriverDryRun(unittest.TestCase):
    def test_dry_run_selects_opt_in(self):
        run = subprocess.run(
            [sys.executable, str(HARNESS / "run_harness.py"), "--dry-run"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("NAC_FULLOS_CARPLAY_HARNESS", run.stdout)
        self.assertIn("stock_full_boot.py", run.stdout)
        self.assertIn("--hold", run.stdout)
        self.assertIn("--no-gate", run.stdout)


if __name__ == "__main__":
    unittest.main()
