"""Offline tests for tools/sidebar_frame_witness.py (T-BOOT-4 pixel gate).

No QEMU and no sockets: synthetic Frames exercise the pixel counters and the
fail-closed verdict. The no-frame case is the regression that produced a
zero-pixel baseline: the witness must refuse it, not count it as a capture.
"""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from rt_viewer import Frame
import sidebar_frame_witness as w

W, H = 1920, 720


def solid_frame(value):
    return Frame(1, W, H, bytes([value]) * (W * H * 3))


def sidebar_frame():
    """Black centre, white left and right sidebar regions (real 1920x720)."""
    px = bytearray(W * H * 3)
    for y in range(H):
        row = y * W * 3
        for x in list(range(0, 320)) + list(range(1600, 1920)):
            px[row + x * 3:row + x * 3 + 3] = b'\xff\xff\xff'
    return Frame(7, W, H, bytes(px))


class PixelCounterTest(unittest.TestCase):
    def test_black_frame_has_zero_sidebars(self):
        self.assertEqual(w.region_nonblack(solid_frame(0), 0, 320), 0)
        self.assertEqual(w.frame_stats(solid_frame(0))['nonblack'], 0)

    def test_white_frame_counts_the_region_only(self):
        f = solid_frame(255)
        self.assertEqual(w.region_nonblack(f, 0, 320), H * 320)
        self.assertEqual(w.region_nonblack(f, 1600, 1920), H * 320)
        stats = w.frame_stats(f)
        self.assertEqual(stats['w'], W)
        self.assertEqual(stats['left'], H * 320)
        self.assertEqual(stats['right'], H * 320)
        self.assertEqual(stats['nonblack'], W * H)
        self.assertEqual(len(stats['sha256']), 64)

    def test_sidebar_bands(self):
        stats = w.frame_stats(sidebar_frame())
        self.assertEqual(stats['left'], H * 320)
        self.assertEqual(stats['right'], H * 320)
        self.assertEqual(stats['nonblack'], 2 * H * 320)


class FrameSelectionTest(unittest.TestCase):
    def test_named_stream_is_preferred(self):
        named = sidebar_frame()
        latest = solid_frame(255)
        server = SimpleNamespace(stream_frames={'hmi': named}, latest_frame=latest)
        self.assertIs(w.hmi_frame(server), named)

    def test_latest_frame_is_the_fallback(self):
        latest = sidebar_frame()
        server = SimpleNamespace(stream_frames={}, latest_frame=latest)
        self.assertIs(w.hmi_frame(server), latest)

    def test_black_or_wrong_size_frame_is_rejected(self):
        self.assertIsNone(w.hmi_frame(SimpleNamespace(
            stream_frames={'hmi': solid_frame(0)}, latest_frame=None)))
        small = Frame(2, 800, 480, bytes(800 * 480 * 3))
        self.assertIsNone(w.hmi_frame(SimpleNamespace(
            stream_frames={'hmi': small}, latest_frame=small)))


class VerdictTest(unittest.TestCase):
    def test_no_frame_fails_closed(self):
        self.assertFalse(w.sidebar_verdict(
            {'w': 0, 'h': 0, 'left': 0, 'right': 0})['pass'])
        self.assertEqual(w.sidebar_verdict(
            {'w': 0, 'h': 0, 'left': 0, 'right': 0})['reason'], 'no_frame')

    def test_blank_sidebar_fails(self):
        stats = {'w': W, 'h': H, 'left': 0, 'right': 230400}
        verdict = w.sidebar_verdict(stats)
        self.assertFalse(verdict['pass'])
        self.assertEqual(verdict['reason'], 'sidebar_blank')

    def test_baseline_capture_passes_with_both_sidebars(self):
        verdict = w.sidebar_verdict(w.frame_stats(sidebar_frame()))
        self.assertTrue(verdict['pass'])

    def test_early_frame_must_keep_90_percent_of_baseline(self):
        base = {'left': 200000, 'right': 200000}
        ok = {'w': W, 'h': H, 'left': 185000, 'right': 185000}
        low = {'w': W, 'h': H, 'left': 179000, 'right': 185000}
        self.assertTrue(w.sidebar_verdict(ok, base)['pass'])
        verdict = w.sidebar_verdict(low, base)
        self.assertFalse(verdict['pass'])
        self.assertEqual(verdict['reason'], 'baseline_low')

    def test_zero_baseline_is_never_accepted(self):
        zero = {'left': 0, 'right': 0}
        verdict = w.sidebar_verdict(w.frame_stats(sidebar_frame()), zero)
        self.assertFalse(verdict['pass'])
        self.assertEqual(verdict['reason'], 'baseline_low')


if __name__ == '__main__':
    unittest.main()
