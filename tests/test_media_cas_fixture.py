#!/usr/bin/env python3
"""Offline tests for the Media CAS fixture (media mock contract, 2026-12-07).

Pins the data-only fixture contract in
`notes/re/media-mock-contract-2026-12-07.md`:

  * schema version 1 (2 is the settings DB),
  * audio rows `class = 0x100`,
  * the basic and clean view families agree on the row set (the reader picks one
    by a process-global flag, so a fixture cannot select the mode),
  * the shipped artifact SHA-256s this contract is derived from, when the
    firmware tree is present.

No QEMU, no build. `vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import hashlib
import os
import sqlite3
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import media_cas_fixture as fx  # noqa: E402

FW = os.path.join(ROOT, "firmware", "w4-44.07.33.32", "unpacked",
                  "rootfs-nand", "ubifs-root")

PINS = {
    "usr/lib/libcas-mms.so":
        "4eddc071cf16a874cfe40268dd1cec00a42feddb6197e6299fb3697e21c19582",
    "usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so":
        "8407816c2be8c67a25e6accee93bf69c8025aa6617e66c11272c5e45e1614c98",
    "usr/lib/libcas-mms-plugin.so":
        "93900ddf93a3cb674ac02f23fd2e44882c99dc4aa7945bb6b0d89555f0492f76",
    "usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0":
        "6a6a19095602a1960e8f9acdda37f3da408d01acd531e0a87a879a40483019d2",
    "etc/mms.conf":
        "45de17faa7b9064dfec6e5b2900b0d586bb3683171a096532998f52026d718dc",
}


class FixtureShape(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def build(self, tracks):
        path = os.path.join(self.tmp.name, f"jukebox-{tracks}.db")
        fx.build_db(path, tracks=tracks)
        return path

    def test_schema_version_is_one(self):
        path = self.build(3)
        con = sqlite3.connect(path)
        try:
            v = con.execute("SELECT version FROM db_scheme_version").fetchone()[0]
        finally:
            con.close()
        self.assertEqual(v, 1)

    def test_audio_class_bit(self):
        path = self.build(3)
        con = sqlite3.connect(path)
        try:
            classes = {r[0] for r in con.execute(
                "SELECT class FROM basic_track_data")}
        finally:
            con.close()
        self.assertEqual(classes, {0x100})

    def test_clean_and_basic_families_agree(self):
        facts = fx.check_db(self.build(5), expect_tracks=5)
        self.assertEqual(facts["rows"], 5)
        self.assertEqual(facts["audio_rows"], 5)
        self.assertEqual(len(facts["albums"]), 5)

    def test_three_vs_seven_differ(self):
        # the runtime differential proof needs the row counts to be observable
        three = fx.check_db(self.build(3), expect_tracks=3)
        seven = fx.check_db(self.build(7), expect_tracks=7)
        self.assertNotEqual(three["sha256"], seven["sha256"])

    def test_rejects_bad_device_id(self):
        with self.assertRaises(ValueError):
            fx.build_db(os.path.join(self.tmp.name, "x.db"), tracks=1,
                        device="../evil")

    def test_root_is_jukebox_datastore(self):
        facts = fx.check_db(self.build(1), expect_tracks=1)
        self.assertEqual(facts["root"], "/media/datastore_rw/jukebox")


@unittest.skipUnless(os.path.isdir(FW), "firmware tree not present")
class ArtifactPins(unittest.TestCase):
    @staticmethod
    def _read(rel):
        with open(os.path.join(FW, rel), "rb") as fh:
            return fh.read()

    def test_pinned_sha256(self):
        for rel, want in PINS.items():
            with self.subTest(rel=rel):
                h = hashlib.sha256(self._read(rel)).hexdigest()
                self.assertEqual(h, want)

    def test_mms_conf_values(self):
        text = self._read("etc/mms.conf").decode("utf-8", "replace")
        self.assertIn("mms_rw_dir=/var/lib/mms", text)
        self.assertIn("jukebox_path=/media/datastore_rw/jukebox", text)
        self.assertIn("audio_dev_type=pulse", text)

    def test_null_sink_is_stock(self):
        text = self._read("etc/pulse/default.pa").decode("utf-8", "replace")
        self.assertIn("module-null-sink", text)
        self.assertIn("set-default-sink null", text)


if __name__ == "__main__":
    unittest.main()
