# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline tests for tools/prepare_from_update.py. No network, no real firmware."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import prepare_from_update as pfu  # noqa: E402


def _write(path: Path, data: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _smime_file(path: Path, payload: bytes = b"plain-payload") -> Path:
    """Create a file that looks S/MIME-enveloped (header only, not real PKCS7)."""
    header = (
        b"MIME-Version: 1.0\n"
        b'Content-Disposition: attachment; filename="smime.p7m"\n'
        b"Content-Type: application/x-pkcs7-mime\n\n"
    )
    return _write(path, header + payload)


def _plain_file(path: Path, payload: bytes = b"\x1f\x8b\x08\x00plain") -> Path:
    return _write(path, payload)


class SmimeDetection(unittest.TestCase):
    def test_detects_smime_header(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = _smime_file(Path(tmp) / "file.nbx")
            self.assertTrue(pfu.is_smime_enveloped(path))

    def test_plain_file_not_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = _plain_file(Path(tmp) / "file.nbx")
            self.assertFalse(pfu.is_smime_enveloped(path))

    def test_missing_file_not_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(pfu.is_smime_enveloped(Path(tmp) / "nope"))

    def test_short_file_not_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = _write(Path(tmp) / "tiny", b"AB")
            self.assertFalse(pfu.is_smime_enveloped(path))


class SplitParts(unittest.TestCase):
    def test_no_parts_returns_base(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = _plain_file(Path(tmp) / "rootfs.fsn")
            parts = pfu.find_split_parts(base)
            self.assertEqual(parts, [base])

    def test_contiguous_parts_ordered(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = _plain_file(Path(tmp) / "rootfs.fsn", b"A")
            _plain_file(Path(tmp) / "rootfs.fsn01", b"B")
            _plain_file(Path(tmp) / "rootfs.fsn02", b"C")
            parts = pfu.find_split_parts(base)
            self.assertEqual([p.name for p in parts],
                             ["rootfs.fsn", "rootfs.fsn01", "rootfs.fsn02"])

    def test_non_contiguous_parts_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = _plain_file(Path(tmp) / "rootfs.fsn", b"A")
            _plain_file(Path(tmp) / "rootfs.fsn01", b"B")
            _plain_file(Path(tmp) / "rootfs.fsn03", b"D")  # gap: no 02
            with self.assertRaises(pfu.StepError) as ctx:
                pfu.find_split_parts(base)
            self.assertIn("non-contiguous", str(ctx.exception))

    def test_unrelated_files_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = _plain_file(Path(tmp) / "rootfs.fsn", b"A")
            _plain_file(Path(tmp) / "other.fsn01", b"X")
            _plain_file(Path(tmp) / "rootfs.fsn.bak", b"Y")
            parts = pfu.find_split_parts(base)
            self.assertEqual(parts, [base])


class KeyFetching(unittest.TestCase):
    def test_fetch_key_rejects_bad_sha(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "wave4.key"
            # Point at a data: URL that yields wrong content.
            with self.assertRaises(pfu.StepError) as ctx:
                pfu.fetch_key(dest, url="data:text/plain,not-a-key")
            self.assertIn("SHA-256 mismatch", str(ctx.exception))

    def test_fetch_key_rejects_non_pem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "wave4.key"
            # Craft content whose sha256 we patch to match, but isn't a PEM.
            data = b"not a pem file"
            digest = hashlib.sha256(data).hexdigest()
            original = pfu.KEY_SHA256
            try:
                pfu.KEY_SHA256 = digest
                with self.assertRaises(pfu.StepError) as ctx:
                    pfu.fetch_key(dest, url="data:text/plain," + data.decode())
                self.assertIn("PEM", str(ctx.exception))
            finally:
                pfu.KEY_SHA256 = original


class DecryptStep(unittest.TestCase):
    def test_missing_auto_tree_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(pfu.StepError) as ctx:
                pfu.step_decrypt(Path(tmp), key=Path(tmp) / "k.key")
            self.assertIn("extract", str(ctx.exception).lower())

    def test_missing_key_file_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            auto = pfu.auto_dir(base)
            auto.mkdir(parents=True)
            with self.assertRaises(pfu.StepError) as ctx:
                pfu.step_decrypt(base, key=base / "missing.key")
            self.assertIn("key file not found", str(ctx.exception))

    def test_marker_skips_already_done(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            auto = pfu.auto_dir(base)
            auto.mkdir(parents=True)
            key = _write(base / "k.key", b"-----BEGIN RSA PRIVATE KEY-----\nfake\n")
            pfu.mark_done(base, "decrypt", "test")
            # Should return early without openssl.
            result = pfu.step_decrypt(base, key=key)
            self.assertEqual(result, auto)


class UnpackStep(unittest.TestCase):
    def test_missing_nand_rootfs_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pfu.auto_dir(base).mkdir(parents=True)
            with self.assertRaises(pfu.StepError) as ctx:
                pfu.step_unpack(base)
            self.assertIn("NAND rootfs not found", str(ctx.exception))

    def test_already_unpacked_skips(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            auto = pfu.auto_dir(base)
            nand = auto / pfu.NAND_ROOTFS_REL
            _plain_file(nand, b"\x31\x18\x10\x06" + b"\x00" * 64)
            rootfs = pfu.rootfs_dir(base)
            _plain_file(rootfs / "bin/busybox", b"busybox")
            result = pfu.step_unpack(base)
            self.assertEqual(result, rootfs)


class PrepareStep(unittest.TestCase):
    def test_missing_helper_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            original = pfu.find_prepare_binary
            try:
                pfu.find_prepare_binary = lambda: None  # type: ignore[assignment]
                with self.assertRaises(pfu.StepError) as ctx:
                    pfu.step_prepare(base, Path(tmp) / "out")
                self.assertIn("helper is missing", str(ctx.exception))
            finally:
                pfu.find_prepare_binary = original  # type: ignore[assignment]


class StatusStep(unittest.TestCase):
    def test_empty_tree_reports_not_done(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            status = pfu.step_status(Path(tmp))
            for name in ("fetch", "extract", "decrypt", "unpack", "prepare"):
                self.assertFalse(status["steps"][name]["done"], name)

    def test_partial_tree_reports_correctly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            auto = pfu.auto_dir(base)
            auto.mkdir(parents=True)
            _smime_file(auto / "1010102/NAC_EU/EMMC/kernel-emmc.nbx")
            _plain_file(auto / "1010110/NAC_B2/OVIP/readwrite-data.tar.gz")
            status = pfu.step_status(base)
            self.assertTrue(status["steps"]["extract"]["done"])
            self.assertFalse(status["steps"]["decrypt"]["done"])
            self.assertEqual(
                status["steps"]["decrypt"]["remaining_encrypted_files"], 1
            )


class CliParsing(unittest.TestCase):
    def test_status_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/prepare_from_update.py"),
                 "status", "--base", tmp, "--json"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertIn("steps", payload)
            self.assertIn("fetch", payload["steps"])

    def test_unknown_command_rejected(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/prepare_from_update.py"), "bogus"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)

    def test_fetch_without_curl_errors_cleanly(self) -> None:
        # With curl hidden from PATH, fetch must fail with a StepError,
        # not a traceback. No network access is attempted.
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["PATH"] = tmp  # empty: no curl, no sh
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/prepare_from_update.py"),
                 "fetch", "--base", tmp],
                capture_output=True, text=True, timeout=15, env=env,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("curl", result.stderr)
            self.assertNotIn("Traceback", result.stderr)


class ConstantsSanity(unittest.TestCase):
    def test_update_id_matches_auto_rel(self) -> None:
        self.assertIn(pfu.UPDATE_ID, str(pfu.AUTO_REL))

    def test_key_url_is_public_github(self) -> None:
        self.assertTrue(pfu.KEY_URL.startswith("https://raw.githubusercontent.com/"))
        self.assertIn("ludwig-v", pfu.KEY_URL)

    def test_update_url_is_official_cdn(self) -> None:
        self.assertIn("cloudfront.net", pfu.UPDATE_URL)
        self.assertIn("44-07-33-32", pfu.UPDATE_URL)

    def test_ubifs_geometry_matches_findings(self) -> None:
        # notes/FINDINGS.md: "rootfs NAND = UBIFS (LEB 253952, minIO 4096)"
        self.assertEqual(pfu.UBIFS_LEB_SIZE, 253952)
        self.assertEqual(pfu.UBIFS_MIN_IO_SIZE, 4096)


if __name__ == "__main__":
    unittest.main()
