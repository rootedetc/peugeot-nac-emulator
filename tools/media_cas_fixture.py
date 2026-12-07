#!/usr/bin/env python3
"""Build/validate the in-process CAS database the shipped Media app reads.

Companion to `notes/re/media-mock-contract-2026-12-07.md`.  The Media tile's
track rows do not come over D-Bus: `libAfwMediaAppFrameworkService.so` (loaded
in-process by `MediaApp`) opens `<mms_rw_dir>/<device>.db` -- normally
`/var/lib/mms/<device>.db` -- through `libcas-mms.so` and browses SQLite.

This tool writes a **data-only** fixture in the schema recovered from the
shipped `libcas-mms-plugin.so` strings, so a runtime lane can hand the real app
rows without touching QML, binaries or `/etc`.

Pins (addresses in notes/re/media-mock-contract-2026-12-07.md):
  * `db_scheme_version.version = 1` for a device DB (2 is `mms_settings.db`)
  * audio rows carry `class = 0x100` (video `0x200`)
  * the shipped reader's tables: `directorys`, `artists`, `albums`, `genres`,
    `composers`, `basic_track_data`, `audio_data`, `audio_combine_view`,
    `tracklist_listing`, `all_audio_tracklist`
  * `clean_*` twins of every table/view.  The clean-vs-basic metadata mode is a
    process-global flag in `libcas-mms.so` (set by `MMS_DB_use_clean_metadata*`),
    NOT a property of the DB, so a fixture cannot select the mode; it must serve
    the same row set in either mode.  Both view families are emitted for that
    reason and `check` asserts they agree.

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
DEFAULT_DEVICE = "jukebox"
DEFAULT_ROOT = "/media/datastore_rw/jukebox"

_DEVICE_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")

DDL = """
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

CREATE TABLE IF NOT EXISTS tracklist_listing (
    id INTEGER PRIMARY KEY, table_name TEXT, tracklist_label TEXT,
    tracklist_id INTEGER, class INTEGER);

CREATE VIEW IF NOT EXISTS all_audio_tracklist AS
  SELECT 1 AS idx, track_id FROM basic_track_data
  WHERE class & 256 ORDER BY LOWER(filename);

-- clean-metadata twins (libcas-mms-plugin.so 0x12c84 / 0x131a7 / 0x1337a).
-- Same row set; the reader picks one family by a process-global flag.
CREATE TABLE IF NOT EXISTS clean_directorys (directory_id INTEGER PRIMARY KEY, directory TEXT);
CREATE TABLE IF NOT EXISTS clean_artists    (artist_id  INTEGER PRIMARY KEY, artist  TEXT);
CREATE TABLE IF NOT EXISTS clean_albums     (album_id   INTEGER PRIMARY KEY, album   TEXT);
CREATE TABLE IF NOT EXISTS clean_genres     (genre_id   INTEGER PRIMARY KEY, genre   TEXT);
CREATE TABLE IF NOT EXISTS clean_composers  (composer_id INTEGER PRIMARY KEY, composer TEXT);

CREATE TABLE IF NOT EXISTS clean_audio_data (
    track_id INTEGER PRIMARY KEY, title TEXT, artist_id INTEGER, album_id INTEGER,
    genre_id INTEGER, composer_id INTEGER, year TEXT, album_art_id INTEGER,
    track_number INTEGER, disc_number INTEGER, track_duration INTEGER,
    size INTEGER, subtype INTEGER, resolution_width INTEGER,
    resolution_height INTEGER, aspect_x INTEGER, aspect_y INTEGER,
    match_level INTEGER, provider_track_id INTEGER,
    FOREIGN KEY(track_id) REFERENCES basic_track_data(track_id) ON DELETE CASCADE);

CREATE VIEW IF NOT EXISTS clean_audio_combine_view AS
  SELECT basic_track_data.track_id AS track_id, filename,
         basic_track_data.directory_id AS directory_id, class, flags, directory,
         title, clean_audio_data.artist_id AS artist_id, artist,
         clean_audio_data.album_id AS album_id, album,
         clean_audio_data.genre_id AS genre_id, genre,
         clean_audio_data.composer_id AS composer_id, composer,
         year, album_art_id, track_number, disc_number, track_duration, size,
         subtype, resolution_width, resolution_height, aspect_x, aspect_y
  FROM basic_track_data
  NATURAL JOIN clean_audio_data NATURAL JOIN clean_directorys
  NATURAL JOIN clean_artists NATURAL JOIN clean_albums
  NATURAL JOIN clean_genres NATURAL JOIN clean_composers;
