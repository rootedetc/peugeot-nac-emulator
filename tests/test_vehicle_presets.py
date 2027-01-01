"""Offline unit tests for tools/vehicle_presets.py."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import vehicle_presets as vp


class VehiclePresetsTests(unittest.TestCase):
    def test_dump_returns_empty(self):
        self.assertEqual(vp.resolve_coding("dump"), {})
        self.assertEqual(vp.resolve_coding(""), {})
        self.assertEqual(
            vp.resolve_coding("dump", engineering_mode=True),
            {vp.KEY_ENGINEERING_MODE: b"\x01"},
        )

    def test_brand_and_powertrain_combinations(self):
        rows = vp.resolve_coding("ds/phev-4wd")
        self.assertEqual(rows[vp.KEY_BRAND], b"\x02")
        self.assertEqual(rows[vp.KEY_ENERGY], b"\x04")
        self.assertEqual(rows[vp.KEY_HYBRID_PRESENT], b"\x01")
        self.assertEqual(rows[vp.KEY_THERMIC_ENGINE], b"\x01")
        self.assertEqual(rows[vp.KEY_BEV], b"\x00")
        self.assertEqual(rows[vp.KEY_REAR_ELECTRIC_MOTOR], b"\x01")
        self.assertEqual(rows[vp.KEY_ELECTRIC_MOTOR], b"\x01")

        # Token order is irrelevant
        self.assertEqual(vp.resolve_coding("electric/opel"), vp.resolve_coding("opel/electric"))
        ev = vp.resolve_coding("opel/electric")
        self.assertEqual(ev[vp.KEY_BRAND], b"\x04")
        self.assertEqual(ev[vp.KEY_ENERGY], b"\x07")
        self.assertEqual(ev[vp.KEY_BEV], b"\x01")
        self.assertEqual(ev[vp.KEY_THERMIC_ENGINE], b"\x00")
        self.assertTrue(set(ev).issubset(vp.ALL_KEYS))
        self.assertTrue(all(len(v) == 1 for v in ev.values()))

    def test_brand_codes_match_expected_universes(self):
        expected = {
            "peugeot": (0, "Pixel"),
            "citroen": (1, "Essentiel"),
            "ds": (2, "Hypnose"),
            "toyota": (3, "Toyota"),
            "opel": (4, "GM"),
            "vauxhall": (5, "GM"),
            "holden": (6, "none"),
            "fiat": (7, "Fiat"),
        }
        for name, (code, universe) in expected.items():
            self.assertEqual(vp.BRANDS[name].code, code)
            self.assertEqual(vp.BRANDS[name].universe, universe)

    def test_invalid_specs_raise(self):
        for bad in ("unknown", "peugeot/ds", "diesel/electric"):
            with self.assertRaises(ValueError):
                vp.resolve_coding(bad)

    def test_cli_list_and_coding(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(vp.main(["list"]), 0)
        listed = json.loads(buf.getvalue())
        self.assertIn("peugeot", listed["brands"])
        self.assertIn("electric", listed["powertrains"])

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(vp.main(["coding", "citroen/diesel", "--engineering-mode", "--format", "json"]), 0)
        coded = json.loads(buf.getvalue())
        self.assertEqual(coded[vp.KEY_BRAND], "01")
        self.assertEqual(coded[vp.KEY_ENERGY], "03")
        self.assertEqual(coded[vp.KEY_ENGINEERING_MODE], "01")

        txt = io.StringIO()
        with redirect_stdout(txt):
            self.assertEqual(vp.main(["coding", "peugeot"]), 0)
        self.assertEqual(txt.getvalue(), f"{vp.KEY_BRAND}\t00\n")


if __name__ == "__main__":
    unittest.main()
