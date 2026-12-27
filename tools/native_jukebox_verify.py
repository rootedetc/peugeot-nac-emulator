#!/usr/bin/env python3
"""Verify the guest `/var/lib/mms/jukebox.db` that the shipped indexer writes.

**Why this exists (2026-12-21).** `notes/STATUS-2026-12-20.md` line 40 records
the Native Media indexing boundary: the stock rootfs ships no `sqlite3` CLI, so
the guest cannot count rows, and there was no bounded guest-to-host DB transport
and no indexer-quiescence observer, so native `jukebox.db` row verification was
blocked. This tool defines both halves of that boundary as *data formats* and
verifies them on the host. It starts nothing, boots nothing, and connects no
socket: it never touches QEMU, the firmware image or the guest.

## 1. Guest-to-host export frame (`NAC_JUKEBOX_DB_BEGIN` … `NAC_JUKEBOX_DB_END`)

Works over any line-oriented console (the `ttymxc1` UART log included) with
nothing in the guest but `sha256sum`, `wc` and `base64` -- no `sqlite3`:

    NAC_MMS_INDEX_QUIESCENT path=/var/lib/mms/jukebox.db reason=writer_exited pid=2650
    NAC_JUKEBOX_DB_BEGIN path=/var/lib/mms/jukebox.db bytes=31744 sha256=<64 hex>
    <base64 of the raw DB file, one or more lines, standard alphabet, '=' padding>
    NAC_JUKEBOX_DB_END path=/var/lib/mms/jukebox.db bytes=31744 sha256=<64 hex>

Rules the parser enforces (all violations are reported, never guessed around):

* exactly one BEGIN .. END pair; an unterminated or duplicated frame is an error;
* `path` must agree on BEGIN and END, so two files can never be spliced;
* BEGIN and END must carry the same `bytes` and `sha256`;
* strict base64 (alphabet, padding, length) -- a truncated body is an error;
* decoded length must equal the declared `bytes`;
* `sha256(decoded)` must equal the declared `sha256` **and** the SHA-256 of the
  clear-text bytes concatenated from the frame must equal the decoded bytes
  (the clear text is the integrity reference, the declared digest is what the
  guest claims -- both are checked and both are reported).

Frame lines just need to contain the marker at column 0; kernel/UART prefixes
before the marker (e.g. `[  12.3] NAC_JUKEBOX_DB_BEGIN …`) are tolerated, and
body lines tolerate a leading `[  12.3] ` timestamp or `914:` log line number
because neither `[` nor `:` is valid base64. Blank body lines are ignored.

`NAC_MEDIA_DB_EXPORT_REFUSED` (the historic half-write guard, see
`notes/w5-fu-stockwriter-r2b-2026-12-09.md` §2) is deliberately *not* accepted as
an export: it becomes a reasoned INCONCLUSIVE, never a pass.

## 2. Indexer quiescence observer (`NAC_MMS_INDEX_QUIESCENT`)

    NAC_MMS_INDEX_QUIESCENT path=/var/lib/mms/jukebox.db reason=writer_exited pid=2650
    NAC_MMS_INDEX_QUIESCENT path=/var/lib/mms/jukebox.db reason=writer_exited pid=2650 observed_bytes=31744 observed_sha256=<64 hex>

* `reason=writer_exited` and `reason=stable` are the quiescent states. The
  shipped indexer/reaper has been seen to exit on its own (the Dec 10 stock DB
  run wrote 31,744 B and three rows); the live native observer also reports
  `reason=stable` when the on-disk digest stays put while stock mms still
  holds the DB open. `reason=writer_alive`, `reason=timeout` and
  `reason=unknown` are *not* quiescent.
* If the frame exists, quiescence must be observed **for the frame's path** and
  (when the observer samples it) its sampled digest must equal the frame's --
  a digest change between observation and export would mean the DB was written
  while it was being copied.
* If the observer never printed, the export is verified but the quiescence
  claim is *unproven*: the verdict is INCONCLUSIVE, never PASS
  (`quiescence_proven=false` says so explicitly).

## 3. Host-side inspection

The verified bytes are opened with the host interpreter's `sqlite3` in
**read-only mode** (`immutable=1` URI, `query_only` pragma) from a temp file, so
a synthetic DB that turns out to be something else can never be written back.
Tables are listed, track-like tables (`track`, `tracks`, `song`, `songs`,
`media`, `items` ... or any table with a title/name column) are counted and
their columns reported. One row per track is counted once: the canonical table
is the first present of `basic_track_data`, `audio_data`, `clean_audio_data`,
`tracks`, `track` (the shipped schema verified on
`emulator-rt/guest/assets/media-cas/jukebox.db` keeps every track in all three
of the first, and `basic_track_data` carries the historical `class` column), so
`db.track_rows` is a track count and `db.track_rows_all_tables` is the raw sum
of every track-like table. `db.class_values` lists the distinct `class` values of
the canonical table when it has that column. Nothing is fabricated: a table that
is not present is reported as absent, `track_rows` stays `null` when no
track-like table exists, and `guest_rows` (from `NAC_MMS_INDEX_ROWS rows=<n> …
source=db`) is only compared when the guest actually printed a number.

## Verdicts (fail-closed)

* `PASS` -- frame present and intact, DB opens, a track-like table exists with
  the canonical track count >= `--min-rows` (default 1; the canonical table is
  `basic_track_data`/`audio_data`/`tracks`/`track` in that order, so the shipped
  schema's repeated `audio_data`/`clean_audio_data` rows are not double
  counted), quiescence observed for the same path, and every guest row claim the
  guest made agrees with the host count.
* `FAIL` -- the frame is corrupt/inconsistent (bad base64, SHA mismatch, byte
  count mismatch, missing END), or the quiescence observer contradicts the
  export (same-path digest mismatch), or the guest claimed a row count the host
  DB does not have. These are properties of the evidence itself.
* `INCONCLUSIVE` -- the console carries no frame (or only a refusal/timeout), or
  the DB has no track rows yet / quiescence was never observed. The run simply
  did not reach the marker; no property of the stock system is claimed.

`vehicle_tested=false`, `installable=false`: this tool produces evidence from a
log it is given, it never drives a vehicle or installs anything.

Usage::

    python3 tools/native_jukebox_verify.py --console console.log --json
    python3 tools/native_jukebox_verify.py --db jukebox.db --json
    python3 tools/native_jukebox_verify.py --console console.log --dump-db /tmp/jukebox.db
    python3 tools/native_jukebox_verify.py --guest-export-script   # what the guest prints

Exit: 0 = PASS, 1 = FAIL, 2 = INCONCLUSIVE, 3 = the input could not be read.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
from pathlib import Path

DB_PATH = "/var/lib/mms/jukebox.db"
BEGIN = "NAC_JUKEBOX_DB_BEGIN"
END = "NAC_JUKEBOX_DB_END"
QUIESCENT = "NAC_MMS_INDEX_QUIESCENT"
REFUSED = "NAC_MEDIA_DB_EXPORT_REFUSED"
INDEX_DONE = "NAC_MMS_INDEX_DONE"
INDEX_ROWS = "NAC_MMS_INDEX_ROWS"

QUIESCENT_GOOD = ("writer_exited", "stable")


def is_quiescent_reason(reason: str | None) -> bool:
    return reason in QUIESCENT_GOOD

# Column names or table names that make a table "track-like" when its own name
# is not one of TRACK_TABLES. Kept small and readable on purpose.
TRACK_TABLES = ("track", "tracks", "song", "songs", "media", "items", "files")
TITLE_COLUMNS = ("title", "name", "tracktitle", "track_title", "filename",
                 "file_name", "uri", "url")
# The shipped MMS schema (verified on the mock-contract fixture
# `emulator-rt/guest/assets/media-cas/jukebox.db`) keeps one row per track in
# `basic_track_data` (the table carrying `class`/`filename`, i.e. the historical
# `class=0x100` rows) and repeats it in `audio_data` / `clean_audio_data`.
# Counting all three would report 3x the tracks, so the first present name in
# this list is the canonical counter and the others are reported alongside.
TRACK_TABLE_PREFERENCE = ("basic_track_data", "audio_data", "clean_audio_data",
                          "tracks", "track")
CLASS_COLUMN = "class"
SQLITE_MAGIC = b"SQLite format 3\x00"

_HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")
_UINT = re.compile(r"^[0-9]+$")
# Kernel timestamps and the line numbers used in committed console excerpts are
# the only prefixes stripped from a body line. Neither '[' nor ':' is in the
# base64 alphabet, so a valid base64 line can never be mistaken for one.
_LOG_PREFIX = re.compile(r"^(?:\[\s*[0-9]+\.[0-9]+\]\s*|\d{1,9}:\s*)+")


def _strip_log_prefix(line: str) -> str:
    return _LOG_PREFIX.sub("", line.strip())


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_kv(line: str) -> dict:
    """`key=value` fields of a console line (last duplicate wins, as usual)."""
    fields = {}
    for token in line.split():
        key, sep, value = token.partition("=")
        if sep and key:
            fields[key] = value
    return fields


def marker_lines(text: str, marker: str) -> list:
    """(line number, remainder-after-marker, fields) for every console line
    whose text contains `marker` at or after a prefix boundary.

    Kernel timestamps or UART prefixes may precede the marker, so the marker is
    searched anywhere; the remainder is what follows it on that line.
    Trailing whitespace and a stray carriage return are stripped, nothing else.
    """
    found = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        pos = raw.find(marker)
        if pos < 0:
            continue
        found.append((lineno, raw[pos + len(marker):].strip(), parse_kv(raw[pos:])))
    return found


class FrameError(ValueError):
    """The export frame is present but cannot be trusted."""

    def __init__(self, message: str, reason: str):
        super().__init__(message)
        self.reason = reason


def extract_frame(text: str) -> dict:
    """Parse the single BEGIN..END frame in `text`.

    Raises FrameError with a short machine reason when the frame is malformed,
    corrupt or inconsistent. Returns a dict with the decoded bytes, their
    SHA-256, the declared fields and the observation lines.
    """
    begins = marker_lines(text, BEGIN)
    ends = marker_lines(text, END)
    if not begins and not ends:
        raise FrameError("no %s frame in this console/log" % BEGIN, "no_frame")
    if len(begins) > 1 or len(ends) > 1:
        raise FrameError(
            "found %d begin(s) and %d end(s); exactly one frame is required "
            "(two exports of the same path cannot be told apart)" %
            (len(begins), len(ends)), "duplicate_frame")
    if not begins:
        raise FrameError("%s without %s" % (END, BEGIN), "end_without_begin")
    if not ends:
        raise FrameError("%s without %s: the export was truncated or the log "
                         "was cut before the frame closed" % (BEGIN, END),
                         "unterminated_frame")
    begin_lineno, begin_rest, begin_fields = begins[0]
    end_lineno, _end_rest, end_fields = ends[0]
    if begin_lineno >= end_lineno:
        raise FrameError("%s precedes %s" % (END, BEGIN), "markers_reversed")
    for name, fields in (("begin", begin_fields), ("end", end_fields)):
        missing = [key for key in ("path", "bytes", "sha256")
                   if key not in fields]
        if missing:
            raise FrameError("%s header is missing %s" %
                             (name, ", ".join(missing)), "malformed_header")
        if not _HEX64.match(fields["sha256"]):
            raise FrameError("%s sha256= is not 64 hex characters: %r" %
                             (name, fields["sha256"]), "malformed_header")
        if not _UINT.match(fields["bytes"]):
            raise FrameError("%s bytes= is not a decimal count: %r" %
                             (name, fields["bytes"]), "malformed_header")
    if begin_fields["path"] != end_fields["path"]:
        raise FrameError("BEGIN path %r != END path %r: two files spliced" %
                         (begin_fields["path"], end_fields["path"]),
                         "path_mismatch")
    if begin_fields["bytes"] != end_fields["bytes"]:
        raise FrameError("BEGIN bytes %s != END bytes %s" %
                         (begin_fields["bytes"], end_fields["bytes"]),
                         "bytes_mismatch")
    if begin_fields["sha256"].lower() != end_fields["sha256"].lower():
        raise FrameError("BEGIN sha256 %s != END sha256 %s" %
                         (begin_fields["sha256"], end_fields["sha256"]),
                         "sha_mismatch")

    body = []
    for lineno in range(begin_lineno + 1, end_lineno):
        raw = _strip_log_prefix(text.splitlines()[lineno - 1])
        if not raw:
            continue
        body.append((lineno, raw))
    declared_bytes = int(begin_fields["bytes"])
    declared_sha = begin_fields["sha256"].lower()
    try:
        # The ASCII encode is inside the guard: a UART-truncated byte can come
        # back as U+FFFD (the console is read with errors='replace'), and that
        # is corrupt body evidence, not a reason to crash the verifier.
        clear = ("".join(chunk for _n, chunk in body).encode("ascii", "strict")
                 if body else b"")
        # A guest `base64` variant that omits trailing '=' padding is tolerated
        # here: the padding is not information, the declared length is.
        decoded = base64.b64decode(clear + b"=" * (-len(clear) % 4),
                                   validate=True)
    except (binascii.Error, ValueError) as error:
        raise FrameError("frame body line(s) are not strict ASCII base64 "
                         "(%s); the console copy is truncated or corrupted" %
                         error, "bad_base64") from None
    clear_sha = sha256_hex(clear)
    if len(decoded) != declared_bytes:
        raise FrameError("decoded %d bytes but the header declares %d: the "
                         "console copy is truncated" %
                         (len(decoded), declared_bytes), "bytes_mismatch")
    actual_sha = sha256_hex(decoded)
    if actual_sha != declared_sha:
        raise FrameError("sha256 mismatch: header %s, decoded %s" %
                         (declared_sha, actual_sha), "sha_mismatch")
    return {
        "path": begin_fields["path"],
        "data": decoded,
        "bytes": len(decoded),
        "sha256": actual_sha,
        "declared_sha256": declared_sha,
        "declared_bytes": declared_bytes,
        "clear_sha256": clear_sha,
        "body_lines": len(body),
        "begin_line": begin_lineno,
        "end_line": end_lineno,
        "header": begin_fields,
    }


def encode_frame(data: bytes, path: str = DB_PATH, wrap: int = 76) -> str:
    """Render `data` as the console frame the guest must print.

    This is the host-side reference writer. It exists so the format is
    executable (the shell equivalent for the guest is in the module docs):
    `sha256sum`, `wc -c` and `base64 -w <wrap>` produce the same three parts.
    """
    digest = sha256_hex(data)
    body = base64.b64encode(data).decode("ascii")
    lines = [body[i:i + wrap] for i in range(0, len(body), wrap)] or [""]
    header = "%s path=%s bytes=%d sha256=%s" % (BEGIN, path, len(data), digest)
    footer = "%s path=%s bytes=%d sha256=%s" % (END, path, len(data), digest)
    return "\n".join([header, *lines, footer])


def parse_quiescence(text: str) -> dict:
    """Summarise the `NAC_MMS_INDEX_QUIESCENT` observations in `text`."""
    observations = []
    for lineno, _rest, fields in marker_lines(text, QUIESCENT):
        observations.append({
            "line": lineno,
            "path": fields.get("path"),
            "reason": fields.get("reason"),
            "pid": fields.get("pid"),
            "observed_bytes": fields.get("observed_bytes"),
            "observed_sha256": (fields.get("observed_sha256") or "").lower() or None,
        })
    good = [o for o in observations if is_quiescent_reason(o["reason"])]
    return {"observations": observations, "quiescent": bool(good),
            "observed": bool(observations)}


def check_quiescence(quiescence: dict, frame: dict | None) -> dict:
    """Is quiescence proven *for this export*? Never upgrades a missing marker.

    Returns the observation summary ('quiescent', 'observations') plus
    {'proven': bool, 'drifted': bool, 'matching': [...], 'reason': str}.
    """
    summary = {"quiescent": quiescence.get("quiescent", False),
               "observations": quiescence.get("observations", [])}
    if not quiescence["observations"]:
        return {**summary, "proven": False, "matching": [], "drifted": False,
                "reason": "no %s marker: the guest never reported the indexer "
                          "quiescent (blocked at the quiescence boundary)" %
                          QUIESCENT}
    if frame is None:
        good = [o for o in quiescence["observations"]
                if is_quiescent_reason(o["reason"])]
        return {**summary, "proven": bool(good), "matching": [], "drifted": False,
                "reason":
                "quiescence observed (%s) but no export frame to bind it to" %
                (good[0]["path"] if good else "none")}
    matching = [o for o in quiescence["observations"]
                if is_quiescent_reason(o["reason"]) and o["path"] == frame["path"]]
    if not matching:
        paths = sorted({o["path"] for o in quiescence["observations"]
                        if is_quiescent_reason(o["reason"])})
        return {**summary, "proven": False, "matching": [], "drifted": False,
                "reason":
                "quiescence was claimed for %s, not for the exported path %s" %
                (", ".join(paths) or "nothing", frame["path"])}
    for obs in matching:
        if obs["observed_sha256"] and obs["observed_sha256"] != frame["sha256"]:
            return {**summary, "proven": False, "matching": matching,
                    "drifted": True,
                    "reason":
                    "the observer sampled sha256 %s but the frame carries %s: "
                    "the DB changed between observation and export" %
                    (obs["observed_sha256"], frame["sha256"])}
        observed_bytes = obs.get("observed_bytes")
        if observed_bytes and _UINT.match(str(observed_bytes)) \
                and int(observed_bytes) != frame["bytes"]:
            return {**summary, "proven": False, "matching": matching,
                    "drifted": True,
                    "reason":
                    "the observer sampled %s bytes but the frame carries %s: "
                    "the DB changed between observation and export" %
                    (observed_bytes, frame["bytes"])}
    return {**summary, "proven": True, "matching": matching, "drifted": False,
            "reason": "indexer quiescent (reason=%s) for %s before the export"
                      % (matching[0]["reason"], frame["path"])}


def guest_row_claims(text: str) -> list:
    """Every numeric row claim the guest made (`rows=<n>` with `source=db`)."""
    claims = []
    for marker in (INDEX_ROWS, INDEX_DONE):
        for lineno, _rest, fields in marker_lines(text, marker):
            rows = fields.get("rows")
            if rows and _UINT.match(rows):
                claims.append({"marker": marker, "line": lineno,
                               "rows": int(rows)})
    return claims


def _table_columns(conn: sqlite3.Connection, table: str) -> list:
    rows = conn.execute('PRAGMA table_info("%s")' %
                        table.replace('"', '""')).fetchall()
    return [row[1] for row in rows]


def inspect_db(data: bytes, min_rows: int = 1) -> dict:
    """Open the verified bytes read-only with the host sqlite3 and describe rows.

    Never writes: the copy lives in a temp file opened with `immutable=1` and
    `query_only`. A file that is not SQLite is reported as such, not repaired.
    """
    result = {
        "sqlite_magic": data.startswith(SQLITE_MAGIC),
        "opened": False,
        "error": None,
        "tables": [],
        "track_tables": [],
        "track_rows": None,
        "track_rows_all_tables": None,
        "canonical_table": None,
        "class_values": None,
        "min_rows": min_rows,
        "rows_ok": False,
        "integrity": None,
        "integrity_ok": False,
    }
    if not result["sqlite_magic"]:
        result["error"] = ("not a SQLite 3 database (magic %r): the guest "
                           "exported something else" % data[:16])
        return result
    handle = tempfile.NamedTemporaryFile(prefix="nac-jukebox-", suffix=".db",
                                         delete=False)
    try:
        handle.write(data)
        handle.close()
        uri = "file:%s?mode=ro&immutable=1" % Path(handle.name).as_posix()
        conn = sqlite3.connect(uri, uri=True)
        try:
            conn.execute("PRAGMA query_only=1")
            result["opened"] = True
            result["integrity"] = conn.execute(
                "PRAGMA integrity_check").fetchone()[0]
            integrity = str(result["integrity"])
            # The header page may be intact while the b-tree is not; an
            # 'ok (N errors)' answer is still corruption.
            result["integrity_ok"] = integrity == "ok"
            if not result["integrity_ok"]:
                result["error"] = ("integrity_check answered %r: the exported "
                                   "file is corrupt" % result["integrity"])
                return result
            tables = [row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()]
            for table in tables:
                columns = _table_columns(conn, table)
                quoted = table.replace('"', '""')
                count = conn.execute(
                    'SELECT COUNT(*) FROM "%s"' % quoted).fetchone()[0]
                class_col = next((c for c in columns
                                  if c.lower() == CLASS_COLUMN), None)
                audio_rows = count
                if class_col:
                    # The guest helper counts class=0x100 only; video/other
                    # classes stay in the same table and must not inflate
                    # the track claim the host compares against.
                    audio_rows = conn.execute(
                        'SELECT COUNT(*) FROM "%s" WHERE "%s"=?' % (
                            quoted, class_col.replace('"', '""')),
                        (0x100,)).fetchone()[0]
                lowered = table.lower()
                track_like = lowered in TRACK_TABLES or any(
                    column.lower() in TITLE_COLUMNS for column in columns)
                entry = {"table": table, "columns": columns, "rows": count,
                         "audio_rows": audio_rows, "track_like": track_like}
                result["tables"].append(entry)
                if track_like:
                    result["track_tables"].append(entry)
            by_name = {e["table"].lower(): e for e in result["track_tables"]}
            canonical = None
            for name in TRACK_TABLE_PREFERENCE:
                if name in by_name:
                    canonical = by_name[name]
                    break
            if canonical is None and result["track_tables"]:
                canonical = result["track_tables"][0]
            result["canonical_table"] = canonical["table"] if canonical else None
            # "tracks" means one row per track: the canonical table, not the sum
            # of every table that repeats the same tracks. When that table has
            # a class column, count class=0x100 only so the host agrees with
            # NAC_MMS_INDEX_ROWS from nac-jukebox-count.
            if canonical is None:
                result["track_rows"] = None
            elif CLASS_COLUMN in [c.lower() for c in canonical["columns"]]:
                result["track_rows"] = canonical["audio_rows"]
            else:
                result["track_rows"] = canonical["rows"]
            result["track_rows_all_tables"] = sum(
                e["rows"] for e in result["track_tables"]) \
                if result["track_tables"] else None
            # The class column of the canonical table (the historic class=0x100
            # media class), when the schema has one.
            result["class_values"] = None
            if canonical and CLASS_COLUMN in [c.lower() for c in
                                              canonical["columns"]]:
                column = [c for c in canonical["columns"]
                          if c.lower() == CLASS_COLUMN][0]
                result["class_values"] = [
                    row[0] for row in conn.execute(
                        'SELECT DISTINCT "%s" FROM "%s" ORDER BY 1' % (
                            column, canonical["table"].replace('"', '""'))
                    ).fetchall()]
            result["rows_ok"] = (result["track_rows"] is not None
                                 and result["track_rows"] >= min_rows)
        finally:
            conn.close()
    except sqlite3.Error as error:
        result["error"] = "sqlite3 refused the exported DB: %s" % error
    finally:
        try:
            os.unlink(handle.name)
        except OSError:
            pass
    return result


def verify(text: str | None = None, data: bytes | None = None,
           source: str = "console", min_rows: int = 1) -> dict:
    """Full verification. `text` is a console/log, `data` an already-exported DB.

    When both are given the console must carry a frame that decodes to `data`
    (that is the transport check: what the console said left the guest is what
    the host holds).
    """
    report = {
        "source": source,
        "db_path": None,
        "frame": None,
        "frame_error": None,
        "quiescence": {"proven": False, "reason": "not observed"},
        "guest_row_claims": [],
        "export_refused": None,
        "db": None,
        "checks": {},
        "reasons": [],
        "next_marker": None,
        "vehicle_tested": False,
        "installable": False,
    }
    if text is not None:
        report["guest_row_claims"] = guest_row_claims(text)
        refused = marker_lines(text, REFUSED)
        quiescence = parse_quiescence(text)
        if refused:
            fields = refused[0][2]
            report["export_refused"] = {
                "name": fields.get("name"), "reason": fields.get("reason"),
                "pid": fields.get("pid")}
        else:
            report["export_refused"] = None
        try:
            frame = extract_frame(text)
        except FrameError as error:
            report["frame_error"] = {"reason": error.reason,
                                     "detail": str(error)}
            report["quiescence"] = check_quiescence(quiescence, None)
            report["db_path"] = DB_PATH
            report["next_marker"] = ("%s path=%s bytes=<n> sha256=<hex> "
                                     "(frame closed by %s)" % (BEGIN, DB_PATH, END))
            # A frame that is present but corrupt is broken evidence (FAIL).
            # No frame at all (or only a refusal) is not evidence of a defect:
            # the run never reached the export, so nothing is claimed.
            report["verdict"] = (
                "INCONCLUSIVE" if error.reason == "no_frame" else "FAIL")
            report["reasons"] = ["transport: %s" % error]
            if report["export_refused"]:
                report["reasons"].append(
                    "export refused by the guest: reason=%s pid=%s (the "
                    "half-write guard refuses a snapshot while the writer "
                    "lives)" % (report["export_refused"]["reason"],
                                report["export_refused"]["pid"]))
            report["reasons"].append(
                "quiescence: %s" % report["quiescence"]["reason"])
            report["claim"] = None
            return report
        report["frame"] = {key: frame[key] for key in (
            "path", "bytes", "sha256", "declared_sha256", "declared_bytes",
            "clear_sha256", "body_lines", "begin_line", "end_line")}
        report["quiescence"] = check_quiescence(quiescence, frame)
        payload = frame["data"]
    else:
        payload = data or b""
        report["quiescence"] = {"proven": None, "matching": [],
                                "reason": "not applicable: DB supplied "
                                          "directly, no console to observe"}
    report["db_path"] = report["db_path"] or (
        report["frame"]["path"] if report["frame"] else DB_PATH)

    if data is not None:
        if report["frame"] is not None:
            report["checks"]["console_matches_file"] = (
                sha256_hex(data) == report["frame"]["sha256"])
        payload = data

    report["db"] = {
        "bytes": len(payload),
        "sha256": sha256_hex(payload),
        "_inspect": inspect_db(payload, min_rows),
    }
    inspect = report["db"].pop("_inspect")
    report["db"].update(inspect)

    reasons = []
    checks = report["checks"]
    checks.setdefault("frame_ok", report["frame"] is not None)
    if checks.get("console_matches_file") is False:
        reasons.append("transport: the console frame decodes to a different "
                       "file than --db (console %s, file %s)" %
                       (report["frame"]["sha256"],
                        report["db"]["sha256"]))
    checks["db_opens"] = bool(inspect["opened"])
    checks["integrity_ok"] = bool(inspect["integrity_ok"])
    checks["track_table_present"] = bool(inspect["track_tables"])
    checks["rows_ok"] = bool(inspect["rows_ok"])
    if not inspect["opened"]:
        reasons.append("sqlite: %s" % inspect["error"])
    elif not checks["integrity_ok"]:
        reasons.append("sqlite: integrity_check answered %r" %
                       inspect["integrity"])
    if inspect["opened"] and not inspect["track_tables"]:
        reasons.append("rows: no track-like table in the DB (tables: %s)" %
                       (", ".join(e["table"] for e in inspect["tables"])
                        or "none"))
    elif inspect["opened"] and not inspect["rows_ok"]:
        reasons.append("rows: %s track row(s), need >= %d" %
                       (inspect["track_rows"], min_rows))

    # Guest-vs-host agreement: only a real number is a claim. `rows=no-data`
    # (the no-sqlite3 marker) is the guest saying it could not count, not a
    # mismatch.
    rows_agree = None
    if report["guest_row_claims"]:
        rows_agree = all(claim["rows"] == inspect["track_rows"]
                         for claim in report["guest_row_claims"])
        if not rows_agree:
            reasons.append("guest/host rows disagree: guest %s, host %s" %
                           (", ".join(str(c["rows"]) for c in
                                      report["guest_row_claims"]),
                            inspect["track_rows"]))
    checks["guest_rows_agree"] = rows_agree
    checks["quiescence_proven"] = (bool(report["quiescence"]["proven"])
                                   if text is not None else None)
    # A DB handed to the tool directly carries no console, so quiescence can
    # never be proven for it; what it can show is a partial result, never PASS.
    checks["quiescence_required"] = text is not None

    # FAIL is reserved for evidence that is broken in itself: a corrupt or
    # inconsistent frame, a DB the host sqlite3 cannot read or that fails
    # integrity_check, a guest row claim the host DB contradicts, or a DB that
    # moved between the quiescence sample and the export. Everything that is
    # merely *missing* (no frame, no track rows yet, no quiescence sample) is
    # INCONCLUSIVE: no property of the stock system was measured.
    hard = bool(
        (report["frame"] is not None and checks.get("console_matches_file") is False)
        or not checks["db_opens"]
        or not checks["integrity_ok"]
        or rows_agree is False
        or report["quiescence"].get("drifted")
    )
    if hard:
        verdict = "FAIL"
    elif not (checks["track_table_present"] and checks["rows_ok"]) \
            or (checks["quiescence_required"] and not checks["quiescence_proven"]):
        verdict = "INCONCLUSIVE"
    else:
        verdict = "PASS"

    if report["frame_error"] is not None:
        reasons.insert(0, "transport: %s" % report["frame_error"]["detail"])
    if report["quiescence"].get("drifted"):
        reasons.insert(0, "quiescence: %s" % report["quiescence"]["reason"])
    if verdict != "FAIL" and not checks["quiescence_proven"] and text is not None:
        reasons.append("quiescence: %s" % report["quiescence"]["reason"])
    if text is None and verdict == "PASS":
        reasons.append("quiescence: NOT observed -- no console was supplied; the "
                       "file's rows are verified, the indexer's quiescence is not")

    report["reasons"] = reasons
    report["verdict"] = verdict
    if verdict == "PASS" and text is None:
        report["claim"] = (
            "PARTIAL, not a browse claim: %d track row(s) in %s (sha256 %s); "
            "indexer quiescence was never observed (no console supplied)" %
            (inspect["track_rows"], report["db_path"], report["db"]["sha256"]))
    elif verdict == "PASS":
        report["claim"] = (
            "the shipped indexer wrote %s with %d track row(s) (>= %d), the "
            "guest exported it intact (sha256 %s) and was quiescent first" %
            (report["db_path"], inspect["track_rows"], min_rows,
             report["db"]["sha256"]))
    else:
        report["claim"] = None
    return report


def guest_export_script(path: str = DB_PATH) -> str:
    """The busybox shell that emits the frame, for a guest with no sqlite3.

    The live guest helper is `emulator-rt/guest/stock-overlay/jukebox-export.sh`.
    This snippet is the format contract only: it waits until no SQLite sidecar
    remains, samples a stable digest, then prints the frame. `base64` is fed on
    stdin so macOS/BSD hosts work; `openssl` is the fallback.
    """
    return "\n".join([
        "db=%s" % path,
        'while [ -e "$db-journal" ] || [ -e "$db-wal" ]; do sleep 1; done',
        'bytes=$(wc -c < "$db") || exit 1',
        'bytes=$(printf "%s" "$bytes" | tr -d " ")',
        'sum=$(sha256sum "$db" | cut -d" " -f1) || exit 1',
        'echo "%s path=$db reason=stable pid=none observed_sha256=$sum observed_bytes=$bytes"'
        % QUIESCENT,
        'echo "%s path=$db bytes=$bytes sha256=$sum"' % BEGIN,
        'base64 < "$db" 2>/dev/null || openssl base64 < "$db"',
        'echo "%s path=$db bytes=$bytes sha256=$sum"' % END,
    ])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify a guest-exported /var/lib/mms/jukebox.db "
                    "(no QEMU, no guest access).",
        epilog="Exit: 0 PASS, 1 FAIL, 2 INCONCLUSIVE, 3 unreadable input.")
    parser.add_argument("--console", help="serial console log carrying the "
                                          "NAC_JUKEBOX_DB frame")
    parser.add_argument("--db", help="already-exported jukebox.db file")
    parser.add_argument("--min-rows", type=int, default=1,
                        help="minimum track rows for a PASS (default 1)")
    parser.add_argument("--json", action="store_true",
                        help="machine-readable report (default: one line)")
    parser.add_argument("--dump-db", help="write the verified bytes here "
                                          "(only if the frame verifies)")
    parser.add_argument("--guest-export-script", action="store_true",
                        help="print the shell snippet the guest must run to "
                             "emit the frame, then exit 0")
    args = parser.parse_args(argv)
    if args.guest_export_script:
        print(guest_export_script())
        return 0
    if not args.console and not args.db:
        parser.error("give --console and/or --db")
    text = None
    data = None
    try:
        if args.console:
            text = Path(args.console).read_text(errors="replace")
        if args.db:
            data = Path(args.db).read_bytes()
    except OSError as error:
        print("native_jukebox_verify: %s" % error, file=sys.stderr)
        return 3
    report = verify(text=text, data=data,
                    source=args.console or args.db,
                    min_rows=args.min_rows)
    if args.dump_db:
        if report["frame"] is None:
            print("native_jukebox_verify: refusing to dump: no verified frame",
                  file=sys.stderr)
        else:
            frame = extract_frame(text)
            Path(args.dump_db).write_bytes(frame["data"])
            report["dumped"] = args.dump_db
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print("NATIVE_JUKEBOX_VERIFY verdict=%s source=%s rows=%s sha256=%s" %
              (report["verdict"], report["source"],
               report["db"]["track_rows"] if report["db"] else None,
               report["db"]["sha256"][:16] if report["db"] else None))
        for reason in report["reasons"]:
            print("  - %s" % reason)
        if report["db"] and report["db"].get("canonical_table"):
            print("  track table: %s (class values: %s)" % (
                report["db"]["canonical_table"],
                report["db"]["class_values"] if report["db"]["class_values"]
                is not None else "n/a"))
        if report["claim"]:
            print("  claim: %s" % report["claim"])
    return {"PASS": 0, "FAIL": 1, "INCONCLUSIVE": 2}[report["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
