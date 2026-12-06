"""Regression tests for the pointer -> guest-frame coordinate mapping.

Host-side only: no QEMU, no guest, no viewer window.  The same integer rules
are used by the AppKit frontend (via ``rt_viewer_mac``) and are cross-checked
end-to-end by ``tools/test_viewer_input.py``.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from input_coords import content_rect, map_pointer  # noqa: E402


class ContentRectTests(unittest.TestCase):
    def test_exact_fit_is_identity(self):
        self.assertEqual(content_rect(1920, 720, 1920, 720), (0, 0, 1920, 720))
        self.assertEqual(content_rect(5, 3, 5, 3), (0, 0, 5, 3))

    def test_half_scale_has_exact_content(self):
        self.assertEqual(content_rect(960, 360, 1920, 720), (0, 0, 960, 360))

    def test_extra_vertical_space_is_split_top_and_bottom(self):
        # 1920x720 into 960x385: content is 960x360, 12 px top, 13 px bottom.
        self.assertEqual(content_rect(960, 385, 1920, 720), (0, 12, 960, 360))

    def test_extra_horizontal_space_is_split_left_and_right(self):
        # 400x240 into 1000x575: content is 958x575, 21 px left, 21 px right.
        self.assertEqual(content_rect(1000, 575, 400, 240), (21, 0, 958, 575))

    def test_wide_view_gets_vertical_bars(self):
        # 400x240 into 900x775: content is 900x540, 117 px top/bottom.
        self.assertEqual(content_rect(900, 775, 400, 240), (0, 117, 900, 540))

    def test_upscaled_frame_fits_and_is_centred(self):
        # 800x480 into 1920x720: content is 1200x720 at x=360.
        self.assertEqual(content_rect(1920, 720, 800, 480), (360, 0, 1200, 720))

    def test_tiny_view_never_produces_non_positive_content(self):
        self.assertEqual(content_rect(1, 1, 1920, 720), (0, 0, 1, 1))
        self.assertEqual(content_rect(1, 1000, 1920, 720), (0, 499, 1, 1))

    def test_content_always_fits_and_keeps_rough_aspect(self):
        frames = ((1920, 720), (800, 480), (1280, 720), (1, 1), (7, 5))
        for fw, fh in frames:
            for vw in (1, 2, 17, 320, 959, 960, 1600, 1920, 2560):
                for vh in (1, 2, 17, 240, 360, 385, 719, 720, 1440):
                    x, y, w, h = content_rect(vw, vh, fw, fh)
                    self.assertGreaterEqual(w, 1)
                    self.assertGreaterEqual(h, 1)
                    self.assertGreaterEqual(x, 0)
                    self.assertGreaterEqual(y, 0)
                    self.assertLessEqual(x + w, vw)
                    self.assertLessEqual(y + h, vh)
                    # integer floor can only under-shoot the exact fit
                    self.assertLessEqual(abs(w * fh - h * fw), fw + fh)

    def test_invalid_dimensions_and_types(self):
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                content_rect(bad, 10, 10, 10)
            with self.assertRaises(ValueError):
                content_rect(10, bad, 10, 10)
            with self.assertRaises(ValueError):
                content_rect(10, 10, bad, 10)
            with self.assertRaises(ValueError):
                content_rect(10, 10, 10, bad)
        with self.assertRaises(TypeError):
            content_rect(10.0, 10, 10, 10)


class MapPointerTests(unittest.TestCase):
    def test_identity_mapping(self):
        for x, y in ((0, 0), (1, 0), (1918, 719), (1919, 719)):
            self.assertEqual(map_pointer(x, y, 1920, 720, 1920, 720),
                             (x, y, True))

    def test_half_scale_content_rounds_to_nearest_source_pixel(self):
        # 960x385 view, content 960x360 at y=12; floor(x*2), floor((y-12)*2)
        self.assertEqual(map_pointer(0, 12, 960, 385, 1920, 720), (0, 0, True))
        self.assertEqual(map_pointer(480, 192, 960, 385, 1920, 720), (960, 360, True))
        self.assertEqual(map_pointer(959, 371, 960, 385, 1920, 720), (1918, 718, True))

    def test_bar_presses_are_outside_and_clamped(self):
        gx, gy, inside = map_pointer(0, 11, 960, 385, 1920, 720)
        self.assertFalse(inside)
        self.assertEqual((gx, gy), (0, 0))
        gx, gy, inside = map_pointer(0, 372, 960, 385, 1920, 720)
        self.assertFalse(inside)
        self.assertEqual((gx, gy), (0, 719))
        gx, gy, inside = map_pointer(959, 384, 960, 385, 1920, 720)
        self.assertFalse(inside)
        self.assertEqual((gx, gy), (1918, 719))

    def test_horizontal_bars_clamp_for_drags(self):
        # 400x240 into 1000x575: content x in [21, 979)
        self.assertEqual(map_pointer(20, 100, 1000, 575, 400, 240),
                         (0, 41, False))
        self.assertEqual(map_pointer(979, 100, 1000, 575, 400, 240),
                         (399, 41, False))
        self.assertEqual(map_pointer(21, 100, 1000, 575, 400, 240),
                         (0, 41, True))

    def test_outside_the_view_is_outside(self):
        for point in ((-1, 0), (0, -1), (960, 0), (0, 385), (10000, 10000)):
            gx, gy, inside = map_pointer(point[0], point[1], 960, 385, 1920, 720)
            self.assertFalse(inside)
            self.assertGreaterEqual(gx, 0)
            self.assertLess(gx, 1920)
            self.assertGreaterEqual(gy, 0)
            self.assertLess(gy, 720)

    def test_stretch_mode_keeps_old_fill_semantics(self):
        self.assertEqual(map_pointer(0, 0, 960, 385, 1920, 720, mode="stretch"),
                         (0, 0, True))
        self.assertEqual(map_pointer(959, 384, 960, 385, 1920, 720, mode="stretch"),
                         (1918, 718, True))
        gx, gy, inside = map_pointer(-1, 385, 960, 385, 1920, 720, mode="stretch")
        self.assertFalse(inside)
        self.assertEqual((gx, gy), (0, 719))

    def test_every_mapped_pixel_is_addressable(self):
        frames = ((1920, 720), (800, 480), (1280, 720), (3, 1), (1, 3))
        for fw, fh in frames:
            for vw in (1, 2, 7, 320, 959, 960, 1600, 1920, 2560):
                for vh in (1, 2, 7, 240, 360, 385, 719, 720, 1440):
                    for x in (0, vw // 2, vw - 1):
                        for y in (0, vh // 2, vh - 1):
                            gx, gy, _inside = map_pointer(x, y, vw, vh, fw, fh)
                            self.assertGreaterEqual(gx, 0)
                            self.assertLess(gx, fw)
                            self.assertGreaterEqual(gy, 0)
                            self.assertLess(gy, fh)

    def test_repeated_calls_are_bit_identical(self):
        first = map_pointer(317, 203, 1013, 587, 1920, 720)
        for _ in range(1000):
            self.assertEqual(map_pointer(317, 203, 1013, 587, 1920, 720), first)

    def test_resize_uses_the_new_geometry(self):
        # Same view-space point, two window sizes. A held drag must follow the
        # current geometry rather than a cached scale.
        self.assertEqual(map_pointer(480, 192, 960, 385, 1920, 720),
                         (960, 360, True))
        self.assertEqual(map_pointer(480, 192, 900, 475, 1920, 720),
                         (1024, 262, True))

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            map_pointer(0, 0, 960, 385, 1920, 720, mode="fit")
        with self.assertRaises(TypeError):
            map_pointer(0.5, 0, 960, 385, 1920, 720)
        with self.assertRaises(TypeError):
            map_pointer(0, "0", 960, 385, 1920, 720)
        with self.assertRaises(ValueError):
            map_pointer(0, 0, 0, 385, 1920, 720)


if __name__ == "__main__":
    unittest.main()
