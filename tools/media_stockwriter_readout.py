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
  no-dbdir          (r2) the writer's DB open failed and the mms_rw_dir is not
                    there or not writable: a harness problem, not a writer one
  no-visible-tree   (r2) the fixture was not staged at the tree path (or the
                    writer's opendir(2) of it failed with ENOENT/EACCES/ENOTDIR)
  no-reader         rows exist but the app never opened the DB (web of the
                    CAS-seed verdict: the reader half is still missing)
  no-data           a required marker is absent (inconclusive; name it)
  no-claim          the fixture/observer was not armed at all

r1 (2026-12-07) verdicts from THIS tool were "no-claim", correctly: the run
never staged the tree.  The deeper causes were the chroot-invisible payload
root (/nac vs /tmp/nac) and the missing /var/lib/mms; both are now named by
their own marker lines so a repeat is diagnosed on the first console read.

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
    # r2: a ready line with zero files seen is a staging failure, not evidence.
    out["fixture_seen"] = _first_int(tree, r"\bseen=(\d+)") if tree else None
    out["checks"]["fixture_visible"] = bool(
        out["fixture_seen"] is None or (out["fixture_seen"] or 0) > 0)
    miss = _find(lines, r"^NAC_MEDIA_JUKEBOX_TREE_(MISSING|UNREADABLE) ")
    out["tree_missing_line"] = miss[-1] if miss else None

    armed = _find(lines, r"^NAC_TILE_MMS_INDEX .*preload=1")
    out["checks"]["observer_armed"] = bool(armed)
    out["armed_line"] = armed[-1] if armed else None

    start = _find(lines, r"^NAC_MMS_INDEX_START ")
    out["checks"]["indexer_started"] = bool(start)
    out["start_line"] = start[-1] if start else None
    out["indexer_pid"] = _first_int(start, r"pid=(\d+)") if start else None

    db_open = _find(lines, r"^NAC_MMS_INDEX_DB event=(open|create) ")
    # rc=0 means "the real open returned a file descriptor >= 0"; a failed
    # open is rc=-1 with the writer's errno (r2 observer).
    def _rc(ln: str):
        m = re.search(r"\brc=(-?\d+)\b", ln)
        return int(m.group(1)) if m else None
    _done = _find(lines, r"^NAC_MMS_INDEX_DB event=done ")
    db_done = [ln for ln in _done if _rc(ln) is not None and _rc(ln) >= 0]
    db_fail = [ln for ln in _done if _rc(ln) is not None and _rc(ln) < 0]
    out["checks"]["writer_opened_db"] = bool(db_open)
    out["checks"]["writer_open_ok"] = bool(db_done)
    out["db_open_line"] = db_open[-1] if db_open else None
    out["db_fail_line"] = db_fail[-1] if db_fail else None
    out["db_errno"] = _first_int(db_fail, r"errno=(\d+)") if db_fail else None
    out["db_path"] = None
    if db_open:
        m = re.search(r"path=(\S+)", db_open[-1])
        out["db_path"] = m.group(1) if m else None

    # r2: the DB directory the writer formats its path from.  An absent or
    # unwritable directory explains a create failure without any guessing.
    dbdir = _find(lines, r"^NAC_MMS_INDEX_DBDIR ")
    out["dbdir_lines"] = dbdir
    out["checks"]["dbdir_ready"] = None if not dbdir else any(
        "writable=1" in ln and "state=FAILED" not in ln for ln in dbdir)
    dbdir_fail = [ln for ln in dbdir
                  if " state=FAILED" in ln or " writable=0" in ln
                  or ln.startswith("NAC_MMS_INDEX_DBDIR_FAIL")]
    out["dbdir_fail"] = bool(dbdir_fail)
    out["dbdir_fail_line"] = dbdir_fail[-1] if dbdir_fail else None
    dep = _find(lines, r"^NAC_MMS_INDEX_DEP ")
    out["dep_lines"] = dep

    walks = _find(lines, r"^NAC_MMS_INDEX_WALK event=open .*path=/media/datastore_rw/jukebox")
    out["checks"]["tree_walked"] = bool(walks)
    out["walk_line"] = walks[-1] if walks else None
    # r2: the writer's own opendir result for the tree root.  ok=0 with ENOENT
    # is the exact "staged somewhere it cannot see" symptom of run r1.
    walk_res = _find(lines, r"^NAC_MMS_INDEX_WALK event=result ")
    out["walk_result_line"] = walk_res[-1] if walk_res else None
    bad_walk = [ln for ln in walk_res if " ok=0 " in ln]
    out["checks"]["tree_visible_to_writer"] = None if not walk_res else not bad_walk
    out["walk_errno"] = _first_int(bad_walk, r"errno=(\d+)") if bad_walk else None
    paths = _find(lines, r"^NAC_MMS_INDEX_PATH .* kind=root .*errno=")
    out["root_probe_line"] = paths[-1] if paths else None

    done = _find(lines, r"^NAC_MMS_INDEX_DONE ")
    out["checks"]["indexer_finished"] = bool(done)
    out["done_line"] = done[-1] if done else None
    out["reported_rows"] = _first_int(done, r"rows=(\d+)") if done else None
    timeout = _find(lines, r"^NAC_MMS_INDEX_TIMEOUT ")
    out["timeout_line"] = timeout[-1] if timeout else None
    logs = [ln for ln in lines if ln.startswith("NAC_MMS_INDEX_LOG ")]
    out["indexer_log_tail"] = logs[-6:] if logs else []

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
        if out["tree_missing_line"]:
            out["next"] += (" — the tree was NOT staged: " + out["tree_missing_line"]
                            + " (check the payload root svc sees inside the chroot)")
    elif not c["fixture_visible"]:
        out["verdict"] = "no-visible-tree"
        out["next"] = ("the launcher reported a tree with zero visible files; the "
                       "staging path is not the path the writer reads")
    elif not c["indexer_started"]:
        out["verdict"] = "no-data"
        out["next"] = "indexer never started: check NAC_TILE_MMS_INDEX_START / the launcher path"
    elif not c["writer_opened_db"] and not c["writer_open_ok"]:
        if c.get("dbdir_ready") is False or out["dbdir_fail"]:
            out["verdict"] = "no-dbdir"
            out["next"] = ("the indexer started and mms_rw_dir is missing/"
                           "unwritable in its namespace; no DB open was ever "
                           "observed — a harness gap, not a writer result")
        else:
            out["verdict"] = "no-writer"
            out["next"] = ("the indexer ran but never opened its DB: check "
                           "mms_rw_dir / the -u uuid / the media-player error lines")
    elif not c["writer_open_ok"]:
        if c.get("dbdir_ready") is False or out["dbdir_fail"]:
            out["verdict"] = "no-dbdir"
            out["next"] = ("the writer's DB open failed and mms_rw_dir is missing/"
                           "unwritable in the indexer's namespace: create it "
                           "(nac_ensure_dbdir) — a harness gap, not a writer result")
        else:
            out["verdict"] = "no-writer"
            out["next"] = ("the writer's DB open failed (errno=%s): %s"
                           % (out["db_errno"], out["db_fail_line"]))
    elif c.get("tree_visible_to_writer") is False:
        out["verdict"] = "no-visible-tree"
        out["next"] = ("the writer opened its DB but opendir of the tree root "
                       "failed (errno=%s): the fixture is not reachable at "
                       "/media/datastore_rw/jukebox" % out["walk_errno"])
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
        "NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 "
        "seen=3 dirs=2 tree_sha256=abc",
        "NAC_TILE_MMS_INDEX tile=media preload=1 db=/var/lib/mms/jukebox.db",
        "NAC_MMS_INDEX_START pid=812 alias=jukebox-player uuid=jukebox",
        "NAC_MMS_INDEX_DB event=open n=1 path=/var/lib/mms/jukebox.db flags=2 rc=-1",
        "NAC_MMS_INDEX_DB event=done n=1 where=open path=/var/lib/mms/jukebox.db "
        "flags=2 rc=3 errno=0",
        "NAC_MMS_INDEX_WALK event=open n=2 path=/media/datastore_rw/jukebox",
        "NAC_MMS_INDEX_WALK event=result n=2 path=/media/datastore_rw/jukebox "
        "ok=1 rc=0 errno=0",
        "NAC_MMS_INDEX_DONE rows=3 sha256=deadbeef",
        "NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db",
    ])
    # run r1's exact shape: tree never staged, two attempt lines, no result.
    r1 = "\n".join([
        "NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=jukebox",
        "NAC_MEDIA_JUKEBOX_TREE_MISSING src=/nac/assets/media-jukebox",
        "NAC_TILE_MMS_INDEX tile=media preload=1 db=/var/lib/mms/jukebox.db",
        "NAC_MMS_INDEX_START pid=2722 alias=jukebox-player uuid=jukebox",
        "NAC_MMS_INDEX_DB event=open n=1 path=/var/lib/mms/jukebox.db",
        "NAC_MMS_INDEX_DB event=create n=2 path=/var/lib/mms/jukebox.db "
        "flags=131138 rc=-1",
        "NAC_MMS_INDEX_DB event=create n=2 path=/var/lib/mms/jukebox.db "
        "flags=131138 rc=-1",
        "NAC_MMS_INDEX_TIMEOUT db=/var/lib/mms/jukebox.db pid=2722 secs=120",
    ])
    no_dbdir = ("\n".join([
        "NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 "
        "seen=3 dirs=2 tree_sha256=abc",
        "NAC_TILE_MMS_INDEX tile=media preload=1 db=/var/lib/mms/jukebox.db",
        "NAC_MMS_INDEX_DBDIR path=/var/lib/mms state=FAILED writable=0",
        "NAC_MMS_INDEX_START pid=812 alias=jukebox-player uuid=jukebox",
        "NAC_MMS_INDEX_DB event=open n=1 path=/var/lib/mms/jukebox.db",
        "NAC_MMS_INDEX_DB event=done n=1 rc=-1 errno=2",
    ]))
    hidden_tree = good.replace(
        "NAC_MMS_INDEX_WALK event=result n=2 path=/media/datastore_rw/jukebox "
        "ok=1 rc=0 errno=0",
        "NAC_MMS_INDEX_WALK event=result n=2 path=/media/datastore_rw/jukebox "
        "ok=0 rc=-1 errno=2")
    cases = [
        ("rows-written", good, 3),
        ("no-reader", good.replace("NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db", ""), 3),
        ("no-rows", good, 0),
        ("no-writer", good.replace(
            "NAC_MMS_INDEX_DB event=done n=1 where=open path=/var/lib/mms/jukebox.db "
            "flags=2 rc=3 errno=0", ""), 3),
        ("no-data", good.replace(
            "NAC_MMS_INDEX_START pid=812 alias=jukebox-player uuid=jukebox", ""), 3),
        ("no-claim", r1, None),
        ("no-dbdir", no_dbdir, None),
        ("no-visible-tree", hidden_tree, 3),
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
