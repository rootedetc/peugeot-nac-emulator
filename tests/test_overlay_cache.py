#!/usr/bin/env python3
"""Offline tests for content-addressed packed-overlay caching.

Covers tools/overlay_cache.py itself plus the three heavy builders wired to it:
the GAL-shim overlay, the connectivity mock overlay and the stock persist
overlay.  Every test uses synthetic inputs in a temp directory; no QEMU, no
firmware bytes, no network.

Pinned contract:
  * identical input material -> hit (the producer runs once, output bytes and
    replayed metadata stay identical),
  * any input or env knob change -> a fresh key / rebuild (zero stale cache),
  * HOST_CACHE_DIR receives the cache entries,
  * NAC_BUILD_CACHE=0 bypasses the cache and never creates/touches it.
"""
from __future__ import annotations

import contextlib
import gzip
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_gal_shim_overlay as gal  # noqa: E402
import native_connectivity_mocks as conn  # noqa: E402
import overlay_cache  # noqa: E402
import stock_full_boot as stock  # noqa: E402
import stock_persist_vuc as persist  # noqa: E402

MASK_WITH_WAYLAND = b"swl-manager.service\nwayland.service\n"


def _cpio_gz(files: dict[str, bytes]) -> bytes:
    builder = stock.Builder()
    for name, data in files.items():
        builder.add_file(name, data, 0o644)
    return gzip.compress(builder.finish(), mtime=0)


def _base_env(cache: Path) -> dict[str, str]:
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin:/usr/sbin:/sbin"),
        "HOME": str(cache.parent / "home"),
        "HOST_CACHE_DIR": str(cache),
        "NAC_BUILD_CACHE": "1",
    }
    return env


class OverlayCacheCoreTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.cache = self.tmp / "cache"
        self.out = self.tmp / "out.bin"
        self.calls = 0

    def run_cached(self, material, env_extra=None, producer=None):
        env = _base_env(self.cache)
        env.update(env_extra or {})

        def default_producer():
            self.calls += 1
            return b"payload-%d" % self.calls

        with mock.patch.dict(os.environ, env, clear=True):
            if producer is not None:
                return overlay_cache.cached_bytes(
                    "test-artifact", material, self.out, producer)
            return overlay_cache.cached_bytes(
                "test-artifact", material, self.out, default_producer)

    def test_miss_then_hit_then_invalidation(self):
        first = self.run_cached(["input=one"])
        self.assertEqual(first["result"], "build")
        self.assertEqual(self.calls, 1)
        self.assertEqual(self.out.read_bytes(), b"payload-1")
        self.assertTrue(list(self.cache.iterdir()))

        self.out.unlink()
        second = self.run_cached(["input=one"])
        self.assertEqual(second["result"], "hit")
        self.assertEqual(self.calls, 1, "hit must not re-run the producer")
        self.assertEqual(self.out.read_bytes(), b"payload-1")

        third = self.run_cached(["input=two"])
        self.assertEqual(third["result"], "build")
        self.assertEqual(self.calls, 2, "changed key material must rebuild")
        self.assertEqual(self.out.read_bytes(), b"payload-2")
        self.assertEqual(len(list(self.cache.glob("test-artifact-*"))), 2)

    def test_file_and_tree_fingerprints_change_with_content(self):
        blob = self.tmp / "blob"
        blob.write_bytes(b"one")
        first = overlay_cache.fingerprint_file(blob)
        blob.write_bytes(b"two")
        self.assertNotEqual(first, overlay_cache.fingerprint_file(blob))

        tree = self.tmp / "tree"
        (tree / "sub").mkdir(parents=True)
        (tree / "sub/a").write_bytes(b"a")
        before = overlay_cache.tree_fingerprint(tree)
        (tree / "sub/a").write_bytes(b"b")
        self.assertNotEqual(before, overlay_cache.tree_fingerprint(tree))
        (tree / "sub/extra").write_bytes(b"c")
        self.assertNotEqual(before, overlay_cache.tree_fingerprint(tree))

    def test_bypass_env_always_rebuilds_and_never_creates_cache(self):
        for _ in range(2):
            result = self.run_cached(
                ["input=one"], env_extra={"NAC_BUILD_CACHE": "0"})
            self.assertEqual(result["result"], "bypass")
        self.assertEqual(self.calls, 2, "NAC_BUILD_CACHE=0 must always build")
        self.assertFalse(self.cache.exists(), "bypass writes nothing to cache")

    def test_cached_files_replays_extra_metadata_on_hit(self):
        outputs_dir = self.tmp / "outs"
        spec_calls = {"a": 0, "b": 0}

        def output_spec():
            return {
                "a": {
                    "dest": outputs_dir / "a.bin",
                    "producer": lambda p: (spec_calls.__setitem__(
                        "a", spec_calls["a"] + 1), Path(p).write_bytes(b"AAA")),
                },
                "b": {
                    "dest": outputs_dir / "b.bin",
                    "producer": lambda p: (spec_calls.__setitem__(
                        "b", spec_calls["b"] + 1), Path(p).write_bytes(b"BBB")),
                },
            }

        env = _base_env(self.cache)
        with mock.patch.dict(os.environ, env, clear=True):
            first = overlay_cache.cached_files(
                "pair", ["k=1"], output_spec(),
                extra_fn=lambda: {"markers": ["MARK"]})
            self.assertEqual(first["result"], "build")
            self.assertEqual(first["extra"], {"markers": ["MARK"]})
            (outputs_dir / "a.bin").unlink()
            second = overlay_cache.cached_files(
                "pair", ["k=1"], output_spec(),
                extra_fn=lambda: {"markers": ["MARK"]})
            self.assertEqual(second["result"], "hit")
            self.assertEqual(second["extra"], {"markers": ["MARK"]})
            self.assertEqual(spec_calls, {"a": 1, "b": 1})
            self.assertEqual((outputs_dir / "a.bin").read_bytes(), b"AAA")
            self.assertEqual((outputs_dir / "b.bin").read_bytes(), b"BBB")

    def test_fetch_existing_returns_installed_entry_or_none(self):
        env = _base_env(self.cache)
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertIsNone(overlay_cache.fetch_existing(
                "pre", ["k=1"], {"artifact": {"dest": self.out}}))
            overlay_cache.cached_files(
                "pre", ["k=1"],
                {"artifact": {
                    "dest": self.out,
                    "producer": lambda p: Path(p).write_bytes(b"DATA")}},
                extra_fn=lambda: {"summary": {"members": ["x"]}})
            self.out.unlink()
            hit = overlay_cache.fetch_existing(
                "pre", ["k=1"], {"artifact": {"dest": self.out}})
            self.assertIsNotNone(hit)
            self.assertEqual(hit["result"], "hit")
            self.assertEqual(hit["extra"], {"summary": {"members": ["x"]}})
            self.assertEqual(self.out.read_bytes(), b"DATA")


class GalOverlayCacheTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.cache = self.tmp / "cache"
        self.base = self.tmp / "base.cpio.gz"
        self.base.write_bytes(_cpio_gz({"nac-full/mask.list": MASK_WITH_WAYLAND}))
        self.out = self.tmp / "gal.cpio.gz"
        self.lib = self.tmp / "libGAL.so"
        self.lib.write_bytes(b"fakelib-one")
        self.env = _base_env(self.cache)

    def build(self, out=None, lib=None, env_extra=None):
        env = dict(self.env)
        env.update(env_extra or {})
        with mock.patch.dict(os.environ, env, clear=True):
            with contextlib.redirect_stdout(io.StringIO()):
                return gal.build_overlay_cpio(
                    "stub", self.base, lib or self.lib, out or self.out)

    def test_hit_replays_summary_and_bytes(self):
        first = self.build()
        self.assertEqual(first["cache"], "build")
        payload = self.out.read_bytes()
        self.out.unlink()
        second = self.build()
        self.assertEqual(second["cache"], "hit")
        self.assertEqual(second["bytes"], first["bytes"])
        self.assertEqual(second["members"], first["members"])
        self.assertEqual(second["mask_removed"], first["mask_removed"])
        self.assertEqual(self.out.read_bytes(), payload)

    def test_base_and_env_and_lib_changes_invalidate(self):
        self.assertEqual(self.build()["cache"], "build")
        self.assertEqual(self.build()["cache"], "hit")

        # Env knob change -> fresh key.
        self.assertEqual(
            self.build(env_extra={"NAC_STOCK_HOME_RETRY": "1"})["cache"],
            "build")
        self.assertEqual(
            self.build(env_extra={"NAC_STOCK_HOME_RETRY": "1"})["cache"],
            "hit")

        # Base archive content change -> fresh key.
        self.base.write_bytes(
            _cpio_gz({"nac-full/mask.list": MASK_WITH_WAYLAND + b"# changed\n"}))
        self.assertEqual(self.build()["cache"], "build")

        # Passed-in artifact content change -> fresh key.
        self.lib.write_bytes(b"fakelib-two")
        self.assertEqual(self.build()["cache"], "build")

    def test_input_material_hashes_files_and_env(self):
        assets = self.tmp / "assets"
        guest = assets / "emulator-rt/guest"
        asset = guest / "assets/ui-app-data-resource.tar.gz"
        asset.parent.mkdir(parents=True)
        asset.write_bytes(b"asset-one")
        env = dict(self.env, NAC_ASSETS=str(assets))
        with mock.patch.dict(os.environ, env, clear=True):
            before = gal.input_material(
                "shim", self.base, self.lib, False, None, None, True)
            env_before = list(before)
            with mock.patch.dict(os.environ, {"NAC_STOCK_GAL_LAYER_ALPHA": "1"}):
                after_env = gal.input_material(
                    "shim", self.base, self.lib, False, None, None, True)
            self.assertNotEqual(
                overlay_cache.build_digest("x", env_before)[0],
                overlay_cache.build_digest("x", after_env)[0])
            self.lib.write_bytes(b"fakelib-three")
            after_lib = gal.input_material(
                "shim", self.base, self.lib, False, None, None, True)
            self.assertNotEqual(
                overlay_cache.build_digest("x", env_before)[0],
                overlay_cache.build_digest("x", after_lib)[0])
            asset.write_bytes(b"asset-two")
            after_asset = gal.input_material(
                "shim", self.base, self.lib, False, None, None, True)
            self.assertNotEqual(
                overlay_cache.build_digest("x", env_before)[0],
                overlay_cache.build_digest("x", after_asset)[0])

    def test_bypass_env_rebuilds_and_creates_no_cache(self):
        first = self.build(env_extra={"NAC_BUILD_CACHE": "0"})
        second = self.build(env_extra={"NAC_BUILD_CACHE": "0"})
        self.assertEqual(first["cache"], "bypass")
        self.assertEqual(second["cache"], "bypass")
        self.assertFalse(self.cache.exists())


class ConnectivityOverlayCacheTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.cache = self.tmp / "cache"
        self.base = self.tmp / "base.cpio.gz"
        self.base.write_bytes(_cpio_gz({"nac-full/mask.list": MASK_WITH_WAYLAND}))
        self.phone = self.tmp / "libNacPhoneMock.so"
        self.wifi = self.tmp / "libNacWifiMock.so"
        self.phone.write_bytes(b"PHONE-1")
        self.wifi.write_bytes(b"WIFI-1")
        self.out = self.tmp / "connectivity.cpio.gz"
        self.env = _base_env(self.cache)

    def run_main(self, out=None, env_extra=None, base=None,
                 phone=None, wifi=None):
        env = dict(self.env)
        env.update(env_extra or {})
        argv = [
            "--overlay-out", str(out or self.out),
            "--phone-so", str(phone or self.phone),
            "--wifi-so", str(wifi or self.wifi),
            "--no-build",
            "--base-initrd", str(base or self.base),
        ]
        with mock.patch.dict(os.environ, env, clear=True):
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                rc = conn.main(argv)
        self.assertEqual(rc, 0)
        return stdout.getvalue()

    def test_hit_then_input_and_env_invalidation(self):
        first = self.run_main()
        self.assertIn("result=build", first)
        payload = self.out.read_bytes()
        second = self.run_main()
        self.assertIn("result=hit", second)
        self.assertEqual(self.out.read_bytes(), payload)

        # Env knob changes the generated EnvironmentFile -> new key.
        third = self.run_main(env_extra={"NAC_STOCK_PHONE_MOCK_NAME": "Changed"})
        self.assertIn("result=build", third)

        # Helper binary bytes change -> new key.
        self.phone.write_bytes(b"PHONE-2")
        fourth = self.run_main(env_extra={"NAC_STOCK_PHONE_MOCK_NAME": "Changed"})
        self.assertIn("result=build", fourth)

        # Base-initrd mask content change -> new key.
        other_base = self.tmp / "base2.cpio.gz"
        other_base.write_bytes(_cpio_gz({
            "nac-full/mask.list": MASK_WITH_WAYLAND + b"connman.service\n"}))
        fifth = self.run_main(base=other_base,
                              env_extra={"NAC_STOCK_PHONE_MOCK_NAME": "Changed"})
        self.assertIn("result=build", fifth)

    def test_bt_hci_env_invalidates_mask_generation(self):
        self.run_main()
        out = self.run_main(env_extra={"NAC_NATIVE_BT_HCI": "1"})
        self.assertIn("result=build", out)

    def test_bypass_env_creates_no_cache_dir(self):
        first = self.run_main(env_extra={"NAC_BUILD_CACHE": "0"})
        second = self.run_main(env_extra={"NAC_BUILD_CACHE": "0"})
        self.assertNotIn("NAC_OVERLAY_CACHE", first)
        self.assertNotIn("NAC_OVERLAY_CACHE", second)
        self.assertFalse(self.cache.exists())


class StockPersistOverlayCacheTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.cache = self.tmp / "cache"
        self.ntw = self.tmp / "ntw.ko"
        self.ntw.write_bytes(b"\x7fELF" + b"module-one")
        self.mask = ROOT / "emulator-rt/guest/stock-overlay/mask.list"
        if not (ROOT / "tools/host_e2fsprogs.py").is_file():
            self.skipTest("repo layout missing host_e2fsprogs")
        self.env = _base_env(self.cache)
        from host_e2fsprogs import find_e2fs_tool
        if not (find_e2fs_tool("mkfs.ext4") or find_e2fs_tool("mke2fs")):
            self.skipTest("mkfs.ext4/mke2fs required to stage persist image")

    def stage(self, name, env_extra=None, ntw=None, mask=None,
              label=persist.PERSIST_FS_LABEL, size_mib=1):
        out = self.tmp / name
        env = dict(self.env)
        env.update(env_extra or {})
        with mock.patch.dict(os.environ, env, clear=True):
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                staged = persist.build_stock_overlay(
                    out, mask or self.mask, ntw or self.ntw,
                    size_mib=size_mib, gal_shim=True, label=label,
                    roots=[], images=[])
        return staged, stdout.getvalue()

    def test_hit_then_module_and_env_invalidation(self):
        first_out = self.tmp / "out1"
        first, log1 = self.stage("out1")
        self.assertIn("result=build", log1)
        self.assertEqual((first_out / "mnt-wt.img").stat().st_size,
                         1024 * 1024)
        cpio1 = (first_out / "vuc-persist.cpio.gz").read_bytes()

        second, log2 = self.stage("out2")
        self.assertIn("result=hit", log2)
        self.assertEqual(
            (self.tmp / "out2/vuc-persist.cpio.gz").read_bytes(), cpio1)
        self.assertEqual((self.tmp / "out2/mnt-wt.img").stat().st_size,
                         1024 * 1024)

        # Module bytes change -> fresh key.
        self.ntw.write_bytes(b"\x7fELF" + b"module-two")
        _, log3 = self.stage("out3")
        self.assertIn("result=build", log3)

        # Label changes the udev rule -> fresh key.
        self.ntw.write_bytes(b"\x7fELF" + b"module-one")
        _, log4 = self.stage("out4", env_extra={"NAC_STOCK_X": "1"})
        self.assertIn("result=hit", log4, "unrelated env must not invalidate")
        _, log_label = self.stage("out5", label="otherlabel")
        self.assertIn("result=build", log_label, "label change must rebuild")
        _, log_size = self.stage("out6", size_mib=2)
        self.assertIn("result=build", log_size, "size change must rebuild")
        self.assertEqual((self.tmp / "out6/mnt-wt.img").stat().st_size,
                         2 * 1024 * 1024)

    def test_bypass_env_creates_no_cache(self):
        _, log1 = self.stage("b1", env_extra={"NAC_BUILD_CACHE": "0"})
        _, log2 = self.stage("b2", env_extra={"NAC_BUILD_CACHE": "0"})
        self.assertNotIn("NAC_OVERLAY_CACHE", log1)
        self.assertNotIn("NAC_OVERLAY_CACHE", log2)
        self.assertFalse(self.cache.exists())
        self.assertTrue((self.tmp / "b1/mnt-wt.img").is_file())
        self.assertTrue((self.tmp / "b2/vuc-persist.cpio.gz").is_file())


class LauncherWiringCacheTests(unittest.TestCase):
    def test_launcher_uses_host_cache_and_unsafe_disposable_drives(self):
        script = (ROOT / "run-native-qemu.sh").read_text()
        self.assertIn("HOST_CACHE_DIR", script)
        self.assertIn("NAC_BUILD_CACHE", script)
        self.assertIn("tools/overlay_cache.py tar-member", script)
        # Disposable snapshot=on drives carry cache=unsafe (ephemeral writes).
        self.assertIn("id=nacroot,format=raw,snapshot=on,cache=unsafe", script)
        self.assertIn("id=nacjukebox,format=raw,snapshot=on,cache=unsafe",
                      script)
        self.assertIn("id=nacvucpersist,format=raw,snapshot=on,cache=unsafe",
                      script)
        hook = (ROOT / "tools/native_vuc_persist_hook.sh").read_text()
        self.assertIn("id=nacvucpersist,format=raw,snapshot=on,cache=unsafe",
                      hook)

    def test_all_three_builders_reference_overlay_cache(self):
        for rel in ("tools/build_gal_shim_overlay.py",
                    "tools/native_connectivity_mocks.py",
                    "tools/stock_persist_vuc.py"):
            self.assertIn("overlay_cache",
                          (ROOT / rel).read_text(), rel)

    def test_launcher_blocks_parse(self):
        for script in (
            ROOT / "run-native-qemu.sh",
            ROOT / "tools/native_vuc_persist_hook.sh",
        ):
            subprocess.run(["sh", "-n", str(script)], check=True)


if __name__ == "__main__":
    unittest.main()
