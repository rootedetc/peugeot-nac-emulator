"""Offline tests for tools/media_cas_fixture.py (Media CAS data fixture).

The fixture is the data-only half of the Media mock: the shipped Media app
reads `<mms_rw_dir>/<device>.db` in-process through libcas-mms.  These tests
pin the recovered schema facts (version 1, audio class 0x100, both combine
views, TLC listing) without any QEMU.
"""
from __future__ import annotations

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import media_cas_fixture as cas  # noqa: E402


class MediaCasFixture(unittest.TestCase):
    def test_build_seven_rows_and_check(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=7)
            facts = cas.check_db(db, expect_tracks=7)
            self.assertEqual(facts['schema_version'], 1)
            self.assertEqual(facts['rows'], 7)
            self.assertEqual(facts['root'], cas.DEFAULT_ROOT)
            self.assertEqual(len(facts['albums']), 7)
            self.assertEqual(len(facts['sha256']), 64)

    def test_row_count_drives_album_count(self):
        with tempfile.TemporaryDirectory() as td:
            for n in (1, 3, 7):
                db = Path(td) / f'dev{n}.db'
                cas.build_db(db, tracks=n)
                facts = cas.check_db(db, expect_tracks=n)
                self.assertEqual(len(facts['albums']), n)

    def test_audio_class_bit(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=2)
            con = sqlite3.connect(db)
            try:
                classes = [r[0] for r in con.execute(
                    'SELECT class FROM basic_track_data')]
            finally:
                con.close()
            self.assertTrue(classes)
            self.assertTrue(all(c == cas.CLASS_AUDIO for c in classes))
            self.assertEqual(cas.CLASS_AUDIO, 0x100)
            self.assertEqual(cas.CLASS_VIDEO, 0x200)

    def test_clean_combine_view_serves_the_same_rows(self):
        # The reader's clean-metadata mode is a runtime observation; the
        # fixture must be valid in either mode.
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=5)
            con = sqlite3.connect(db)
            try:
                basic = con.execute(
                    'SELECT track_id, title, artist, album '
                    'FROM audio_combine_view ORDER BY track_id').fetchall()
                clean = con.execute(
                    'SELECT track_id, title, artist, album '
                    'FROM clean_audio_combine_view ORDER BY track_id').fetchall()
                self.assertEqual(basic, clean)
                self.assertEqual(len(basic), 5)
            finally:
                con.close()

    def test_tlc_listing_has_the_browse_categories(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=2)
            facts = cas.check_db(db)
            self.assertEqual(facts['tlc_categories'],
                             ['artist', 'album', 'genre', 'composer'])
            con = sqlite3.connect(db)
            try:
                cats = con.execute(
                    'SELECT category FROM audio_tlc_listing ORDER BY idx'
                ).fetchall()
            finally:
                con.close()
            self.assertEqual([c for (c,) in cats],
                             ['artist', 'album', 'genre', 'composer'])

    def test_manifest_names_rows_and_hash(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            man = Path(td) / 'manifest.txt'
            cas.build_db(db, tracks=3)
            facts = cas.check_db(db, expect_tracks=3)
            cas.write_manifest(man, facts)
            text = man.read_text()
            self.assertIn('rows=3', text)
            self.assertIn(f"sha256={facts['sha256']}", text)
            self.assertIn(f"path={db}", text)

    def test_wrong_schema_version_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=1)
            con = sqlite3.connect(db)
            with con:
                con.execute('UPDATE db_scheme_version SET version = 2')
            con.close()
            with self.assertRaises(AssertionError):
                cas.check_db(db)

    def test_expect_tracks_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=3)
            with self.assertRaises(AssertionError):
                cas.check_db(db, expect_tracks=7)

    def test_invalid_device_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                cas.build_db(Path(td) / 'x.db', device='../etc')

    def test_no_hex_literals_in_sql(self):
        # The guest sqlite is a 2013 build; 0x.. literals are not portable in
        # DDL strings the shipped reader prepares.
        self.assertNotIn('0x', cas.DDL.lower())

    def test_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / 'a.db'
            b = Path(td) / 'b.db'
            cas.build_db(a, tracks=3)
            cas.build_db(b, tracks=3)
            self.assertEqual(cas._sha256(a), cas._sha256(b))

    def test_rebuild_over_the_same_path_is_repeatable(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=7)
            first = cas.check_db(db, expect_tracks=7)['sha256']
            cas.build_db(db, tracks=7)
            self.assertEqual(cas.check_db(db, expect_tracks=7)['sha256'], first)

    def test_hash_does_not_depend_on_the_build_second(self):
        # The evidence manifest records the fixture sha256; a CURRENT_TIMESTAMP
        # default would silently change it between builds.
        import time
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / 'a.db'
            b = Path(td) / 'b.db'
            cas.build_db(a, tracks=3)
            time.sleep(1.1)
            cas.build_db(b, tracks=3)
            self.assertEqual(cas._sha256(a), cas._sha256(b))


class PrepareRtPacksFixture(unittest.TestCase):
    """The runtime build must pack the fixture under /nac/assets/media-cas."""

    def test_prepare_rt_has_the_fixture_stage_and_pack(self):
        src = (ROOT / 'tools/prepare_rt.py').read_text()
        self.assertIn('def stage_media_cas_fixture', src)
        self.assertIn('media-cas', src)
        self.assertIn('NAC_MEDIA_CAS_FIXTURE_PACKED', src)


if __name__ == '__main__':
    unittest.main()
