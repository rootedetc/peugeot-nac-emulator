"""Offline unit tests for the opt-in native systemd Virtual Car layer."""
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import native_virtual_car_probe as vcar  # noqa: E402


class TestNativeVirtualCar(unittest.TestCase):
    def test_vehicle_observer_dropin(self):
        from unittest.mock import patch
        with patch.dict("os.environ", NAC_MOCK_VEHICLE_OBSERVE="1"):
            data = vcar.overlay()
            self.assertIn(b"nac-mock-vehicle.service.d/zz-observe.conf", data)
            self.assertIn(b"Environment=NAC_MOCK_VEHICLE_OBSERVE=1\n", data)
        with patch.dict("os.environ", NAC_MOCK_VEHICLE_OBSERVE="yes"):
            with self.assertRaises(ValueError):
                vcar.overlay()

    def test_watchdog_opt_in(self):
        from unittest.mock import patch
        import native_hmi_apps_probe
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="0"):
            self.assertNotIn(b"zz-tcg.conf", vcar.overlay())
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="1"):
            # One drop-in per guarded unit; the count follows the probe's own
            # UNITS table so adding a unit can never leave this stale.
            self.assertEqual(len(native_hmi_apps_probe.UNITS), 14)
            self.assertEqual(vcar.overlay().count(b"WatchdogSec=0\n"),
                             len(native_hmi_apps_probe.UNITS))

    def test_radio_start_budget_is_opt_in(self):
        """Only the RAM drop-in is packed; the shipped unit stays byte-identical.

        brs-amfmcore.service is Type=notify with no TimeoutStartSec, so the
        radio core inherits systemd's 90 s default and systemd aborted it under
        TCG (Result=timeout). Opting in adds exactly one drop-in that moves the
        start deadline; the unit file itself is never a member, no watchdog is
        armed and the HMI watchdog lane does not imply the radio change.
        """
        from unittest.mock import patch
        unit = b"nac-full/run/systemd/system/brs-amfmcore.service"
        dropin = unit + b".d/zz-tcg-radio.conf\x00"
        with patch.dict("os.environ", NAC_TCG_RADIO_BUDGET="0"):
            raw = vcar.overlay()
        self.assertNotIn(b".service.d/zz-tcg-radio.conf", raw)
        self.assertNotIn(unit + b"\x00", raw)
        with patch.dict("os.environ", {"NAC_TCG_RADIO_BUDGET": "0",
                                       "NAC_TCG_WATCHDOG": "1"}):
            raw = vcar.overlay()
        self.assertNotIn(b"brs-amfmcore.service.d/zz-tcg-radio.conf", raw)
        with patch.dict("os.environ", NAC_TCG_RADIO_BUDGET="1"):
            raw = vcar.overlay()
        self.assertEqual(raw.count(dropin), 1)
        tail = raw[raw.index(dropin):]
        self.assertIn(b"TimeoutStartSec=600s\n", tail[:512])
        self.assertNotIn(b"WatchdogSec", tail[:512])
        self.assertNotIn(b"Restart=", tail[:512])
        self.assertNotIn(b"ExecStart=", tail[:512])
        # The shipped unit is never replaced or shadowed by the overlay.
        self.assertNotIn(unit + b"\x00", raw)
        with patch.dict("os.environ", NAC_TCG_RADIO_BUDGET="yes"):
            with self.assertRaises(ValueError):
                vcar.overlay()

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

    def test_fresh_mock_vehicle_is_packed_last(self):
        """The launcher's freshly built helper must win over the packed copy.

        rt-stock-full.cpio.gz carries a libNacMockVehicle.so that goes stale as
        soon as nac_mock_vehicle.c changes (a stale one pushes the CarInfo
        DateTime group every 2 s and floods the console). The launcher builds
        it into its own temp dir and packs it as the same member, so the later
        initramfs member overwrites the packed one.
        """
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp) / 'libNacMockVehicle.so'
            fresh.write_bytes(b'\x7fELF fresh-mock')
            raw = vcar.overlay(mock_vehicle=fresh)
        marker = b'nac-full/helpers/libNacMockVehicle.so\x00'
        self.assertEqual(raw.count(marker), 1)
        # the fresh bytes are what the member carries
        self.assertIn(b'\x7fELF fresh-mock', raw)
        # and the launcher really stages it there (no cached copy is used)
        launcher = (REPO / 'run-native-qemu.sh').read_text()
        self.assertIn('--out "$tmp/libNacMockVehicle.so"', launcher)
        self.assertIn('--out-env NAC_MOCK_VEHICLE_OUT', launcher)
        self.assertIn('build_mock_vehicle.sh', launcher)
        self.assertIn('mock_vehicle=$tmp/libNacMockVehicle.so', launcher)
        builder = (REPO / 'emulator-rt/guest-src/build_mock_vehicle.sh').read_text()
        self.assertIn('NAC_MOCK_VEHICLE_OUT', builder)

    def test_display_manager_dropin_fails_fast(self):
        """Only the display manager gets the shorter start budget.

        DispMgrDaemon skips sd_notify("READY=1") when its 8000 ms
        getSockAddress() timer expires, so the shared 3600 s start timeout held
        the wedged unit in `activating` for an hour and blocked the HMI units
        ordered after it. The overlay must carry the short budget for exactly
        that unit and the long one for the other eleven.
        """
        import native_hmi_apps_probe as probe
        from unittest.mock import patch
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="1"):
            raw = vcar.overlay()
        member = b"nac-full/run/systemd/system/"
        dm = (member + b"ovip-core-ssw-display-manager.service.d/zz-tcg.conf\x00")
        self.assertEqual(raw.count(dm), 1)
        tail = raw[raw.index(dm):]
        self.assertIn(b"TimeoutStartSec=90s\n", tail[:512])
        self.assertNotIn(b"Restart=on-failure", raw)
        self.assertNotIn(b"RestartSec=", tail[:512])
        self.assertEqual(raw.count(b"TimeoutStartSec=300\n"),
                         len(probe.UNITS) - 1)

    def test_overlay_supplies_pcl_preload_without_display_base(self):
        members = {entry['name']: entry for entry in vcar.stock.cpio_parse(vcar.overlay())}
        preload = members['nac-full/helpers/libNacPclSeed.so']
        self.assertEqual(preload['body'],
                         (vcar.OVERLAY.parent / 'libNacPclSeed.so').read_bytes())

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
