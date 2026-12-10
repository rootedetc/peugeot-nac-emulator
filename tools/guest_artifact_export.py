#!/usr/bin/env python3
"""Host-side collector for guest finish artifacts (no QEMU).

Why this module exists
----------------------
The witness talks to the guest over the serial console only. Guest files such
as ``/tmp/nac-phone-mock.log``, ``/tmp/nac-wifi-mock.log``,
``/tmp/nac-profile-mock.log``, the per-tile app logs (``/tmp/nac-tile-apps/
<tile>.log``, ``/tmp/nac-hmi-*.log``, ``/tmp/nac-nav-*.log``) and the Media
jukebox DB live in the guest /tmp, which teardown discards, and SIX_EVIDENCE
is a HOST path the guest cannot write. ``emulator-rt/guest/nac-evidence.sh``
therefore streams each file over the console as framed base64 records, and
this module reassembles them into ``<evidence>/guest-logs/``,
``<evidence>/app-logs/`` and ``<evidence>/media-db/`` at witness finish.

Fail closed
-----------
A file is written only when its frame is complete, its chunk sequence is
contiguous, its declared exported size is within the cap, and the declared
sha256 matches the decoded bytes. Everything else is a named no-claim:

  ``absent``      the guest said the file does not exist (no file is written)
  ``no-data``     no frame at all for that name
  ``truncated``   BEGIN without END (the console lost the tail)
  ``hash-mismatch`` / ``size-mismatch`` / ``missing-chunk`` / ``corrupt-chunk``
  ``too-large``   the declared export exceeds the hard cap
  ``error``       the guest could not read the file

A partial frame never creates a file and a row count is never invented: the
Media DB row count is read from the verified copy with sqlite3 on the host,
and is ``null`` (with the error named) when it cannot be read.

The console format (one record per line, space-free values)
-----------------------------------------------------------
  SIX_GUEST_LOG_BEGIN name=<n> file_bytes=<n> export_bytes=<n> truncated=<0|1> sha256=<hex>
  SIX_GUEST_LOG_DATA name=<n> seq=<4d> <base64>
  SIX_GUEST_LOG_END name=<n> status=ok
  SIX_GUEST_LOG_ABSENT name=<n> path=<p>
  SIX_GUEST_LOG_ERROR name=<n> reason=<token>

Usage:
  python3 tools/guest_artifact_export.py --console <console.log> --evidence <dir>
  python3 tools/guest_artifact_export.py --console-dir <SIX_EVIDENCE> --evidence <dir>

``--console-dir`` reads the newest ``console-*-end.log`` the witness dumped
(same selector as ``tools/media_db_transport.py``).
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import media_db_transport as MEDIA  # noqa: E402
import media_stockwriter_readout as STOCK  # noqa: E402

# The three guest logs the finish dump exports. Names are the guest basenames:
# the same name is used for the frame and for the evidence file.
GUEST_LOGS = ("nac-phone-mock.log", "nac-wifi-mock.log", "nac-profile-mock.log")
LOG_MAX = 1 << 20            # 1 MiB exported per log (tail)
LOG_HARD_MAX = 1 << 20       # a console frame is never trusted beyond this
CHUNK_B64_MAX = 1024         # one DATA record's base64 payload
MEDIA_DB_MAX = 1 << 20       # same default as the Media transport
# B19: the full per-tile app logs (tile, HMI, nav, D-Bus watch) ride the same
# channel with their own cap. The guest caps at the same number and keeps the
# tail; the host refuses a declared export above it.
APP_LOG_MAX = 4 << 20
APP_LOG_HARD_MAX = 4 << 20

BEGIN = "SIX_GUEST_LOG_BEGIN"
END = "SIX_GUEST_LOG_END"
ABSENT = "SIX_GUEST_LOG_ABSENT"
ERROR = "SIX_GUEST_LOG_ERROR"
DATA = "SIX_GUEST_LOG_DATA"
DATA_RE = re.compile(
    r"^SIX_GUEST_LOG_DATA name=(\S+) seq=(\d{4}) ([A-Za-z0-9+/=]+)$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
LOG_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
APP_GROUP_RE = re.compile(
    r"^SIX_APP_LOG_GROUP group=(\S+) matches=(\d+)(?: globs=(\S+))?"
    r"(?: reason=(\S+))?$", re.M)
APP_SOURCE_RE = re.compile(r"^SIX_APP_LOG_SOURCE name=(\S+) path=(\S+)$", re.M)
# The climate mode's reduced DLT transfer (the 2026-12-10 slot-3 run overflowed
# the console with a whole-file export): the guest prints this line before the
# frame, naming the filter and the cap. `pattern` is last and runs to the end
# of the line because the default pattern itself contains spaces.
DLT_FILTER_RE = re.compile(
    r"^SIX_CLIMATE_DLT_FILTER mode=(\S+) keep_bytes=(\d+) source=(\S+) "
    r"pattern=(.+)$", re.M)
# Same shape for the phone lane's parent activation DLT export
# (SIX_PHONE_DLT_FILTER, nac-evidence.sh phone_lane_export).
PHONE_DLT_FILTER_RE = re.compile(
    r"^SIX_PHONE_DLT_FILTER mode=(\S+) keep_bytes=(\d+) source=(\S+) "
    r"pattern=(.+)$", re.M)
MEDIA_BEGIN_RE = re.compile(r"^SIX_MEDIA_DB_BEGIN\b.*\bname=(\S+)", re.M)
ROWS_RE = re.compile(
    r"^NAC_MMS_INDEX_ROWS rows=(\S+) class=0x100 source=(\S+)"
    r"(?: bytes=(\d+))?", re.M)
STUB_START_RE = re.compile(r"^SIX_PROFILE_STUB\s*$", re.M)
STUB_END = "SIX_PROFILE_STUB_END"


def parse_fields(text: str) -> dict:
    """``k=v k=v`` -> dict; a token without '=' or a duplicate key is an error."""
    out: dict = {}
    for tok in text.split():
        key, sep, value = tok.partition("=")
        if not sep or not key:
            raise ValueError(f"field_without_value:{tok[:32]}")
        if key in out:
            raise ValueError(f"duplicate_field:{key}")
        out[key] = value
    return out


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_log_frames(text: str) -> dict:
    """name -> [frame, ...] in console order (a later attempt wins later)."""
    frames: dict = {}
    for lineno, raw in enumerate((text or "").splitlines(), 1):
        line = raw.replace("\x00", "").rstrip()
        if line.startswith(BEGIN + " "):
            fields = None
            error = None
            try:
                fields = parse_fields(line[len(BEGIN):].strip())
            except ValueError as exc:
                error = str(exc)
            name = (fields or {}).get("name")
            frames.setdefault(name, []).append({
                "line": lineno, "begin": fields, "begin_error": error,
                "end": None, "absent": None, "error": None,
                "chunks": {}, "dropped": 0, "errors": []})
        elif line.startswith(DATA + " "):
            m = DATA_RE.match(line)
            if not m:
                # A corrupted record: count it on the frame it names (when the
                # name itself is still readable); the sequence check decides.
                nm = re.match(r"^SIX_GUEST_LOG_DATA name=(\S+) ", line)
                last = _last_open(frames, nm.group(1)) if nm else None
                if last is not None:
                    last["dropped"] += 1
                continue
            name, seq, payload = m.group(1), int(m.group(2)), m.group(3)
            last = _last_open(frames, name)
            if last is None:
                continue  # orphan: its BEGIN was lost
            if last["end"] is not None:
                last["errors"].append(f"data_after_end:{lineno}")
                continue
            last["chunks"].setdefault(seq, []).append(payload)
        elif line.startswith(END + " "):
            fields = _safe_fields(line[len(END):].strip())
            name = (fields or {}).get("name")
            last = _last_open(frames, name)
            if last is not None:
                last["end"] = fields
            else:
                frames.setdefault(None, []).append({
                    "line": lineno, "begin": None, "begin_error": None,
                    "end": fields, "absent": None, "error": None,
                    "chunks": {}, "dropped": 0,
                    "errors": ["end_without_begin"]})
        elif line.startswith(ABSENT + " "):
            fields = _safe_fields(line[len(ABSENT):].strip())
            name = (fields or {}).get("name")
            frames.setdefault(name, []).append({
                "line": lineno, "begin": None, "begin_error": None,
                "end": None, "absent": fields, "error": None,
                "chunks": {}, "dropped": 0, "errors": []})
        elif line.startswith(ERROR + " "):
            fields = _safe_fields(line[len(ERROR):].strip())
            name = (fields or {}).get("name")
            frames.setdefault(name, []).append({
                "line": lineno, "begin": None, "begin_error": None,
                "end": None, "absent": None, "error": fields,
                "chunks": {}, "dropped": 0, "errors": []})
    return frames


def _safe_fields(text: str):
    try:
        return parse_fields(text)
    except ValueError:
        return None


def _last_open(frames: dict, name=None):
    """Newest frame for name that has no END yet (or the newest at all)."""
    pool = frames.get(name) if name is not None else [
        f for rows in frames.values() for f in rows]
    if not pool:
        return None
    for frame in reversed(pool):
        if frame["end"] is None and frame["absent"] is None \
                and frame["error"] is None:
            return frame
    return None


def _eval_log_frame(frame, max_bytes: int,
                    hard_max: int = LOG_HARD_MAX) -> dict:
    """One frame -> a manifest record (with `data` only when verified)."""
    if frame is None:
        return {"status": "no-data"}
    if frame["absent"] is not None:
        return {"status": "absent",
                "path": frame["absent"].get("path")}
    if frame["error"] is not None:
        return {"status": "error", "reason": frame["error"].get("reason")}
    if frame["end"] is None:
        return {"status": "truncated"}
    if frame["end"].get("status") != "ok":
        return {"status": "error",
                "reason": frame["end"].get("status") or "end_without_status"}
    b = frame["begin"] or {}
    if frame["begin_error"]:
        return {"status": "bad-frame", "reason": frame["begin_error"]}
    need = ("name", "file_bytes", "export_bytes", "truncated", "sha256")
    if any(k not in b for k in need):
        return {"status": "bad-frame",
                "reason": "missing_begin_fields",
                "missing": sorted(k for k in need if k not in b)}
    file_bytes, export_bytes = _int(b["file_bytes"]), _int(b["export_bytes"])
    trunc, sha = _int(b["truncated"]), b["sha256"]
    if file_bytes is None or file_bytes < 0:
        return {"status": "bad-frame", "reason": "bad_file_bytes"}
    if export_bytes is None or export_bytes < 0:
        return {"status": "bad-frame", "reason": "bad_export_bytes"}
    if export_bytes > max_bytes or export_bytes > hard_max:
        return {"status": "too-large", "export_bytes": export_bytes,
                "max": min(max_bytes, hard_max)}
    if export_bytes > file_bytes:
        return {"status": "bad-frame", "reason": "export_gt_file",
                "file_bytes": file_bytes, "export_bytes": export_bytes}
    if trunc not in (0, 1) or trunc != int(file_bytes > export_bytes):
        return {"status": "bad-frame", "reason": "truncated_flag",
                "truncated": b["truncated"], "file_bytes": file_bytes,
                "export_bytes": export_bytes}
    if not HEX64_RE.match(sha or ""):
        return {"status": "bad-frame", "reason": "bad_sha_field"}
    if frame["errors"]:
        return {"status": "bad-frame", "reason": frame["errors"][0]}

    seqs = sorted(frame["chunks"])
    if seqs != list(range(len(seqs))):
        return {"status": "missing-chunk",
                "have": len(seqs), "want_max": seqs[-1] if seqs else None}
    parts = []
    for seq in seqs:
        copies = set(frame["chunks"][seq])
        if len(copies) != 1:
            return {"status": "conflicting-copies", "seq": seq}
        payload = copies.pop()
        if len(payload) > CHUNK_B64_MAX:
            return {"status": "corrupt-chunk", "seq": seq,
                    "reason": "chunk_too_long"}
        try:
            parts.append(base64.b64decode(payload, validate=True))
        except (binascii.Error, ValueError):
            return {"status": "corrupt-chunk", "seq": seq}
    data = b"".join(parts)
    if len(data) != export_bytes:
        return {"status": "size-mismatch", "got": len(data),
                "want": export_bytes}
    got = hashlib.sha256(data).hexdigest()
    if got != sha:
        return {"status": "hash-mismatch", "got": got, "want": sha}
    return {"status": "exported", "bytes": export_bytes,
            "file_bytes": file_bytes, "truncated": bool(trunc),
            "sha256": got, "chunks": len(seqs),
            "dropped_records": frame["dropped"], "data": data}


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".guest-artifact-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def export_guest_logs(text: str, evidence_dir, *, names=GUEST_LOGS,
                      max_bytes: int = LOG_MAX) -> dict:
    """Reassemble the framed guest logs; write only verified files."""
    frames = parse_log_frames(text or "")
    dest = Path(evidence_dir) / "guest-logs"
    manifest: dict = {}
    for name in names:
        if not LOG_NAME_RE.match(name):
            manifest[name] = {"status": "bad-name"}
            continue
        attempts = frames.get(name) or []
        rec = _eval_log_frame(attempts[-1] if attempts else None, max_bytes)
        rec["attempts"] = len(attempts)
        data = rec.pop("data", None)
        if rec.get("status") == "exported":
            _atomic_write(dest / name, data)
            rec["path"] = str(dest / name)
        manifest[name] = rec
    return manifest


def parse_app_log_index(text: str) -> dict:
    """Newest GROUP/SOURCE declarations from the guest app-log block.

    A re-sent dump repeats the lines; the newest declaration wins, exactly
    like the newest frame wins in ``parse_log_frames``.
    """
    groups: dict = {}
    sources: dict = {}
    for m in APP_GROUP_RE.finditer(text or ""):
        groups[m.group(1)] = {"matches": int(m.group(2)),
                              "globs": m.group(3),
                              "reason": m.group(4)}
    for m in APP_SOURCE_RE.finditer(text or ""):
        sources[m.group(1)] = m.group(2)
    return {"groups": groups, "sources": sources}


def export_app_logs(text: str, evidence_dir, *,
                    max_bytes: int = APP_LOG_MAX) -> dict:
    """Reassemble the full per-tile app logs; write only verified files.

    The guest names every frame after the guest basename and declares its
    source path in a ``SIX_APP_LOG_SOURCE`` line. A group with no matching
    file is recorded as ``absent`` (matches=0), never as an empty log. The
    same frame rules as the mock logs apply (complete, contiguous, within the
    cap, sha256 verified); a truncated file keeps the guest's tail with
    ``truncated=true`` plus the original size and the sha256 of what was
    exported.
    """
    frames = parse_log_frames(text or "")
    index = parse_app_log_index(text or "")
    dest = Path(evidence_dir) / "app-logs"
    files: dict = {}
    for name, source in index["sources"].items():
        if not LOG_NAME_RE.match(name):
            files[name] = {"status": "bad-name", "source": source}
            continue
        attempts = frames.get(name) or []
        rec = _eval_log_frame(attempts[-1] if attempts else None, max_bytes,
                              hard_max=APP_LOG_HARD_MAX)
        rec["source"] = source
        rec["attempts"] = len(attempts)
        data = rec.pop("data", None)
        if rec.get("status") == "exported":
            _atomic_write(dest / name, data)
            rec["path"] = str(dest / name)
        files[name] = rec
    groups: dict = {}
    for group, info in index["groups"].items():
        rec = {"matches": info["matches"], "globs": info["globs"]}
        if info.get("reason"):
            # e.g. no-tile / invalid-tile: the absence is explicit, not a 0
            # that could be mistaken for "the glob was not tried".
            rec["reason"] = info["reason"]
        if info["matches"] == 0:
            rec["status"] = "absent"
        groups[group] = rec
    out: dict = {"cap_bytes": max_bytes, "files": files, "groups": groups}
    if not index["groups"] and not index["sources"]:
        out["status"] = "no-data"
    return out


def _last_media_name(text: str):
    found = MEDIA_BEGIN_RE.findall(text or "")
    return found[-1] if found else None


def parse_guest_rows(text: str) -> dict | None:
    """The newest guest-side ``NAC_MMS_INDEX_ROWS`` line, if any."""
    rows = ROWS_RE.findall(text or "")
    if not rows:
        return None
    raw, source, byte_count = rows[-1]
    return {"rows": int(raw) if raw.isdigit() else None,
            "raw": raw, "source": source,
            "bytes": int(byte_count) if byte_count else None}


def export_media_db(text: str, evidence_dir, *, name: str | None = None,
                    max_bytes: int = MEDIA_DB_MAX) -> dict:
    """Verify the console DB transport and write the copy + row count."""
    name = name or _last_media_name(text) or "jukebox.db"
    if not MEDIA.NAME_RE.match(name):
        return {"ok": False, "verdict": "no-data", "reason": "bad_name",
                "name": name}
    out = Path(evidence_dir) / "media-db" / name
    res = MEDIA.extract_text(text, out, name=name, max_bytes=max_bytes)
    rec = {"name": name,
           "ok": bool(res.get("ok")),
           "verdict": res.get("verdict"),
           "reason": res.get("reason")}
    for key in ("bytes", "sha256", "frame_line", "dropped_records",
                "copies_ok", "copies_rejected", "writer_done_sha256",
                "writer_done_matches"):
        if res.get(key) is not None:
            rec[key] = res[key]
    if res.get("ok"):
        rec["path"] = str(out)
        # Rows come from the verified copy only. sqlite3 runs on the HOST
        # here; the guest's own count (when it has sqlite3) is kept next to it
        # and the two must agree for a `rows` claim.
        try:
            rec["rows_class_0x100"] = STOCK.count_rows(str(out))
        except Exception as exc:  # noqa: BLE001 - never invent a count
            rec["rows_class_0x100"] = None
            rec["rows_error"] = f"{type(exc).__name__}: {exc}"
        guest = parse_guest_rows(text)
        if guest:
            rec["guest_rows"] = guest
            if (guest["rows"] is not None
                    and rec.get("rows_class_0x100") is not None):
                rec["rows_agree"] = guest["rows"] == rec["rows_class_0x100"]
    return rec


def parse_dlt_filter(text: str) -> dict | None:
    """The newest SIX_CLIMATE_DLT_FILTER line, or None.

    The climate mode emits it before the reduced DLT frame; the newest line
    wins, like every other repeated declaration here.
    """
    return _parse_dlt_filter_line(DLT_FILTER_RE, text)


def parse_phone_dlt_filter(text: str) -> dict | None:
    """The newest SIX_PHONE_DLT_FILTER line, or None (same shape as climate)."""
    return _parse_dlt_filter_line(PHONE_DLT_FILTER_RE, text)


def _parse_dlt_filter_line(regex: re.Pattern, text: str) -> dict | None:
    hits = regex.findall(text or "")
    if not hits:
        return None
    mode, keep, source, pattern = hits[-1]
    return {"mode": mode, "keep_bytes": int(keep),
            "source": source, "pattern": pattern.strip()}


def parse_profile_stub_summary(text: str) -> dict:
    """Counts from the newest SIX_PROFILE_STUB block (READY/REGISTER/...)."""
    starts = [m for m in STUB_START_RE.finditer(text or "")]
    if not starts:
        return {"present": False}
    start = starts[-1].end()
    end = text.find(STUB_END, start)
    block = text[start:end if end >= 0 else len(text)]
    counts: dict = {}
    log: dict = {}
    for line in block.splitlines():
        if line.startswith("SIX_PROFILE_STUB_COUNT "):
            for tok in line.split()[1:]:
                key, sep, value = tok.partition("=")
                if not sep:
                    continue
                counts[key] = int(value) if value.lstrip("-").isdigit() \
                    else value
        elif line.startswith("SIX_PROFILE_STUB_LOG "):
            for tok in line.split()[1:]:
                key, sep, value = tok.partition("=")
                if sep:
                    log[key] = value
    return {"present": True, "completed": end >= 0,
            "log": log, "counts": counts}


def collect_finish_artifacts(text: str, evidence_dir, *,
                             media_db_enabled: bool = False,
                             media_db_name: str | None = None) -> dict:
    """Write guest-logs/, media-db/ + the JSON manifests; return the manifest."""
    ev = Path(evidence_dir)
    ev.mkdir(parents=True, exist_ok=True)
    manifest = {
        "guest_logs": export_guest_logs(text, ev),
        "app_logs": export_app_logs(text, ev),
        "profile_stub": parse_profile_stub_summary(text),
        "log_max_bytes": LOG_MAX,
        "app_log_max_bytes": APP_LOG_MAX,
        "vehicle_tested": False,
        "installable": False,
    }
    # The reduced climate DLT transfer is self-describing: when the guest said
    # what it filtered, record it next to the frame it belongs to.
    dlt_filter = parse_dlt_filter(text)
    if dlt_filter:
        manifest["climate_dlt_filter"] = dlt_filter
    phone_filter = parse_phone_dlt_filter(text)
    if phone_filter:
        manifest["phone_dlt_filter"] = phone_filter
    media_frames = bool(MEDIA_BEGIN_RE.search(text or "")) or \
        "SIX_MEDIA_DB_REFUSED" in (text or "") or \
        "SIX_MEDIA_DB_ABORT" in (text or "")
    if media_db_enabled or media_frames:
        manifest["media_db"] = export_media_db(
            text, ev, name=media_db_name)
        (ev / "media-db.json").write_text(
            json.dumps(manifest["media_db"], indent=2, sort_keys=True) + "\n")
    (ev / "guest-artifacts.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--console", help="run console log (serial capture)")
    ap.add_argument("--console-dir",
                    help="SIX_EVIDENCE dir: newest console-<tag>[-end].log")
    ap.add_argument("--evidence", required=True,
                    help="where guest-logs/ and media-db/ are written")
    ap.add_argument("--media-db", action="store_true",
                    help="also collect the Media DB frame")
    ap.add_argument("--name", default=None, help="expected Media DB basename")
    a = ap.parse_args(argv)
    if bool(a.console) == bool(a.console_dir):
        ap.error("exactly one of --console / --console-dir is required")
    console = a.console or MEDIA.select_console(a.console_dir)
    if console is None:
        print("GUEST_ARTIFACTS " + json.dumps(
            {"ok": False, "reason": "no_console_artifact"}, sort_keys=True))
        return 1
    try:
        text = Path(console).read_text(errors="replace")
    except OSError as exc:
        print("GUEST_ARTIFACTS " + json.dumps(
            {"ok": False, "reason": "console_unreadable",
             "detail": f"{type(exc).__name__}: {exc}"}, sort_keys=True))
        return 1
    got = collect_finish_artifacts(text, a.evidence,
                                  media_db_enabled=a.media_db,
                                  media_db_name=a.name)
    print("GUEST_ARTIFACTS " + json.dumps(got, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