"""

# The queries the shipped reader's own helpers run against these tables; the
# fixture must be able to answer all of them (used by check_db below).


def build_db(path, tracks=3, device=DEFAULT_DEVICE, root=DEFAULT_ROOT):
    """Create a device CAS DB with `tracks` distinct albums/tracks. Returns rows."""
    if tracks < 1:
        raise ValueError("tracks must be >= 1")
    if not _DEVICE_RE.match(device):
        raise ValueError(f"invalid device id: {device!r}")
    con = sqlite3.connect(path)
    try:
        con.executescript(DDL)
        with con:
            con.execute("DELETE FROM db_scheme_version")
            con.execute(
                "INSERT INTO db_scheme_version(version) VALUES (?)",
                (SCHEMA_VERSION,),
            )
            for tbl in ("clean_directorys", "clean_artists", "clean_albums",
                        "clean_genres", "clean_composers"):
                con.execute(f"DELETE FROM {tbl}")
            con.execute("DELETE FROM directorys")
            con.execute("INSERT OR REPLACE INTO directorys VALUES (1, ?)", (root,))
            con.execute("INSERT OR REPLACE INTO clean_directorys VALUES (1, ?)",
                        (root,))
            for i in range(1, tracks + 1):
                for base, clean, val in (
                    ("artists", "clean_artists", f"Fixture Artist {i}"),
                    ("albums", "clean_albums", f"Fixture Album {i}"),
                    ("genres", "clean_genres", f"Fixture Genre {i}"),
                    ("composers", "clean_composers", f"Fixture Composer {i}"),
                ):
                    con.execute(f"INSERT OR REPLACE INTO {base} VALUES (?, ?)",
                                (i, val))
                    con.execute(f"INSERT OR REPLACE INTO {clean} VALUES (?, ?)",
                                (i, val))
                con.execute(
                    "INSERT OR REPLACE INTO basic_track_data VALUES (?,?,?,?,?)",
                    (i, f"{i:02d}-fixture-track.mp3", 1, CLASS_AUDIO, 0),
                )
                row = (i, f"Fixture Track {i}", i, i, i, i, "2026", 0, i, 1,
                       180 + i, 0, 0, 0, 0, 0, 0)
                con.execute(
                    "INSERT OR REPLACE INTO audio_data VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", row)
                # clean twin carries the two extra clean_*_data columns
                con.execute(
                    "INSERT OR REPLACE INTO clean_audio_data VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", row + (0, i))
            con.execute("DELETE FROM tracklist_listing")
            con.execute(
                "INSERT INTO tracklist_listing VALUES (?,?,?,?,?)",
                (CLASS_AUDIO, "all_audio_tracklist", "All Audio", None,
                 CLASS_AUDIO),
            )
        return tracks
    finally:
        con.close()


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_db(path, expect_tracks=None):
    """Validate the fixture against the queries the shipped browse code uses."""
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        version = con.execute("SELECT version FROM db_scheme_version").fetchone()
        assert version and version[0] == SCHEMA_VERSION, f"version {version}"
        root = con.execute(
            "SELECT directory FROM directorys LIMIT 1 OFFSET 0").fetchone()
        assert root and root[0], f"directory {root}"
        n_basic = con.execute("SELECT COUNT(*) FROM basic_track_data").fetchone()[0]
        n_audio = con.execute(
            "SELECT COUNT(*) FROM basic_track_data WHERE class & ?",
            (CLASS_AUDIO,)).fetchone()[0]
        basic_albums = [r[0] for r in con.execute(
            "SELECT DISTINCT album FROM main.audio_combine_view ORDER BY album")]
        clean_albums = [r[0] for r in con.execute(
            "SELECT DISTINCT album FROM main.clean_audio_combine_view ORDER BY album")]
        one = con.execute(
            "SELECT ALL * FROM main.audio_combine_view WHERE track_id = 1"
        ).fetchone()
        assert one and one[5] == root[0], "combine view row/root"
        n_tl = con.execute(
            "SELECT COUNT(*) FROM all_audio_tracklist").fetchone()[0]
        assert n_audio == n_basic == len(basic_albums) == n_tl, (
            f"rows basic={n_basic} audio={n_audio} albums={len(basic_albums)} tl={n_tl}")
        # the clean family must serve the same rows, whichever mode is active
        assert clean_albums == basic_albums, (
            f"clean/basic album sets differ: {clean_albums} != {basic_albums}")
        if expect_tracks is not None:
            assert n_basic == expect_tracks, (
                f"expected {expect_tracks} rows, found {n_basic}")
        return dict(path=str(path), sha256=_sha256(path), device_db=True,
                    schema_version=version[0], root=root[0], rows=n_basic,
                    audio_rows=n_audio, albums=basic_albums)
    finally:
        con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="write a fixture device DB")
    b.add_argument("--out", required=True)
    b.add_argument("--tracks", type=int, default=3)
    b.add_argument("--device", default=DEFAULT_DEVICE)
    b.add_argument("--root", default=DEFAULT_ROOT)
    c = sub.add_parser("check", help="validate a fixture device DB")
    c.add_argument("--db", required=True)
    c.add_argument("--tracks", type=int, default=None)
    a = ap.parse_args(argv)

    if a.cmd == "build":
        n = build_db(a.out, tracks=a.tracks, device=a.device, root=a.root)
        facts = check_db(a.out, expect_tracks=n)
        print("NAC_MEDIA_CAS_FIXTURE_BUILT path={path} rows={rows} "
              "version={schema_version} sha256={sha256}".format(**facts))
        return 0
    facts = check_db(a.db, expect_tracks=a.tracks)
    print("NAC_MEDIA_CAS_FIXTURE_OK path={path} rows={rows} "
          "version={schema_version} sha256={sha256}".format(**facts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
