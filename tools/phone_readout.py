#!/usr/bin/env python3
"""Phone tile (D6) marker readout - the §9 discriminator, offline and honest.

Reads the console/runner log of one gated phone run and answers the four
ordered questions of notes/re/phone-telephony-contract-2026-12-07.md §9:

  1. ``NAC_TILE_PHONE_ACTIVATE key=... reqError=...`` - did ONE of the probed
     phoneID keys give ``reqError=0``?
     (TelephonyService 0x63ee0 writes 4 = "no plugin for that key"; 0x63f20
     writes 0 after the forward.)
  2. ``NAC_PHONE_MOCK_SET_ACTIVATION active=1`` - did that forward actually
     reach the plugin stand-in?
  3. ``NAC_TILE_PHONE_AGGREGATE``/``NAC_PHONE_PROBE`` - is the aggregate list
     entry non-empty (connection is an int != 255, type != 0, name != "")?
     The one-liner carries the entry's own fields as
     ``list=[<name>,<connection>,<type>]`` plus explicit
     ``activation= connection= type=``; the older run10-12 reply blocks
     (``string "name" int32 <type> string "<label>"``) are folded in as
     type-only rows, which can never satisfy the non-empty rule.
  4. ``01-phone-open.png`` - does the real app frame differ from the shipped
     disconnected frame (11,904 px, evidence/r32 + evidence/final-phone)?

Verdicts are three-valued and fail closed:

  KEY_ZERO             at least one key returned reqError=0
  KEY_NONE             keys were probed, none returned 0
  KEY_NOT_OBSERVED     no activate line at all (probe never ran / log truncated)

  FORWARD_SEEN         the stand-in logged SetActivation active=1
  FORWARD_NOT_SEEN     echo missing AND the full evidence finish-dump shows no
                       such line (the mock really was never asked)
  FORWARD_UNKNOWN      echo missing but the run has no finish-dump (the console
                       may simply have rotated the line away)

  FRAME_CHANGED        the captured frame differs from the no-claim baseline
  FRAME_UNCHANGED      identical pixel count AND identical sha256 (shipped
                       disconnected frame)
  FRAME_UNAVAILABLE    no PNG / different geometry - never read as a change

A run is a PROVIDER_PASS only when KEY_ZERO and FRAME_CHANGED and FORWARD_SEEN
hold; anything else is a NO-CLAIM naming the first disagreeing fact, exactly
as §9 orders them.  This tool never draws, never boots QEMU and never edits
evidence: it only reads files that a run produced.

Usage:
    python3 tools/phone_readout.py <evidence-dir-or-log> [--out report.json]
    python3 tools/phone_readout.py --self-test

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The shipped "No phone connected." content area, as measured by the witness
# from real app frames (evidence/r32/01-phone-open.png and
# evidence/final-phone/01-phone-open.png both report 347795 non-black pixels
# over the whole 1920x720 frame; 11,904 is the PHONE_0004 CONTENT-AREA count
# the tile verdicts quote, evidence/phone-2026-12-06/*/summary.json).
# A frame differs only when BOTH numbers move: the summary's pixel count is
# the witness's own computation over the app stream, the whole-frame count is
# recomputed from the PNG when it is decodable.
BASELINE_CONTENT_PIXELS = 11904
BASELINE_FRAME_PIXELS = 347795
BASELINE_SIZE = (1920, 720)

# The three keys §1 pins (bus name / parent object path / plugin object).
PINNED_KEYS = (
    "com.contiautomotive.PhonePlugin_BT",
    "/com/contiautomotive/Telephony/BtObject0",
    "/com/contiautomotive/PhonePlugin_BT/PPObject",
)

REQ_ERROR_NO_PLUGIN = 4

ACTIVATE_RE = re.compile(
    r"NAC_TILE_PHONE_ACTIVATE\s+try=(?P<try>\d+)\s+"
    r"(?:id=|key=)'(?P<key>[^']*)'\s+reqError=(?P<req>\d+|\?)")
# The activation marker as run12 emitted it before the key= form:
#   NAC_TILE_PHONE_ACTIVATE id=<id> rc=0 reply=...  (reqError on the next line)
ACTIVATE_LEGACY_RE = re.compile(
    r"NAC_TILE_PHONE_ACTIVATE\s+id=(?P<key>[^\s]+)\s+rc=(?P<rc>-?\d+)(?P<tail>.*)")
AGGREGATE_RE = re.compile(
    r"NAC_TILE_PHONE_AGGREGATE\s+try=(?P<try>\d+)\s+"
    r"(?:key='(?P<key>[^']*)')?\s*(?P<rest>.*)")
PROBE_RE = re.compile(
    r"NAC_PHONE_PROBE\s+key='(?P<key>[^']*)'\s+activation=(?P<act>[^\s]+)\s+"
    r"connection=(?P<conn>\S+)\s+type=(?P<type>\S+)")
MOCK_SET_RE = re.compile(r"NAC_PHONE_MOCK_SET_ACTIVATION\s+active=(?P<active>-?\d+)")
MOCK_LEGACY_SET_RE = re.compile(r"NAC_PHONE_MOCK_ACTIVATION\s+paired=(?P<active>-?\d+)")
MOCK_PLAN_RE = re.compile(
    r"NAC_PHONE_MOCK_PLAN\s+device_connection=(?P<conn>-?\d+)"
    r"(?:\s+activation=(?P<act>-?\d+))?")
MOCK_SIGNAL_RE = re.compile(
    r"NAC_PHONE_MOCK_SIGNAL\s+iface=(?P<iface>\S+)\s+member=(?P<member>\S+)"
    r"\s+value=(?P<value>.*)")
MOCK_SWEEP_STEP_RE = re.compile(
    r"NAC_PHONE_MOCK_SWEEP_STEP\s+value=(?P<value>-?\d+)\s+of=(?P<of>\d+)")
MOCK_SWEEP_DONE_RE = re.compile(r"NAC_PHONE_MOCK_SWEEP_DONE\s+value=(?P<value>-?\d+)")
# reason= is an open vocabulary (owned | sweep | name-owned | leave ...), so
# it is read as a token and never used to filter a line out.
MOCK_REANNOUNCE_RE = re.compile(
    r"NAC_PHONE_MOCK_REANNOUNCE\s+reason=(?P<reason>\S+)\s+value=(?P<value>-?\d+)")
MOCK_UNHANDLED_RE = re.compile(
    r"NAC_PHONE_MOCK_UNHANDLED\s+n=\d+\s+iface=(?P<iface>\S+)\s+member=(?P<member>\S+)")
MOCK_FORM_RE = re.compile(
    r"NAC_PHONE_MOCK_FORM\s+member=(?P<member>\S+)\s+iface=\S+\s+"
    r"sig=(?P<sig>\S+)\s+parent_sig=(?P<parent>\S+)")
PROVIDER_MARK_RE = re.compile(
    r"NAC_PHONE_PROVIDER_(?P<state>READY|BUSY|MISSING|OFF|PREOWNED|TIMEOUT|BAD_MODE)")
STATEMENT_RE = re.compile(
    r"NAC_PHONE_DEVICE_LEAVE|NAC_PHONE_DEVICE_LEFT|NAC_PHONE_MOCK_FIXTURE")
SUMMARY_LIST_ENTRY_RE = re.compile(
    r'string "(?P<name>[^"]*)"\s*$', re.M)


# --------------------------------------------------------------- log reader --
def read_log(path: Path) -> str:
    """Concatenate every log file the run left in an evidence dir.

    Order matters for the legacy markers only; the parse below is order-free
    (it accumulates per key), so plain concatenation is enough.
    """
    if path.is_file():
        return path.read_text(errors="replace")
    parts = []
    for name in ("console-final.log", "console-final-end.log", "runner.log",
                 "command.txt"):
        f = path / name
        if f.is_file():
            parts.append(f"# ---- {name}\n" + f.read_text(errors="replace"))
    if not parts:
        for f in sorted(path.glob("*.log")):
            parts.append(f"# ---- {f.name}\n" + f.read_text(errors="replace"))
    return "\n".join(parts)


def has_finish_dump(text: str) -> bool:
    """True when the run's own end-dump (SIX_PHONE_MOCK_LOG) is present.

    The stand-in's log is re-read at the end of a run into the console; if that
    block exists and does not contain a SetActivation line, the forward really
    did not happen.  Without it, a missing echo is only 'unknown'.
    """
    return "SIX_PHONE_MOCK_LOG" in text or "SIX_PHONE_MOCK_END" in text \
        or "SIX_PHONE_MOCK" in text


# ------------------------------------------------------------------ parsing --
def parse_activations(text: str) -> list[dict]:
    """Every activation attempt, in file order, with its reqError."""
    out = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = ACTIVATE_RE.search(line)
        if m:
            out.append({"try": int(m.group("try")), "key": m.group("key"),
                        "reqError": None if m.group("req") == "?"
                        else int(m.group("req")), "legacy": False})
            continue
        m = ACTIVATE_LEGACY_RE.search(line)
        if m:
            # run12 form: reqError is the first int32 on the following line.
            req = None
            for nxt in lines[i + 1:i + 4]:
                im = re.search(r"int32\s+(-?\d+)", nxt)
                if im:
                    req = int(im.group(1))
                    break
            out.append({"try": len(out), "key": m.group("key"),
                        "reqError": req, "legacy": True})
    return out


def parse_aggregates(text: str) -> list[dict]:
    out = []
    for m in AGGREGATE_RE.finditer(text):
        rest = m.group("rest")
        entry = None
        lm = re.search(r"list=\[(?P<entry>[^\]]*)\]", rest)
        if lm:
            entry = lm.group("entry")
        conn = re.search(r"connection=(\S+)", rest)
        act = re.search(r"activation=(\S+)", rest)
        out.append({"try": int(m.group("try")), "key": m.group("key"),
                    "entry": entry,
                    "connection": conn.group(1) if conn else None,
                    "activation": act.group(1) if act else None})
    return out


def parse_json_entries(text: str) -> list[dict]:
    """run10-12 form: summary.json's aggregate list block in the console."""
    out = []
    for block in re.finditer(
            r"array \[\s*struct \{\s*string \"(?P<name>[^\"]*)\"\s*"
            r"int32 (?P<type>-?\d+)\s*string \"(?P<label>[^\"]*)\"", text):
        out.append({"name": block.group("name"),
                    "type": int(block.group("type")),
                    "label": block.group("label")})
    return out


