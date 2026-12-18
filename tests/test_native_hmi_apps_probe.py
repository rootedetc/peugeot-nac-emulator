"""Offline checks for the native HMI diagnostics."""
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import native_hmi_apps_probe as probe


class HmiProbeTests(unittest.TestCase):
    def test_default_and_invalid(self):
        builder = Mock()
        probe.pack(builder, {})
        for key in ("NAC_TCG_WATCHDOG", "NAC_HMI_DIAG"):
            with self.assertRaises(ValueError):
                probe.pack(builder, {key: "yes"})
        builder.add_file.assert_not_called()

    def test_scoped_overrides(self):
        builder = Mock()
        probe.pack(builder, {"NAC_TCG_WATCHDOG": "1"})
        calls = builder.add_file.call_args_list
        self.assertEqual(len(calls), 9)
        self.assertEqual(len({c.args[0] for c in calls}), 9)
        for call in calls:
            path, data = call.args
            self.assertTrue(path.endswith(".service.d/zz-tcg.conf"))
            self.assertEqual(data, b"[Service]\nWatchdogSec=0\nTimeoutStartSec=300\n")

    def test_diagnostics_independent(self):
        builder = Mock()
        probe.pack(builder, {"NAC_HMI_DIAG": "1"})
        files = {Path(c.args[0]).name: c.args[1] for c in builder.add_file.call_args_list}
        self.assertIn(b"/run/nac-full/hmi-diag.sh", files["nac-hmi-diag.service"])
        subprocess.run(["sh", "-n"], input=files["hmi-diag.sh"], check=True)
        self.assertNotIn("zz-tcg.conf", files)

    def test_observed_and_declared_bus_names(self):
        broker = (Path(__file__).resolve().parents[1] /
                  "emulator-rt/guest/stock-overlay/broker.sh").read_text()
        for unit, name in (("veh-climate", "ClimateService"),
                           ("veh-drive-app", "DriveService"),
                           ("conn-phone-app", "PhoneService"),
                           ("conn-internet-app", "internet.InternetDataService")):
            self.assertIn(f"ovip-sys-{unit}.service:com.ovip.hmi.{name}\n", broker)
