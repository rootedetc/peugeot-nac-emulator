"""Offline stock compositor picking tests."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compositor_pick import (
    analyze,
    analyze_log,
    diagnose_point,
    parse_gal2d_layer_trace,
    parse_wayland_touch_trace,
)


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


class TraceCLI(unittest.TestCase):
    def setUp(self):
        self.log_lines = [
            "boot noise",
            ("NAC_GAL2D_LAYER src=306 dst=306 sw=800 sh=480 dx=0 dy=0 dw=800 dh=480 "
             "opacity=255 alpha=0 src_nz=0 dst_nz=10 dst_fb=1 skip=0 "
             "src_phys=0x12000000 dst_phys=0x14000000 src_syn=0 dst_syn=0"),
            ("NAC_GAL2D_LAYER src=306 dst=306 sw=200 sh=100 dx=100 dy=50 dw=200 dh=100 "
             "opacity=255 alpha=1 src_nz=12 dst_nz=12 dst_fb=1 skip=0"),
            ("NAC_GAL2D_LAYER src=306 dst=306 sw=100 sh=100 dx=0 dy=0 dw=100 dh=100 "
             "opacity=0 alpha=1 src_nz=5 dst_nz=5 dst_fb=1 skip=0"),
            ("NAC_GAL2D_LAYER src=306 dst=306 sw=100 sh=100 dx=0 dy=0 dw=100 dh=100 "
             "opacity=255 alpha=1 src_nz=5 dst_nz=5 dst_fb=1 skip=1"),
            "[123] -> wl_touch@5.down(10, 11, wl_surface@8, 0, 150.0, 75.0)",
            "[124] -> wl_touch@5.motion(12, 0, 160.5, 80.5)",
            "[125] -> wl_touch@5.up(13, 14, 0)",
        ]

    def test_parse_gal2d_layer_trace_and_anomalies(self):
        layers = parse_gal2d_layer_trace(self.log_lines)
        self.assertEqual(len(layers), 4)
        self.assertEqual([l["z"] for l in layers], [0, 1, 2, 3])
        self.assertEqual(layers[0]["src_phys"], "0x12000000")
        self.assertIn("src_nz=0", layers[0]["anomalies"])
        self.assertTrue(layers[0]["visible"])
        self.assertIn("opacity=0", layers[2]["anomalies"])
        self.assertFalse(layers[2]["visible"])
        self.assertIn("skip=1", layers[3]["anomalies"])
        self.assertFalse(layers[3]["visible"])

    def test_parse_wayland_touch_trace(self):
        events = parse_wayland_touch_trace(self.log_lines)
        self.assertEqual([e["event"] for e in events], ["down", "motion", "up"])
        self.assertEqual(events[0]["surface"], 8)
        self.assertEqual(events[0]["x"], 150.0)
        self.assertEqual(events[1]["y"], 80.5)
        self.assertEqual(events[2]["finger"], 0)

    def test_diagnose_point_never_fabricates_alpha(self):
        layers = parse_gal2d_layer_trace(self.log_lines)
        # Over alpha-enabled layer (z=1): must stay unknown.
        pt_alpha = diagnose_point(layers, 150, 75)
        self.assertEqual(pt_alpha["status"], "unknown")
        self.assertEqual(pt_alpha["reason"], "missing_alpha")
        self.assertEqual(pt_alpha["checks"][0]["line"], 3)
        # Over base opaque layer only (z=0): hit.
        pt_base = diagnose_point(layers, 500, 300)
        self.assertEqual(pt_base["status"], "hit")
        self.assertEqual(pt_base["checks"][0]["line"], 2)
        # Outside all visible layers: miss.
        pt_miss = diagnose_point(layers, 900, 900)
        self.assertEqual(pt_miss["status"], "miss")

    def test_cli_json_output(self):
        script = Path(__file__).resolve().parent / "compositor_pick.py"
        with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as tf:
            tf.write("\n".join(self.log_lines) + "\n")
            log_path = Path(tf.name)
        try:
            proc = subprocess.run(
                [sys.executable, str(script), "--log", str(log_path),
                 "--point", "150,75", "--point", "500,300", "--json"],
                check=True, capture_output=True, text=True,
            )
            data = json.loads(proc.stdout)
        finally:
            log_path.unlink(missing_ok=True)
        self.assertEqual(len(data["visible_layers"]), 2)
        self.assertEqual(len(data["hidden_layers"]), 2)
        self.assertEqual(len(data["touch_events"]), 3)
        self.assertEqual([p["status"] for p in data["points"]], ["unknown", "hit"])
        anom_tags = {tag for entry in data["anomalies"] for tag in entry["anomalies"]}
        self.assertEqual(anom_tags, {"src_nz=0", "opacity=0", "skip=1"})


if __name__ == "__main__":
    unittest.main()
