"""Offline stock compositor picking tests."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compositor_pick import analyze


class Picking(unittest.TestCase):
    def setUp(self):
        record = "NAC_GAL2D_LAYER sw=2 sh=2 dx=0 dy=0 dw=4 dh=4 opacity=255 alpha=1 skip=0"
        self.lines = [record, record, "[123] -> wl_touch@5.down(10, 11, wl_surface@8, 0, 3.0, 2.0)"]
        self.top = dict(line=2, surface="overlay", z=3, threshold=10, samples={"1,1": 11})
        self.base = dict(line=1, surface="base", z=1, opaque=True)
        self.scene = dict(layers=[self.top, self.base], events=[["down", 3, 2]])

    def first(self):
        return analyze(self.lines, self.scene)["predicted"][0]

    def test_stack_and_tie(self):
        self.assertEqual(self.first()["owner"], "overlay")
        self.base["z"] = 3
        self.assertEqual(self.first()["owner"], "base")

    def test_scaled_threshold(self):
        for alpha, owner in [(0, "base"), (10, "base"), (11, "overlay")]:
            self.top["samples"]["1,1"] = alpha
            hit = self.first()
            self.assertEqual(hit["checks"][0]["pixel"], [1, 1])
            self.assertEqual(hit["owner"], owner)

    def test_missing_alpha_and_opaque_override(self):
        del self.top["samples"]
        self.assertEqual(self.first()["status"], "unknown")
        self.top["opaque"] = True
        self.assertEqual(self.first()["owner"], "overlay")

    def test_visibility(self):
        self.top["visible"] = False
        self.assertEqual(self.first()["owner"], "base")
        self.top["visible"] = True
        original = self.lines[1]
        for field, replacement in [("opacity=255", "opacity=0"), ("skip=0", "skip=1"),
                                   ("dw=4", "dw=0"), ("dx=0", "dx=4294967295")]:
            self.lines[1] = original.replace(field, replacement)
            self.assertEqual(self.first()["owner"], "base")

    def test_capture_release_and_server_evidence(self):
        self.scene["events"].extend([["move", 9, 9], ["up"], ["down", 4, 2]])
        result = analyze(self.lines, self.scene)
        self.assertEqual([p["owner"] for p in result["predicted"]],
                         ["overlay", "overlay", "overlay", None])
        self.assertEqual(result["observed_down"], [dict(line=3, touch=5, surface=8, finger=0)])

    def test_wrong_line(self):
        self.top["line"] = 3
        with self.assertRaises(ValueError):
            self.first()


if __name__ == "__main__":
    unittest.main()
