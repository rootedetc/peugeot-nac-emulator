"""Offline tests for the Media CAS data fixture and its opt-in wiring.

The fixture is the data-only half of the Media mock: the shipped Media app
reads ``<mms_rw_dir>/<device>.db`` in-process through libcas-mms and browses
SQLite.  These tests pin the recovered schema facts (version 1, audio class
0x100, combine views, tracklist view) and the wiring that keeps the seed
opt-in: the guest hook, the media-tile launcher, the host env passthrough and
the MMS_DB_open_database observer/redirect.

No QEMU: every check is a source scan or a temp-dir SQLite build.

Run: python3 -m unittest tests.test_media_cas_fixture -v
"""
from __future__ import annotations

import hashlib
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import media_cas_fixture as cas  # noqa: E402

HOOK = ROOT / 'emulator-rt' / 'guest' / 'services.d' / '50-media-cas-fixture.sh'
LAUNCHER = ROOT / 'emulator-rt' / 'guest' / 'nac-tile-apps.sh'
QEMU = ROOT / 'tools' / 'qemu_rt3.py'
PREPARE = ROOT / 'tools' / 'prepare_rt.py'
CAS_SRC = ROOT / 'emulator-rt' / 'guest-src' / 'nac_cas_seed.c'
CAS_BUILD = ROOT / 'emulator-rt' / 'guest-src' / 'build_cas_seed.sh'
GITIGNORE = ROOT / '.gitignore'

# Firmware pins (skipped when the read-only rootfs is not staged, e.g. on CI).
ROOTFS = ROOT / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root'
CAS_LIB = ROOTFS / 'usr/lib/libcas-mms.so'
CAS_PLUGIN = ROOTFS / 'usr/lib/libcas-mms-plugin.so'


def read(path: Path) -> str:
    return path.read_text(errors='replace')


