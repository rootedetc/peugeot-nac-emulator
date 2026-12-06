#!/usr/bin/env python3
"""Classify a nav-strace run: the three B5 questions, fail-closed.

Input is the run's console log (the witness tee) plus, optionally, the guest
spy log.  Nothing here runs QEMU or reads firmware: it is a pure text
classifier so the same code can be exercised offline against synthetic logs
(`tests/test_nav_strace_readout.py`) and against a real run's evidence.

The three discriminating questions (W10 §7, board §7.11b):
  Q1  did open/openat("/media/nav/map/ROOT.NDS") happen, and with what result
      (ENOENT vs open error vs opened, and were bytes read)?
  Q2  what does the NRemoting registry slot 0 hold for ILocationStorage?
  Q3  was /run/navkit created, and by whom?

Vocabulary is deliberately closed: every answer is one of the values below or
`inconclusive:<why>`.  A missing marker is never read as a negative.

Usage:
    python3 tools/nav_strace_readout.py <console.log> [--spy <spy.log>]
        [--json <out.json>] [--strict]
    python3 tools/nav_strace_readout.py --self-test

Exit 0 when every question has a non-inconclusive answer, 1 otherwise
(--strict makes inconclusive exit 1 too; default is the same, the flag exists
so a caller can be explicit).
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

ROOT_NDS = "/media/nav/map/ROOT.NDS"
MAPDATA_SVC = "com.tomtom.mapdataaccess.MapDataAccessControl"
MAPVIEW_SVC = "org.genivi.mapviewer.Session"
SAFETY_SVC = "com.tomtom.safetylocationinfo.SafetyLocationInfoControl"

# errno names used by the C spy; only the ones a map open can plausibly hit.
ERRNO_NAMES = {
    1: "EPERM", 2: "ENOENT", 5: "EIO", 12: "ENOMEM", 13: "EACCES",
    20: "ENOTDIR", 21: "EISDIR", 22: "EINVAL", 24: "EMFILE", 36: "ENAMETOOLONG",
    40: "ELOOP",
}

ROOT_RE = re.compile(
    r"NAV_SPY_ROOT path=(?P<path>\S+) result=(?P<result>\S+)"
    r"(?: errno=(?P<errno>\d+))?(?: fd=(?P<fd>-?\d+))?")
OPEN_RE = re.compile(
    r"NAV_SPY_OPEN kind=(?P<kind>\S+) path=(?P<path>\S+)")
READ_RE = re.compile(
    r"NAV_SPY_READ fd=(?P<fd>-?\d+) kind=(?P<kind>\S+) bytes=(?P<bytes>\d+)")
REG_RE = re.compile(r"NAV_SPY_REG phase=(?P<phase>\S+) (?P<fields>.*)$")
LOAD_RE = re.compile(r"NAV_SPY_LOAD pid=(?P<pid>\d+)")
SUMMARY_RE = re.compile(r"NAV_SPY_SUMMARY (?P<fields>.*)$")
DBUS_RE = re.compile(
    r"NAC_DBUS_CALL svc=(?P<svc>\S+) path=(?P<path>\S+)"
    r" iface=(?P<iface>\S+) method=(?P<method>\S+)")
UNOWNED_RE = re.compile(r"ServiceUnknown")


def _kv(text: str) -> dict:
    out = {}
    for part in text.split():
        if "=" in part:
            key, val = part.split("=", 1)
            out[key] = val
    return out


def read_texts(paths: list[Path]) -> str:
    chunks = []
    for path in paths:
        try:
            chunks.append(path.read_text(errors="replace"))
        except OSError as exc:
            chunks.append(f"\n# unreadable: {path} ({exc})\n")
    return "\n".join(chunks)


def classify(text: str) -> dict:
    facts = {
        "spy_loaded": False,
        "spy_log_lines": 0,
        "root_events": [],
        "tracked_opens": [],
        "reads": [],
        "registry": [],
        "summary": {},
        "dbus_calls": {},
        "service_unknown": 0,
        "navkit_socket_absent": 0,
        "navkit_socket_lines": [],
        "owner_map_ready": [],
        "owner_map_refused": [],
        "nav_fdt_block": [],
        "navcore_owned": [],
        "nav_spy_preload": [],
        "nav_spy_missing": [],
        "nav_spy_diag_problem": [],
        "app_exit": [],
        "crashes": [],
        "pixels": [],
    }

    for line in text.splitlines():
        if LOAD_RE.search(line):
            facts["spy_loaded"] = True
            facts["spy_log_lines"] += 1
        m = ROOT_RE.search(line)
        if m:
            ev = m.groupdict()
            ev["errno_name"] = ERRNO_NAMES.get(int(ev["errno"]), "") if ev["errno"] else ""
            facts["root_events"].append(ev)
            facts["spy_log_lines"] += 1
            continue
        m = OPEN_RE.search(line)
        if m:
            facts["tracked_opens"].append(m.groupdict())
            facts["spy_log_lines"] += 1
            continue
        m = READ_RE.search(line)
        if m:
            g = m.groupdict()
            facts["reads"].append({"fd": int(g["fd"]), "kind": g["kind"],
                                   "bytes": int(g["bytes"])})
            facts["spy_log_lines"] += 1
            continue
        m = REG_RE.search(line)
        if m:
            facts["registry"].append({"phase": m.group("phase"),
                                      **_kv(m.group("fields"))})
            facts["spy_log_lines"] += 1
            continue
        m = SUMMARY_RE.search(line)
        if m:
            facts["summary"] = _kv(m.group("fields"))
            facts["spy_log_lines"] += 1
            continue
        m = DBUS_RE.search(line)
        if m:
            svc = m.group("svc")
            facts["dbus_calls"].setdefault(svc, {})
            facts["dbus_calls"][svc][m.group("method")] = \
                facts["dbus_calls"][svc].get(m.group("method"), 0) + 1
            continue
        if UNOWNED_RE.search(line):
            facts["service_unknown"] += 1
        if "NO_NAVKIT_SOCKET" in line:
            facts["navkit_socket_absent"] += 1
        if "navkit" in line and ("LISTEN" in line or "SIX_NAV_SOCK" in line):
            facts["navkit_socket_lines"].append(line.strip())
        if "NAC_OWNER_MAP_READY" in line:
            facts["owner_map_ready"].append(line.strip())
        if "NAC_OWNER_MAP_REFUSED" in line:
            facts["owner_map_refused"].append(line.strip())
        if "SIX_NAV_FDT" in line:
            facts["nav_fdt_block"].append(line.strip())
        if "NAC_NAVCORE_NAME_OWNED" in line:
            facts["navcore_owned"].append(line.strip())
        # Wiring of the opt-in nav open-spy: where the observation stopped.
        # These are launcher/boot markers, not spy output, so a missing
        # NAV_SPY_LOAD can be attributed instead of guessed.
        if "NAC_TILE_NAV_SPY preload=" in line:
            facts["nav_spy_preload"].append(line.strip())
        if "NAC_TILE_NAV_SPY_MISSING" in line:
            facts["nav_spy_missing"].append(line.strip())
        if any(token in line for token in (
                "NAC_RT_TILE_DIAG_WRITE_MISSING",
                "NAC_RT_TILE_DIAG_WRITE_FAILED",
                "NAC_TILE_DIAG_ENV_MISSING")):
            facts["nav_spy_diag_problem"].append(line.strip())
        if "NAC_TILE_APP_EXIT tile=nav" in line or "SIX_NAV_APP_EXIT" in line:
            facts["app_exit"].append(line.strip())
        if "NAC_RT_CRASH" in line:
            facts["crashes"].append(line.strip())
        if re.search(r"SIX nav open pixels=|SIX_NAV_PIXELS", line):
            facts["pixels"].append(line.strip())

    answers = {
        "q1_root_nds_open": q1(facts),
        "q2_registry_slot0": q2(facts),
        "q3_navkit_socket": q3(facts),
    }
    return {
        "generated": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "answers": answers,
        "supporting": {
            "spy_loaded": facts["spy_loaded"],
            "spy_log_lines": facts["spy_log_lines"],
            "owner_map_ready": facts["owner_map_ready"],
            "owner_map_refused": facts["owner_map_refused"],
            "nav_fdt_block": facts["nav_fdt_block"],
            "navcore_names_owned": len(facts["navcore_owned"]),
            "nav_spy_preload": facts["nav_spy_preload"],
            "nav_spy_missing": facts["nav_spy_missing"],
            "nav_spy_diag_problem": facts["nav_spy_diag_problem"],
            "dbus_calls": facts["dbus_calls"],
            "service_unknown_lines": facts["service_unknown"],
            "app_exit": facts["app_exit"],
            "crashes": facts["crashes"][:6],
            "pixels": facts["pixels"],
            "tracked_opens": facts["tracked_opens"][:12],
            "reads": facts["reads"][:12],
            "summary": facts["summary"],
            "navkit_socket_absent_lines": facts["navkit_socket_absent"],
        },
        "open_questions_remaining": _remaining(answers),
    }


def q1(facts: dict) -> dict:
    """ROOT.NDS open: the dataset question at the syscall boundary."""
    roots = facts["root_events"]
    reads = sum(r["bytes"] for r in facts["reads"])
    refused = facts["owner_map_refused"]
    staging = ""
    if refused:
        # `NAC_OWNER_MAP_REFUSED reason=<r>`: the dataset never reached
        # /media/nav/map, so an ENOENT here does NOT discriminate the dataset.
        staging = refused[0].split("reason=", 1)[-1].split()[0] if "reason=" in \
            refused[0] else "refused"
    base = {"staging_refused": staging or "no"}
    if not roots:
        if facts["spy_loaded"]:
            return {**base, "answer": "inconclusive:spy_loaded_no_root_event",
                    "detail": "the spy ran but never saw ROOT.NDS; check the "
                              "filter/offset and whether NavKitApp is the "
                              "process that opens the dataset"}
        if facts["nav_spy_missing"]:
            return {**base, "answer": "inconclusive:spy_artifact_missing",
                    "detail": "the launcher saw NAC_RT_NAV_OPEN_SPY=1 but "
                              "reported NAC_TILE_NAV_SPY_MISSING: the runtime "
                              "did not pack libNacNavOpenSpy.so, so the "
                              "syscall question is unanswered"}
        if facts["nav_spy_preload"]:
            return {**base, "answer": "inconclusive:spy_preload_not_loaded",
                    "detail": "the launcher requested the spy preload but no "
                              "NAV_SPY_LOAD appeared: the .so was in the env "
                              "word list and did not initialise; inspect the "
                              "loader error in navkit.log"}
        if facts["nav_spy_diag_problem"]:
            return {**base, "answer": "inconclusive:spy_diag_env_problem",
                    "detail": "the launcher could not load the tile diag env "
                              "(NAC_TILE_DIAG_ENV_MISSING / write failed), so "
                              "the switch never reached the nav launch"}
        return {**base, "answer": "inconclusive:spy_not_loaded",
                "detail": "no NAC_TILE_NAV_SPY preload marker and no "
                          "NAV_SPY_LOAD: the switches did not reach the tile "
                          "launch; the syscall question is unanswered"}
    first = roots[0]
    result = first["result"]
    if result == "enoent":
        answer = "no:ENOENT"
    elif result == "ok":
        answer = "yes:opened"
    elif result == "error":
        answer = f"yes:error(errno={first.get('errno')}" \
                 f"{':' + first['errno_name'] if first.get('errno_name') else ''})"
    else:
        answer = f"yes:{result}"
    detail = ("opened and read %d bytes -> the SQLite/ZipVFS pager "
              "consumed the file" % reads) if result == "ok" and reads \
             else ("opened but zero bytes read -> open succeeded, the engine "
                   "did not get to the pager") if result == "ok" \
             else "syscall-level result; the engine's own diagnostics " \
                  "(sqlite3_open / 'Failed to open ROOT.NDS') must agree"
    if staging and result != "ok":
        detail = (f"staging was refused (reason={staging}), so this run does "
                  f"NOT discriminate the dataset question; fix staging first. "
                  + detail)
    return {**base, "answer": answer, "events": len(roots),
            "read_bytes_total": reads, "detail": detail}


def q2(facts: dict) -> dict:
    reg = facts["registry"]
    if not reg:
        return {"answer": "inconclusive:no_registry_snapshot",
                "detail": "registry dump off or the address window was "
                          "unreadable; rerun with NAC_NAV_SPY_REGISTRY=1"}
    last = reg[-1]
    words = [last.get(f"w{i}") for i in range(4)]
    null_word = any(w in ("0x0", "0", None) for w in words)
    return {
        "answer": "observed",
        "snapshots": len(reg),
        "last_phase": last.get("phase"),
        "base": last.get("base"),
        "storage": last.get("storage"),
        "obj": last.get("obj"),
        "words": words,
        "slot0": last.get("w0"),
        "note": ("a zero word in the window is consistent with 'no service "
                 "bound'; which word is the registered instance is an open "
                 "question (see the note, §registry)") if null_word
                else "no zero word in the window; compare phases",
    }


def q3(facts: dict) -> dict:
    if facts["navkit_socket_absent"]:
        return {"answer": "absent",
                "detail": "NO_NAVKIT_SOCKET observed after the crash: the "
                          "socket was absent at crash time; an echoed shell "
                          "command containing the marker is not a socket line"}
    if facts["navkit_socket_lines"]:
        return {"answer": "socket_seen",
                "lines": facts["navkit_socket_lines"][:6],
                "owner": "unknown: `ss -lx` names the path, not the owner; "
                         "`ls -l /run/navkit` + /proc/<pid>/fd links are the "
                         "next observation"}
    return {"answer": "inconclusive:no_socket_probe",
            "detail": "the nav evidence mode did not run (no NO_NAVKIT_SOCKET "
                      "and no ss output)"}


def _remaining(answers: dict) -> list:
    out = []
    for key, val in answers.items():
        if str(val.get("answer", "")).startswith("inconclusive"):
            out.append({"question": key, "why": val["answer"],
                        "detail": val.get("detail", "")})
    return out


def render(report: dict) -> str:
    lines = ["NAV_STRACE_READOUT " + report["generated"]]
    for key, val in report["answers"].items():
        lines.append(f"  {key}: {val.get('answer')}")
        for field in ("detail", "events", "read_bytes_total", "snapshots",
                      "slot0", "words", "owner"):
            if field in val and val[field] not in (None, "", []):
                lines.append(f"      {field}={val[field]}")
    sup = report["supporting"]
    lines.append("  supporting:")
    for key in ("spy_loaded", "spy_log_lines", "navcore_names_owned",
                "service_unknown_lines", "navkit_socket_absent_lines"):
        lines.append(f"      {key}={sup[key]}")
    for key in ("owner_map_ready", "owner_map_refused", "app_exit",
                "pixels", "crashes"):
        for item in sup[key][:3]:
            lines.append(f"      {key}: {item}")
    calls = sup["dbus_calls"]
    for svc in (MAPVIEW_SVC, MAPDATA_SVC, SAFETY_SVC):
        if svc in calls:
            lines.append(f"      dbus {svc}: {calls[svc]}")
    if report["open_questions_remaining"]:
        lines.append("  OPEN QUESTIONS:")
        for item in report["open_questions_remaining"]:
            lines.append(f"      {item['question']} -> {item['why']}")
    lines.append("  VERDICT " + ("COMPLETE" if not report["open_questions_remaining"]
                                 else "INCOMPLETE"))
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("console", nargs="?", help="console log file")
    ap.add_argument("--spy", action="append", default=[], help="guest spy log")
    ap.add_argument("--json", type=Path, help="write the report as JSON")
    ap.add_argument("--strict", action="store_true",
                    help="alias for the default fail-closed behaviour")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        sample = "\n".join([
            "NAV_SPY_LOAD pid=3605 log=/tmp/nav-open-spy.log",
            f"NAV_SPY_ROOT path={ROOT_NDS} result=enoent errno=2 fd=-1",
            "NAV_SPY_OPEN kind=openat path=/media/nav/map/PSA.NKS flags=0 rc=7 errno=0 fd=7",
            "NAV_SPY_REG phase=open#1 base=0x37970000 storage=0x3ab47344 "
            "obj=0x3a427cd0 w0=0x37c739dc w1=0x0 w2=0x0 w3=0x0",
            "NO_NAVKIT_SOCKET",
            f"NAC_DBUS_CALL svc={MAPVIEW_SVC} path=/org/genivi/mapviewer/Session "
            f"iface={MAPVIEW_SVC} method=CreateSession",
        ])
        print(render(classify(sample)))
        return 0

    if not args.console:
        ap.error("console log required (or --self-test)")
    paths = [Path(args.console)] + [Path(p) for p in args.spy]
    report = classify(read_texts(paths))
    print(render(report))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2) + "\n")
        print(f"NAV_STRACE_READOUT_JSON {args.json}")
    incomplete = bool(report["open_questions_remaining"])
    return 1 if incomplete else 0


if __name__ == "__main__":
    sys.exit(main())
