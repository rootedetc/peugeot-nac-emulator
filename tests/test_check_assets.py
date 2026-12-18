"""Offline tests for tools/check_assets.py (no firmware, no QEMU).

The staged profile backs `tools/fetch_boot_bundle.sh` and `check_host.sh`, so
it must list everything the default launch paths open: the stock lane boots
`emulator/images/board-headless.dtb` (qemu_rt3.run_qemu stock modes, run-real.sh
default), while the diagnostic lane boots `board-rt.dtb`. It must also keep
naming only the minimal bundle, so the optional full-tree assets stay optional.
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

import check_assets  # noqa: E402


def staged_names():
    return [str(path.relative_to(check_assets.ROOT)) for path, _min, _note in check_assets.STAGED]


class TestStagedProfileContents(unittest.TestCase):
    def test_stock_lane_dtb_is_required(self):
        names = staged_names()
        self.assertIn('firmware/w4-44.07.33.32/emulator/images/board-headless.dtb', names)
        self.assertIn('firmware/w4-44.07.33.32/emulator/images/board-rt.dtb', names)

    def test_dtb_minimums_match_the_reviewed_images(self):
        mins = {str(path.relative_to(check_assets.ROOT)): minimum
                for path, minimum, _note in check_assets.STAGED}
        self.assertGreaterEqual(mins['firmware/w4-44.07.33.32/emulator/images/board-headless.dtb'],
                                30 * 1024)
        self.assertGreaterEqual(mins['firmware/w4-44.07.33.32/emulator/images/board-rt.dtb'],
                                30 * 1024)

    def test_minimal_bundle_still_skips_full_tree_assets(self):
        names = staged_names()
        self.assertNotIn('firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root', names)
        for optional in ('ui-gm-wvga', 'ui-pixel-wvga', 'ui-pixel-hd'):
            self.assertFalse([name for name in names if optional in name], optional)


class TestZigProbe(unittest.TestCase):
    def make_zig(self, body, mode=0o755):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / 'zig'
        path.write_text('#!/bin/sh\n' + body)
        path.chmod(mode)
        return path

    def test_accepts_the_pinned_version(self):
        self.assertIsNone(check_assets.zig_problem(self.make_zig("echo 0.14.1\n")))

    def test_missing_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check_assets.zig_problem(Path(tmp) / 'zig'),
                             'not a regular file')

    def test_truncated_binary_without_exec_bit(self):
        self.assertEqual(check_assets.zig_problem(self.make_zig("echo 0.14.1\n", 0o644)),
                         'not executable')

    def test_wrong_version(self):
        self.assertIn('!= 0.14.1',
                      check_assets.zig_problem(self.make_zig("echo 0.13.0\n")))

    def test_failing_binary(self):
        self.assertIn('exited 3',
                      check_assets.zig_problem(self.make_zig("echo 0.14.1\nexit 3\n")))

    def test_wrong_architecture_or_garbage(self):
        self.assertIn('version unknown',
                      check_assets.zig_problem(self.make_zig("exit 0\n")))


class TestMainExitStatus(unittest.TestCase):
    def run_main(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_assets.main()
        return code, out.getvalue()

    def test_missing_staged_asset_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.object(check_assets, 'STAGED',
                                      ((root / 'emulator/images/board-headless.dtb',
                                        30 * 1024, 'stock lane DT'),)), \
                    mock.patch.object(check_assets, 'ZIG', root / 'tools/zig/zig'), \
                    mock.patch.object(check_assets, 'DEBS', root / 'emulator-rt/debs'), \
                    mock.patch('sys.argv', ['check_assets.py', '--staged']):
                code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn('board-headless.dtb', out)
        self.assertIn('MISSING 1 required asset', out)

    def test_present_staged_asset_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dtb = root / 'emulator/images/board-headless.dtb'
            dtb.parent.mkdir(parents=True)
            dtb.write_bytes(b'\xd0\x0d\xfe\xed' + b'\0' * (31 * 1024))
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.object(check_assets, 'STAGED',
                                      ((dtb, 30 * 1024, 'stock lane DT'),)), \
                    mock.patch.object(check_assets, 'ZIG', root / 'tools/zig/zig'), \
                    mock.patch.object(check_assets, 'DEBS', root / 'emulator-rt/debs'), \
                    mock.patch('sys.argv', ['check_assets.py', '--staged']):
                code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn('ASSETS OK', out)


class TestNacAssetsFallback(unittest.TestCase):
    """Isolated worktrees borrow out-of-band assets; their own copy always wins.

    Firmware, images and the Zig toolchain are not in git, so a populated
    checkout stages them once and a secondary worktree points NAC_ASSETS at it
    (the same convention as check_rootfs_image.py and run-native-qemu.sh). The
    fallback must never mask a file the worktree really is missing: a local hit
    wins, and a relative path is only rewritten when the checkout lacks it.
    """

    REL = 'firmware/w4-44.07.33.32/emulator/images/zImage'

    def test_local_copy_wins_over_nac_assets(self):
        with tempfile.TemporaryDirectory() as local, \
                tempfile.TemporaryDirectory() as assets:
            root = Path(local)
            rel = 'firmware/w4-44.07.33.32/emulator/images/zImage'
            for base, body in ((root, b'local'), (Path(assets), b'assets')):
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                (base / rel).write_bytes(body)
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.dict(os.environ, {'NAC_ASSETS': assets}):
                self.assertEqual(check_assets.resolve(root / rel), root / rel)

    def test_worktree_miss_borrows_from_nac_assets(self):
        with tempfile.TemporaryDirectory() as local, \
                tempfile.TemporaryDirectory() as assets:
            root = Path(local)
            (Path(assets) / self.REL).parent.mkdir(parents=True)
            (Path(assets) / self.REL).write_bytes(b'assets')
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.dict(os.environ, {'NAC_ASSETS': assets}):
                self.assertEqual(check_assets.resolve(root / self.REL),
                                 Path(assets) / self.REL)

    def test_nothing_is_borrowed_without_nac_assets(self):
        with tempfile.TemporaryDirectory() as local:
            root = Path(local)
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.dict(os.environ):
                os.environ.pop('NAC_ASSETS', None)
                self.assertEqual(check_assets.resolve(root / self.REL),
                                 root / self.REL)

    def test_paths_outside_the_worktree_are_never_rewritten(self):
        with tempfile.TemporaryDirectory() as outside, \
                tempfile.TemporaryDirectory() as assets:
            path = Path(outside) / 'zImage'
            with mock.patch.dict(os.environ, {'NAC_ASSETS': assets}):
                self.assertEqual(check_assets.resolve(path), path)

    def test_native_error_names_every_candidate(self):
        # A partial NAC_ASSETS tree must not produce an error that only names
        # the worktree path: the reader needs the root that was consulted.
        with tempfile.TemporaryDirectory() as local, \
                tempfile.TemporaryDirectory() as assets:
            root = Path(local)
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.dict(os.environ, {'NAC_ASSETS': assets}):
                message = str(check_assets.native_error(root / self.REL))
            self.assertIn(str(root / self.REL), message)
            self.assertIn(str(Path(assets) / self.REL), message)
            self.assertIn('NAC_ASSETS', message)


if __name__ == '__main__':
    unittest.main()