class FixtureBuild(unittest.TestCase):
    def test_build_three_rows_and_check(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=3)
            facts = cas.check_db(db, expect_tracks=3)
            self.assertEqual(facts['schema_version'], 1)
            self.assertEqual(facts['rows'], 3)
            self.assertEqual(facts['root'], cas.DEFAULT_ROOT)
            self.assertEqual(len(facts['albums']), 3)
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
        # The guest sqlite is a 2013 build; 0x.. literals are not portable.
        self.assertNotIn('0x', cas.DDL.lower())
        self.assertNotIn('0x100', cas.DDL.lower())

    def test_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / 'a.db'
            b = Path(td) / 'b.db'
            cas.build_db(a, tracks=3)
            cas.build_db(b, tracks=3)
            self.assertEqual(cas._sha256(a), cas._sha256(b))

    def test_tracklist_row_matches_the_shipped_view_name(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / 'jukebox.db'
            cas.build_db(db, tracks=2)
            con = sqlite3.connect(db)
            try:
                rows = con.execute(
                    'SELECT id, table_name, class FROM tracklist_listing').fetchall()
            finally:
                con.close()
            self.assertEqual(rows, [(1, cas.TRACKLIST_VIEW, cas.CLASS_AUDIO)])


class FixtureSchema(unittest.TestCase):
    """The fixture must expose the columns the shipped reader selects."""

    def _db(self, td):
        db = Path(td) / 'jukebox.db'
        cas.build_db(db, tracks=2)
        return db

    def test_basic_combine_view_column_order(self):
        with tempfile.TemporaryDirectory() as td:
            con = sqlite3.connect(self._db(td))
            try:
                cols = [r[1] for r in con.execute(
                    'PRAGMA table_info(audio_combine_view)')]
            finally:
                con.close()
            self.assertEqual(cols, [
                'track_id', 'filename', 'directory_id', 'class', 'flags',
                'directory', 'title', 'artist_id', 'artist', 'album_id',
                'album', 'genre_id', 'genre', 'composer_id', 'composer',
                'year', 'album_art_id', 'track_number', 'disc_number',
                'track_duration', 'size', 'subtype', 'resolution_width',
                'resolution_height', 'aspect_x', 'aspect_y'])

    def test_clean_combine_view_adds_match_columns(self):
        with tempfile.TemporaryDirectory() as td:
            con = sqlite3.connect(self._db(td))
            try:
                cols = [r[1] for r in con.execute(
                    'PRAGMA table_info(clean_audio_combine_view)')]
            finally:
                con.close()
            self.assertIn('match_level', cols)
            self.assertIn('provider_track_id', cols)
            self.assertNotIn('resolution_width', cols)

    def test_reader_queries_used_by_libcas(self):
        # These are the exact shapes seen in libcas-mms.so (SELECT ALL * FROM
        # main.<view>, the count-by-view queries and the tracklist id lookup).
        with tempfile.TemporaryDirectory() as td:
            con = sqlite3.connect(self._db(td))
            try:
                one = con.execute(
                    'SELECT ALL * FROM main.audio_combine_view WHERE track_id = 1'
                ).fetchone()
                clean = con.execute(
                    'SELECT ALL * FROM main.clean_audio_combine_view '
                    'WHERE track_id = 1').fetchone()
                n = con.execute(
                    'SELECT COUNT(DISTINCT artist) FROM main.audio_combine_view'
                ).fetchone()[0]
                tid = con.execute(
                    'SELECT id FROM main.tracklist_listing WHERE class = 256'
                ).fetchone()
            finally:
                con.close()
            self.assertEqual(len(one), 26)
            self.assertEqual(len(clean), 24)
            self.assertEqual(n, 2)
            self.assertEqual(tid, (1,))


class OptInWiring(unittest.TestCase):
    def test_hook_is_opt_in_and_defaults_to_the_recovered_path(self):
        hook = read(HOOK)
        self.assertIn('[ "${NAC_RT_MEDIA_CAS_FIXTURE:-0}" = "1" ] || return 0', hook)
        self.assertIn('${NAC_RT_MEDIA_CAS_DIR:-/var/lib/mms}', hook)
        self.assertIn('${NAC_RT_MEDIA_CAS_DEVICE:-jukebox}', hook)
        self.assertIn('/tmp/nac/assets/media-cas/$device.db', hook)
        self.assertIn('NAC_MEDIA_CAS_FIXTURE_STAGED path=$dest', hook)
        self.assertIn('NAC_MEDIA_CAS_FIXTURE_MISSING', hook)

    def test_hook_never_seeds_the_settings_db(self):
        hook = read(HOOK)
        # The settings DB is schema version 2 and a different consumer; the
        # device id is refused instead of copied.
        self.assertIn('|mms_settings)', hook)
        self.assertIn('NAC_MEDIA_CAS_FIXTURE_REFUSED', hook)
        self.assertNotIn('mms_settings.db', hook)

    def test_hook_writes_only_the_device_db(self):
        hook = read(HOOK)
        # Only the QEMU snapshot overlay is written (the base image is never
        # touched): the destination is derived from the mms.conf directory.
        self.assertIn('snapshot=on', hook)
        self.assertIn('dest=$dir/$device.db', hook)
        self.assertIn('/bin/cp -f "$src" "$dest"', hook)

    def test_media_launcher_adds_the_observer_for_the_media_tile_only(self):
        launcher = read(LAUNCHER)
        self.assertIn('[ "$t" = media ] && [ "${NAC_RT_MEDIA_CAS_FIXTURE:-0}" = 1 ]',
                      launcher)
        self.assertIn('libNacCasSeed.so', launcher)
        self.assertIn('NAC_RT_CAS_SEED_DB="$cas_seed_db"', launcher)
        self.assertIn('NAC_TILE_CAS_SEED tile=media preload=$cas_preload', launcher)
        # The seed path the launcher exports must be the same one the hook
        # stages (dir/device.db), not an independent guess.
        self.assertIn('cas_seed_db=$cas_dir/$cas_dev.db', launcher)

    def test_tile_launcher_reads_the_persisted_knob(self):
        # The tile launch runs from the initramfs shell and does not inherit
        # the boot env; hmi-start.sh must persist the knob like
        # NAC_TILE_MMS_MODE, or the launcher silently sees 0.
        hmi = read(ROOT / 'emulator-rt' / 'guest' / 'hmi-start.sh')
        self.assertIn('NAC_RT_MEDIA_CAS_FIXTURE=%s', hmi)
        self.assertIn('NAC_RT_MEDIA_CAS_DEVICE=%s', hmi)
        self.assertIn('NAC_RT_MEDIA_CAS_DIR=%s', hmi)
        launcher = read(LAUNCHER)
        self.assertIn(
            'export NAC_RT_MEDIA_CAS_FIXTURE NAC_RT_MEDIA_CAS_DEVICE '
            'NAC_RT_MEDIA_CAS_DIR', launcher)

    def test_host_lane_forwards_every_knob(self):
        src = read(QEMU)
        m = re.search(r"for name in \('W', 'H',.*?\):", src, re.S)
        self.assertIsNotNone(m, 'the NAC_RT_* passthrough list moved')
        block = m.group(0)
        for knob in ('MEDIA_CAS_FIXTURE', 'MEDIA_CAS_DEVICE', 'MEDIA_CAS_DIR',
                     'MEDIA_CAS_SRC', 'MEDIA_CAS_TRACKS'):
            self.assertIn(f"'{knob}'", block,
                          f'{knob} is read in the guest but not forwarded')

    def test_prepare_rt_builds_the_fixture_and_the_observer(self):
        src = read(PREPARE)
        self.assertIn('def stage_media_cas_fixture():', src)
        self.assertIn('media_cas_fixture.build_db', src)
        self.assertIn('media_cas_fixture.check_db', src)
        self.assertIn('"media-cas"', src)
        self.assertIn('def build_cas_seed():', src)
        run_all = src.split('def run_all():', 1)[1]
        self.assertIn('stage_media_cas_fixture()', run_all)
        self.assertIn('build_cas_seed()', run_all)
        self.assertLess(run_all.index('stage_media_cas_fixture()'),
                        run_all.index('pack_initrd()'),
                        'fixture must be staged before the cpio is packed')

    def test_generated_fixture_is_not_committed(self):
        ignored = read(GITIGNORE)
        self.assertIn('emulator-rt/guest/assets/media-cas/', ignored)


class Observer(unittest.TestCase):
    def test_interposer_targets_the_open_symbol_only(self):
        src = read(CAS_SRC)
        self.assertIn('int MMS_DB_open_database(const char *path, void **ppDb)',
                      src)
        self.assertIn('dlsym(RTLD_NEXT, "MMS_DB_open_database")', src)
        self.assertIn('MMS_DB_is_using_clean_metadata_ex', src)
        # The honest boundary from the RE note §5.3: the reader functions are
        # never reimplemented; rows must come from the shipped libcas-mms.
        self.assertNotIn('MMS_DBs_', src)
        self.assertNotIn('sqlite3_', src)

    def test_interposer_never_redirects_the_settings_db(self):
        src = read(CAS_SRC)
        self.assertIn('mms_settings.db', src)
        self.assertIn('strcmp(base, "mms_settings.db") != 0', src)

    def test_markers_reach_the_serial_console(self):
        # The witness may only tail the last lines of the app log, so the
        # observation must also land on /dev/console (nac_runup_hold pattern).
        src = read(CAS_SRC)
        self.assertIn('/dev/console', src)
        self.assertIn('NAC_CAS_SEED open_req=', src)
        self.assertIn('NAC_CAS_SEED open_rc=', src)

    def test_build_script_matches_the_guest_abi_pattern(self):
        script = read(CAS_BUILD)
        self.assertIn('arm-linux.3.10.0-gnueabihf.2.18', script)
        self.assertIn('-nostdlib', script)
        self.assertIn('libdl-2.18.so', script)
        self.assertIn('libNacCasSeed.so', script)


class ShippedPins(unittest.TestCase):
    """Static pins against the read-only firmware tree (skipped when absent)."""

    def setUp(self):
        if not CAS_LIB.exists() or not CAS_PLUGIN.exists():
            self.skipTest('firmware rootfs not staged')

    def test_cas_library_sha256(self):
        h = hashlib.sha256(CAS_LIB.read_bytes()).hexdigest()
        self.assertEqual(
            h, '4eddc071cf16a874cfe40268dd1cec00a42feddb6197e6299fb3697e21c19582')

    def test_plugin_sha256(self):
        h = hashlib.sha256(CAS_PLUGIN.read_bytes()).hexdigest()
        self.assertEqual(
            h, '93900ddf93a3cb674ac02f23fd2e44882c99dc4aa7945bb6b0d89555f0492f76')

    def test_plugin_ddl_is_the_fixture_template(self):
        data = CAS_PLUGIN.read_bytes()
        for token in (
                b'CREATE TABLE IF NOT EXISTS basic_track_data (',
                b'CREATE TABLE IF NOT EXISTS %s_data (',
                b'CREATE VIEW IF NOT EXISTS %s_combine_view AS SELECT',
                b'CREATE TABLE IF NOT EXISTS %Q (idx INTEGER PRIMARY KEY, track_id INTEGER,',
                b'CREATE VIEW IF NOT EXISTS %Q AS SELECT 1 AS \'idx\',track_id FROM',
                b'clean_%s'):
            self.assertIn(token, data, token)

    def test_reader_exports_the_interposed_symbol(self):
        data = CAS_LIB.read_bytes()
        self.assertIn(b'MMS_DB_open_database', data)
        self.assertIn(b'MMS_DB_is_using_clean_metadata_ex', data)


if __name__ == '__main__':
    unittest.main()