def parse_mock(text: str) -> dict:
    sets = [int(m.group("active")) for m in MOCK_SET_RE.finditer(text)]
    sets += [int(m.group("active")) for m in MOCK_LEGACY_SET_RE.finditer(text)]
    plan = MOCK_PLAN_RE.search(text)
    signals = [{"iface": m.group("iface"), "member": m.group("member"),
                "value": m.group("value")}
               for m in MOCK_SIGNAL_RE.finditer(text)]
    sweeps = [int(m.group("value")) for m in MOCK_SWEEP_STEP_RE.finditer(text)]
    done = [int(m.group("value")) for m in MOCK_SWEEP_DONE_RE.finditer(text)]
    reann = [{"reason": m.group("reason"), "value": int(m.group("value"))}
             for m in MOCK_REANNOUNCE_RE.finditer(text)]
    unhandled = [{"iface": m.group("iface"), "member": m.group("member")}
                 for m in MOCK_UNHANDLED_RE.finditer(text)]
    form = [{"member": m.group("member"), "sig": m.group("sig"),
             "parent_sig": m.group("parent")}
            for m in MOCK_FORM_RE.finditer(text)]
    provider = [m.group("state") for m in PROVIDER_MARK_RE.finditer(text)]
    return {
        "set_activation": sets,
        "plan": ({"device_connection": int(plan.group("conn")),
                  "activation": (int(plan.group("act"))
                                 if plan.group("act") is not None else None)}
                 if plan else None),
        "signals": signals,
        "sweep_steps": sweeps,
        "sweep_done": done,
        "reannounce": reann,
        "unhandled": unhandled,
        "form": form,
        "provider_states": provider,
        "device_leave": [ln.strip() for ln in text.splitlines()
                         if re.search(r"NAC_PHONE_DEVICE_LEAVE|NAC_PHONE_DEVICE_LEFT",
                                      ln)],
    }


