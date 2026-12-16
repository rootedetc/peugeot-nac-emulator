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

Successful completion marker::

    NAC_CAS_SEED open_done n=<n> path=/var/lib/mms/jukebox.db rc=0 clean=<n> effective=/var/lib/mms/jukebox.db redirect=0

Legacy markers without `effective=` / `redirect=` remain readable for
diagnostic visibility, but their redirection state is explicitly flagged as
ambiguous unless a launcher `NAC_TILE_CAS_SEED ... preload=1 db=<other>` line
already proves the run was redirected. Partial or malformed suffixes after
`clean=<n>` are rejected and never accepted as a valid open.

The verdict rule is deliberately tiny and fail-closed, and is unit-tested
against synthetic logs without QEMU:

  * a successful unredirected completion first seen in moment N was reached by
    moment N;
  * redirected completions (`redirect=1`, `effective != target`, or a known
    mismatched `NAC_TILE_CAS_SEED db=`) and partial/malformed suffixes cannot
    prove a real jukebox DB open;
  * requests, failed completions and libc file observations are diagnostics,
    not proof that the reader opened the jukebox database;
  * absence of observations does not establish that the path is dead code.

Nothing here runs a guest, draws a frame or claims a row. It only classifies
marker text. `vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import re

ACCEPT_PREFIX = "NAC_CAS_SEED open_done"
DONE_PREFIX = "NAC_CAS_SEED open_done"
CLOSE_DONE_PREFIX = "NAC_CAS_SEED_NO_REAL"
STAT_PREFIX = "NAC_STAT_SPY"
DEFAULT_MMS_DIR = "/var/lib/mms"

MOMENTS = ("launch", "sources", "select")

_OPEN_REQ_RE = re.compile(
    r"NAC_CAS_SEED open_req=(?P<path>\S+)")
_OPEN_DONE_BASE_RE = re.compile(
    r"NAC_CAS_SEED open_done n=(?P<n>\d+) path=(?P<path>\S+) "
    r"rc=(?P<rc>-?\d+) clean=(?P<clean>-?\d+)(?P<tail>.*)$")
_OPEN_DONE_SUFFIX_RE = re.compile(
    r"^ effective=(?P<effective>\S+) redirect=(?P<redirect>[01])\s*$")
_LAUNCH_CAS_SEED_RE = re.compile(
    r"NAC_TILE_CAS_SEED\b[^\n]*\bpreload=1\b[^\n]*\bdb=(?P<db>\S+)")
_STAT_OPEN_RE = re.compile(
    r"NAC_STAT_SPY (?:open|open64|fopen|__xstat64?|openat) .*?path=(?P<path>\S+)")


def parse_launch_seed_db(line: str) -> str | None:
    """Extract `db=<path>` from a launcher `NAC_TILE_CAS_SEED preload=1` line."""
    m = _LAUNCH_CAS_SEED_RE.search(line)
    return m.group("db") if m else None


def is_well_formed_cas_path(path: str | None) -> bool:
    """True for a concrete absolute path (never None, empty, or C sentinels)."""
    return bool(path and path.startswith("/")
                and path not in ("(null)", "(empty)"))


def parse_open_done_line(line: str, seed_db: str | None = None, *,
                         anchored: bool = False) -> dict | None:
    """Parse one `NAC_CAS_SEED open_done` line into a normalized record.

    Formats:
      * New (unambiguous): `... rc=<rc> clean=<clean> effective=<path> redirect=<0|1>`
        with a well-formed absolute `effective` path and no trailing tokens.
      * Legacy (ambiguous unless launcher `seed_db` proves redirection):
        `... rc=<rc> clean=<clean>` with no trailing suffix.
      * Partial/malformed suffix: anything else after `clean=<clean>` sets
        `malformed_suffix=True` and is never accepted as a valid open.
    """
    m = (_OPEN_DONE_BASE_RE.match(line) if anchored
         else _OPEN_DONE_BASE_RE.search(line))
    if not m:
        return None
    path = m.group("path")
    tail = m.group("tail")
    malformed_suffix = False
    effective: str | None = None
    redirect: bool | None = None
    redirect_ambiguous = False

    if not tail.strip():
        if seed_db and seed_db != path:
            redirect = True
        else:
            redirect_ambiguous = True
    else:
        sm = _OPEN_DONE_SUFFIX_RE.match(tail)
        if sm and is_well_formed_cas_path(sm.group("effective")):
            effective = sm.group("effective")
            redirect = bool(sm.group("redirect") == "1" or effective != path)
        else:
            malformed_suffix = True

    return {
        "source": "cas_seed",
        "kind": "open_done",
        "path": path,
        "effective_path": effective,
        "redirect": redirect,
        "redirect_ambiguous": redirect_ambiguous,
        "malformed_suffix": malformed_suffix,
        "seed_db": seed_db,
        "rc": int(m.group("rc")),
        "clean": int(m.group("clean")),
        "n": int(m.group("n")),
        "done": None,
        "line": line,
    }


def is_cas_path(path: str, mms_dir: str = DEFAULT_MMS_DIR) -> bool:
    """True for the device CAS DB, False for the settings DB and everything else.

    `mms_settings.db` is schema version 2 and is never the media reader's
    device open (`notes/re/media-mock-contract-2026-12-07.md` §4.2), so it
    is excluded even from device observations.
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
    seed_db: str | None = None
    for line in text.splitlines():
        s = parse_launch_seed_db(line)
        if s is not None:
            seed_db = s
        m = _OPEN_REQ_RE.search(line)
        if m:
            path = m.group("path")
            if is_cas_path(path, mms_dir):
                out.append({"source": "cas_seed", "kind": "open_req",
                            "path": path, "done": None, "line": line})
            continue
        done = parse_open_done_line(line, seed_db=seed_db)
        if done:
            if is_cas_path(done["path"], mms_dir):
                done_by_n[done["n"]] = done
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


def _done_record(rec: dict) -> dict | None:
    if rec.get("kind") == "open_req":
        done = rec.get("done")
        return done if isinstance(done, dict) else None
    return rec if rec.get("kind") == "open_done" else None


def _is_malformed_open(rec: dict, mms_dir: str) -> bool:
    done = _done_record(rec)
    target = mms_dir.rstrip("/") + "/jukebox.db"
    return bool(done and done.get("path") == target
                and done.get("malformed_suffix"))


def _is_redirected_open(rec: dict, mms_dir: str) -> bool:
    done = _done_record(rec)
    target = mms_dir.rstrip("/") + "/jukebox.db"
    if not done or done.get("path") != target or done.get("malformed_suffix"):
        return False
    eff = done.get("effective_path")
    return done.get("redirect") is True or (eff is not None and eff != target)


def _successful_open(rec: dict, mms_dir: str, *,
                     allow_ambiguous: bool = True) -> bool:
    done = _done_record(rec)
    target = mms_dir.rstrip("/") + "/jukebox.db"
    if not (done and done.get("path") == target and done.get("rc") == 0):
        return False
    if done.get("malformed_suffix"):
        return False
    if done.get("redirect") is True:
        return False
    eff = done.get("effective_path")
    if done.get("redirect_ambiguous"):
        return allow_ambiguous and eff is None
    return (done.get("redirect") is False
            and is_well_formed_cas_path(eff)
            and eff == target)


def accept_line_open(text: str, mms_dir: str = DEFAULT_MMS_DIR, *,
                     allow_ambiguous: bool = True) -> bool:
    """Accept only a successful unredirected CAS completion for jukebox.db."""
    return any(_successful_open(r, mms_dir, allow_ambiguous=allow_ambiguous)
               for r in parse_open_events(text, mms_dir))


def classify_moments(samples: dict[str, str], mms_dir: str = DEFAULT_MMS_DIR) -> dict:
    """Decide which moment first reached the CAS open, from three console samples.

    `samples` maps a moment name in MOMENTS to the console text captured AFTER
    that moment's action. The console is cumulative, so "first in moment N"
    means: present in sample N, absent in every earlier sample.

    Returns a dict with `verdict` in:
      * `open-at-launch`  - successful completion observed by launch sample
      * `open-at-sources` - first open after the SOURCES activation
      * `open-at-select`  - first open after the per-device select
      * `never`           - no relevant observations in any sample
      * `no-success`      - observations exist, but do not prove a successful open
      * `no-data`         - a sample is missing; nothing may be claimed
    plus `first_path`, `first_effective_path`, `first_redirect`,
    `redirect_ambiguous`, `redirected_opens`, `first_source`, per-moment counts
    and observations.
    """
    missing = [m for m in MOMENTS if samples.get(m) is None]
    if missing:
        return {"verdict": "no-data", "missing": missing, "first_path": None,
                "first_effective_path": None, "first_redirect": None,
                "redirect_ambiguous": False, "redirected_opens": 0,
                "malformed_opens": 0,
                "first_source": None, "counts": {m: 0 for m in MOMENTS}}

    per = {m: parse_open_events(samples[m] or "", mms_dir) for m in MOMENTS}
    counts = {m: len(per[m]) for m in MOMENTS}
    redirected_opens = max(
        sum(1 for r in per[m] if _is_redirected_open(r, mms_dir))
        for m in MOMENTS)
    malformed_opens = max(
        sum(1 for r in per[m] if _is_malformed_open(r, mms_dir))
        for m in MOMENTS)
    for m in MOMENTS:
        first = next((r for r in per[m] if _successful_open(r, mms_dir)), None)
        if first:
            done = _done_record(first) or {}
            return {"verdict": f"open-at-{m}", "first_moment": m,
                    "first_path": first.get("path"),
                    "first_effective_path": done.get("effective_path"),
                    "first_redirect": done.get("redirect"),
                    "redirect_ambiguous": bool(done.get("redirect_ambiguous")),
                    "redirected_opens": redirected_opens,
                    "malformed_opens": malformed_opens,
                    "first_source": first.get("source"),
                    "counts": counts, "observations": per}
    return {"verdict": "no-success" if any(counts.values()) else "never",
            "first_moment": None, "first_path": None,
            "first_effective_path": None, "first_redirect": None,
            "redirect_ambiguous": False,
            "redirected_opens": redirected_opens,
            "malformed_opens": malformed_opens,
            "first_source": None, "counts": counts, "observations": per}


def moment_summary(rec: dict) -> str:
    """One console line per moment, built from the same facts as the verdict."""
    return "MEDIA OPEN MOMENT moment={moment} cas_seed={cas} stat_spy={stat}".format(
        moment=rec.get("moment", "?"),
        cas=rec.get("cas_seed", 0),
        stat=rec.get("stat_spy", 0))


def next_step(verdict: str, *, redirect_ambiguous: bool = False,
              redirected: bool = False, malformed: bool = False) -> str:
    """The documented follow-up for each verdict (run plan §6)."""
    if verdict == "no-success" and redirected:
        return ("inconclusive: CAS open was redirected (NAC_RT_CAS_SEED_DB) "
                "and cannot prove a real jukebox DB open; re-run without "
                "redirection")
    if verdict == "no-success" and malformed:
        return ("inconclusive: CAS open_done marker has a partial or malformed "
                "effective/redirect suffix and cannot prove a real jukebox DB "
                "open; inspect observer output")
    base = {
        "open-at-launch": "successful CAS open observed by launch; next = 3-vs-7 row "
                          "differential (contract §5.1-5)",
        "open-at-sources": "successful CAS open first observed after SOURCES; next = "
                           "3-vs-7 row differential",
        "open-at-select": "successful CAS open first observed after select; next = "
                          "capture the select member and the 3-vs-7 differential",
        "never": "no CAS open observations; consider the stock-writer branch "
                 "(mms indexing /media/datastore_rw/jukebox); no dead-code claim",
        "no-success": "inconclusive: observations did not prove a successful "
                      "jukebox CAS open; inspect requests, results and file observations",
        "no-data": "inconclusive: a moment sample is missing; re-run, do not claim",
    }.get(verdict, "unclassified")
    if verdict.startswith("open-at-") and redirect_ambiguous:
        return (base + "; note: legacy open_done marker omits effective "
                "path/redirect so redirection remains ambiguous")
    return base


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
    res["next"] = next_step(
        res["verdict"],
        redirect_ambiguous=bool(res.get("redirect_ambiguous")),
        redirected=bool(res.get("redirected_opens")),
        malformed=bool(res.get("malformed_opens")))
    print("MEDIA_OPEN_TRIGGER " + json.dumps(res, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
