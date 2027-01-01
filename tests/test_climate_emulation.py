#!/usr/bin/env python3
"""Offline unit tests for 1-zone & 2-zone climate calibration."""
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


if __name__ == "__main__":
    unittest.main()
