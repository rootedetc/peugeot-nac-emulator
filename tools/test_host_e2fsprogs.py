"""Offline tests for Homebrew e2fsprogs lookup (no QEMU, no firmware)."""

import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import host_e2fsprogs as e2fs
import native_nav_map_preflight as pfp
import stock_persist_vuc as spv


def _install(directory, name):
    path = Path(directory) / name
    path.write_text("#!/bin/sh\nexit 0\n")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return str(path)


class HostE2fsprogsTests(unittest.TestCase):
    def test_homebrew_sbin_dirs_are_the_documented_keg_paths(self):
        self.assertEqual(
            e2fs.HOMEBREW_E2FSPROGS_SBIN,
            ("/opt/homebrew/opt/e2fsprogs/sbin",
             "/usr/local/opt/e2fsprogs/sbin"))
        self.assertEqual(
            e2fs.LINUX_E2FSPROGS_SBIN,
            ("/usr/sbin", "/sbin", "/usr/local/sbin"))

    def test_linux_sbin_fallback_finds_tools_when_path_misses(self):
        with tempfile.TemporaryDirectory() as directory:
            installed = _install(directory, "mkfs.ext4")
            with patch.object(e2fs.shutil, "which", return_value=None), \
                    patch.object(e2fs, "HOMEBREW_E2FSPROGS_SBIN", ()), \
                    patch.object(e2fs, "LINUX_E2FSPROGS_SBIN", (directory,)):
                found = e2fs.find_e2fs_tool("mkfs.ext4")
            self.assertEqual(found, installed)

    def test_finds_a_tool_in_an_injected_sbin_dir_when_path_misses(self):
        with tempfile.TemporaryDirectory() as directory:
            installed = _install(directory, "debugfs")
            with patch.object(e2fs.shutil, "which", return_value=None):
                found = e2fs.find_e2fs_tool("debugfs", extra_dirs=[directory])
            self.assertEqual(found, installed)

    def test_missing_tool_stays_absent(self):
        # Isolate PATH, injected dirs, env, AND the keg-only Homebrew sbin
        # fallbacks: a real macOS e2fsprogs install must not make this
        # "absent" assertion succeed by finding the host binary.
        env = {k: v for k, v in os.environ.items()
               if k != "NAC_E2FSPROGS_SBIN"}
        with patch.object(e2fs.shutil, "which", return_value=None), \
                patch.object(e2fs, "HOMEBREW_E2FSPROGS_SBIN", ()), \
                patch.object(e2fs, "LINUX_E2FSPROGS_SBIN", ()), \
                patch.dict(os.environ, env, clear=True):
            self.assertIsNone(
                e2fs.find_e2fs_tool("mkfs.ext4", extra_dirs=["/no/such/sbin"]))

    def test_real_homebrew_mkfs_and_debugfs_are_found_when_installed(self):
        brew_sbin = Path("/opt/homebrew/opt/e2fsprogs/sbin")
        mkfs = brew_sbin / "mkfs.ext4"
        debugfs = brew_sbin / "debugfs"
        if not (mkfs.is_file() and debugfs.is_file()):
            self.skipTest("Homebrew e2fsprogs keg is not installed")
        found_mkfs = e2fs.find_e2fs_tool("mkfs.ext4")
        found_debugfs = e2fs.find_e2fs_tool("debugfs")
        self.assertIsNotNone(found_mkfs)
        self.assertIsNotNone(found_debugfs)
        self.assertTrue(Path(found_mkfs).is_file())
        self.assertTrue(Path(found_debugfs).is_file())
        self.assertTrue(os.access(found_mkfs, os.X_OK))
        self.assertTrue(os.access(found_debugfs, os.X_OK))

    def test_nav_preflight_uses_the_shared_finder(self):
        with tempfile.TemporaryDirectory() as directory:
            installed = _install(directory, "debugfs")
            with patch.object(e2fs.shutil, "which", return_value=None), \
                    patch.dict(os.environ, {"NAC_E2FSPROGS_SBIN": directory},
                               clear=False):
                os.environ.pop("NAC_DEBUGFS", None)
                self.assertEqual(pfp._debugfs_binary(None), installed)

    def test_persist_helper_uses_the_shared_finder(self):
        with tempfile.TemporaryDirectory() as directory:
            installed = _install(directory, "debugfs")
            with patch.object(e2fs.shutil, "which", return_value=None), \
                    patch.dict(os.environ, {"NAC_E2FSPROGS_SBIN": directory},
                               clear=False):
                os.environ.pop("NAC_DEBUGFS", None)
                self.assertEqual(spv.debugfs_binary(), installed)

    def test_explicit_debugfs_never_falls_back(self):
        self.assertIsNone(spv.debugfs_binary("/no/such/debugfs"))
        self.assertEqual(pfp._debugfs_binary("/explicit/debugfs"),
                         "/explicit/debugfs")


if __name__ == "__main__":
    unittest.main()
