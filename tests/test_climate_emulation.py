#!/usr/bin/env python3
"""Offline unit tests for 1-zone & 2-zone climate calibration, CAN 0x350/0x2AD/0x0F6
encoding, and BSI climate state."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import native_virtual_car_probe as vcar
from cockpit.car import bsi


class ClimateCalibrationTests(unittest.TestCase):
    def _with_pcl_fixture(self):
        td = tempfile.TemporaryDirectory()
        p = Path(td.name) / "pcl-climate.txt"
        p.write_text(
            "# app: ovip-sys-veh-climate\n"
            "ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001\t01\n"
            "ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000\t01\n"
        )
        return td, p

    def test_climate_zones_env_parsing(self):
        self.assertEqual(vcar.climate_zones({}), 1)
        self.assertEqual(vcar.climate_zones({"NAC_CLIMATE_ZONES": "1"}), 1)
        self.assertEqual(vcar.climate_zones({"NAC_CLIMATE_ZONES": "2"}), 2)
        with self.assertRaises(ValueError):
            vcar.climate_zones({"NAC_CLIMATE_ZONES": "3"})

    def test_1zone_calibration_keys(self):
        td, p = self._with_pcl_fixture()
        self.addCleanup(td.cleanup)
        with mock.patch.object(vcar.stock, "asset_path", return_value=p):
            rows = vcar.calibration("climate", zones=1)
        # RFTA_Monozone (groupType=2): TYPE_CLIM=3, TYPE_MIX=0, TYPE_DIST=0
        self.assertEqual(rows["ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001"], b"\x03")
        self.assertEqual(rows["ERG_OVIP_BTEL_ATT_DG_TYPE_MIX_000"], b"\x00")
        self.assertEqual(rows["ERG_OVIP_DBH_BTEL_ATT_DG_TYPE_DIST_000"], b"\x00")
        self.assertEqual(rows["ERG_OVIP_DBE_BTEL_ATT_DG_PRES_MONO_000"], b"\x00")
        self.assertEqual(rows["ERG_OVIP_DFV_BTEL_TEMP_ADJUST_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_D8W_BTEL_ATT_DG_PRES_RECYCL_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000"], b"\x01")

    def test_2zone_calibration_keys(self):
        td, p = self._with_pcl_fixture()
        self.addCleanup(td.cleanup)
        with mock.patch.object(vcar.stock, "asset_path", return_value=p):
            rows = vcar.calibration("climate", zones=2)
        # RFTA_BizoneTemp_MonozoneDist (groupType=0): TYPE_CLIM=3, TYPE_MIX=1, TYPE_DIST=0
        self.assertEqual(rows["ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001"], b"\x03")
        self.assertEqual(rows["ERG_OVIP_BTEL_ATT_DG_TYPE_MIX_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_DBH_BTEL_ATT_DG_TYPE_DIST_000"], b"\x00")
        self.assertEqual(rows["ERG_OVIP_DBE_BTEL_ATT_DG_PRES_MONO_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_DFV_BTEL_TEMP_ADJUST_000"], b"\x01")


class BsiClimateZoneTests(unittest.TestCase):
    def test_1zone_temp_sync_and_can_0x350_encoding(self):
        car = bsi.Car(zones=1)
        self.assertEqual(car.state["ac"], bsi.AC_ON)
        self.assertEqual(car.state["fan"], bsi.FAN_AUTO)
        car.press(253)  # temp_l +1
        self.assertEqual(car.state["temp_l"], 12)
        self.assertEqual(car.state["temp_r"], 12)
        frames = dict(car.frames())
        f350 = frames[0x350]
        self.assertEqual((f350[0] >> 2) & 0x3, bsi.AC_ON)
        self.assertEqual(f350[3] & 0x1F, 12)
        self.assertEqual(f350[4] & 0x1F, 12)
        self.assertEqual(f350[5] & 0x0F, bsi.FAN_AUTO)

    def test_2zone_independent_and_mono_sync(self):
        car = bsi.Car(zones=2)
        car.press(253)  # temp_l +1 -> 12
        car.press(256)  # temp_r -1 -> 10
        self.assertEqual(car.state["temp_l"], 12)
        self.assertEqual(car.state["temp_r"], 10)
        # Toggle mono on (button 264); left temp change now syncs right
        car.press(264)
        self.assertEqual(car.state["mono"], 1)
        car.press(253)
        self.assertEqual(car.state["temp_l"], 13)
        self.assertEqual(car.state["temp_r"], 13)
        # Switching to zones=1 via command syncs temps and clears mono
        car.command("zones", 1)
        self.assertEqual(car.zones, 1)
        self.assertEqual(car.state["mono"], 0)


if __name__ == "__main__":
    unittest.main()
