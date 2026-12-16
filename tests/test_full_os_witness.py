#!/usr/bin/env python3
"""Regression tests for tools/full_os_witness.py (D9 matrix harness).

Audit 2026-12-16 reproduced two failures that let the D9 acceptance command
report a full pass:

1. ``--matrix --screens ""`` (an unset ``--screens "$VAR"``) validated zero
   rows and exited 0 with ``pass=true``.
2. The ``carousel`` row -- the owner's #1 criterion -- passed on any lit hmi
   frame: the guest carousel-show proof was gated by the evidence file's own
   ``requires_home`` switch, which could simply be omitted or set false.

It also reproduced a parser failure in the safe direction: ``read_ppm`` used
``data.split(None, 4)``, which consumed leading whitespace bytes of the first
pixel and rejected a frame as unreadable; and it never required maxval 255
(the W87 corrected-decoder rule).

No QEMU, no guest, no firmware access: every test is synthetic evidence.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import full_os_witness as fow  # noqa: E402

TOOL = ROOT / 'tools' / 'full_os_witness.py'


def write_ppm(path: Path, colour=b'\x10\x20\x30', width=1920, height=720):
    px = colour * (width * height)
    path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + px)
    return hashlib.sha256(px).hexdigest()


def build_matrix_evidence(ev: Path, screens: Path, carousel_proof: bool):
    """Everything REQUIRED_SCREENS needs -- deliberately minimal by design.

    The tile summaries carry only page-shape facts, and the extra rows carry
    no data/service assertions at all: that mirrors what the harness can
    actually check, so the test fails only on the gates it claims.
    """
    for name in fow.REQUIRED_SCREENS:
        if fow.SCREENS[name][0] == 'tile':
            d = ev / name
            d.mkdir(parents=True)
            sha = write_ppm(d / f'{name}.ppm')
            (d / 'summary.json').write_text(json.dumps({
                'pass': True,
                'detail': {name: {
                    'open': True, 'home': True,
                    'home_proof': 'guest-marker',
                    'bridge_loaded': True, 'gl_swap': True,
                    'capture_skip': False, 'threshold': 1000,
                    'frame': {'w': 1920, 'h': 720, 'stream': name,
                              'sha256': sha, 'source': 'glReadPixels',
                              'ppm': str(d / f'{name}.ppm')},
                }},
            }))
            continue
        d = screens / name
        d.mkdir(parents=True)
        sha = write_ppm(d / 'screen.ppm', colour=b'\x40\x50\x60')
        stream = 'hmi' if name in ('carousel', 'statusline') else 'mediaapp'
        markers = ['NAC_RT_GLDIAG swap#0 draw_fb=0']
        meta = {
            'screen': name, 'pass': True, 'threshold': 1000,
            'ppm': 'screen.ppm',
            'pixel_proof': {'source': 'glReadPixels', 'stream': stream,
                            'w': 1920, 'h': 720, 'sha256': sha,
                            'markers': markers},
        }
        if name == 'carousel' and carousel_proof:
            meta['home_proof'] = 'guest-hmi-carousel-show'
            meta['pixel_proof']['markers'] = markers + [
                 'NAC_HMI_TRACE ' + fow.CAROUSEL_SHOW_MARKER + ' id=0x10']
        (d / 'screen.json').write_text(json.dumps(meta))


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), *args],
                          cwd=ROOT, text=True, capture_output=True)


class MatrixFalsePass(unittest.TestCase):
    """The two reproduced false passes must fail closed."""

    def test_full_matrix_without_carousel_proof_fails(self):
        with tempfile.TemporaryDirectory(prefix='fow-carousel-') as td:
            ev, screens = Path(td) / 'evidence', Path(td) / 'screens'
            build_matrix_evidence(ev, screens, carousel_proof=False)
            proc = run_cli('--matrix', '--screens', 'all', '--no-run',
                           '--evidence', str(ev),
                           '--screen-evidence', str(screens))
            report = json.loads((ev / 'summary.json').read_text())
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertFalse(report['pass'])
            row = report['matrix']['rows']['carousel']
            self.assertEqual(row['status'], 'FAIL')
            self.assertTrue(any('carousel' in f and 'home_proof' in f
                                for f in row['fails']), row['fails'])
            # Nothing may be silently skipped: every required row is reported.
            self.assertEqual(set(report['matrix']['rows']),
                             set(fow.REQUIRED_SCREENS))
            self.assertEqual(tuple(report['screens']), fow.REQUIRED_SCREENS)

    def test_full_matrix_with_carousel_proof_still_passes(self):
        with tempfile.TemporaryDirectory(prefix='fow-pass-') as td:
            ev, screens = Path(td) / 'evidence', Path(td) / 'screens'
            build_matrix_evidence(ev, screens, carousel_proof=True)
            proc = run_cli('--matrix', '--screens', 'all', '--no-run',
                           '--evidence', str(ev),
                           '--screen-evidence', str(screens))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads((ev / 'summary.json').read_text())
            self.assertTrue(report['pass'])
            self.assertEqual(report['matrix']['rows']['carousel']['status'],
                             'PASS')
            # A green screen matrix must not read as a D1-D10 verdict.
            self.assertIn('D10 snapshot=on / rootfs integrity',
                          report['criteria']['not_asserted'])
            self.assertFalse(report['vehicle_tested'])
            self.assertFalse(report['installable'])

    def test_empty_screen_list_is_an_error_not_a_pass(self):
        with tempfile.TemporaryDirectory(prefix='fow-empty-') as td:
            d = Path(td)
            proc = run_cli('--matrix', '--screens', '', '--no-run',
                           '--evidence', str(d / 'evidence'),
                           '--screen-evidence', str(d / 'screens'))
            self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
            self.assertIn('empty list is not a pass', proc.stderr)
            self.assertFalse((d / 'evidence' / 'summary.json').exists())
            # And the validator itself fails closed, not only the CLI.
            self.assertFalse(fow.validate_matrix(d / 'evidence', {}, {}, ())
                             ['pass'])


class CarouselGate(unittest.TestCase):
    """The carousel row is a HOME surface by definition."""

    def _meta(self, directory: Path, **over):
        directory.mkdir(parents=True, exist_ok=True)
        sha = write_ppm(directory / 'screen.ppm', colour=b'\x30\x40\x50')
        meta = {
            'screen': 'carousel', 'pass': True, 'threshold': 1000,
            'ppm': 'screen.ppm',
            'pixel_proof': {'source': 'glReadPixels', 'stream': 'hmi',
                            'w': 1920, 'h': 720, 'sha256': sha,
                            'markers': ['NAC_RT_GLDIAG swap#0 draw_fb=0']},
        }
        meta.update(over)
        (directory / 'screen.json').write_text(json.dumps(meta))
        return directory

    def test_lit_hmi_frame_alone_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='fow-car-') as td:
            d = self._meta(Path(td) / 'carousel')
            fails = fow.validate_screen_evidence('carousel', d)
            self.assertTrue(any('home_proof' in f for f in fails), fails)
            self.assertTrue(any('carousel show marker' in f for f in fails),
                            fails)

    def test_evidence_cannot_opt_out_with_requires_home_false(self):
        with tempfile.TemporaryDirectory(prefix='fow-car-') as td:
            d = self._meta(Path(td) / 'carousel', requires_home=False,
                           home_proof='none')
            self.assertTrue(fow.validate_screen_evidence('carousel', d))

    def test_guest_show_plus_shipped_marker_passes(self):
        with tempfile.TemporaryDirectory(prefix='fow-car-') as td:
            d = self._meta(
                Path(td) / 'carousel', home_proof='guest-hmi-carousel-show')
            meta = json.loads((d / 'screen.json').read_text())
            show = 'NAC_HMI_TRACE ' + fow.CAROUSEL_SHOW_MARKER
            swap = meta['pixel_proof']['markers'][0]
            for unproven in (show, show + ' id=0x0', 'echo ' + show + ' id=0x10'):
                meta['pixel_proof']['markers'] = [swap, unproven]
                (d / 'screen.json').write_text(json.dumps(meta))
                self.assertTrue(fow.validate_screen_evidence('carousel', d))
            meta['pixel_proof']['markers'][-1] = show + ' id=0x10'
            (d / 'screen.json').write_text(json.dumps(meta))
            self.assertEqual(fow.validate_screen_evidence('carousel', d), [])

    def test_other_rows_keep_the_metadata_driven_home_rule(self):
        with tempfile.TemporaryDirectory(prefix='fow-car-') as td:
            d = self._meta(Path(td) / 'statusline')
            meta = json.loads((d / 'screen.json').read_text())
            meta['screen'] = 'statusline'
            (d / 'screen.json').write_text(json.dumps(meta))
            self.assertEqual(fow.validate_screen_evidence('statusline', d), [])
            meta['requires_home'] = True
            (d / 'screen.json').write_text(json.dumps(meta))
            self.assertTrue(fow.validate_screen_evidence('statusline', d))


class PpmParser(unittest.TestCase):
    """Header/payload split must never eat raster bytes."""

    def test_whitespace_leading_raster_is_readable(self):
        with tempfile.TemporaryDirectory(prefix='fow-ppm-') as td:
            p = Path(td) / 'f.ppm'
            sha = write_ppm(p, colour=b'\x20\x20\x20')
            parsed = fow.read_ppm(p)
            self.assertIsNotNone(parsed)
            self.assertEqual(parsed[:2], (1920, 720))
            self.assertEqual(fow.ppm_sha256(p)[2], sha)
            self.assertEqual(fow.ppm_sha256(p)[3], 1920 * 720)

    def test_lf_and_crlf_leading_rasters_are_readable(self):
        with tempfile.TemporaryDirectory(prefix='fow-ppm-') as td:
            for i, colour in enumerate((b'\x0a\x0a\x0a', b'\x0d\x0a\x20')):
                p = Path(td) / f'f{i}.ppm'
                write_ppm(p, colour=colour)
                self.assertIsNotNone(fow.read_ppm(p), colour)

    def test_non_255_maxval_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='fow-ppm-') as td:
            p = Path(td) / 'f.ppm'
            p.write_bytes(b'P6\n2 2\n1000\n' + b'\x10\x20\x30' * 4)
            self.assertIsNone(fow.read_ppm(p))

    def test_truncated_or_oversized_raster_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='fow-ppm-') as td:
            truncated = Path(td) / 'short.ppm'
            truncated.write_bytes(b'P6\n2 2\n255\n' + b'\x10\x20\x30' * 3)
            self.assertIsNone(fow.read_ppm(truncated))
            extra = Path(td) / 'long.ppm'
            extra.write_bytes(b'P6\n2 2\n255\n' + b'\x10\x20\x30' * 5)
            self.assertIsNone(fow.read_ppm(extra))

    def test_non_p6_and_missing_header_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix='fow-ppm-') as td:
            p3 = Path(td) / 'p3.ppm'
            p3.write_bytes(b'P3\n1 1\n255\n1 2 3\n')
            self.assertIsNone(fow.read_ppm(p3))
            empty = Path(td) / 'empty.ppm'
            empty.write_bytes(b'')
            self.assertIsNone(fow.read_ppm(empty))
            self.assertIsNone(fow.read_ppm(Path(td) / 'absent.ppm'))


class SelfTest(unittest.TestCase):
    def test_in_file_self_test_passes(self):
        self.assertEqual(fow.run_self_test(verbose=False), 0)


if __name__ == '__main__':
    unittest.main()
