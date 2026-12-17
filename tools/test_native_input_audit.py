"""Offline tests for native_input_audit.

Runs both as ``python3 -m unittest tools.test_native_input_audit`` from the repo
root and under ``python3 -m unittest discover -s tools`` (where tools/ is the
top-level directory), so the sibling module is imported from this file's own
directory instead of the current working directory.
"""
import sys
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native_input_audit import WINDOW, analyze, delta  # noqa: E402


class InputAudit(unittest.TestCase):
    def setUp(self):
        self.images = {tag: Image.new('RGB', (4, 3), 'white')
                       for tag in WINDOW + ['diag-01', 'diag-02']}

    def test_boot_recurrence_and_target_loss(self):
        self.images['diag-01'] = Image.new('RGB', (2, 1))
        self.images['probe-1'].putpixel((1, 1), (0, 0, 0))
        self.images['diag-02'] = self.images['probe-1'].copy()
        report = analyze(self.images, (1, 1))
        self.assertEqual(report['probe_matches'], ['diag-02'])
        self.assertEqual(report['black_samples'], ['diag-01'])
        self.assertIn('target-black-before-click', report['flags'])
        self.assertEqual(report['post_vs_probe_px'], [1, 1, 1])
        self.assertEqual(report['pointer_verdict'], 'no-claim')

    def test_cross_window_drift(self):
        for i in range(1, 4):
            self.images[f'pre-{i}'].putpixel((0, 0), (1, 2, 3))
        self.assertEqual(analyze(self.images, (0, 0))['idle_max_px'], 1)

    def test_missing_and_incomparable(self):
        for tag in ('diag-01', 'control-3', 'post-2', 'probe-1'):
            with self.assertRaises(ValueError):
                analyze({k: v for k, v in self.images.items() if k != tag}, (0, 0))
        self.images['post-2'] = Image.new('RGB', (3, 4))
        with self.assertRaises(ValueError):
            analyze(self.images, (0, 0))

    def test_count_rgb_pixel_once(self):
        a = Image.new('RGB', (4, 3))
        b = a.copy()
        b.putpixel((1, 1), (255, 0, 255))
        self.assertEqual(delta(a, b), 1)