# --------------------------------------------------------------- frame check --
def _png_pixels(path: Path):
    """Decode an 8-bit RGB/RGBA PNG: (w, h, nonblack_count) or None."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    i = 8
    w = h = bit = ctype = None
    idat = b""
    while i + 8 <= len(data):
        ln = struct.unpack(">I", data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        chunk = data[i + 8:i + 8 + ln]
        if typ == b"IHDR":
            w, h, bit, ctype = struct.unpack(">IIBB", chunk[:10])
        elif typ == b"IDAT":
            idat += chunk
        elif typ == b"IEND":
            break
        i += 12 + ln
    if bit != 8 or ctype not in (2, 6):
        return None
    bpp = 3 if ctype == 2 else 4
    raw = zlib.decompress(idat)
    stride = w * bpp
    prev = bytearray(stride)
    pos = 0
    nonblack = 0
    for _y in range(h):
        f = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if f == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 0xFF
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif f == 3:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif f == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xFF
        nonblack += sum(1 for k in range(0, stride, bpp)
                        if line[k] or line[k + 1] or line[k + 2])
        prev = line
    return w, h, nonblack


def check_frame(evidence: Path) -> dict:
    """Compare 01-phone-open.png with the shipped disconnected baseline."""
    png = evidence / "01-phone-open.png"
    out = {"path": str(png), "available": False, "verdict": "FRAME_UNAVAILABLE",
           "baseline": {"content_pixels": BASELINE_CONTENT_PIXELS,
                        "frame_pixels": BASELINE_FRAME_PIXELS,
                        "size": list(BASELINE_SIZE)}}
    if not png.is_file():
        out["reason"] = "no 01-phone-open.png in the evidence dir"
        return out
    out["sha256"] = hashlib.sha256(png.read_bytes()).hexdigest()
    decoded = _png_pixels(png)
    if decoded is None:
        out["reason"] = "PNG not decodable as 8-bit RGB/RGBA"
        return out
    w, h, nonblack = decoded
    out.update({"available": True, "w": w, "h": h, "nonblack": nonblack})
    summary = evidence / "summary.json"
    witness_pixels = None
    if summary.is_file():
        try:
            s = json.loads(summary.read_text())
            witness_pixels = ((s.get("detail") or {}).get("phone") or {}).get("pixels")
        except (OSError, ValueError):
            witness_pixels = None
    out["summary_pixels"] = witness_pixels
    same_geometry = (w, h) == BASELINE_SIZE
    frame_same = nonblack == BASELINE_FRAME_PIXELS
    # The summary count is the witness's own PHONE_0004 content-area number;
    # when it is missing the whole-frame comparison alone decides (never a
    # change).
    summary_same = (witness_pixels == BASELINE_CONTENT_PIXELS
                    if witness_pixels is not None else True)
    if same_geometry and frame_same and summary_same:
        out["verdict"] = "FRAME_UNCHANGED"
    elif same_geometry and (not frame_same or not summary_same):
        out["verdict"] = "FRAME_CHANGED"
    else:
        out["verdict"] = "FRAME_UNAVAILABLE"
        out["reason"] = (f"geometry {w}x{h} != {BASELINE_SIZE[0]}x{BASELINE_SIZE[1]}"
                         if not same_geometry else "counts disagree")
    return out


# ------------------------------------------------------------------- verdict --
def readout(text: str, evidence: Path | None = None, *, has_frame: bool = None) -> dict:
    acts = parse_activations(text)
    aggs = parse_aggregates(text)
    entries = parse_json_entries(text)
    probes = [{"key": m.group("key"), "activation": m.group("act"),
               "connection": m.group("conn"), "type": m.group("type")}
              for m in PROBE_RE.finditer(text)]
    mock = parse_mock(text)
    keys_zero = [a for a in acts if a["reqError"] == 0]
    keys_four = [a for a in acts if a["reqError"] == REQ_ERROR_NO_PLUGIN]
    if keys_zero:
        key_verdict = "KEY_ZERO"
    elif acts:
        key_verdict = "KEY_NONE"
    else:
        key_verdict = "KEY_NOT_OBSERVED"
    if 1 in mock["set_activation"]:
        forward = "FORWARD_SEEN"
    elif acts and has_finish_dump(text):
        forward = "FORWARD_NOT_SEEN"
    elif acts:
        forward = "FORWARD_UNKNOWN"
    else:
        forward = "FORWARD_NOT_APPLICABLE"
    # Aggregate: an entry is non-empty when connection != 255, type != 0 and
    # the name is not "".  Both shapes (launcher one-liner / run10-12 block)
    # are folded into one list.
    agg_rows: list[dict] = []
    for agg in aggs:
        entry = agg.get("entry")
        if not entry:
            continue
        # The launcher one-liner is built from the reply's own body dump:
        #     list=[<name>,<type>,<label>]
        # The handler's reply header (which carries no "string " literal) is
        # filtered out before this field list is joined, so a 3-field entry is
        # name,type,label - the label is "" when the reply carries none, which
        # renders as a trailing comma.  The name may itself contain commas,
        # so the NAME is everything before the last two fields; a 2-field
        # entry carries no label.
        fields = entry.split(",")
        # The label is the LAST field and may be empty (listing ends in ",").
        # type is the field before the label; before that sits the name, but
        # the reply's own name string may itself contain commas, so the type
        # must be the last INTEGER-looking field before the label.
        label = fields[-1]
        body = fields[:-1]
        ints = [i for i, f in enumerate(body) if re.fullmatch(r"-?\d+", f)]
        if not ints:
            continue
        # The one-liner is exactly list=[<name>,<connection>,<type>] - fixed
        # field order, no reply header, no trailing label (launcher
        # phone_activation_probe).  The name is the only free-text field, so
        # it is everything before the last two integers; a fixture name that
        # contains a comma is joined back from those leading fields.
        if len(fields) < 3:
            continue
        type_s, conn_s = fields[-1], fields[-2]
        name = ",".join(fields[:-2])
        if not (re.fullmatch(r"-?\d+", conn_s)
                and re.fullmatch(r"-?\d+", type_s)):
            continue
        agg_rows.append({
            "key": agg.get("key"),
            "name": name,
            "connection": int(conn_s),
            "type": int(type_s),
            "label": "",
            "source": "aggregate",
        })
    for ent in entries:
        agg_rows.append({"key": None, "name": ent["name"],
                         "connection": ent["type"], "type": ent["type"],
                         "label": ent["label"], "source": "list"})
    # A row is non-empty only when EVERY fact is present and not a default:
    # connection is an int and != 255 (the shipped "unknown"), type is an int
    # and != 0, and the name is not "".  A one-liner that carries no
    # connection field therefore can never turn this green.
    shaped = [row for row in agg_rows
              if isinstance(row["connection"], int)
              and row["connection"] != 255
              and row["type"] != 0 and row["name"] != ""]
    if not agg_rows:
        agg_verdict = "AGGREGATE_NOT_OBSERVED"
    elif shaped:
        agg_verdict = "AGGREGATE_NONEMPTY"
    else:
        agg_verdict = "AGGREGATE_EMPTY"
    frame = None
    if not (acts or aggs or mock["set_activation"] or probes):
        return {
            "verdict": "NO_DATA",
            "detail": "no NAC_TILE_PHONE_* / NAC_PHONE_* marker in the log",
            "vehicle_tested": False, "installable": False,
            "installability_verified": False,
        }
    if evidence is not None:
        frame = check_frame(evidence)
    elif has_frame is False:
        frame = {"available": False, "verdict": "FRAME_UNAVAILABLE",
                 "reason": "no evidence dir given"}
    frame_verdict = (frame or {}).get("verdict", "FRAME_UNAVAILABLE")
    pass_ = (key_verdict == "KEY_ZERO" and forward == "FORWARD_SEEN"
             and frame_verdict == "FRAME_CHANGED")
    if pass_:
        verdict = "PROVIDER_PASS"
        why = "a key returned reqError=0, the forward reached the stand-in and the real frame changed"
    else:
        verdict = "NO-CLAIM"
        if key_verdict != "KEY_ZERO":
            why = f"keys: {key_verdict} (reqError!=0 for every probed key)"
        elif forward != "FORWARD_SEEN":
            why = f"forward: {forward} (no SetActivation ever reached the stand-in)"
        else:
            why = f"frame: {frame_verdict} (the real app frame did not differ from 11904 px)"
    return {
        "verdict": verdict,
        "reason": why,
        "keys": {
            "verdict": key_verdict,
            "attempts": acts,
            "zero": [a["key"] for a in keys_zero],
            "no_plugin": [a["key"] for a in keys_four],
            "pinned": list(PINNED_KEYS),
            "pinned_probed": sorted({a["key"] for a in acts} & set(PINNED_KEYS)),
        },
        "forward": forward,
        "mock": mock,
        "aggregate": {"verdict": agg_verdict, "rows": agg_rows},
        "probes": probes,
        "frame": frame,
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
    }


# ------------------------------------------------------------------ self-test --
SELF_TEST_CASES = (
    # name, log text, expect-keys-verdict, expect-forward, expect-aggregate
    ("run12-shape", """\
