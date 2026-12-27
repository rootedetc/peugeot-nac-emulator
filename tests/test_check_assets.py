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


class TestDoctor(unittest.TestCase):
    def test_doctor_qemu_requires_gal2d_marker_on_real_sized_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'\x7fELF' + b'\0' * 1_000_000)
            qemu.chmod(0o755)
            result = check_assets.doctor_qemu({'NAC_QEMU': str(qemu), 'HOME': tmp})
            self.assertFalse(result['ok'])
            self.assertIn('nac-gal2d', result['detail'])
            self.assertIn('build_qemu_native.sh', result['hint'])

    def test_doctor_qemu_accepts_stub_and_gal2d_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            qemu = Path(tmp) / 'qemu-system-arm'
            qemu.write_bytes(b'stub-qemu')
            qemu.chmod(0o755)
            stub = check_assets.doctor_qemu({'NAC_VUC_QEMU': str(qemu), 'HOME': tmp})
            self.assertTrue(stub['ok'])
            qemu.write_bytes(b'xxnac-gal2dxx' + b'\0' * 1_000_000)
            qemu.chmod(0o755)
            real = check_assets.doctor_qemu({'NAC_QEMU': str(qemu), 'HOME': tmp})
            self.assertTrue(real['ok'])
            self.assertTrue(real['gal2d'])

    def test_doctor_owner_map_skips_when_absent_and_fails_closed(self):
        skipped = check_assets.doctor_owner_map({'HOME': '/no/such/nac-home'})
        self.assertTrue(skipped['ok'])
        self.assertTrue(skipped['skipped'])
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'map.ext4'
            image.write_bytes(b'not-an-ext4-image')
            bad = check_assets.doctor_owner_map({
                'HOME': tmp, 'NAC_NAV_MAP_IMG': str(image)})
            self.assertFalse(bad['ok'])
            self.assertFalse(bad['skipped'])
            self.assertTrue(bad['hint'])

    def test_doctor_audio_macos_loads_shared_cache_framework(self):
        if os.uname().sysname != 'Darwin':
            self.skipTest('macOS AudioToolbox check')
        result = check_assets.doctor_audio()
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['player'], 'CoreAudio')
        self.assertIn('AudioToolbox', result['detail'])

    def test_doctor_cli_prints_honesty_invariants(self):
        fake = {
            'ok': True, 'path': '/tmp/qemu', 'detail': 'nac-gal2d present',
            'hint': None, 'gal2d': True,
        }
        skip_map = {
            'ok': True, 'optional': True, 'skipped': True, 'path': None,
            'detail': 'no owner map image supplied', 'hint': None,
        }
        with mock.patch.object(check_assets, 'doctor_qemu', return_value=fake), \
                mock.patch.object(check_assets, 'doctor_zig', return_value=fake), \
                mock.patch.object(check_assets, 'doctor_rootfs', return_value=fake), \
                mock.patch.object(check_assets, 'doctor_whd', return_value=fake), \
                mock.patch.object(check_assets, 'doctor_audio', return_value=fake), \
                mock.patch.object(check_assets, 'doctor_owner_map',
                                  return_value=skip_map), \
                mock.patch('sys.argv', ['check_assets.py', '--doctor']):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = check_assets.main()
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn('DOCTOR OK', text)
        self.assertIn('qemu-9patch-gal2d', text)
        self.assertIn('owner-map-ext4', text)
        self.assertIn('SKIP', text)
        self.assertIn('vehicle_tested=false', text)
        self.assertIn('installable=false', text)
        self.assertIn('installability_verified=false', text)

    def test_doctor_rootfs_hint_names_the_boot_image_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'worktree'
            home = Path(tmp) / 'home'
            root.mkdir()
            home.mkdir()
            env = {'HOME': str(home)}
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.object(check_assets, 'FW',
                                      root / 'firmware/w4-44.07.33.32'), \
                    mock.patch.dict(os.environ, env, clear=False):
                os.environ.pop('NAC_ASSETS', None)
                result = check_assets.doctor_rootfs(env)
            self.assertFalse(result['ok'])
            self.assertIn(
                'firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img',
                result['detail'])
            self.assertIn(
                'firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img',
                result['hint'])
            self.assertTrue(result['tried'])
            self.assertTrue(any(
                path.endswith(
                    'firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img')
                for path in result['tried']))

    def test_doctor_falls_back_to_owner_checkout_when_worktree_has_no_firmware(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'worktree'
            home = Path(tmp) / 'home'
            owner = home / 'Documents' / 'peugeot'
            rel = Path('firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img')
            (owner / rel).parent.mkdir(parents=True)
            (owner / rel).write_bytes(b'rootfs')
            zig_rel = Path('tools/zig/zig')
            (owner / zig_rel).parent.mkdir(parents=True)
            (owner / zig_rel).write_text('#!/bin/sh\necho 0.14.1\n')
            (owner / zig_rel).chmod(0o755)
            root.mkdir()
            env = {'HOME': str(home)}
            with mock.patch.object(check_assets, 'ROOT', root), \
                    mock.patch.object(check_assets, 'ZIG', root / zig_rel), \
                    mock.patch.object(check_assets, 'FW',
                                      root / 'firmware/w4-44.07.33.32'):
                found, tried = check_assets.doctor_resolve(root / rel, env)
                self.assertEqual(found, owner / rel)
                self.assertIn(root / rel, tried)
                self.assertIn(owner / rel, tried)
                zig = check_assets.doctor_zig(env)
                self.assertEqual(zig['path'], str(owner / zig_rel))

    def test_doctor_explicit_nac_assets_does_not_borrow_owner_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'worktree'
            home = Path(tmp) / 'home'
            assets = Path(tmp) / 'assets'
            owner = home / 'Documents' / 'peugeot'
            rel = Path('firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img')
            (owner / rel).parent.mkdir(parents=True)
            (owner / rel).write_bytes(b'owner')
            assets.mkdir()
            root.mkdir()
            env = {'HOME': str(home), 'NAC_ASSETS': str(assets)}
            with mock.patch.object(check_assets, 'ROOT', root):
                found, tried = check_assets.doctor_resolve(root / rel, env)
            self.assertEqual(found, root / rel)
            self.assertIn(assets / rel, tried)
            self.assertNotIn(owner / rel, tried)

    def test_doctor_cli_prints_rootfs_path_and_tried_on_miss(self):
        bad = {
            'ok': False, 'path': None,
            'detail': 'rootfs-sd.img missing under firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img',
            'hint': 'restore firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img from the boot bundle, or set NAC_ASSETS to the checkout that holds it',
            'tried': [
                '/tmp/worktree/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img',
            ],
        }
        good = {
            'ok': True, 'path': '/tmp/ok', 'detail': 'ok', 'hint': None,
        }
        skip_map = {
            'ok': True, 'skipped': True, 'path': None,
            'detail': 'no owner map image supplied', 'hint': None,
        }
        with mock.patch.object(check_assets, 'doctor_qemu', return_value=good), \
                mock.patch.object(check_assets, 'doctor_zig', return_value=good), \
                mock.patch.object(check_assets, 'doctor_rootfs', return_value=bad), \
                mock.patch.object(check_assets, 'doctor_whd', return_value=good), \
                mock.patch.object(check_assets, 'doctor_audio', return_value=good), \
                mock.patch.object(check_assets, 'doctor_owner_map',
                                  return_value=skip_map), \
                mock.patch('sys.argv', ['check_assets.py', '--doctor']):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = check_assets.main()
        text = out.getvalue()
        self.assertEqual(code, 1)
        self.assertIn('firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img', text)
        self.assertIn('tried:', text)
        self.assertIn('DOCTOR host=', text)

    def test_doctor_cli_fails_closed_on_required_check(self):
        bad = {
            'ok': False, 'path': None, 'detail': 'missing',
            'hint': 'install it',
        }
        good = {
            'ok': True, 'path': '/tmp/ok', 'detail': 'ok', 'hint': None,
        }
        skip_map = {
            'ok': True, 'skipped': True, 'path': None,
            'detail': 'no owner map image supplied', 'hint': None,
        }
        with mock.patch.object(check_assets, 'doctor_qemu', return_value=bad), \
                mock.patch.object(check_assets, 'doctor_zig', return_value=good), \
                mock.patch.object(check_assets, 'doctor_rootfs', return_value=good), \
                mock.patch.object(check_assets, 'doctor_whd', return_value=good), \
                mock.patch.object(check_assets, 'doctor_audio', return_value=good), \
                mock.patch.object(check_assets, 'doctor_owner_map',
                                  return_value=skip_map), \
                mock.patch('sys.argv', ['check_assets.py', '--doctor']):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = check_assets.main()
        self.assertEqual(code, 1)
        self.assertIn('DOCTOR FAIL', out.getvalue())
        self.assertIn('hint: install it', out.getvalue())


if __name__ == '__main__':
    unittest.main()
