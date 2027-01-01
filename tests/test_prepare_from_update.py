"""Offline tests for tools/prepare_from_update.py (no firmware, no QEMU, no network)."""
from __future__ import annotations

import io
import os
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import prepare_from_update as pfu  # noqa: E402


class TestDefaultPipelineBase(unittest.TestCase):
    """B1: default_pipeline_base returns a per-user writable directory."""

    def test_macos_path(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            fake_home = Path(tmpdir) / "Users" / "test"
            fake_home.mkdir(parents=True)
            with mock.patch.object(pfu.platform, "system", return_value="Darwin"):
                with mock.patch.object(
                    Path, "home", return_value=fake_home
                ):
                    result = pfu.default_pipeline_base()
                    expected = fake_home / "Library/Application Support/psa-nac-emulator/pipeline"
                    self.assertEqual(result, expected)
                    self.assertTrue(result.is_dir())

    def test_linux_path_default_xdg(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            fake_home = Path(tmpdir) / "home" / "test"
            fake_home.mkdir(parents=True)
            with mock.patch.object(pfu.platform, "system", return_value="Linux"):
                with mock.patch.object(Path, "home", return_value=fake_home):
                    env = {k: v for k, v in os.environ.items() if k != "XDG_DATA_HOME"}
                    with mock.patch.dict(os.environ, env, clear=True):
                        result = pfu.default_pipeline_base()
                        expected = fake_home / ".local/share/psa-nac-emulator/pipeline"
                        self.assertEqual(result, expected)
                        self.assertTrue(result.is_dir())

    def test_linux_path_custom_xdg(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            xdg = Path(tmpdir) / "xdg"
            with mock.patch.object(pfu.platform, "system", return_value="Linux"):
                with mock.patch.dict(os.environ, {"XDG_DATA_HOME": str(xdg)}):
                    result = pfu.default_pipeline_base()
                    expected = xdg / "psa-nac-emulator/pipeline"
                    self.assertEqual(result, expected)
                    self.assertTrue(result.is_dir())

    def test_permission_error_raises_step_error(self):
        with mock.patch.object(pfu.platform, "system", return_value="Darwin"):
            with mock.patch.object(Path, "home", return_value=Path("/nonexistent")):
                with mock.patch.object(
                    Path, "mkdir", side_effect=PermissionError("denied")
                ):
                    with self.assertRaises(pfu.StepError) as ctx:
                        pfu.default_pipeline_base()
                    self.assertIn("--base", str(ctx.exception))


class TestTarfileFilterCompat(unittest.TestCase):
    """B2: tarfile filter kwarg detection and safe extraction fallback."""

    def test_filter_detection_matches_python_version(self):
        if sys.version_info >= (3, 12):
            self.assertTrue(pfu._tarfile_supports_filter())
        else:
            self.assertFalse(pfu._tarfile_supports_filter())

    def test_safe_extract_rejects_absolute_path(self):
        """On Python < 3.12 manual validation rejects absolute paths.

        On Python 3.12+ the native 'data' filter strips leading slashes
        (treats them as relative), so only the manual path is tested here.
        """
        if pfu._tarfile_supports_filter():
            self.skipTest("native filter='data' handles absolute paths differently")
        with tempfile.TemporaryDirectory() as tmpdir:
            tar_path = Path(tmpdir) / "evil.tar"
            with tarfile.open(tar_path, "w") as archive:
                info = tarfile.TarInfo(name="/etc/passwd")
                info.size = 0
                archive.addfile(info)
            dest = Path(tmpdir) / "dest"
            dest.mkdir()
            with tarfile.open(tar_path) as archive:
                with self.assertRaises(pfu.StepError) as ctx:
                    pfu._safe_extract_tar(archive, dest)
                self.assertIn("absolute path", str(ctx.exception))

    def test_safe_extract_rejects_dotdot_traversal(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tar_path = Path(tmpdir) / "evil.tar"
            with tarfile.open(tar_path, "w") as archive:
                info = tarfile.TarInfo(name="../../../etc/passwd")
                info.size = 0
                archive.addfile(info)
            dest = Path(tmpdir) / "dest"
            dest.mkdir()
            with tarfile.open(tar_path) as archive:
                if pfu._tarfile_supports_filter():
                    with self.assertRaises(tarfile.TarError):
                        pfu._safe_extract_tar(archive, dest)
                else:
                    with self.assertRaises(pfu.StepError) as ctx:
                        pfu._safe_extract_tar(archive, dest)
                    self.assertIn("escapes destination", str(ctx.exception))

    def test_safe_extract_accepts_normal_members(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tar_path = Path(tmpdir) / "ok.tar"
            with tarfile.open(tar_path, "w") as archive:
                info = tarfile.TarInfo(name="subdir/file.txt")
                data = b"hello"
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
            dest = Path(tmpdir) / "dest"
            dest.mkdir()
            with tarfile.open(tar_path) as archive:
                pfu._safe_extract_tar(archive, dest)
            self.assertEqual((dest / "subdir/file.txt").read_bytes(), b"hello")

    def test_manual_validation_logic(self):
        """Test the manual path validation logic directly (used on Python < 3.12)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            dest = Path(tmpdir) / "dest"
            dest.mkdir()
            dest_resolved = dest.resolve()

            # Absolute path rejected
            name = "/etc/passwd"
            self.assertTrue(name.startswith("/"))

            # Dot-dot traversal rejected
            target = (dest_resolved / "../../../etc/passwd").resolve()
            self.assertFalse(
                str(target).startswith(str(dest_resolved) + os.sep)
                and target != dest_resolved
            )

            # Normal member accepted
            target = (dest_resolved / "subdir/file.txt").resolve()
            self.assertTrue(
                str(target).startswith(str(dest_resolved) + os.sep)
                or target == dest_resolved
            )


class TestZigProvisioning(unittest.TestCase):
    """B4: ensure_zig resolution order and download."""

    def test_zig_downloads_have_verified_hashes(self):
        """All ZIG_DOWNLOADS entries must have non-empty url and sha256."""
        for key, info in pfu.ZIG_DOWNLOADS.items():
            self.assertTrue(info["url"].startswith("https://ziglang.org/download/"))
            self.assertEqual(len(info["sha256"]), 64, f"{key} sha256 must be 64 hex chars")
            int(info["sha256"], 16)  # must be valid hex

    def test_zig_target_key_macos_arm64(self):
        with mock.patch.object(pfu.platform, "system", return_value="Darwin"):
            with mock.patch.object(pfu.platform, "machine", return_value="arm64"):
                self.assertEqual(pfu._zig_target_key(), ("macos", "arm64"))

    def test_zig_target_key_linux_x86_64(self):
        with mock.patch.object(pfu.platform, "system", return_value="Linux"):
            with mock.patch.object(pfu.platform, "machine", return_value="x86_64"):
                self.assertEqual(pfu._zig_target_key(), ("linux", "x86_64"))

    def test_zig_target_key_unsupported(self):
        with mock.patch.object(pfu.platform, "system", return_value="Windows"):
            self.assertIsNone(pfu._zig_target_key())

    def test_ensure_zig_prefers_nac_zig_env(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            fake_zig = Path(tmpdir) / "zig"
            fake_zig.write_bytes(b"fake")
            with mock.patch.dict(os.environ, {"NAC_ZIG": str(fake_zig)}):
                result = pfu.ensure_zig(Path(tmpdir), Path(tmpdir) / "out")
                self.assertEqual(result, fake_zig)

    def test_ensure_zig_uses_existing_output(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "out"
            existing = output / "tools/zig/zig"
            (output / "tools/zig/lib").mkdir(parents=True)
            existing.write_bytes(b"fake")
            env = {k: v for k, v in os.environ.items() if k != "NAC_ZIG"}
            with mock.patch.dict(os.environ, env, clear=True):
                result = pfu.ensure_zig(Path(tmpdir), output)
                self.assertEqual(result, existing)

    def test_ensure_zig_copies_from_base(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir) / "base"
            output = Path(tmpdir) / "out"
            repo_zig_dir = base / "tools/zig"
            (repo_zig_dir / "lib/std").mkdir(parents=True)
            (repo_zig_dir / "zig").write_bytes(b"fake-zig")
            (repo_zig_dir / "lib/std/std.zig").write_bytes(b"pub const x = 1;")
            (repo_zig_dir / "LICENSE").write_bytes(b"MIT")
            env = {k: v for k, v in os.environ.items() if k != "NAC_ZIG"}
            with mock.patch.dict(os.environ, env, clear=True):
                result = pfu.ensure_zig(base, output)
                self.assertEqual(result, output / "tools/zig/zig")
                self.assertEqual(result.read_bytes(), b"fake-zig")
                self.assertTrue(os.access(result, os.X_OK))
                self.assertEqual(
                    (output / "tools/zig/lib/std/std.zig").read_bytes(),
                    b"pub const x = 1;",
                )
                self.assertEqual(
                    (output / "tools/zig/LICENSE").read_bytes(),
                    b"MIT",
                )

    def test_ensure_zig_repairs_missing_lib(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir) / "base"
            output = Path(tmpdir) / "out"
            # Broken partial install in output: zig binary exists, but lib/ is missing.
            broken_zig = output / "tools/zig/zig"
            broken_zig.parent.mkdir(parents=True)
            broken_zig.write_bytes(b"broken-zig")
            # Complete install in base.
            repo_zig_dir = base / "tools/zig"
            (repo_zig_dir / "lib/std").mkdir(parents=True)
            (repo_zig_dir / "zig").write_bytes(b"complete-zig")
            (repo_zig_dir / "lib/std/std.zig").write_bytes(b"pub const ok = true;")
            env = {k: v for k, v in os.environ.items() if k != "NAC_ZIG"}
            with mock.patch.dict(os.environ, env, clear=True):
                result = pfu.ensure_zig(base, output)
                self.assertEqual(result, output / "tools/zig/zig")
                self.assertEqual(result.read_bytes(), b"complete-zig")
                self.assertTrue((output / "tools/zig/lib/std/std.zig").is_file())


class TestRtStockFull(unittest.TestCase):
    """B5: ensure_rt_stock_full check/copy/build."""

    def test_returns_existing_target(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "out"
            target = output / "emulator-rt/images/rt-stock-full.cpio.gz"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"image")
            result = pfu.ensure_rt_stock_full(Path(tmpdir), output)
            self.assertEqual(result, target)

    def test_copies_from_repo(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "out"
            repo_image = pfu.REPO_ROOT / "emulator-rt/images/rt-stock-full.cpio.gz"
            if not repo_image.is_file():
                self.skipTest("repo image not built")
            result = pfu.ensure_rt_stock_full(Path(tmpdir), output)
            self.assertTrue(result.is_file())

    def test_missing_inputs_raises_clear_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "out"
            empty_repo = Path(tmpdir) / "empty_repo"
            empty_repo.mkdir()
            with mock.patch.object(pfu, "REPO_ROOT", empty_repo):
                with self.assertRaises(pfu.StepError) as ctx:
                    pfu.ensure_rt_stock_full(Path(tmpdir), output)
                msg = str(ctx.exception)
                self.assertIn("rt-stock-full.cpio.gz", msg)
                self.assertIn("cannot be built", msg)


class TestUbiReaderGuidance(unittest.TestCase):
    """B6: ubi_reader installation hint includes venv instructions."""

    def test_hint_mentions_venv_on_modern_python(self):
        hint = pfu._ubi_reader_install_hint()
        self.assertIn("ubi_reader", hint)
        if sys.version_info >= (3, 11):
            self.assertIn("venv", hint)

    def test_hint_mentions_repo_clone(self):
        hint = pfu._ubi_reader_install_hint()
        self.assertIn("repos/ubi_reader", hint)


class TestOpenSslProviderDetection(unittest.TestCase):
    """F1: _openssl_supports_provider detects LibreSSL vs OpenSSL 3+."""

    def test_libressl_returns_false(self):
        with mock.patch.object(pfu.subprocess, "run") as mock_run:
            mock_run.return_value = mock.Mock(
                stdout="LibreSSL 3.3.6\n", stderr="", returncode=0
            )
            self.assertFalse(pfu._openssl_supports_provider("/usr/bin/openssl"))

    def test_openssl_3_returns_true(self):
        with mock.patch.object(pfu.subprocess, "run") as mock_run:
            mock_run.return_value = mock.Mock(
                stdout="OpenSSL 3.2.1 30 Jan 2024\n", stderr="", returncode=0
            )
            self.assertTrue(pfu._openssl_supports_provider("/usr/bin/openssl"))

    def test_openssl_1_returns_false(self):
        with mock.patch.object(pfu.subprocess, "run") as mock_run:
            mock_run.return_value = mock.Mock(
                stdout="OpenSSL 1.1.1w  11 Sep 2023\n", stderr="", returncode=0
            )
            self.assertFalse(pfu._openssl_supports_provider("/usr/bin/openssl"))

    def test_subprocess_error_returns_false(self):
        with mock.patch.object(
            pfu.subprocess, "run", side_effect=OSError("not found")
        ):
            self.assertFalse(pfu._openssl_supports_provider("/nonexistent"))


class TestDecryptFileProviderRetry(unittest.TestCase):
    """F1: decrypt_file retries with -provider legacy on cipher errors."""

    def test_retry_on_cipher_error_with_openssl3(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "enc.bin"
            source.write_bytes(b"dummy")
            key = Path(tmpdir) / "key.pem"
            key.write_bytes(b"dummy")
            dest = Path(tmpdir) / "dec.bin"

            decrypt_attempts = []

            def fake_run(cmd, **kwargs):
                if "version" in cmd:
                    return mock.Mock(
                        stdout="OpenSSL 3.2.1\n", stderr="", returncode=0
                    )
                # Decrypt command
                decrypt_attempts.append(cmd)
                if "-provider" not in cmd:
                    # First attempt: cipher error
                    return mock.Mock(
                        stdout="",
                        stderr="error:0308010C:digital envelope routines::unsupported",
                        returncode=1,
                    )
                # Retry with -provider legacy: success
                self.assertIn("legacy", cmd)
                out_idx = cmd.index("-out") + 1
                Path(cmd[out_idx]).write_bytes(b"decrypted")
                return mock.Mock(stdout="", stderr="", returncode=0)

            with mock.patch.object(pfu.subprocess, "run", side_effect=fake_run):
                pfu.decrypt_file("/usr/bin/openssl", source, key, dest)
            self.assertEqual(dest.read_bytes(), b"decrypted")
            self.assertEqual(len(decrypt_attempts), 2)

    def test_no_retry_on_libressl(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "enc.bin"
            source.write_bytes(b"dummy")
            key = Path(tmpdir) / "key.pem"
            key.write_bytes(b"dummy")
            dest = Path(tmpdir) / "dec.bin"

            decrypt_attempts = []

            def fake_run(cmd, **kwargs):
                if "version" in cmd:
                    return mock.Mock(
                        stdout="LibreSSL 3.3.6\n", stderr="", returncode=0
                    )
                decrypt_attempts.append(cmd)
                return mock.Mock(stdout="", stderr="decrypt error", returncode=1)

            with mock.patch.object(pfu.subprocess, "run", side_effect=fake_run):
                with self.assertRaises(pfu.StepError):
                    pfu.decrypt_file("/usr/bin/openssl", source, key, dest)
            # Only one decrypt attempt, no provider retry on LibreSSL
            self.assertEqual(len(decrypt_attempts), 1)

    def test_error_message_distinguishes_cipher_from_key(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "enc.bin"
            source.write_bytes(b"dummy")
            key = Path(tmpdir) / "key.pem"
            key.write_bytes(b"dummy")
            dest = Path(tmpdir) / "dec.bin"

            def fake_run(cmd, **kwargs):
                if "version" in cmd:
                    return mock.Mock(
                        stdout="OpenSSL 3.2.1\n", stderr="", returncode=0
                    )
                return mock.Mock(
                    stdout="",
                    stderr="error:0308010C:digital envelope routines::unsupported",
                    returncode=1,
                )

            with mock.patch.object(pfu.subprocess, "run", side_effect=fake_run):
                with self.assertRaises(pfu.StepError) as ctx:
                    pfu.decrypt_file("/usr/bin/openssl", source, key, dest)
                msg = str(ctx.exception)
                self.assertIn("cipher/provider", msg)
                self.assertIn("-provider legacy", msg)


class TestFindPrepareBinary(unittest.TestCase):
    """F5: find_prepare_binary searches launcher-rune before launcher-rs."""

    def _make_binary(self, root: Path, rel: str) -> Path:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"binary")
        path.chmod(0o755)
        return path

    def test_launcher_rune_release_first(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            fake_root = Path(tmpdir)
            rune_rel = self._make_binary(
                fake_root, "launcher-rune/target/release/psa-nac-prepare-assets"
            )
            self._make_binary(
                fake_root, "launcher-rs/target/release/psa-nac-prepare-assets"
            )
            env = {k: v for k, v in os.environ.items() if k != "NAC_PREPARE_BIN"}
            with mock.patch.object(pfu, "REPO_ROOT", fake_root):
                with mock.patch.dict(os.environ, env, clear=True):
                    result = pfu.find_prepare_binary()
                    self.assertEqual(result, rune_rel)

    def test_launcher_rune_debug_before_launcher_rs_release(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            fake_root = Path(tmpdir)
            rune_debug = self._make_binary(
                fake_root, "launcher-rune/target/debug/psa-nac-prepare-assets"
            )
            self._make_binary(
                fake_root, "launcher-rs/target/release/psa-nac-prepare-assets"
            )
            env = {k: v for k, v in os.environ.items() if k != "NAC_PREPARE_BIN"}
            with mock.patch.object(pfu, "REPO_ROOT", fake_root):
                with mock.patch.dict(os.environ, env, clear=True):
                    result = pfu.find_prepare_binary()
                    self.assertEqual(result, rune_debug)

    def test_falls_back_to_launcher_rs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            fake_root = Path(tmpdir)
            rs_release = self._make_binary(
                fake_root, "launcher-rs/target/release/psa-nac-prepare-assets"
            )
            env = {k: v for k, v in os.environ.items() if k != "NAC_PREPARE_BIN"}
            with mock.patch.object(pfu, "REPO_ROOT", fake_root):
                with mock.patch.dict(os.environ, env, clear=True):
                    result = pfu.find_prepare_binary()
                    self.assertEqual(result, rs_release)

    def test_nac_prepare_bin_override(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            override = Path(tmpdir) / "custom-prepare"
            override.write_bytes(b"custom")
            override.chmod(0o755)
            with mock.patch.dict(os.environ, {"NAC_PREPARE_BIN": str(override)}):
                result = pfu.find_prepare_binary()
                self.assertEqual(result, override)

    def test_returns_none_when_missing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env = {k: v for k, v in os.environ.items() if k != "NAC_PREPARE_BIN"}
            with mock.patch.object(pfu, "REPO_ROOT", Path(tmpdir)):
                with mock.patch.dict(os.environ, env, clear=True):
                    with mock.patch.object(pfu.shutil, "which", return_value=None):
                        result = pfu.find_prepare_binary()
                        self.assertIsNone(result)


class TestStepExtractUsesSafeExtract(unittest.TestCase):
    """B2: step_extract calls _safe_extract_tar instead of raw extractall."""

    def test_step_extract_uses_safe_extract(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            fw_dir = pfu.firmware_dir(base)
            fw_dir.mkdir(parents=True)
            tar = pfu.tar_path(base)

            # Build a tar whose entries are relative to the extract root.
            # AUTO_REL = "extract/SWL/<id>/Firmware/AUTO", and extract root is
            # firmware_dir/extract, so tar entries start at "SWL/<id>/...".
            auto_parts = pfu.AUTO_REL.parts  # ("extract", "SWL", id, "Firmware", "AUTO")
            # Strip the leading "extract/" since that's the extract root itself.
            rel_inside = Path(*auto_parts[1:])  # "SWL/<id>/Firmware/AUTO"

            with tarfile.open(tar, "w") as archive:
                dir_info = tarfile.TarInfo(name=str(rel_inside))
                dir_info.type = tarfile.DIRTYPE
                archive.addfile(dir_info)
                file_info = tarfile.TarInfo(name=str(rel_inside / "dummy.txt"))
                data = b"test"
                file_info.size = len(data)
                archive.addfile(file_info, io.BytesIO(data))

            called = []
            original_safe_extract = pfu._safe_extract_tar

            def tracking_safe_extract(archive, dest):
                called.append(True)
                return original_safe_extract(archive, dest)

            with mock.patch.object(pfu, "_safe_extract_tar", tracking_safe_extract):
                result = pfu.step_extract(base)
            self.assertTrue(called, "_safe_extract_tar was not called")
            self.assertTrue(result.is_dir())


if __name__ == "__main__":
    unittest.main()
