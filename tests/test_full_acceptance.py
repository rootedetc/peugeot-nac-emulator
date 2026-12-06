"""Offline tests for tools/full_acceptance.py (no QEMU, no guest).

The aggregator is the independent gate over the six per-tile run directories:
it must not trust ``summary.json``'s pass/open/home booleans, and it must fail
closed on missing evidence.  These tests exercise the pure validators and the
CLI against synthetic 1920x720 PPM evidence.
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import full_acceptance as fa  # noqa: E402
import full_os_witness as fow  # noqa: E402


def quiet_main(args):
    with contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        try:
            return fa.main(args)
        except SystemExit as exc:
            return int(exc.code)


class FullAcceptanceSelfTest(unittest.TestCase):
    def test_synthetic_self_test(self):
        self.assertEqual(fa.run_self_test(verbose=False), 0)


class AggregationTest(unittest.TestCase):
    def _good_root(self, td):
        root = Path(td) / 'good'
        fa._make_good_root(root)
        return root, {tile: root / tile for tile in fa.TILES}

    def test_all_six_pass(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            result = fa.validate_runs(mapping)
            self.assertTrue(result['pass'], result)
            for tile in fa.TILES:
                self.assertEqual(result['rows'][tile]['status'], 'PASS')
                self.assertEqual(result['rows'][tile]['fails'], [])
            self.assertEqual(result['global_fails'], [])

    def test_missing_tile_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            import shutil
            shutil.rmtree(root / 'phone')
            result = fa.validate_runs(mapping)
            self.assertFalse(result['pass'])
            self.assertEqual(result['rows']['phone']['status'], 'FAIL')

    def test_summary_cannot_override_raw_home_delta(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            # The summary still claims pass/home=true, but the raw console
            # shows no new carousel requestShow after the stock HOME command.
            fa._write_run(root, 'media', baseline=3, count=3)
            summary = json.loads((root / 'media' / 'summary.json').read_text())
            self.assertTrue(summary['pass'])
            self.assertTrue(summary['detail']['media']['home'])
            result = fa.validate_runs(mapping)
            self.assertFalse(result['pass'])
            self.assertTrue(any('requestShow count' in fail
                                for fail in result['rows']['media']['fails']))

    def test_black_app_center_fails_despite_sidebars(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            fa._write_run(root, 'drive', app=(0, 0, 0))
            # Keep the summary's self-report optimistic; the raw center band is
            # black, so the independent gate must reject it.
            result = fa.validate_runs(mapping)
            self.assertFalse(result['pass'])
            self.assertTrue(any('app center-band' in fail
                                for fail in result['rows']['drive']['fails']))

    def test_stock_0x20_ack_required(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            fa._write_run(root, 'apps', command=36)
            result = fa.validate_runs(mapping)
            self.assertFalse(result['pass'])
            self.assertTrue(any('command=32' in fail
                                for fail in result['rows']['apps']['fails']))

    def test_stock_home_client_required(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            fa._write_run(root, 'apps', client='SomeOtherClient')
            result = fa.validate_runs(mapping)
            self.assertFalse(result['pass'])
            self.assertTrue(any('HMIInternalApplication' in fail
                                for fail in result['rows']['apps']['fails']))

    def test_swapped_home_frame_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            summary = json.loads((root / 'nav' / 'summary.json').read_text())
            summary['detail']['nav']['home_frame'] = dict(
                summary['detail']['nav']['frame'])
            (root / 'nav' / 'summary.json').write_text(json.dumps(summary))
            result = fa.validate_runs(mapping)
            self.assertFalse(result['pass'])
            self.assertTrue(any('identical' in fail or 'stream' in fail
                                for fail in result['rows']['nav']['fails']))

    def test_png_only_committed_evidence_passes(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            tile = 'media'
            run = root / tile
            for suffix in ('open', 'home'):
                (run / f'01-{tile}-{suffix}.ppm').unlink()
            app_sha = fow._write_png(run / f'01-{tile}-open.png',
                                     colour=b'\x10\x20\x30')
            home_sha = fow._write_png(run / f'01-{tile}-home.png',
                                      colour=b'\x30\x40\x50')
            summary = json.loads((run / 'summary.json').read_text())
            detail = summary['detail'][tile]
            detail['pixels'] = fa.THRESHOLDS[tile]
            detail['frame'].update({'ppm': str(run / 'missing.ppm'),
                                    'png': str(run / f'01-{tile}-open.png'),
                                    'sha256': app_sha})
            detail['home_frame'].update({'ppm': str(run / 'missing.ppm'),
                                         'png': str(run / f'01-{tile}-home.png'),
                                         'sha256': home_sha})
            (run / 'summary.json').write_text(json.dumps(summary))
            result = fa.validate_runs(mapping)
            self.assertTrue(result['pass'], result['rows'][tile]['fails'])

    def test_artifact_outside_run_directory_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root, mapping = self._good_root(td)
            tile = 'settings'
            run = root / tile
            outside = Path(td) / 'outside.ppm'
            outside.write_bytes((run / f'01-{tile}-open.ppm').read_bytes())
            (run / f'01-{tile}-open.ppm').unlink()
            summary = json.loads((run / 'summary.json').read_text())
            summary['detail'][tile]['frame']['ppm'] = str(outside)
            (run / 'summary.json').write_text(json.dumps(summary))
            result = fa.validate_runs(mapping)
            self.assertFalse(result['pass'])
            self.assertTrue(any('no frame artifact inside' in fail
                                for fail in result['rows'][tile]['fails']))


class CliTest(unittest.TestCase):
    def test_report_is_written_and_summaries_are_untouched(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / 'run1'
            fa._make_good_root(root)
            before = (root / 'media' / 'summary.json').read_text()
            report = Path(td) / 'report.json'
            self.assertEqual(quiet_main(['--root', str(root),
                                         '--json', str(report)]), 0)
            self.assertEqual((root / 'media' / 'summary.json').read_text(),
                             before)
            data = json.loads(report.read_text())
            self.assertTrue(data['pass'])
            self.assertEqual(data['mode'], 'offline-evidence')
            self.assertFalse(data['runtime_claim'])
            self.assertFalse(data['vehicle_tested'])
            self.assertFalse(data['installable'])
            self.assertEqual(data['tiles_supplied'], sorted(fa.TILES))

    def test_missing_root_exits_1(self):
        with tempfile.TemporaryDirectory() as td:
            report = Path(td) / 'report.json'
            rc = quiet_main(['--root', str(Path(td) / 'absent'),
                             '--json', str(report)])
            self.assertEqual(rc, 1)
            data = json.loads(report.read_text())
            self.assertFalse(data['pass'])
            self.assertEqual(len(data['rows']), 6)
            for tile in fa.TILES:
                self.assertEqual(data['rows'][tile]['status'], 'FAIL')

    def test_manifest_and_explicit_runs(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / 'run1'
            fa._make_good_root(root)
            manifest = Path(td) / 'manifest.json'
            manifest.write_text(json.dumps(
                {tile: str(root / tile) for tile in fa.TILES}))
            report = Path(td) / 'report.json'
            self.assertEqual(quiet_main(['--manifest', str(manifest),
                                         '--json', str(report)]), 0)
            self.assertTrue(json.loads(report.read_text())['pass'])
            args = ['--json', str(report)]
            for tile in fa.TILES:
                args += ['--run', f'{tile}={root / tile}']
            self.assertEqual(quiet_main(args), 0)

    def test_duplicate_run_mapping_is_a_usage_error(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / 'run1'
            fa._make_good_root(root)
            rc = quiet_main(['--run', f'media={root / "media"}',
                             '--run', f'media={root / "media"}',
                             '--json', str(Path(td) / 'report.json')])
            self.assertEqual(rc, 2)


class ArtifactParserTest(unittest.TestCase):
    def test_ppm_raster_may_start_with_whitespace(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'frame.ppm'
            width, height = 2, 1
            rgb = b'\x20\x30\x40\xaa\xbb\xcc'
            path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + rgb)
            parsed = fow.read_ppm(path)
            self.assertIsNotNone(parsed)
            self.assertEqual(parsed, (width, height, rgb))

    def test_ppm_header_comments_are_allowed(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'frame.ppm'
            rgb = b'\x01\x02\x03\x04\x05\x06'
            path.write_bytes(b'P6\n# a comment\n2 1\n255\n' + rgb)
            self.assertEqual(fow.read_ppm(path), (2, 1, rgb))

    def test_echoed_grep_is_not_an_app_log_block(self):
        console = (
            "/ # chroot /mnt/root /bin/sh -c 'echo SIX_LOG_media; "
            "/bin/busybox grep -aE \"NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#\" "
            "/tmp/media.log; echo SIX_LOG_END_media'\n")
        self.assertEqual(fa._app_log_block(console, 'media'), '')

    def test_count_nonblack_region_and_early_stop(self):
        width, height = 4, 2
        rgb = (b'\x00\x00\x00' * width + b'\x10\x20\x30' * width) * 1
        # Row 0 is black, row 1 is non-black.
        rgb = (b'\x00\x00\x00' * width) + (b'\x10\x20\x30' * width)
        self.assertEqual(fa.count_nonblack(rgb, width, height), width)
        self.assertEqual(fa.count_nonblack(rgb, width, height, 0, 2, 1, 2), 2)
        self.assertEqual(fa.count_nonblack(rgb, width, height, 0, 2, 0, 1), 0)
        self.assertEqual(fa.count_nonblack(rgb, width, height, 0, 2, 0, 2,
                                           stop_at=1), 1)


if __name__ == '__main__':
    unittest.main()
