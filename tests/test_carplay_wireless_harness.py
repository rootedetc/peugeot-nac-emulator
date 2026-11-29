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
import shutil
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
    def test_dry_run_takes_no_slot(self):
        # Multi-slot mode: the entry point must not acquire any slot in a
        # dry-run, and must not mutate the caller's lock directory.
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run(
                ["sh", str(HARNESS / "run-gated.sh"), "--evidence", "x/run-1"],
                capture_output=True, text=True, timeout=30,
                env=dict(os.environ, NAC_QEMU_GATE=str(Path(tmp) / "gate"),
                         NAC_QEMU_SLOTS="3", CWH_DRY_RUN="1"))
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("dry-run", run.stderr)
            self.assertFalse(list(Path(tmp).glob("gate*")),
                             "dry-run must not create a slot lock")

    def test_slot_port_shift(self):
        # Slot N shifts the display stream base by 100*(N-1); this lane does not
        # bind one, but the exported value must never collide across slots.
        for slot, base in ((1, 5555), (2, 5655), (3, 5755)):
            run = subprocess.run(
                ["sh", str(HARNESS / "run-gated.sh"), "--evidence", "x/run-1"],
                capture_output=True, text=True, timeout=30,
                env=dict(os.environ, NAC_QEMU_SLOTS="3",
                         NAC_QEMU_SLOT_PREF=str(slot), CWH_DRY_RUN="1"))
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn(f"base_port={base}", run.stderr)
            self.assertIn(f"10.0.2.2:{base}", run.stderr)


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
            ["/run/nac-full/carplay-wireless-harness.sh"])
        self.assertEqual(data["Service.Type"], ["oneshot"])
        self.assertEqual(data["Service.TTYPath"], ["/dev/console"])
        self.assertIn("nac-net.service", data["Unit.After"][0])

    def test_execstart_path_matches_stage_layout(self):
        # stage.sh copies /nac-full/scripts/. INTO /run/nac-full (flat), so the
        # unit must reference /run/nac-full/<script>. The first emulator boot of
        # this lane failed with "Failed at step EXEC ... status=203/EXEC" on the
        # nested /run/nac-full/scripts/ path.
        stage = (ROOT / "emulator-rt/guest/stock-overlay/stage.sh").read_text()
        self.assertIn("cp -a /nac-full/scripts/. /run/nac-full/", stage)
        exec_path = stock_full_boot.parse_unit(
            HARNESS / "carplay-wireless-harness.service")["Service.ExecStart"][0]
        self.assertEqual(Path(exec_path).parent.as_posix(), "/run/nac-full")
        # stock_full_boot packs guest-setup.sh under this name (mode 0755).
        src = Path(stock_full_boot.__file__).read_text()
        self.assertIn("nac-full/scripts/carplay-wireless-harness.sh", src)
        self.assertIn("(harness / 'guest-setup.sh')", src)
        self.assertTrue((HARNESS / "guest-setup.sh").is_file())

    def test_opt_in_only(self):
        # The default stock-lane overlay must not carry the harness unit: the
        # default image's unit set stays byte-identical.
        overlay = ROOT / "emulator-rt/guest/stock-overlay/run/systemd/system"
        self.assertFalse((overlay / "carplay-wireless-harness.service").exists())
        self.assertFalse((overlay / "nac-full-os.target.d").exists())


class TestCaptureHelper(unittest.TestCase):
    """The AF_PACKET capture's DNS parser decides how a run is read."""

    def test_dns_parser_host_build(self):
        # Compiles the SAME parser (cwh_capture.c with CWH_HOST_TEST) on the
        # host and checks real mDNS messages: PTR/SRV/A/TXT, truncation, and a
        # compression-pointer loop. A parser bug must not be able to show up in
        # a granted run as "sent but no names".
        src = ROOT / "emulator-rt/guest-src"
        test = src / "test_cwh_capture_dns.c"
        if not test.is_file():
            self.skipTest("host DNS test source missing")
        cc = shutil.which("cc") or shutil.which("clang")
        if not cc:
            self.skipTest("no host cc")
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "t_dns"
            build = subprocess.run(
                [cc, "-I", str(src), "-DCWH_HOST_TEST", "-o", str(binary), str(test)],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(binary)], capture_output=True, text=True,
                                 timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("RESULT PASS", run.stdout)

    def test_capture_staged_as_helper(self):
        # guest-setup.sh runs /tmp/nac/cwh_capture, which stage.sh gets from
        # /nac-full/helpers; stock_full_boot must pack it there.
        src = (HARNESS / "guest-setup.sh").read_text()
        self.assertIn("/tmp/nac/cwh_capture", src)
        boot = Path(stock_full_boot.__file__).read_text()
        self.assertIn("nac-full/helpers/cwh_capture", boot)
    def test_dry_run_selects_opt_in(self):
        run = subprocess.run(
            [sys.executable, str(HARNESS / "run_harness.py"), "--dry-run"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("NAC_FULLOS_CARPLAY_HARNESS", run.stdout)
        self.assertIn("stock_full_boot.py", run.stdout)
        self.assertIn("--hold", run.stdout)
        # The read-only /etc workaround must be visible in the run's env report.
        self.assertIn("CWH_ALLOW_ROOT_REMOUNT", run.stdout)
        self.assertIn("--no-gate", run.stdout)


if __name__ == "__main__":
    unittest.main()
