"""Offline checks for the opt-in stock HOME cold boot."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCH = ROOT / "run-native-qemu.sh"
OVERLAY = ROOT / "emulator-rt/guest/stock-overlay"


class FastCold(unittest.TestCase):
    def config(self, *args, flag="0", expected=0):
        env = {k: v for k, v in os.environ.items() if not k.startswith("NAC_")}
        env["NAC_FAST_COLD_BOOT"] = flag
        result = subprocess.run([LAUNCH, "--headless", "--print-config", *args],
                                env=env, capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, expected, result.stderr)
        return result.stdout if not expected else result.stderr

    def test_flag_matches_environment(self):
        config = self.config("--fast-cold")
        self.assertEqual(config, self.config(flag="1"))
        for token in ("fast_cold=1", "quiet=1", "settings_start=1", "hmi_apps=0",
                      "snapshot=none", "light=1", "gal_shim=1", "nav_start=0"):
            self.assertIn(token, config)

    def test_regular_lanes(self):
        for lane in ("--stock-ui", "--full"):
            config = self.config(lane)
            self.assertNotIn("fast_cold=", config)
            self.assertIn("light=0", config)
            self.assertIn("hmi_apps=1", config)

    def test_reject_incompatible_lanes(self):
        self.assertIn("must be 0 or 1", self.config(flag="yes", expected=2))
        for args in (("--stock-os",), ("--full",), ("--radio-mock",),
                     ("--savevm", "unused"), ("--loadvm", "unused")):
            self.assertIn("--fast-cold requires", self.config("--fast-cold", *args, expected=2))

    def test_console_and_staging(self):
        script = LAUNCH.read_text()
        self.assertIn('if [ "$fast_cold" = 1 ]; then append="$append quiet loglevel=3"', script)
        self.assertIn('NAC_BOOT_QUIET=1', script[script.index('case "$fast_cold"'):script.index('mem=${mem_flag')])
        self.assertIn(': > "$tmp/light/nac-full/with-fast-cold"', script)
        self.assertIn(': > "$tmp/light/nac-full/scripts/fast-cold"', script)

    def test_ram_masks(self):
        stage = (OVERLAY / "stage.sh").read_text()
        start = stage.index("    if $BB test -e /nac-full/with-fast-cold")
        fragment = stage[start:stage.index("\n    fi", start) + len("\n    fi")]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            master = root / "ovip-sys-hmi-uifwkmasterprocess.service.d"
            master.mkdir()
            drop = master / "zz-nac-stock-wayland.conf"
            drop.write_text("After=wayland.service\nAfter=ovip-core-audio-system-adapter.service\n")
            fragment = fragment.replace("/run/nac-etc-systemd", tmp).replace("/nac-full/", tmp + "/")
            for enabled in (False, True):
                if enabled:
                    (root / "with-fast-cold").touch()
                subprocess.run(["sh", "-ec", "BB=\n" + fragment], check=True)
                links = {p.name for p in root.glob("*.service") if os.readlink(p) == "/dev/null"}
                self.assertEqual(links, {f"ovip-sys-{name}.service" for name in (
                    "media-app", "radio-app", "veh-drive-app", "conn-phone-app",
                    "conn-internet-app", "veh-climate", "conn-carplayapplication")} if enabled else set())
            self.assertEqual(drop.read_text(), "After=wayland.service\n")

    def test_process_diagnostic_preserves_systemd_state(self):
        report = (OVERLAY / "report.sh").read_text()
        body = report[report.index("proc_state() {"):report.index("proc_state DispMgrDaemon")]
        with tempfile.TemporaryDirectory() as tmp:
            proc = Path(tmp) / "123"
            proc.mkdir()
            (proc / "comm").write_text("SurfaceManager\n")
            (proc / "status").write_text("State:\tS (sleeping)\n")
            for name in ("stack", "wchan", "syscall"):
                (proc / name).touch()
            code = body.replace("/proc/", tmp + "/") + """
state=running
proc_state SurfaceManager
test "$state" = running
"""
            result = subprocess.run(["sh", "-uc", code], check=True,
                                    text=True, capture_output=True)
            self.assertIn("pid=123 state=S (sleeping)", result.stdout)

    def test_only_masked_calibrations_are_skipped(self):
        seed = (OVERLAY / "scripts/vcar-seed.sh").read_text()
        code = seed[seed.index("for file in *.txt; do"):seed.index("    dir=$MOUNT_POINT/$app")]
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("conn-internet-app", "veh-drive-app", "veh-climate", "hmi-settings"):
                (Path(tmp) / f"ovip-sys-{name}.txt").touch()
            code = code.replace("/run/nac-full/fast-cold", "fast-cold") + 'echo "$app"; done'
            for enabled in (False, True):
                if enabled:
                    (Path(tmp) / "fast-cold").touch()
                rows = subprocess.check_output(["sh", "-ec", code], cwd=tmp, text=True).splitlines()
                self.assertIn("ovip-sys-hmi-settings", rows)
                self.assertEqual(len(rows), 1 if enabled else 4)

    def test_report_skips_direct_carplay_even_when_executable(self):
        report = (OVERLAY / "report.sh").read_text()
        start = report.index("if [ -e /run/nac-full/fast-cold ]; then", report.index("# T-CARPLAY-2:"))
        end = report.index("# W-CARPLAY-S1", start)
        code = report[start:end].replace("/run/nac-full/fast-cold", "/dev/null")
        code = code.replace("/run/nac-full/carplay-s3.sh", "/bin/false")
        out = subprocess.check_output(["sh", "-ec", code], text=True)
        self.assertIn("state=skipped reason=fast-cold", out)
