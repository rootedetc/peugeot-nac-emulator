#!/usr/bin/env python3
"""Build/validate the in-process CAS database the shipped Media app reads.

The Media tile's library rows do not come over D-Bus.  `MediaApp` loads
`libAfwMediaAppFrameworkService.so` in-process; that plugin opens
`<mms_rw_dir>/<device>.db` -- normally `/var/lib/mms/<device>.db` -- through
`libcas-mms.so` and browses the SQLite CAS database.  This tool writes a
**data-only** fixture in the schema recovered from the shipped
`libcas-mms-plugin.so` / `libcas-mms.so` strings, so a runtime lane can hand
the real app rows without touching QML or shipped bytes.

Pins (notes/re/media-data-path-2026-12-04.md,
notes/re/media-cas-seed-2026-12-06.md):
  * `db_scheme_version.version = 1` for a device DB (2 is the settings DB)
  * audio rows carry `class = 0x100` (video `0x200`)
  * `directorys(directory_id, directory)`, `basic_track_data(...)`,
    `<kind>_data`, `<kind>_combine_view`, `tracklist_listing`
  * the reader may run with `MMS_DB_is_using_clean_metadata()` true, in which
    case it queries `clean_<kind>_combine_view` joined against
    `clean_artists`/`clean_albums`/... -- the fixture carries both families so
    the rows are served either way (the mode stays a runtime observation, it
    is not assumed here)
  * `tracklist_listing` is the plugin's `(id, table_name, tracklist_label,
    tracklist_id, class)` shape, with the `all_audio_tracklist` view

Usage:
  python3 tools/media_cas_fixture.py build --out /tmp/jukebox.db --tracks 7
  python3 tools/media_cas_fixture.py check --db /tmp/jukebox.db --tracks 7

Offline only; `vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import sqlite3
import sys

SCHEMA_VERSION = 1
SETTINGS_SCHEMA_VERSION = 2
CLASS_AUDIO = 0x100
CLASS_VIDEO = 0x200
DEFAULT_DEVICE = 'jukebox'
DEFAULT_ROOT = '/media/datastore_rw/jukebox'

# Neutral demo metadata.  The point is realistic CAS shape (artists, albums,
# genres, composers, durations, track numbers), not a claim about real media.
ARTISTS = ('Demo Artist', 'Second Artist', 'Third Artist')
TITLES = (
    'First Light', 'Night Drive', 'Open Road', 'City Lines',
    'Quiet Miles', 'Long Way Home', 'Morning Run',
)
_DEVICE_RE = re.compile(r'^[A-Za-z0-9_.-]{1,64}$')

DDL = """
CREATE TABLE IF NOT EXISTS db_scheme_version (
    version INTEGER, created_date DATE default CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS directorys (directory_id INTEGER PRIMARY KEY, directory TEXT);
CREATE TABLE IF NOT EXISTS artists    (artist_id  INTEGER PRIMARY KEY, artist  TEXT);
CREATE TABLE IF NOT EXISTS albums     (album_id   INTEGER PRIMARY KEY, album   TEXT);
CREATE TABLE IF NOT EXISTS genres     (genre_id   INTEGER PRIMARY KEY, genre   TEXT);
CREATE TABLE IF NOT EXISTS composers  (composer_id INTEGER PRIMARY KEY, composer TEXT);
CREATE TABLE IF NOT EXISTS clean_artists    (artist_id  INTEGER PRIMARY KEY, artist  TEXT);
CREATE TABLE IF NOT EXISTS clean_albums     (album_id   INTEGER PRIMARY KEY, album   TEXT);
CREATE TABLE IF NOT EXISTS clean_genres     (genre_id   INTEGER PRIMARY KEY, genre   TEXT);
CREATE TABLE IF NOT EXISTS clean_composers  (composer_id INTEGER PRIMARY KEY, composer TEXT);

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
         year, album_art_id, track_number, disc_number, track_duration, size, subtype,
         match_level, provider_track_id
  FROM basic_track_data
  NATURAL JOIN clean_audio_data NATURAL JOIN directorys
  NATURAL JOIN clean_artists NATURAL JOIN clean_albums
  NATURAL JOIN clean_genres NATURAL JOIN clean_composers;

CREATE TABLE IF NOT EXISTS tracklist_listing (
    id INTEGER PRIMARY KEY, table_name TEXT, tracklist_label TEXT,
    tracklist_id INTEGER, class INTEGER,
    FOREIGN KEY(tracklist_id) REFERENCES basic_track_data(track_id) ON DELETE CASCADE);

CREATE VIEW IF NOT EXISTS all_audio_tracklist AS
  SELECT 1 AS idx, track_id FROM basic_track_data
  WHERE class & 256 ORDER BY LOWER(filename);

-- The plugin also creates the device image table; the reader opens the DB
-- with the same schema family, so carry it (empty) for a writer-shaped DB.
CREATE TABLE IF NOT EXISTS image_data (
    track_id INTEGER PRIMARY KEY, description TEXT, date_taken TEXT,
    orientation INTEGER, size INTEGER, subtype INTEGER,
    FOREIGN KEY(track_id) REFERENCES basic_track_data(track_id) ON DELETE CASCADE);

CREATE VIEW IF NOT EXISTS image_combine_view AS
  SELECT basic_track_data.track_id AS track_id, filename,
         basic_track_data.directory_id AS directory_id, class, flags, directory,
         description, date_taken, orientation, size, subtype
  FROM basic_track_data
  NATURAL JOIN image_data NATURAL JOIN directorys;

CREATE TABLE IF NOT EXISTS device_settings (key TEXT PRIMARY KEY, value BLOB);

-- TLC listing: (idx, category, table_name); the plugin creates and fills it
-- for the browse-category surfaces.
CREATE TABLE IF NOT EXISTS audio_tlc_listing (
    idx INTEGER PRIMARY KEY, category TEXT, table_name TEXT);
CREATE TABLE IF NOT EXISTS video_tlc_listing (
    idx INTEGER PRIMARY KEY, category TEXT, table_name TEXT);
"""

TLC_CATEGORIES = (
    ('artist', 'artists'),
    ('album', 'albums'),
    ('genre', 'genres'),
    ('composer', 'composers'),
)


def build_db(path, tracks=7, device=DEFAULT_DEVICE, root=DEFAULT_ROOT):
    """Create a device CAS DB with `tracks` distinct rows. Returns rows."""
    if tracks < 1:
        raise ValueError('tracks must be >= 1')
    if not _DEVICE_RE.match(device):
        raise ValueError(f'invalid device id: {device!r}')
    # The builder is deterministic and re-runnable: start from an empty file so
    # a repeat build cannot hit a UNIQUE constraint on the previous rows.
    if os.path.exists(path):
        os.unlink(path)
    con = sqlite3.connect(path)
    try:
        con.executescript(DDL)
        with con:
            con.execute('DELETE FROM db_scheme_version')
            # Pin the row's date: the column default is CURRENT_TIMESTAMP,
            # which would make the evidence sha256 change on every rebuild.
            con.execute('INSERT INTO db_scheme_version(version, created_date) '
                        'VALUES (?, ?)', (SCHEMA_VERSION, '2026-01-01 00:00:00'))
            con.execute('DELETE FROM directorys')
            con.execute('INSERT INTO directorys VALUES (1, ?)', (root,))
            for table in ('artists', 'albums', 'genres', 'composers',
                          'clean_artists', 'clean_albums', 'clean_genres',
                          'clean_composers'):
                con.execute(f'DELETE FROM {table}')
            for i, artist in enumerate(ARTISTS, 1):
                con.execute('INSERT INTO artists VALUES (?, ?)', (i, artist))
                con.execute('INSERT INTO clean_artists VALUES (?, ?)', (i, artist))
            for i in range(1, tracks + 1):
                genre = f'Demo Genre {i}'
                composer = f'Demo Composer {i}'
                album = f'Demo Album {i}'
                con.execute('INSERT INTO albums VALUES (?, ?)', (i, album))
                con.execute('INSERT INTO clean_albums VALUES (?, ?)', (i, album))
                con.execute('INSERT INTO genres VALUES (?, ?)', (i, genre))
                con.execute('INSERT INTO clean_genres VALUES (?, ?)', (i, genre))
                con.execute('INSERT INTO composers VALUES (?, ?)', (i, composer))
                con.execute('INSERT INTO clean_composers VALUES (?, ?)',
                            (i, composer))
                filename = f'{i:02d}-demo-track.mp3'
                con.execute(
                    'INSERT INTO basic_track_data VALUES (?,?,?,?,?)',
                    (i, filename, 1, CLASS_AUDIO, 0))
                title = TITLES[(i - 1) % len(TITLES)]
                artist_id = ((i - 1) % len(ARTISTS)) + 1
                album_id = i
                duration = 180 + 7 * i
                size = 3_000_000 + 100_000 * i
                con.execute(
                    'INSERT INTO audio_data VALUES '
                    '(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (i, title, artist_id, album_id, i, i, '2026', 0, i, 1,
                     duration, size, 0, 0, 0, 0, 0))
                con.execute(
                    'INSERT INTO clean_audio_data VALUES '
                    '(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (i, title, artist_id, album_id, i, i, '2026', 0, i, 1,
                     duration, size, 0, 0, ''))
            con.execute('DELETE FROM tracklist_listing')
            con.execute(
                'INSERT INTO tracklist_listing VALUES (?,?,?,?,?)',
                (CLASS_AUDIO, 'all_audio_tracklist', 'All Audio', None,
                 CLASS_AUDIO))
            for table in ('audio_tlc_listing', 'video_tlc_listing'):
                con.execute(f'DELETE FROM {table}')
                if table == 'audio_tlc_listing':
                    for idx, (category, name) in enumerate(TLC_CATEGORIES, 1):
                        con.execute(f'INSERT INTO {table} VALUES (?,?,?)',
                                    (idx, category, name))
            con.execute('DELETE FROM device_settings')
        return tracks
    finally:
        con.close()


def _sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _count(con, sql, args=()):
    return con.execute(sql, args).fetchone()[0]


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
        n_basic = _count(con, 'SELECT COUNT(*) FROM basic_track_data')
        n_audio = _count(con,
                         'SELECT COUNT(*) FROM basic_track_data WHERE class & ?',
                         (CLASS_AUDIO,))
        n_albums = _count(con,
                          'SELECT COUNT(DISTINCT album) FROM main.audio_combine_view')
        albums = [r[0] for r in con.execute(
            'SELECT DISTINCT album FROM main.audio_combine_view ORDER BY album')]
        one = con.execute(
            'SELECT ALL * FROM main.audio_combine_view WHERE track_id = 1'
        ).fetchone()
        assert one and one[5] == root[0], 'combine view row/root'
        # Clean view must serve the same rows (the reader's metadata mode is a
        # runtime observation; both families are valid).
        n_clean = _count(con, 'SELECT COUNT(*) FROM main.clean_audio_combine_view')
        n_tl = _count(con, 'SELECT COUNT(*) FROM all_audio_tracklist')
        assert n_audio == n_basic == n_albums == n_tl == n_clean, (
            f'rows basic={n_basic} audio={n_audio} albums={n_albums} '
            f'tl={n_tl} clean={n_clean}')
        # The browse-category queries the reader issues must be well formed.
        artists = [r[0] for r in con.execute(
            'SELECT DISTINCT artist FROM main.audio_combine_view ORDER BY LOWER(artist)')]
        cat_rows = con.execute(
            'SELECT category, table_name FROM audio_tlc_listing '
            'ORDER BY idx').fetchall()
        assert cat_rows, 'audio_tlc_listing empty'
        if expect_tracks is not None:
            assert n_basic == expect_tracks, (
                f'expected {expect_tracks} rows, found {n_basic}')
        return dict(path=str(path), sha256=_sha256(path), device_db=True,
                    schema_version=version[0], root=root[0], rows=n_basic,
                    audio_rows=n_audio, albums=albums, artists=artists,
                    tlc_categories=[c for c, _ in cat_rows])
    finally:
        con.close()


def write_manifest(path, facts):
    """Write the small text manifest the guest staging hook reads."""
    lines = [
        'NAC_MEDIA_CAS_MANIFEST 1',
        f"path={facts['path']}",
        f"sha256={facts['sha256']}",
        f"rows={facts['rows']}",
        f"version={facts['schema_version']}",
        f"root={facts['root']}",
        f"albums={len(facts['albums'])}",
        f"artists={len(facts['artists'])}",
    ]
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build', help='write a fixture device DB')
    b.add_argument('--out', required=True)
    b.add_argument('--tracks', type=int, default=7)
    b.add_argument('--device', default=DEFAULT_DEVICE)
    b.add_argument('--root', default=DEFAULT_ROOT)
    b.add_argument('--manifest', default=None,
                   help='also write the guest text manifest here')
    c = sub.add_parser('check', help='validate a fixture device DB')
    c.add_argument('--db', required=True)
    c.add_argument('--tracks', type=int, default=None)
    a = ap.parse_args(argv)

    if a.cmd == 'build':
        n = build_db(a.out, tracks=a.tracks, device=a.device, root=a.root)
        facts = check_db(a.out, expect_tracks=n)
        if a.manifest:
            write_manifest(a.manifest, facts)
        print('NAC_MEDIA_CAS_FIXTURE_BUILT path={path} rows={rows} '
              'version={schema_version} sha256={sha256}'.format(**facts))
        return 0
    facts = check_db(a.db, expect_tracks=a.tracks)
    print('NAC_MEDIA_CAS_FIXTURE_OK path={path} rows={rows} '
          'version={schema_version} sha256={sha256}'.format(**facts))
    return 0


if __name__ == '__main__':
    sys.exit(main())
