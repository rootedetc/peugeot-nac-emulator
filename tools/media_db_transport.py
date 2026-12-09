#!/usr/bin/env python3
"""Reassemble the Media jukebox SQLite DB from the serial-console transport.

Companion to `emulator-rt/guest/nac-media-db-export.sh`.  The guest cannot
write into SIX_EVIDENCE (that is a HOST path), and the only guest->host
evidence channel in this lane is the serial console.  The exporter streams
the named DB as framed base64 records - per-chunk digest, whole-file size and
sha256 trailer - and this tool:

  * takes the LAST export attempt in the console (an earlier truncated
    attempt is discarded, a later truncated one makes the whole read a
    no-claim),
  * requires every chunk 0..count-1 exactly once (duplicate copies allowed
    only when they agree and their per-chunk digest checks),
  * verifies each chunk's length, the total size and the total sha256,
  * cross-checks the writer's own `NAC_MMS_INDEX_DONE ... sha256=` marker
    when it is present (a contradiction is a failure, an absent marker is
    not invented),
  * validates the SQLite header and `PRAGMA quick_check` before an atomic
    rename into place.

Any missing / duplicated / conflicting chunk, a truncated frame, a guest
refusal/abort, a size or sha mismatch, or a non-SQLite payload is a
fail-closed no-claim: the output file is not created or replaced.

Usage:
  python3 tools/media_db_transport.py --console <console.log> --out <copy.db>
  python3 tools/media_db_transport.py --console-dir <SIX_EVIDENCE> --out <copy.db>
  python3 tools/media_db_transport.py --console <console.log> --out <copy.db> \
      --json <verdict.json>
  python3 tools/media_db_transport.py --self-test

`six_tile_witness.py` keeps the raw serial capture in its temp run dir and
copies it into SIX_EVIDENCE as `console-<tag>.log` / `console-<tag>-end.log`
(tag = final, guest-exit, stalled, ...).  `--console-dir` selects the newest
`-end` copy (falling back to the newest `console-*.log`), so the recipe does
not have to guess a tag; the copy is the full serial log, not the bounded
SIX_* text sections.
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

NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}\.db$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
DATA_RE = re.compile(
    r"^SIX_MEDIA_DB seq=(\d{4}) sha=([0-9a-f]{8}) data=([A-Za-z0-9+/=]+)$")
SQLITE_MAGIC = b"SQLite format 3\x00"
DEFAULT_MAX = 1 << 20          # 1 MiB: the transport is opt-in and bounded
HARD_MAX = 8 << 20            # never trust a console with an unbounded frame
CHUNK_HARD_MAX = 1 << 20
BEGIN = "SIX_MEDIA_DB_BEGIN"
END = "SIX_MEDIA_DB_END"
DATA = "SIX_MEDIA_DB "
ABORT = "SIX_MEDIA_DB_ABORT"
REFUSED = "SIX_MEDIA_DB_REFUSED"


class BadField(ValueError):
    pass


def parse_fields(text: str) -> dict:
    """`k=v k=v` -> dict. Space-free values only; duplicates are an error."""
    out: dict = {}
    for tok in text.split():
        key, sep, value = tok.partition("=")
        if not sep or not key:
            raise BadField(f"field_without_value:{tok[:32]}")
        if key in out:
            raise BadField(f"duplicate_field:{key}")
        out[key] = value
    return out


def _keyword(line: str, word: str) -> bool:
    return line == word or line.startswith(word + " ")


def parse_frames(text: str):
    """(frames, refused) from console text. Noise lines are ignored."""
    frames: list = []
    refused: list = []
    cur = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.replace("\x00", "").rstrip()
        if _keyword(line, BEGIN):
            if cur is not None and cur["end"] is None and not cur["abort"]:
                cur["truncated"] = True
            cur = {"line": lineno, "begin": line, "begin_fields": None,
                   "end": None, "end_fields": None, "chunks": {},
                   "abort": None, "truncated": False, "errors": []}
            frames.append(cur)
            try:
                cur["begin_fields"] = parse_fields(line[len(BEGIN):].strip())
            except BadField as exc:
                cur["errors"].append(str(exc))
        elif _keyword(line, END):
            if cur is None:
                continue
            if cur["end"] is not None:
                cur["errors"].append("duplicate_end")
                continue
            cur["end"] = line
            try:
                cur["end_fields"] = parse_fields(line[len(END):].strip())
            except BadField as exc:
                cur["errors"].append(str(exc))
        elif _keyword(line, ABORT):
            if cur is not None:
                cur["abort"] = line
        elif _keyword(line, REFUSED):
            refused.append(line)
        elif line.startswith(DATA):
            m = DATA_RE.match(line)
            if cur is None:
                continue  # orphan record: its BEGIN was lost
            if cur["end"] is not None:
                cur["errors"].append(f"data_after_end:{lineno}")
                continue
            if not m:
                # A corrupted/truncated copy, not a protocol violation: the
                # per-chunk digest and the total sha decide. The other copy
                # (or a repeat run) can still carry this chunk.
                cur["dropped"] = cur.get("dropped", 0) + 1
                continue
            seq = int(m.group(1))
            cur["chunks"].setdefault(seq, []).append((m.group(2), m.group(3)))
    return frames, refused


def _verdict(reason=None, **extra) -> dict:
    out = {"ok": reason is None, "verdict": "db-exported" if reason is None
           else "no-claim", "reason": reason,
           "vehicle_tested": False, "installable": False}
    out.update(extra)
    return out


def _writer_done(text: str):
    """The LAST `NAC_MMS_INDEX_DONE ... db=<p> sha256=<hex>` fact, or None."""
    found = None
    for raw in text.splitlines():
        line = raw.replace("\x00", "").rstrip()
        if not line.startswith("NAC_MMS_INDEX_DONE "):
            continue
        m = re.search(r"\bdb=(\S+)", line)
        s = re.search(r"\bsha256=([0-9a-fA-F]{64})\b", line)
        if not m or not s:
            continue
        found = {"db": m.group(1), "sha256": s.group(1).lower()}
    return found


def decode_text(text: str, *, name: str = "jukebox.db",
                max_bytes: int = DEFAULT_MAX) -> dict:
    """Verify the last export attempt in `text`; return a verdict (+ data)."""
    if not NAME_RE.match(name or ""):
        return _verdict("bad_expected_name")
    if not 0 < max_bytes <= HARD_MAX:
        return _verdict("bad_max_bytes")

    frames, refused = parse_frames(text)
    base = {"name": name, "frames": len(frames)}
    if not frames:
        if refused:
            base["refused"] = refused[-1]
            return _verdict("guest_refused", **base)
        return _verdict("no_frame", **base)

    frame = frames[-1]
    base["frame_line"] = frame["line"]
    base["dropped_records"] = frame.get("dropped", 0)
    if frame["truncated"]:
        return _verdict("truncated_frame", **base)
    if frame["abort"]:
        base["abort"] = frame["abort"]
        return _verdict("guest_aborted", **base)
    if frame["end"] is None:
        return _verdict("incomplete_frame", **base)
    if frame["errors"]:
        base["errors"] = frame["errors"][:8]
        return _verdict("frame_errors", **base)

    b = frame["begin_fields"] or {}
    need = {"v", "name", "size", "chunk", "count", "copies", "sha256"}
    if need - b.keys():
        return _verdict("missing_begin_fields",
                        missing=sorted(need - b.keys()), **base)
    if b["v"] != "1":
        return _verdict("unsupported_version", version=b["v"], **base)
    if b["name"] != name:
        return _verdict("name_mismatch", got=b["name"], want=name, **base)
    if not NAME_RE.match(b["name"]):
        return _verdict("bad_name", got=b["name"], **base)
    try:
        size, chunk, count, copies = (int(b["size"]), int(b["chunk"]),
                                      int(b["count"]), int(b["copies"]))
    except ValueError:
        return _verdict("bad_number", **base)
    if size <= 0:
        return _verdict("empty", **base)
    if size > max_bytes:
        return _verdict("too_large", size=size, max=max_bytes, **base)
    if not 1 <= chunk <= CHUNK_HARD_MAX:
        return _verdict("bad_chunk", chunk=chunk, **base)
    if count != (size + chunk - 1) // chunk:
        return _verdict("count_mismatch", count=count, size=size,
                        chunk=chunk, **base)
    if count > 9999:
        return _verdict("too_many_chunks", count=count, **base)
    if copies not in (1, 2):
        return _verdict("bad_copies", copies=copies, **base)
    if not HEX64_RE.match(b["sha256"]):
        return _verdict("bad_sha_field", **base)

    e = frame["end_fields"] or {}
    need_end = {"v", "name", "size", "count", "sha256"}
    if need_end - e.keys():
        return _verdict("missing_end_fields",
                        missing=sorted(need_end - e.keys()), **base)
    for key in sorted(need_end):
        if e[key] != b[key]:
            return _verdict("end_mismatch", field=key, begin=b[key],
                            end=e[key], **base)

    extra = sorted(set(frame["chunks"]) - set(range(count)))
    if extra:
        return _verdict("unexpected_chunk", seq=extra[0], **base)

    pieces: list = []
    copies_ok = 0
    copies_bad = 0
    for seq in range(count):
        records = frame["chunks"].get(seq)
        if not records:
            return _verdict("missing_chunk", seq=seq, **base)
        valid: list = []
        for sha8, data in records:
            if hashlib.sha256(data.encode("ascii")).hexdigest()[:8] != sha8:
                copies_bad += 1
                continue
            try:
                raw = base64.b64decode(data, validate=True)
            except (binascii.Error, ValueError):
                copies_bad += 1
                continue
            valid.append(raw)
            copies_ok += 1
        if not valid:
            return _verdict("bad_chunk", seq=seq, **base)
        if len(set(valid)) != 1:
            return _verdict("conflicting_copies", seq=seq, **base)
        want = chunk if seq < count - 1 else size - chunk * (count - 1)
        if len(valid[0]) != want:
            return _verdict("chunk_length", seq=seq, got=len(valid[0]),
                            want=want, **base)
        pieces.append(valid[0])

    data = b"".join(pieces)
    digest = hashlib.sha256(data).hexdigest()
    if len(data) != size:
        return _verdict("size_mismatch", got=len(data), want=size, **base)
    if digest != b["sha256"]:
        return _verdict("sha_mismatch", got=digest, want=b["sha256"], **base)
    if not data.startswith(SQLITE_MAGIC):
        return _verdict("not_sqlite", **base)

    done = _writer_done(text)
    if done:
        base["writer_done_sha256"] = done["sha256"]
        if os.path.basename(done["db"]) == name:
            base["writer_done_matches"] = done["sha256"] == digest
            if done["sha256"] != digest:
                return _verdict("writer_sha_mismatch", got=digest,
                                writer=done["sha256"], **base)

    out = _verdict(bytes=len(data), sha256=digest, chunk=chunk, chunks=count,
                   copies=copies, copies_ok=copies_ok,
                   copies_rejected=copies_bad, **base)
    out["data"] = data
    return out


def select_console(evidence_dir) -> str | None:
    """Newest dumped console artifact: `console-*-end.log`, then any copy.

    The witness writes these full copies into SIX_EVIDENCE; the raw
    `console.log` stays in its temp run dir, so it is not a reliable evidence
    file. A `-end` copy is taken after the finish evidence dump, so it contains
    everything the earlier copy does plus the dump itself.
    """
    d = Path(evidence_dir)
    for pattern in ("console-*-end.log", "console-*.log"):
        cands = [p for p in d.glob(pattern) if p.is_file()]
        if cands:
            return str(max(cands, key=lambda p: (p.stat().st_mtime, p.name)))
    return None


def sqlite_quick_check(path: str) -> str:
    """'ok' for a healthy DB; the sqlite error/result text otherwise."""
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        return f"{type(exc).__name__}: {exc}"
    try:
        row = con.execute("PRAGMA quick_check").fetchone()
        return str(row[0]) if row else "no_result"
    except sqlite3.Error as exc:
        return f"{type(exc).__name__}: {exc}"
    finally:
        con.close()


def extract_text(text: str, out_path, *, name: str = "jukebox.db",
                 max_bytes: int = DEFAULT_MAX) -> dict:
    """Decode + verify console `text`, then atomically write `out_path`."""
    result = decode_text(text, name=name, max_bytes=max_bytes)
    data = result.pop("data", None)
    if not result["ok"]:
        return result
    out = Path(out_path)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".media-db-", dir=str(out.parent))
    except OSError as exc:
        return _verdict("out_unwritable", out=str(out),
                        detail=f"{type(exc).__name__}: {exc}")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        check = sqlite_quick_check(tmp)
        if check != "ok":
            os.unlink(tmp)
            result.update(ok=False, verdict="no-claim",
                          reason="sqlite_quick_check_failed",
                          sqlite_check=check)
            return result
        os.replace(tmp, out)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    result["out"] = str(out)
    return result


def extract_console(console_path, out_path, *, name: str = "jukebox.db",
                    max_bytes: int = DEFAULT_MAX) -> dict:
    """Read `console_path` and hand it to extract_text (same verdicts)."""
    try:
        text = Path(console_path).read_text(errors="replace")
    except OSError as exc:
        return _verdict("console_unreadable", console=str(console_path),
                        detail=f"{type(exc).__name__}: {exc}")
    result = extract_text(text, out_path, name=name, max_bytes=max_bytes)
    result["console"] = str(console_path)
    return result


# ----------------------------------------------------------------- self-test
def _frame(data: bytes, name: str = "jukebox.db", chunk: int = 48,
           copies: int = 2, *, total_sha: str | None = None,
           drop: int | None = None, corrupt=(), end: bool = True) -> str:
    """Guest-format records for `data` (mirrors nac-media-db-export.sh)."""
    count = (len(data) + chunk - 1) // chunk
    sha = hashlib.sha256(data).hexdigest()
    lines = [f"SIX_MEDIA_DB_BEGIN v=1 name={name} size={len(data)} "
             f"chunk={chunk} count={count} copies={copies} "
             f"sha256={total_sha or sha}"]
    for i in range(count):
        part = data[i * chunk:(i + 1) * chunk]
        b64 = base64.b64encode(part).decode()
        csha = hashlib.sha256(b64.encode()).hexdigest()[:8]
        if i == drop:
            continue
        for c in range(copies):
            if (i, c) in corrupt:
                bad = b64[:-4] + ("AAAA" if b64[-4:] != "AAAA" else "BBBB")
                lines.append(f"SIX_MEDIA_DB seq={i:04d} sha={csha} data={bad}")
            else:
                lines.append(f"SIX_MEDIA_DB seq={i:04d} sha={csha} data={b64}")
    if end:
        lines.append(f"SIX_MEDIA_DB_END v=1 name={name} size={len(data)} "
                     f"count={count} sha256={total_sha or sha}")
    return "\n".join(lines) + "\n"


def _self_test() -> int:
    tmp = tempfile.TemporaryDirectory()
    dbpath = os.path.join(tmp.name, "fixture.db")
    con = sqlite3.connect(dbpath)
    con.execute("CREATE TABLE t (x INTEGER)")
    con.executemany("INSERT INTO t VALUES (?)", [(i,) for i in range(30)])
    con.commit()
    con.close()
    data = Path(dbpath).read_bytes()

    cases = []

    def case(want_ok, label, text, **kw):
        got = decode_text(text, **kw)
        cases.append((want_ok == got["ok"], label, got.get("reason")))

    case(True, "good copies=2", _frame(data))
    case(True, "good copies=1", _frame(data, copies=1))
    case(False, "missing chunk", _frame(data, drop=1))
    case(True, "one corrupt copy survives", _frame(data, corrupt={(1, 0)}))
    case(False, "all copies corrupt", _frame(data, copies=1, corrupt={(1, 0)}))
    case(False, "total sha wrong", _frame(data, total_sha="0" * 64))
    case(False, "truncated frame", _frame(data, drop=None, end=False))
    inter = []
    for i, ln in enumerate(_frame(data).splitlines()):
        if i % 7 == 0:
            inter.append("[noise] unrelated HMI console line")
        inter.append(ln)
    case(True, "noise interleaved", "\n".join(inter) + "\n")
    case(False, "name mismatch", _frame(data, name="other.db"))
    case(False, "non-sqlite payload", _frame(b"not a database at all"))
    case(False, "too large", _frame(data), max_bytes=10)
    case(False, "later truncated attempt wins",
         _frame(data) + _frame(data, end=False))
    case(True, "earlier truncated attempt discarded",
         _frame(data, end=False) + _frame(data))
    case(False, "guest abort", _frame(data, end=False) +
         "SIX_MEDIA_DB_ABORT seq=0002 reason=changed_during_export\n")
    case(False, "guest refusal",
         "SIX_MEDIA_DB_REFUSED name=jukebox.db reason=not_sqlite\n")

    conflicts = _frame(data, copies=1)
    part = data[0:48]
    other = base64.b64encode(bytes(reversed(part))).decode()
    osha = hashlib.sha256(other.encode()).hexdigest()[:8]
    conflicts = conflicts.replace(
        "\n", f"\nSIX_MEDIA_DB seq=0000 sha={osha} data={other}\n", 1)
    case(False, "conflicting copies", conflicts)

    # extract_console: real file out, atomic, verified.
    console = os.path.join(tmp.name, "console.log")
    Path(console).write_text(_frame(data))
    out = os.path.join(tmp.name, "out.db")
    got = extract_console(console, out)
    cases.append((got["ok"] and Path(out).read_bytes() == data,
                  "extract round-trip", got.get("reason")))
    # A failed decode must not create the output.
    bad_console = os.path.join(tmp.name, "bad.log")
    Path(bad_console).write_text(_frame(data, drop=0))
    bad_out = os.path.join(tmp.name, "bad.db")
    got = extract_console(bad_console, bad_out)
    cases.append((not got["ok"] and not os.path.exists(bad_out),
                  "failure writes nothing", got.get("reason")))

    tmp.cleanup()
    fails = 0
    for ok, label, reason in cases:
        if ok:
            print(f"ok   {label}")
        else:
            fails += 1
            print(f"FAIL {label} reason={reason}")
    print(f"self-test: {len(cases) - fails}/{len(cases)} passed")
    return 0 if fails == 0 else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--console", help="run console log (serial capture)")
    ap.add_argument("--console-dir",
                    help="SIX_EVIDENCE dir: pick the newest "
                         "console-<tag>[-end].log the witness dumped")
    ap.add_argument("--out", help="where to write the verified DB copy")
    ap.add_argument("--name", default="jukebox.db",
                    help="expected DB basename (default: jukebox.db)")
    ap.add_argument("--max-bytes", type=int, default=DEFAULT_MAX,
                    help=f"hard size cap (default {DEFAULT_MAX}, "
                         f"max {HARD_MAX})")
    ap.add_argument("--json", help="write the verdict as JSON here")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)

    if a.self_test:
        return _self_test()
    if bool(a.console) == bool(a.console_dir) or not a.out:
        ap.error("exactly one of --console / --console-dir and --out are "
                 "required (or use --self-test)")
    console = a.console
    if console is None:
        console = select_console(a.console_dir)
    if console is None:
        result = _verdict("no_console_artifact",
                          console_dir=str(a.console_dir))
    else:
        result = extract_console(console, a.out, name=a.name,
                                 max_bytes=a.max_bytes)
    print("MEDIA_DB_TRANSPORT " + json.dumps(result, sort_keys=True))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(result, fh, indent=2, sort_keys=True)
            fh.write("\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
