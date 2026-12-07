#!/usr/bin/env python3
"""Media CAS open-trigger discriminator: moment recorder and verdict logic.

Companion to `notes/media-open-trigger-run-2026-12-07.md` and the observer
`emulator-rt/guest-src/nac_cas_seed.c`.

The static RE (`notes/re/media-mock-contract-2026-12-07.md` §3) found no
statically discoverable caller of `MMSCasController::openDb` (0x37c32b48) in
any Media binary, so whether the shipped reader ever opens
`/var/lib/mms/<id>.db` is a *runtime* question. This module records the three
moments the discriminator run must separate:

    moment 1  app launch              -> expect zero CAS opens
    moment 2  SOURCES via stock focus/activate channel
    moment 3  per-device select on com.contiautomotive.Multimedia.AudioManager

Accept line::

    NAC_CAS_SEED open_req=/var/lib/mms/<id>.db

The verdict rule is deliberately tiny and fail-closed, and is unit-tested
against synthetic logs without QEMU:

  * a line seen for the first time in moment N proves the open is live and was
    reached by moment N;
  * the same line already present at moment 1 means the open is a launch
    trigger (still live, but a different result);
  * absent in all three moments = the in-process CAS read is dead code for the
    local store, and G5 moves to the stock-writer branch.

Nothing here runs a guest, draws a frame or claims a row. It only classifies
marker text. `vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import re

ACCEPT_PREFIX = "NAC_CAS_SEED open_req="
DONE_PREFIX = "NAC_CAS_SEED open_done"
CLOSE_DONE_PREFIX = "NAC_CAS_SEED_NO_REAL"
STAT_PREFIX = "NAC_STAT_SPY"
DEFAULT_MMS_DIR = "/var/lib/mms"

MOMENTS = ("launch", "sources", "select")

_OPEN_REQ_RE = re.compile(
    r"NAC_CAS_SEED open_req=(?P<path>\S+)")
_OPEN_DONE_RE = re.compile(
    r"NAC_CAS_SEED open_done n=(?P<n>\d+) path=(?P<path>\S+) "
    r"rc=(?P<rc>-?\d+) clean=(?P<clean>-?\d+)")
_STAT_OPEN_RE = re.compile(
    r"NAC_STAT_SPY (?:open|open64|fopen|__xstat64?|openat) .*?path=(?P<path>\S+)")


def is_cas_path(path: str, mms_dir: str = DEFAULT_MMS_DIR) -> bool:
    """True for the device CAS DB, False for the settings DB and everything else.

    `mms_settings.db` is schema version 2 and is never the media reader's
    device open (`notes/re/media-mock-contract-2026-12-07.md` §4.2), so an open
    of it must not satisfy the accept line.
    """
    if not path:
        return False
    base = path.rsplit("/", 1)[-1]
    if base == "mms_settings.db":
        return False
    return path.startswith(mms_dir.rstrip("/") + "/") and base.endswith(".db")


def parse_open_events(text: str, mms_dir: str = DEFAULT_MMS_DIR) -> list[dict]:
    """Every CAS open observation in `text`, in order.

    Both witnesses are merged: the function interposer (`open_req=` /
    `open_done`) and the libc stat spy on the CAS directory. Each record keeps
    its own source so the verdict can say which observer saw it, never a
    blend that hides a disagreement.
    """
    out: list[dict] = []
    done_by_n: dict[int, dict] = {}
    for line in text.splitlines():
        m = _OPEN_REQ_RE.search(line)
        if m:
            path = m.group("path")
            if is_cas_path(path, mms_dir):
                out.append({"source": "cas_seed", "kind": "open_req",
                            "path": path, "done": None, "line": line})
            continue
        m = _OPEN_DONE_RE.search(line)
        if m:
            path = m.group("path")
            done_by_n[int(m.group("n"))] = {
                "source": "cas_seed", "kind": "open_done", "path": path,
                "rc": int(m.group("rc")), "clean": int(m.group("clean")),
                "n": int(m.group("n")), "done": None, "line": line}
            continue
        if STAT_PREFIX in line:
            m = _STAT_OPEN_RE.search(line)
            if m and is_cas_path(m.group("path"), mms_dir):
                out.append({"source": "stat_spy", "kind": "stat_open",
                            "path": m.group("path"), "done": None,
                            "line": line})
    # Attach each open_done to the open_req for the same path, in order, so a
    # caller sees the return code next to the path. An unpaired done (its req
    # line scrolled out of a tail window) is kept as its own observation
    # rather than guessed onto another path.
    for n in sorted(done_by_n):
        done = done_by_n[n]
        for rec in out:
            if rec["kind"] == "open_req" and rec["path"] == done["path"] \
                    and rec["done"] is None:
                rec["done"] = done
                break
        else:
            out.append(done)
    return out


def accept_line_open(text: str, mms_dir: str = DEFAULT_MMS_DIR) -> bool:
    """The fail-closed accept rule: a CAS open_req line exists in `text`."""
    return any(r.get("kind") == "open_req" for r in parse_open_events(text, mms_dir))


def classify_moments(samples: dict[str, str], mms_dir: str = DEFAULT_MMS_DIR) -> dict:
    """Decide which moment first reached the CAS open, from three console samples.

    `samples` maps a moment name in MOMENTS to the console text captured AFTER
    that moment's action. The console is cumulative, so "first in moment N"
    means: present in sample N, absent in every earlier sample.

    Returns a dict with `verdict` in:
      * `open-at-launch`  - already open at launch (a launch-time trigger)
      * `open-at-sources` - first open after the SOURCES activation
      * `open-at-select`  - first open after the per-device select
      * `never`           - absent in all three (dead code for the local store)
      * `no-data`         - a sample is missing; nothing may be claimed
    plus `first_path`, `first_source` and per-moment counts.
    """
    missing = [m for m in MOMENTS if samples.get(m) is None]
    if missing:
        return {"verdict": "no-data", "missing": missing, "first_path": None,
                "first_source": None, "counts": {m: 0 for m in MOMENTS}}

    per = {m: parse_open_events(samples[m] or "", mms_dir) for m in MOMENTS}
    counts = {m: len(per[m]) for m in MOMENTS}
    prev = set()
    for m in MOMENTS:
        seen = {(r.get("kind"), r.get("path")) for r in per[m]}
        new = seen - prev
        if new:
            first = next(r for r in per[m]
                         if (r.get("kind"), r.get("path")) in new)
            return {"verdict": f"open-at-{m}", "first_moment": m,
                    "first_path": first.get("path"),
                    "first_source": first.get("source"),
                    "counts": counts}
        prev = seen
    return {"verdict": "never", "first_moment": None, "first_path": None,
            "first_source": None, "counts": counts}


def moment_summary(rec: dict) -> str:
    """One console line per moment, built from the same facts as the verdict."""
    return "MEDIA OPEN MOMENT moment={moment} cas_seed={cas} stat_spy={stat}".format(
        moment=rec.get("moment", "?"),
        cas=rec.get("cas_seed", 0),
        stat=rec.get("stat_spy", 0))


def next_step(verdict: str) -> str:
    """The documented follow-up for each verdict (run plan §6)."""
    return {
        "open-at-launch": "live: CAS read happens at launch; next = 3-vs-7 row "
                          "differential (contract §5.1-5)",
        "open-at-sources": "live: SOURCES activation triggers the open; next = "
                           "3-vs-7 row differential",
        "open-at-select": "live: per-device select triggers the open; next = "
                          "capture the select member and the 3-vs-7 differential",
        "never": "dead code for the local store: G5 moves to the stock-writer "
                 "branch (mms indexing /media/datastore_rw/jukebox)",
        "no-data": "inconclusive: a moment sample is missing; re-run, do not claim",
    }.get(verdict, "unclassified")


def main(argv=None):
    import argparse
    import json
    import sys
    from pathlib import Path

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--launch", type=Path, help="console sample after launch")
    ap.add_argument("--sources", type=Path, help="console sample after SOURCES")
    ap.add_argument("--select", type=Path, help="console sample after select")
    ap.add_argument("--mms-dir", default=DEFAULT_MMS_DIR)
    a = ap.parse_args(argv)

    def read(p):
        return p.read_text(errors="replace") if p else None

    samples = {"launch": read(a.launch), "sources": read(a.sources),
               "select": read(a.select)}
    res = classify_moments(samples, a.mms_dir)
    res["next"] = next_step(res["verdict"])
    print("MEDIA_OPEN_TRIGGER " + json.dumps(res, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
