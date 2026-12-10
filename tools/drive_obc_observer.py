#!/usr/bin/env python3
"""Read a Drive (L4) run's peer-channel observation and say what it proves.

Companion to the `NAC_MOCK_VEHICLE_OBSERVE=1` knob in
`emulator-rt/guest-src/nac_mock_vehicle.c`.

Why the mock is the observer: the shipped stack talks to the sensor framework
over a *peer* D-Bus socket (`unix:path=/tmp/nac-sensor-bus`). A peer socket is
point-to-point, so no third client can watch it (the in-guest
`nac_dbus_watch`/`nac_signal_sniff` helpers only see the system bus). The only
honest observer of what a client asked the sensor server for, and what it was
pushed, is the server itself. The knob makes the mock print, log-only:

  NAC_SENSOR_PEER_CONNECT conn=<n> pid=<pid|0>
  NAC_SENSOR_REGISTER     conn=<n> pid=<pid|0> n=<n> on=<0|1>
                          nreg_before=<n> nreg_after=<n> part=<k>/<K> ids=<8 ids>
  NAC_SENSOR_NOTIFY       conn=<n> pid=<pid|0> n=<n> round=<n>
                          nreg_after=<n> part=<k>/<K> ids=<8 ids>
  NAC_SENSOR_NOTIFY_SENT  conn=<n> pid=<pid|0> round=<n> path=<p> rc=<0|1>

Ids are chunked 8 per line because the guest console truncates long lines: the
2026-12-09 run3c line `NAC_MOCK_VEHICLE_REGISTER n=53 ... ids=` kept only 24 of
the 32 the mock printed, which is exactly the evidence that was missing.

The three stages this tool distinguishes (the 2026-12-10 board requirement:
"distinguish selection, send, and client consumption"):

* **selected** — the ids a connection put in its registration set
  (`NAC_SENSOR_REGISTER on=1`, `NAC_SENSOR_NOTIFY` rounds). The NOTIFY line is
  emitted BEFORE the message leaves the mock, so on its own it proves
  selection only.
* **queued** — ids from a NOTIFY round whose `NAC_SENSOR_NOTIFY_SENT` line for
  the same (conn, round) reports `rc=1` (libdbus accepted the message on that
  connection). A NOTIFY round without an rc=1 SENT line is never counted as
  queued.
* **consumed** — the app's own `CObcLogic::` output in the exported
  `drive.log`, and that file must match the sha256 recorded in
  `guest-artifacts.json`; on a mismatch nothing is claimed about consumption.

What this tool will and will not claim
--------------------------------------
* It NEVER claims the Drive app subscribed to the OBC ids unless the caller
  supplies the OBC id set (`--obc-ids`); the numeric OBC ids are still an open
  RE question (U1 in `notes/re/drive-content-2026-12-07.md`). Without the set
  the verdict is `observed`, not `obc_*`.
* Fail-closed on missing chunks: an id list that is split over `part=k/K`
  lines and never completes is NOT silently dropped - the event is recorded
  as incomplete, `truncated_ids=true` is set, and no complete positive claim
  (subscribed/delivered) is made from that connection; with `--obc-ids` the
  verdict becomes `obc_indeterminate_incomplete_ids`.
* A missing observation (`verdict=unobserved`) is an explicit negative - it
  means the observer was off or the packed mock predates the knob, not silence.

Read-only: parses text/JSON, computes a sha256, writes nothing.

    python3 tools/drive_obc_observer.py --evidence evidence/<run> \
        [--obc-ids 100,101] [--json]

Exit codes: 0 = determined (observation captured) / 2 = not observed /
1 = usage or input error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

# Console is a serial line with interleaved writes; anchor only on the marker.
LAUNCH_RE = re.compile(r"NAC_TILE_APP_LAUNCH\s+tile=drive\s+pid=(\d+)")
DRIVE_SERVICE_PID_RE = re.compile(
    r"NAC_HOME_TRACE notify_ids cid_str='-(\d+)-\d+' "
    r"name_str='ovip-sys-veh-drive-app\.service'"
)
OBS_RE = re.compile(r"^(NAC_SENSOR_(?:PEER_CONNECT|REGISTER|NOTIFY|NOTIFY_SENT))\b(.*)$")
SENT_RE = re.compile(r"^NAC_SENSOR_NOTIFY_SENT\b")
OBC_COUNT_RE = re.compile(r"CObcLogic::")
# Existing (unobserved) register line: proves the mock was up and clients
# registered, even when the OBSERVE knob was off. Used only to explain a
# negative, never as positive evidence.
LEGACY_REGISTER_RE = re.compile(r"^NAC_MOCK_VEHICLE_REGISTER\s+peer=")


def _kv(body: str) -> dict:
    """Parse the key=value fields of one observation line (ids last, optional)."""
    out: dict = {}
    m = re.search(r"\bids=(.*)$", body)
    if m:
        raw = m.group(1)
        # Fail closed: only a well-formed, complete-looking list parses. An
        # empty ids= on a line that declares n>0, a trailing comma or any
        # non-numeric token is recorded as unparsed, never as a shorter list.
        if raw and not raw.endswith(","):
            items = [x for x in raw.split(",")]
            if all(x.strip().isdigit() for x in items if x.strip() != ""):
                out["ids"] = [int(x) for x in items if x.strip()]
            else:
                out["ids_unparsed"] = raw
        elif raw.endswith(","):
            out["ids_unparsed"] = raw
        body = body[: m.start()]
    for k, v in re.findall(r"\b([a-z_]+)=([^\s]+)", body):
        out[k] = v
    return out


class Connection:
    def __init__(self, conn: int):
        self.conn = conn
        self.pid = 0
        self.pid_seen = set()
        self.registered: set[int] = set()
        self.reg_events: list[dict] = []
        self.notify_rounds = 0
        self.notified: set[int] = set()          # selected by a NOTIFY round
        self.queued: set[int] = set()            # confirmed sent (rc=1)
        self.unconfirmed_rounds: list[int] = []  # NOTIFY without rc=1 SENT
        self.notify_events: list[dict] = []


class Observation:
    def __init__(self):
        self.conns: dict[int, Connection] = {}
        self.markers = 0
        self.legacy_registers = 0
        self.incomplete_events: list[dict] = []
        self._pending: dict[tuple[int, str], dict] = {}
        # (conn, round) -> True once an rc=1 SENT line was seen.
        self._sent_ok: set = set()
        # Notify rounds that produced a complete id set, per conn: the id list
        # of the round (for pairing with the SENT confirmation).
        self._round_ids: dict[int, dict[int, set]] = {}

    def _conn(self, n: int) -> Connection:
        if n not in self.conns:
            self.conns[n] = Connection(n)
        return self.conns[n]

    def _mark_incomplete(self, conn: int, kind: str, why: str) -> None:
        self.incomplete_events.append({"conn": conn, "kind": kind, "why": why})

    def feed(self, line: str) -> None:
        if LEGACY_REGISTER_RE.match(line):
            self.legacy_registers += 1
            return
        m = OBS_RE.match(line)
        if not m:
            return
        kind, body = m.group(1), m.group(2)
        self.markers += 1
        f = _kv(body)
        try:
            conn = int(f["conn"])
            pid = int(f.get("pid", "0") or 0)
        except (KeyError, ValueError):
            self._mark_incomplete(0, kind, "invalid connection or PID")
            return
        c = self._conn(conn)
        if pid > 0:
            c.pid = pid
            c.pid_seen.add(pid)

        if kind == "NAC_SENSOR_PEER_CONNECT":
            return

        if kind == "NAC_SENSOR_NOTIFY_SENT":
            try:
                rnd = int(f.get("round", ""))
            except ValueError:
                return
            if f.get("rc") == "1":
                self._sent_ok.add((conn, rnd))
            return

        try:
            part = f.get("part", "1/1")
            pnum, ptotal = (int(x) for x in part.split("/", 1))
            ids_total = int(f["n"])
            if not 1 <= pnum <= ptotal or ids_total < 0:
                raise ValueError("invalid chunk bounds")
        except (KeyError, ValueError):
            self._mark_incomplete(conn, kind, "unparseable part field")
            return
        if "ids_unparsed" in f:
            self._mark_incomplete(conn, kind, "unparseable id list")
        ids = f.get("ids", [])
        if f.get("ids_unparsed") is None and not ids and ids_total > 0:
            # n>0 but nothing parsed out of ids=: the chunk was truncated.
            self._mark_incomplete(conn, kind, "ids empty while n>0")

        key = (conn, kind)
        if pnum == 1:
            if key in self._pending:
                self._mark_incomplete(conn, kind, "new event before prior chunks")
            self._pending[key] = {"parts": [], "total": ptotal, "meta": f}
        pending = self._pending.get(key)
        if (pending is None or ptotal != pending["total"]
                or pnum != len(pending["parts"]) + 1):
            self._mark_incomplete(conn, kind, "missing or out-of-order chunk")
            self._pending.pop(key, None)
            return
        pending["parts"].append(ids)
        if pnum < ptotal:
            return

        self._pending.pop(key)
        got = [sensor_id for chunk in pending["parts"] for sensor_id in chunk]
        if len(got) != ids_total:
            self._mark_incomplete(conn, kind,
                                  f"assembled {len(got)} ids, header said {ids_total}")
            return
        meta = pending["meta"]

        if kind == "NAC_SENSOR_REGISTER":
            on = meta.get("on") == "1"
            ev = {"ids": got, "on": on,
                  "nreg_before": int(meta.get("nreg_before", "0") or 0),
                  "nreg_after": int(meta.get("nreg_after", "0") or 0)}
            c.reg_events.append(ev)
            if on:
                c.registered.update(got)
            else:
                c.registered.difference_update(got)
        elif kind == "NAC_SENSOR_NOTIFY":
            try:
                rnd = int(meta.get("round", "0") or 0)
            except ValueError:
                return
            c.notify_rounds = max(c.notify_rounds, rnd)
            c.notified.update(got)
            self._round_ids.setdefault(conn, {})[rnd] = set(got)
            c.notify_events.append({"round": rnd, "ids": got,
                                    "nreg_after": int(meta.get("nreg_after", "0") or 0)})

    def finish(self) -> None:
        """Close out incomplete multi-part events and apply confirmations."""
        for (conn, kind), pend in self._pending.items():
            if pend["parts"]:
                self._mark_incomplete(conn, kind,
                                      f"{len(pend['parts'])}/{pend['total']} parts seen")
        self._pending = {}
        for n, c in self.conns.items():
            per_round = self._round_ids.get(n, {})
            for rnd in sorted(per_round):
                if (n, rnd) in self._sent_ok:
                    c.queued |= per_round[rnd]
                else:
                    # A logged notify round without an rc=1 SENT line is
                    # unconfirmed: selected, never queued.
                    c.unconfirmed_rounds.append(rnd)


def parse_console(text: str) -> tuple[Observation, set[int]]:
    obs = Observation()
    drive_pids: set[int] = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = LAUNCH_RE.search(line) or DRIVE_SERVICE_PID_RE.search(line)
        if m:
            drive_pids.add(int(m.group(1)))
            continue
        obs.feed(line)
    obs.finish()
    return obs, drive_pids


def _conn_view(c: Connection) -> dict:
    return {"pid": c.pid,
            "registered": sorted(c.registered),
            "n_registered": len(c.registered),
            "notify_rounds": c.notify_rounds,
            "unconfirmed_rounds": sorted(set(c.unconfirmed_rounds)),
            "notified": sorted(c.notified),
            "n_notified": len(c.notified),
            "queued": sorted(c.queued),
            "n_queued": len(c.queued)}


def classify(console_text: str | None, drive_log: str | None,
             recorded_sha: str | None, obc_ids: set[int] | None) -> dict:
    rec: dict = {"verdict": "uncaptured", "reasons": []}
    if console_text is None:
        rec["reasons"].append("no console text supplied")
        return rec

    obs, drive_pids = parse_console(console_text)
    rec["observer_markers"] = obs.markers
    rec["legacy_register_lines"] = obs.legacy_registers
    rec["drive_pids"] = sorted(drive_pids)
    rec["connections"] = {str(n): _conn_view(c)
                          for n, c in sorted(obs.conns.items())}
    if obs.incomplete_events:
        rec["truncated_ids"] = True
        rec["incomplete_events"] = obs.incomplete_events
        rec["reasons"].append(
            f"{len(obs.incomplete_events)} id list(s) incomplete on the console; "
            "no complete positive claim is made from them (fail-closed)")

    if obs.markers == 0:
        rec["verdict"] = "unobserved"
        rec["reasons"].append(
            "no NAC_SENSOR_* marker: NAC_MOCK_VEHICLE_OBSERVE was off or the "
            "packed mock predates the knob")
        if obs.legacy_registers:
            rec["reasons"].append(
                f"{obs.legacy_registers} legacy NAC_MOCK_VEHICLE_REGISTER line(s) "
                "exist, but they have no connection identity and truncate at 24 ids")
        return rec

    if not drive_pids:
        rec["verdict"] = "no_drive_launch"
        rec["reasons"].append("no Drive launch or service PID marker")
        return rec

    drive_conns = [c for c in obs.conns.values() if c.pid in drive_pids]
    if not drive_conns:
        rec["verdict"] = "drive_not_connected"
        rec["reasons"].append(
            "peer connection(s) observed, but none matches a recorded Drive PID")
        return rec

    reg = set().union(*(c.registered for c in drive_conns))
    got = set().union(*(c.notified for c in drive_conns))
    queued = set().union(*(c.queued for c in drive_conns))
    rounds = max(c.notify_rounds for c in drive_conns)
    unconfirmed = sorted({r for c in drive_conns for r in c.unconfirmed_rounds})
    complete = not obs.incomplete_events
    rec["drive"] = {
        "conns": [c.conn for c in drive_conns],
        "selected": sorted(reg),
        "n_selected": len(reg),
        "notified": sorted(got),
        "n_notified": len(got),
        "queued": sorted(queued),
        "n_queued": len(queued),
        "notify_rounds": rounds,
        "unconfirmed_rounds": unconfirmed,
        "complete": complete,
    }
    rec["verdict"] = "observed"

    if obc_ids is not None:
        if not complete:
            rec["obc_state"] = "indeterminate_incomplete_ids"
            rec["verdict"] = "obc_" + rec["obc_state"]
        else:
            missing_reg = sorted(obc_ids - reg)
            missing_queued = sorted(obc_ids - queued)
            rec["obc"] = {"ids": sorted(obc_ids),
                          "selected": not missing_reg,
                          "queued": not missing_queued,
                          "missing_selected": missing_reg,
                          "missing_queued": missing_queued}
            if not missing_reg and not missing_queued:
                rec["obc_state"] = "selected_and_queued"
            elif not missing_reg:
                rec["obc_state"] = "selected_not_queued"
            elif len(missing_reg) == len(obc_ids):
                rec["obc_state"] = "never_selected"
            else:
                rec["obc_state"] = "partially_selected"
            rec["verdict"] = "obc_" + rec["obc_state"]

    # A CObcLogic line is an app-side trace, not proof which sensor was used.
    if drive_log is None or not recorded_sha:
        rec["consumption"] = "unknown"
        rec["reasons"].append("missing drive.log or recorded SHA-256")
        return rec

    path = Path(drive_log)
    try:
        log_bytes = path.read_bytes()
    except OSError:
        rec["consumption"] = "unknown"
        rec["reasons"].append("cannot read drive.log")
        return rec
    actual = hashlib.sha256(log_bytes).hexdigest()
    rec["drive_log_sha256"] = actual
    if actual != recorded_sha:
        rec["verdict"] = "app_log_mismatch"
        rec["consumption"] = "unknown"
        rec["reasons"].append(
            f"drive.log sha256 {actual} != guest-artifacts {recorded_sha}")
        return rec
    n = len(OBC_COUNT_RE.findall(log_bytes.decode(errors="replace")))
    rec["consumption"] = "cobclogic_observed" if n else "cobclogic_not_observed"
    rec["cobclogic_lines"] = n

    return rec


def _recorded_sha(artifacts: Path | None) -> str | None:
    if artifacts is None or not artifacts.exists():
        return None
    try:
        data = json.loads(artifacts.read_text())
    except (OSError, json.JSONDecodeError):
        return None
    f = ((data.get("app_logs") or {}).get("files") or {}).get("drive.log") or {}
    return f.get("sha256")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--evidence", help="run dir (console-exception-end.log, "
                                       "app-logs/drive.log, guest-artifacts.json)")
    ap.add_argument("--console", help="console log path (default: evidence)")
    ap.add_argument("--drive-log", help="exported drive.log path")
    ap.add_argument("--artifacts", help="guest-artifacts.json path")
    ap.add_argument("--obc-ids", help="comma-separated OBC sensor ids (RE U1)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    ev = Path(a.evidence) if a.evidence else None
    console = Path(a.console) if a.console else (ev / "console-exception-end.log" if ev else None)
    dlog = Path(a.drive_log) if a.drive_log else (ev / "app-logs" / "drive.log" if ev else None)
    art = Path(a.artifacts) if a.artifacts else (ev / "guest-artifacts.json" if ev else None)

    if console is None or not console.exists():
        print(f"drive_obc_observer: no console log at {console}", file=sys.stderr)
        return 1
    console_text = console.read_text(errors="replace")

    obc = None
    if a.obc_ids:
        try:
            obc = {int(x) for x in a.obc_ids.split(",") if x.strip()}
        except ValueError:
            print("drive_obc_observer: --obc-ids must be comma-separated ints",
                  file=sys.stderr)
            return 1

    rec = classify(console_text,
                   str(dlog) if dlog and dlog.exists() else None,
                   _recorded_sha(art), obc)
    if a.json:
        print(json.dumps(rec, indent=2, sort_keys=True))
    else:
        print(f"DRIVE OBC OBSERVER verdict={rec['verdict']}")
        for r in rec.get("reasons", []):
            print(f"  reason: {r}")
        d = rec.get("drive")
        if d:
            print(f"  drive conns={d['conns']} selected={d['n_selected']} "
                  f"queued={d['n_queued']} notified={d['n_notified']} "
                  f"notify_rounds={d['notify_rounds']} "
                  f"unconfirmed_rounds={d['unconfirmed_rounds']} "
                  f"complete={d['complete']}")
        if rec.get("obc"):
            o = rec["obc"]
            print(f"  obc selected={o['selected']} queued={o['queued']} "
                  f"missing_selected={o['missing_selected']} "
                  f"missing_queued={o['missing_queued']}")
        if "consumption" in rec:
            print(f"  consumption={rec['consumption']} "
                  f"cobclogic_lines={rec.get('cobclogic_lines', 'n/a')}")
    if rec["verdict"] == "unobserved":
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
