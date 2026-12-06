#!/usr/bin/env python3
"""Build/validate the in-process CAS database the shipped Media app reads.

The Media tile's library rows do not come over D-Bus.  `libAfwMediaAppFrameworkService.so`
(loaded in-process by `MediaApp`) opens `<mms_rw_dir>/<device>.db` -- normally
`/var/lib/mms/<device>.db` -- through `libcas-mms.so` and browses SQLite.  This
tool writes a **data-only** fixture in the schema recovered from the shipped
`libcas-mms-plugin.so` DDL strings, so a runtime lane can hand the real app rows
without touching QML or binaries.

Pins (see notes/re/media-cas-seed-2026-12-06.md and the earlier
notes/re/media-data-path-2026-12-04.md):
  * `db_scheme_version.version = 1` for a device DB (2 is `mms_settings.db`)
  * audio rows carry `class = 0x100` (video `0x200`)
  * `directorys(directory_id, directory)`, `basic_track_data(track_id,
    filename, directory_id, class, flags)`, `audio_data(...)`,
    `audio_combine_view`, `tracklist_listing`, `all_audio_tracklist`
  * the optional clean-metadata path (`clean_artists`/`clean_audio_data`/
    `clean_audio_combine_view`): the DDL is the same shipped template with the
    clean table names; whether the shipped config uses it is not pinned, so the
    fixture carries both and each row is written to both.

The fixture origin is the `zeron/orch-media-path` lane's builder
(`tools/media_cas_fixture.py` @98d3e24); this copy adds the clean-metadata
tables and the contract checks the media-fidelity lane needs.

Usage:
  python3 tools/media_cas_fixture.py build --out /tmp/jukebox.db --tracks 3
  python3 tools/media_cas_fixture.py check --db /tmp/jukebox.db --tracks 3

Offline only; `vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sqlite3
import sys

SCHEMA_VERSION = 1
CLASS_AUDIO = 0x100
CLASS_VIDEO = 0x200
DEFAULT_DEVICE = 'jukebox'
DEFAULT_ROOT = '/media/datastore_rw/jukebox'
# libcas-mms-plugin.so 0x10d83: CREATE VIEW %Q AS SELECT 1 AS 'idx',track_id
# FROM basic_track_data WHERE class & %d ORDER BY LOWER(filename)
TRACKLIST_VIEW = 'all_audio_tracklist'

_DEVICE_RE = re.compile(r'^[A-Za-z0-9_.-]{1,64}$')

# The DDL below is the shipped libcas-mms-plugin.so template (file offsets in
# notes/re/media-cas-seed-2026-12-06.md §4), expanded for the audio kind.  The
# `clean_` block repeats the same `%s_data` / `%s_combine_view` template with
# the clean table names and the two extra columns (match_level,
# provider_track_id) that the clean variant adds.
DDL = f"""
CREATE TABLE IF NOT EXISTS db_scheme_version (
    version INTEGER, created_date DATE default CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS directorys (directory_id INTEGER PRIMARY KEY, directory TEXT);
CREATE TABLE IF NOT EXISTS artists    (artist_id  INTEGER PRIMARY KEY, artist  TEXT);
CREATE TABLE IF NOT EXISTS albums     (album_id   INTEGER PRIMARY KEY, album   TEXT);
CREATE TABLE IF NOT EXISTS genres     (genre_id   INTEGER PRIMARY KEY, genre   TEXT);
CREATE TABLE IF NOT EXISTS composers  (composer_id INTEGER PRIMARY KEY, composer TEXT);

CREATE TABLE IF NOT EXISTS basic_track_data (
    track_id INTEGER PRIMARY KEY, filename TEXT, directory_id INTEGER,
    class INTEGER, flags INTEGER);

CREATE TABLE IF NOT EXISTS audio_data (
    track_id INTEGER PRIMARY KEY, title TEXT, artist_id INTEGER, album_id INTEGER,
    genre_id INTEGER, composer_id INTEGER, year TEXT, album_art_id INTEGER,
    track_number INTEGER, disc_number INTEGER, track_duration INTEGER,
    size INTEGER, subtype INTEGER, resolution_width INTEGER,
    resolution_height INTEGER, aspect_x INTEGER, aspect_y INTEGER,
    FOREIGN KEY(track_id) REFERENCES basic_track_data(track_id) ON DELETE CASCADE);

CREATE VIEW IF NOT EXISTS audio_combine_view AS
  SELECT basic_track_data.track_id AS track_id, filename,
         basic_track_data.directory_id AS directory_id, class, flags, directory,
         title, audio_data.artist_id AS artist_id, artist,
         audio_data.album_id AS album_id, album,
         audio_data.genre_id AS genre_id, genre,
         audio_data.composer_id AS composer_id, composer,
         year, album_art_id, track_number, disc_number, track_duration, size,
         subtype, resolution_width, resolution_height, aspect_x, aspect_y
  FROM basic_track_data
  NATURAL JOIN audio_data NATURAL JOIN directorys
  NATURAL JOIN artists NATURAL JOIN albums NATURAL JOIN genres NATURAL JOIN composers;

CREATE TABLE IF NOT EXISTS clean_artists   (artist_id  INTEGER PRIMARY KEY, artist  TEXT);
CREATE TABLE IF NOT EXISTS clean_albums    (album_id   INTEGER PRIMARY KEY, album   TEXT);
CREATE TABLE IF NOT EXISTS clean_genres    (genre_id   INTEGER PRIMARY KEY, genre   TEXT);
CREATE TABLE IF NOT EXISTS clean_composers (composer_id INTEGER PRIMARY KEY, composer TEXT);

CREATE TABLE IF NOT EXISTS clean_audio_data (
    track_id INTEGER PRIMARY KEY, title TEXT, artist_id INTEGER, album_id INTEGER,
    genre_id INTEGER, composer_id INTEGER, year TEXT, album_art_id INTEGER,
    track_number INTEGER, disc_number INTEGER, track_duration INTEGER,
    size INTEGER, subtype INTEGER, match_level INTEGER, provider_track_id TEXT,
    FOREIGN KEY(track_id) REFERENCES basic_track_data(track_id) ON DELETE CASCADE);

CREATE VIEW IF NOT EXISTS clean_audio_combine_view AS
  SELECT basic_track_data.track_id AS track_id, filename,
         basic_track_data.directory_id AS directory_id, class, flags, directory,
         title, clean_audio_data.artist_id AS artist_id, artist,
         clean_audio_data.album_id AS album_id, album,
         clean_audio_data.genre_id AS genre_id, genre,
         clean_audio_data.composer_id AS composer_id, composer,
         year, album_art_id, track_number, disc_number, track_duration, size,
         subtype, match_level, provider_track_id
  FROM basic_track_data
  NATURAL JOIN clean_audio_data NATURAL JOIN directorys
  NATURAL JOIN clean_artists NATURAL JOIN clean_albums
  NATURAL JOIN clean_genres NATURAL JOIN clean_composers;

CREATE TABLE IF NOT EXISTS tracklist_listing (
    id INTEGER PRIMARY KEY, table_name TEXT, tracklist_label TEXT,
    tracklist_id INTEGER, class INTEGER,
    FOREIGN KEY(tracklist_id) REFERENCES basic_track_data(track_id) ON DELETE CASCADE);

CREATE VIEW IF NOT EXISTS {TRACKLIST_VIEW} AS
  SELECT 1 AS idx, track_id FROM basic_track_data
  WHERE class & 256 ORDER BY LOWER(filename);
"""


def build_db(path, tracks=3, device=DEFAULT_DEVICE, root=DEFAULT_ROOT):
    """Create a device CAS DB with `tracks` distinct albums/tracks. Returns rows."""
    if tracks < 1:
        raise ValueError('tracks must be >= 1')
    if not _DEVICE_RE.match(device):
        raise ValueError(f'invalid device id: {device!r}')
    con = sqlite3.connect(path)
    try:
        con.executescript(DDL)
        with con:
            con.execute('DELETE FROM db_scheme_version')
            con.execute('INSERT INTO db_scheme_version(version) VALUES (?)',
                        (SCHEMA_VERSION,))
            con.execute('INSERT OR REPLACE INTO directorys VALUES (1, ?)', (root,))
            for i in range(1, tracks + 1):
                con.execute('INSERT OR REPLACE INTO artists VALUES (?, ?)',
                            (i, f'Fixture Artist {i}'))
                con.execute('INSERT OR REPLACE INTO albums VALUES (?, ?)',
                            (i, f'Fixture Album {i}'))
                con.execute('INSERT OR REPLACE INTO genres VALUES (?, ?)',
                            (i, f'Fixture Genre {i}'))
                con.execute('INSERT OR REPLACE INTO composers VALUES (?, ?)',
                            (i, f'Fixture Composer {i}'))
                con.execute(
                    'INSERT OR REPLACE INTO basic_track_data VALUES (?,?,?,?,?)',
                    (i, f'{i:02d}-fixture-track.mp3', 1, CLASS_AUDIO, 0))
                con.execute(
                    'INSERT OR REPLACE INTO audio_data VALUES '
                    '(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (i, f'Fixture Track {i}', i, i, i, i, '2026', 0, i, 1,
                     180 + i, 0, 0, 0, 0, 0, 0))
                # Same row through the clean-metadata path.  match_level 0 and
                # an empty provider id are the "no provider match" values; the
                # shipped reader selects this view only when the app enabled
                # clean metadata (open question, see the note §6).
                con.execute('INSERT OR REPLACE INTO clean_artists VALUES (?, ?)',
                            (i, f'Fixture Artist {i}'))
                con.execute('INSERT OR REPLACE INTO clean_albums VALUES (?, ?)',
                            (i, f'Fixture Album {i}'))
                con.execute('INSERT OR REPLACE INTO clean_genres VALUES (?, ?)',
                            (i, f'Fixture Genre {i}'))
                con.execute('INSERT OR REPLACE INTO clean_composers VALUES (?, ?)',
                            (i, f'Fixture Composer {i}'))
                con.execute(
                    'INSERT OR REPLACE INTO clean_audio_data VALUES '
                    '(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (i, f'Fixture Track {i}', i, i, i, i, '2026', 0, i, 1,
                     180 + i, 0, 0, 0, ''))
            con.execute('DELETE FROM tracklist_listing')
            con.execute(
                'INSERT INTO tracklist_listing VALUES (?,?,?,?,?)',
                (1, TRACKLIST_VIEW, 'All Audio', None, CLASS_AUDIO))
        return tracks
    finally:
        con.close()


def _sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def check_db(path, expect_tracks=None):
    """Validate the fixture against the queries the shipped browse code uses.

    Returns a dict of facts; raises AssertionError with the failing fact.
    """
    con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    try:
        version = con.execute('SELECT version FROM db_scheme_version').fetchone()
        assert version and version[0] == SCHEMA_VERSION, f'version {version}'
        root = con.execute(
            'SELECT directory FROM directorys LIMIT 1 OFFSET 0').fetchone()
        assert root and root[0], f'directory {root}'
        n_basic = con.execute('SELECT COUNT(*) FROM basic_track_data').fetchone()[0]
        n_audio = con.execute(
            'SELECT COUNT(*) FROM basic_track_data WHERE class & ?',
            (CLASS_AUDIO,)).fetchone()[0]
        n_albums = con.execute(
            'SELECT COUNT(DISTINCT album) FROM main.audio_combine_view').fetchone()[0]
        albums = [r[0] for r in con.execute(
            'SELECT DISTINCT album FROM main.audio_combine_view ORDER BY album')]
        one = con.execute(
            'SELECT ALL * FROM main.audio_combine_view WHERE track_id = 1'
        ).fetchone()
        assert one and one[5] == root[0], 'combine view row/root'
        # Plugin view (file 0x12efc): 26 columns, in this exact order.
        assert len(one) == 26, f'audio_combine_view columns {len(one)}'
        n_clean = con.execute(
            'SELECT COUNT(*) FROM main.clean_audio_combine_view').fetchone()[0]
        clean_one = con.execute(
            'SELECT ALL * FROM main.clean_audio_combine_view WHERE track_id = 1'
        ).fetchone()
        # Plugin clean view (file 0x1337a): 24 columns (no resolution/aspect,
        # plus match_level and provider_track_id).
        assert clean_one and len(clean_one) == 24, (
            f'clean_audio_combine_view columns {len(clean_one) if clean_one else 0}')
        n_tl = con.execute(
            f'SELECT COUNT(*) FROM main.{TRACKLIST_VIEW}').fetchone()[0]
        tl_id = con.execute(
            'SELECT id FROM main.tracklist_listing WHERE class = ?',
            (CLASS_AUDIO,)).fetchone()
        assert tl_id, 'tracklist_listing has no audio row'
        tl_rows = con.execute(
            f'SELECT track_id FROM main.{TRACKLIST_VIEW} ORDER BY idx '
            'LIMIT -1 OFFSET 0').fetchall()
        assert n_audio == n_basic == n_albums == n_tl == len(tl_rows), (
            f'rows basic={n_basic} audio={n_audio} albums={n_albums} '
            f'tl={n_tl} tl_rows={len(tl_rows)}')
        assert n_clean == n_audio, f'clean rows {n_clean} != audio {n_audio}'
        if expect_tracks is not None:
            assert n_basic == expect_tracks, (
                f'expected {expect_tracks} rows, found {n_basic}')
        return dict(path=str(path), sha256=_sha256(path), device_db=True,
                    schema_version=version[0], root=root[0], rows=n_basic,
                    audio_rows=n_audio, clean_rows=n_clean, albums=albums,
                    tracklist_view=TRACKLIST_VIEW)
    finally:
        con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build', help='write a fixture device DB')
    b.add_argument('--out', required=True)
    b.add_argument('--tracks', type=int, default=3)
    b.add_argument('--device', default=DEFAULT_DEVICE)
    b.add_argument('--root', default=DEFAULT_ROOT)
    c = sub.add_parser('check', help='validate a fixture device DB')
    c.add_argument('--db', required=True)
    c.add_argument('--tracks', type=int, default=None)
    a = ap.parse_args(argv)

    if a.cmd == 'build':
        n = build_db(a.out, tracks=a.tracks, device=a.device, root=a.root)
        facts = check_db(a.out, expect_tracks=n)
        print('NAC_MEDIA_CAS_FIXTURE_BUILT path={path} rows={rows} '
              'version={schema_version} sha256={sha256}'.format(**facts))
        return 0
    facts = check_db(a.db, expect_tracks=a.tracks)
    print('NAC_MEDIA_CAS_FIXTURE_OK path={path} rows={rows} '
          'version={schema_version} sha256={sha256}'.format(**facts))
    return 0


if __name__ == '__main__':
    sys.exit(main())
