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

    def test_finds_a_tool_in_an_injected_sbin_dir_when_path_misses(self):
        with tempfile.TemporaryDirectory() as directory:
            installed = _install(directory, "debugfs")
            with patch.object(e2fs.shutil, "which", return_value=None):
                found = e2fs.find_e2fs_tool("debugfs", extra_dirs=[directory])
            self.assertEqual(found, installed)

    def test_missing_tool_stays_absent(self):
        with patch.object(e2fs.shutil, "which", return_value=None):
            self.assertIsNone(
                e2fs.find_e2fs_tool("mkfs.ext4", extra_dirs=["/no/such/sbin"]))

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