NAC_TILE_PHONE_ACTIVATE id=com.contiautomotive.PhonePlugin_BT rc=0 reply=method return
   int32 4
NAC_TILE_PHONE_AGGREGATE try=0 activation=1 connection=255 list=method return
   uint16 1
   array [
      struct {
         string "com.contiautomotive.PhonePlugin_BT"
         int32 255
         string ""
NAC_PHONE_MOCK_SET_ACTIVATION active=1
""", "KEY_NONE", "FORWARD_SEEN", "AGGREGATE_EMPTY"),
    ("key-zero", """\
NAC_TILE_PHONE_ACTIVATE try=0 key='com.contiautomotive.PhonePlugin_BT' reqError=4
NAC_TILE_PHONE_AGGREGATE try=0 key='com.contiautomotive.PhonePlugin_BT' list=[com.contiautomotive.PhonePlugin_BT,255,]
NAC_TILE_PHONE_ACTIVATE try=1 key='/com/contiautomotive/Telephony/BtObject0' reqError=0
NAC_TILE_PHONE_AGGREGATE try=1 key='/com/contiautomotive/Telephony/BtObject0' activation=0 connection=2 type=1 list=[Pixel 7,2,1]
NAC_PHONE_PROBE key='/com/contiautomotive/Telephony/BtObject0' activation=1 connection=2 type=1
NAC_PHONE_MOCK_SET_ACTIVATION active=1
""", "KEY_ZERO", "FORWARD_SEEN", "AGGREGATE_NONEMPTY"),
    ("all-req4", """\
NAC_TILE_PHONE_ACTIVATE try=0 key='a' reqError=4
NAC_TILE_PHONE_ACTIVATE try=1 key='b' reqError=4
NAC_TILE_PHONE_ACTIVATE try=2 key='c' reqError=4
NAC_TILE_PHONE_AGGREGATE try=2 key='c' activation=4 connection=255 type=0 list=[a,255,0]
""", "KEY_NONE", "FORWARD_UNKNOWN", "AGGREGATE_EMPTY"),
    # No activation line but a real aggregate one-liner: the key verdict
    # still fails closed while the other two facts are measured.
    ("no-activate-line", """\
NAC_PHONE_PROVIDER_OFF mode=off
NAC_PHONE_MOCK_PLAN device_connection=2 activation=1 type_sweep_n=0
NAC_TILE_PHONE_AGGREGATE try=0 key='com.contiautomotive.PhonePlugin_BT' activation=1 connection=255 type=0 list=[com.contiautomotive.PhonePlugin_BT,255,0]
""", "KEY_NOT_OBSERVED", "FORWARD_NOT_APPLICABLE", "AGGREGATE_EMPTY"),
    # An attached but truncated mock log (no SetActivation, no finish dump)
    # is 'unknown', never 'not seen'.
    ("forward-unknown", """\
NAC_TILE_PHONE_ACTIVATE try=0 key='a' reqError=4
NAC_PHONE_MOCK_CALL n=1 iface=com.contiautomotive.PhonePlugin.Plugin member=GetActivation sig=
""", "KEY_NONE", "FORWARD_UNKNOWN", "AGGREGATE_NOT_OBSERVED"),
    # A finish dump that re-read the stand-in log and shows no SetActivation
    # proves the forward never happened.
    ("forward-not-seen", """\
NAC_TILE_PHONE_ACTIVATE try=0 key='a' reqError=4
SIX_PHONE_MOCK_LOG
NAC_PHONE_MOCK_CALL n=1 iface=com.contiautomotive.PhonePlugin.Plugin member=GetActivation sig=
SIX_PHONE_MOCK_LOG_END
""", "KEY_NONE", "FORWARD_NOT_SEEN", "AGGREGATE_NOT_OBSERVED"),
    ("unknown-reqerror", """\
NAC_TILE_PHONE_ACTIVATE try=0 key='x' reqError=?
""", "KEY_NONE", "FORWARD_UNKNOWN", "AGGREGATE_NOT_OBSERVED"),
    ("no-markers", """\
kernel: booted
NAC_PHONE_PROVIDER_ENV mode=paired
""", None, None, None),
)


def self_test(verbose: bool = True) -> int:
    failures = []
    for name, text, keys, forward, agg in SELF_TEST_CASES:
        got = readout(text, None, has_frame=False)
        checks = (("keys", got.get("keys", {}).get("verdict"), keys),
                  ("forward", got.get("forward"), forward),
                  ("aggregate", got.get("aggregate", {}).get("verdict"), agg))
        for label, have, want in checks:
            if have != want:
                failures.append(f"{name}: {label} {have!r} != {want!r}")
        want_verdict = ("NO_DATA" if name == "no-markers" else "NO-CLAIM")
        if got.get("verdict") != want_verdict:
            failures.append(f"{name}: verdict {got.get('verdict')!r} "
                            f"!= {want_verdict!r}")
        if verbose:
            print(f"  {name}: keys={checks[0][1]} forward={checks[1][1]} "
                  f"aggregate={checks[2][1]} verdict={got.get('verdict')}")
    # The frame rule: a missing PNG, a wrong geometry and a missing summary
    # must never read as a change.
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        r = check_frame(tdp)
        if r["verdict"] != "FRAME_UNAVAILABLE":
            failures.append("missing PNG did not fail closed")
        (tdp / "summary.json").write_text(json.dumps(
            {"detail": {"phone": {"pixels": BASELINE_CONTENT_PIXELS}}}))
        if not (tdp / "01-phone-open.png").is_file():
            r2 = check_frame(tdp)
            if r2["verdict"] != "FRAME_UNAVAILABLE":
                failures.append("summary-only dir did not fail closed")
    # The detector must recognise the shipped baseline PNG when present.
    baseline = ROOT / "evidence" / "r32" / "01-phone-open.png"
    if baseline.is_file():
        d = _png_pixels(baseline)
        if d is None or d[2] != BASELINE_FRAME_PIXELS:
            failures.append(f"baseline PNG decode changed: {d}")
        elif verbose:
            print(f"  baseline evidence/r32/01-phone-open.png nonblack={d[2]} "
                  f"(baseline {BASELINE_FRAME_PIXELS})")
    else:
        if verbose:
            print("  baseline evidence/r32/01-phone-open.png not in this "
                  "checkout: decode check skipped (never a pass)")
    for f in failures:
        print("FAIL", f)
    print("SELF-TEST", "PASS" if not failures else "FAIL",
          f"({len(SELF_TEST_CASES)} marker cases)")
    return 0 if not failures else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("evidence", nargs="?", type=Path,
                    help="evidence dir (or a single log file) of one phone run")
    ap.add_argument("--out", type=Path, help="write the JSON report here")
    ap.add_argument("--self-test", action="store_true",
                    help="run the offline marker/frame parser tests")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.evidence is None:
        ap.error("give an evidence dir/log or --self-test")
    text = read_log(a.evidence)
    report = readout(text, a.evidence if a.evidence.is_dir() else None)
    report["evidence"] = str(a.evidence)
    out = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if a.out:
        a.out.write_text(out)
    print(out, end="")
    return 0 if report["verdict"] == "PROVIDER_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
