"""Offline unit tests for the opt-in native systemd Virtual Car layer."""
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import native_virtual_car_probe as vcar  # noqa: E402


class TestNativeVirtualCar(unittest.TestCase):
    def test_watchdog_opt_in(self):
        from unittest.mock import patch
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="0"):
            self.assertNotIn(b"zz-tcg.conf", vcar.overlay())
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="1"):
            self.assertEqual(vcar.overlay().count(b"WatchdogSec=0\n"), 9)

    def test_opt_in_only_dropins(self):
        target_d = vcar.OVERLAY / "run" / "systemd" / "system" / "nac-full-os.target.d"
        self.assertFalse(target_d.exists(), "vcar drop-in must stay opt-in only")
        self.assertTrue((vcar.OVERLAY / "vcar-target.conf").is_file())
        self.assertTrue((vcar.OVERLAY / "vcar-sensor.conf").is_file())

    def test_internet_wifi_hwcap_and_no_obc(self):
        rows = vcar.calibration("internet")
        hw = rows["ERG_OVIP_LOADING_SETUP_HWCONFIG"]
        self.assertEqual(len(hw), 3)
        self.assertEqual(hw[2] & 1, 1)
        self.assertNotIn("ERG_DUH_BTEL_OBC_000", rows)

    def test_drive_vehicle_options_not_obc_only(self):
        rows = vcar.calibration("drive")
        self.assertEqual(rows["ERG_DUI_BTEL_OBC_STT_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_BTEL_AUTO_HEADLIGHT_DIPPING_000"], b"\x01")
        self.assertNotIn("ERG_DUH_BTEL_OBC_000", rows)
        self.assertNotIn("ERG_DUD_BTEL_OBC_PERMANENTPAGE_000", rows)

    def test_climate_and_profile_calibration(self):
        self.assertTrue(vcar.calibration("climate"))
        self.assertTrue(vcar.calibration("settings-userprofile"))

    def test_overlay_cpio_contains_dropins_and_fixtures(self):
        raw = vcar.overlay()
        self.assertIn(b"nac-full/run/systemd/system/nac-full-os.target.d/vcar.conf", raw)
        self.assertIn(b"nac-full/run/systemd/system/nac-mock-vehicle.service.d/vcar.conf", raw)
        self.assertIn(b"nac-full/run/systemd/system/nac-broker.service.d/vcar.conf", raw)
        self.assertEqual(raw.count(b"Environment=NAC_MOCK_EXT_TEMP_RAW=121\n"), 2)
        for unit in ("vcar-audit.service", "vcar-calibration.service"):
            self.assertIn(f"nac-full/run/systemd/system/{unit}\0".encode(), raw)
        self.assertIn(b"nac-full/scripts/vcar-audit.sh\x00", raw)
        self.assertIn(b"nac-full/scripts/vcar-seed.sh", raw)
        for app in vcar.APPS.values():
            self.assertIn(f"nac-full/scripts/vcar/{app}.itz".encode(), raw)
            self.assertIn(f"nac-full/scripts/vcar/{app}.txt".encode(), raw)


if __name__ == "__main__":
    unittest.main()
