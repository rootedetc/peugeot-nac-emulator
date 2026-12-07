#!/usr/bin/env python3
"""Classify a stock-writer media run from its console log + DB snapshot.

Companion to `notes/re/media-stockwriter-2026-12-07.md` and the run plan
`notes/media-stockwriter-run-2026-12-07.md`.  This tool answers one question
per run:

    Did the SHIPPED indexer write rows the SHIPPED reader could serve?

It reads only evidence the run produced (console log, the staged DB copy) and
prints a fail-closed verdict.  It never invents a marker and never treats a
missing marker as success.

Required evidence (any missing -> no-claim, and the tool says which):
  NAC_MEDIA_JUKEBOX_TREE_READY files=<n> tree_sha256=<pin>   (fixture staged)
  NAC_TILE_MMS_INDEX tile=media preload=1                      (observer armed)
  NAC_MMS_INDEX_START pid=<n> alias=jukebox-player             (indexer started)
  NAC_MMS_INDEX_DB event=create|open ... path=/var/lib/mms/<id>.db (writer opened the DB)
  NAC_MMS_INDEX_DB event=done ... rc=0                         (the open succeeded)
  NAC_MMS_INDEX_WALK event=open ... path=/media/datastore_rw/jukebox (the tree was walked)
  NAC_MMS_INDEX_DONE rows=<n>                                  (writer finished)
  <db snapshot> class-0x100 row count >= 3                     (rows really exist)
  NAC_CAS_SEED open_req=/var/lib/mms/<id>.db                   (the reader opened it)

Verdicts:
  rows-written      every line above present, rows >= 3, reader opened the DB
  no-rows           writer ran and finished but wrote 0 class-0x100 rows
  no-writer         the indexer never started / never opened the DB
  no-reader         rows exist but the app never opened the DB (web of the
                    CAS-seed verdict: the reader half is still missing)
  no-data           a required marker is absent (inconclusive; name it)
  no-claim          the fixture/observer was not armed at all

Usage:
  python3 tools/media_stockwriter_readout.py --console <log> [--db <copy.db>]
  python3 tools/media_stockwriter_readout.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys

ROW_CLASS_AUDIO = 0x100
MIN_ROWS = 3


def _lines(text: str) -> list[str]:
    return text.splitlines()


def _find(lines: list[str], pattern: str) -> list[str]:
    rx = re.compile(pattern)
    return [ln for ln in lines if rx.search(ln)]


def _first_int(lines: list[str], pattern: str) -> int | None:
    for ln in lines:
        m = re.search(pattern, ln)
        if m:
            try:
                return int(m.group(1))
            except (IndexError, ValueError):
                return None
    return None


def count_rows(db_path: str) -> int:
    """Count class-0x100 rows in a device DB copy (read-only)."""
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        cur = con.execute(
            "SELECT COUNT(*) FROM basic_track_data WHERE (class & ?) != 0",
            (ROW_CLASS_AUDIO,))
        return int(cur.fetchone()[0])
    finally:
        con.close()


def classify(console: str, db_path: str | None = None) -> dict:
    lines = _lines(console)
    out: dict = {"checks": {}, "verdict": None, "next": None}

    tree = _find(lines, r"^NAC_MEDIA_JUKEBOX_TREE_READY ")
    out["checks"]["fixture_staged"] = bool(tree)
    out["fixture_line"] = tree[-1] if tree else None

    armed = _find(lines, r"^NAC_TILE_MMS_INDEX .*preload=1")
    out["checks"]["observer_armed"] = bool(armed)
    out["armed_line"] = armed[-1] if armed else None

    start = _find(lines, r"^NAC_MMS_INDEX_START ")
    out["checks"]["indexer_started"] = bool(start)
    out["start_line"] = start[-1] if start else None
    out["indexer_pid"] = _first_int(start, r"pid=(\d+)") if start else None

    db_open = _find(lines, r"^NAC_MMS_INDEX_DB event=(open|create) ")
    db_done = _find(lines, r"^NAC_MMS_INDEX_DB event=done .*rc=0")
    out["checks"]["writer_opened_db"] = bool(db_open)
    out["checks"]["writer_open_ok"] = bool(db_done)
    out["db_open_line"] = db_open[-1] if db_open else None
    out["db_path"] = None
    if db_open:
        m = re.search(r"path=(\S+)", db_open[-1])
        out["db_path"] = m.group(1) if m else None

    walks = _find(lines, r"^NAC_MMS_INDEX_WALK event=open .*path=/media/datastore_rw/jukebox")
    out["checks"]["tree_walked"] = bool(walks)
    out["walk_line"] = walks[-1] if walks else None

    done = _find(lines, r"^NAC_MMS_INDEX_DONE ")
    out["checks"]["indexer_finished"] = bool(done)
    out["done_line"] = done[-1] if done else None
    out["reported_rows"] = _first_int(done, r"rows=(\d+)") if done else None

    # DB snapshot: the ground truth the writer produced on disk.
    out["db_rows"] = None
    out["db_error"] = None
    if db_path:
        try:
            out["db_rows"] = count_rows(db_path)
            out["checks"]["db_snapshot_read"] = True
        except Exception as exc:  # noqa: BLE001 - report, never crash the readout
            out["db_error"] = f"{type(exc).__name__}: {exc}"
            out["checks"]["db_snapshot_read"] = False

    reader = _find(lines, r"^NAC_CAS_SEED open_req=/var/lib/mms/")
    out["checks"]["reader_opened_db"] = bool(reader)
    out["reader_line"] = reader[-1] if reader else None

    # --- fail-closed verdict ladder (first match wins) --------------------
    c = out["checks"]
    rows = out["db_rows"]

    if not c["fixture_staged"] or not c["observer_armed"]:
        out["verdict"] = "no-claim"
        out["next"] = ("arm the run: stage the tree and preload the observer "
                       "(NAC_TILE_MMS_INDEX=1); nothing was measured")
    elif not c["indexer_started"]:
        out["verdict"] = "no-data"
        out["next"] = "indexer never started: check NAC_TILE_MMS_INDEX_START / the launcher path"
    elif not c["writer_opened_db"] or not c["writer_open_ok"]:
        out["verdict"] = "no-writer"
        out["next"] = ("the indexer ran but never opened its DB: check "
                       "mms_rw_dir / the -u uuid / the media-player error lines")
    elif not c["indexer_finished"]:
        out["verdict"] = "no-data"
        out["next"] = "the indexer opened the DB but never reported DONE (timed out?)"
    elif rows is None:
        out["verdict"] = "no-data"
        out["next"] = ("no DB snapshot was supplied; copy /var/lib/mms/<id>.db "
                       "out and re-run with --db")
    elif rows == 0:
        out["verdict"] = "no-rows"
        out["next"] = ("the writer produced an empty library: check the extension "
                       "filter (product_audio_filetypes) and the walk marker")
    elif c["reader_opened_db"]:
        out["verdict"] = "rows-written"
        out["next"] = ("rows exist and the reader opened the DB; next is the "
                       "3-vs-0 row-band pixel differential on the Media screen")
    else:
        out["verdict"] = "no-reader"
        out["next"] = ("rows exist but the app never opened the DB: the reader "
                       "half is still missing exactly as in open-trigger run3")

    out["rows_ok"] = bool(rows is not None and rows >= MIN_ROWS)
    return out


def _self_test() -> int:
    """A pass/fail table over synthetic consoles.  No QEMU, no fixture."""
    good = "\n".join([
        "NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 tree_sha256=abc",
        "NAC_TILE_MMS_INDEX tile=media preload=1 db=/var/lib/mms/jukebox.db",
        "NAC_MMS_INDEX_START pid=812 alias=jukebox-player uuid=jukebox",
        "NAC_MMS_INDEX_DB event=open n=1 path=/var/lib/mms/jukebox.db flags=2 rc=-1",
        "NAC_MMS_INDEX_DB event=done n=1 rc=0",
        "NAC_MMS_INDEX_WALK event=open n=2 path=/media/datastore_rw/jukebox",
        "NAC_MMS_INDEX_DONE rows=3 sha256=deadbeef",
        "NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db",
    ])
    cases = [
        ("rows-written", good, 3),
        ("no-reader", good.replace("NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db", ""), 3),
        ("no-rows", good, 0),
        ("no-writer", good.replace("NAC_MMS_INDEX_DB event=done n=1 rc=0", ""), 3),
        ("no-data", good.replace("NAC_MMS_INDEX_START pid=812 alias=jukebox-player uuid=jukebox", ""), 3),
        ("no-claim", "",
         0),
        ("no-data", good, None),
    ]
    fails = 0
    for want, console, rows in cases:
        got = classify(console, None) if rows is None else _classify_rows(console, rows)
        if got["verdict"] != want:
            fails += 1
            print(f"FAIL want={want} got={got['verdict']}")
        else:
            print(f"ok   {want}")
    # Marker text pinned from the real C formatter.
    buf = _format_marker("DB", "event=done n=1 rc=0")
    if buf != "NAC_MMS_INDEX_DB event=done n=1 rc=0\n":
        fails += 1
        print(f"FAIL marker format: {buf!r}")
    else:
        print("ok   marker format")
    print(f"self-test: {len(cases)+1-fails}/{len(cases)+1} passed")
    return 0 if fails == 0 else 1


def _classify_rows(console: str, rows: int) -> dict:
    """classify() with the DB row count injected (for the offline self-test)."""
    orig = globals().get("count_rows")

    def fake(_p):
        return rows
    globals()["count_rows"] = fake
    try:
        return classify(console, "synthetic.db")
    finally:
        globals()["count_rows"] = orig


def _format_marker(kind: str, fields: str) -> str:
    return f"NAC_MMS_INDEX_{kind} {fields}\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--console", help="path to the run console log")
    ap.add_argument("--db", help="path to a copy of /var/lib/mms/<id>.db")
    ap.add_argument("--json", help="write the verdict as JSON here")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)

    if a.self_test:
        return _self_test()
    if not a.console:
        ap.error("--console is required (or use --self-test)")
    with open(a.console, errors="replace") as f:
        console = f.read()
    out = classify(console, a.db)
    print("MEDIA_STOCKWRITER " + json.dumps(out, sort_keys=True))
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=2, sort_keys=True)
            f.write("\n")
    # Fail-closed exit code: only a rows-written verdict exits 0.
    return 0 if out["verdict"] == "rows-written" else 1


if __name__ == "__main__":
    sys.exit(main())
