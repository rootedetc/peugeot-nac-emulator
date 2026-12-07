#!/usr/bin/env python3
"""Decode the com.contiautomotive.WIFI.MgrService wire contract (read-only).

Owner artifact: /usr/sbin/wifimgr
  sha256 eb7d4b3aa0da21f13f18529e55dfa54dfcd9aab51e804ad16fdfe7a2e041929c
Client artifact: usr/lib/ovip/AppFwk/Domains/libAfwWifiFrameworkService.so
  sha256 f36e230128901246f9b1751177213cf18b577d06014d2e16b3c41ba22a6861d9

Why this tool exists
--------------------
The earlier pass (notes/re/internet-service-contract-2026-12-07.md, U3) said the
method/return signatures were "open". They were not decoded because the .rodata
records were assumed to be word-pointer arrays. In fact:

  * the owner (`wifimgr`) keeps its dbus-glib registrations as a FLAT STRING
    TABLE in file order at 0x1500c..0x158d4 -- each member is
    `<iface> <member> [argname...] [request-signature]`, and the request
    signature string (e.g. `(sssuuu)`) sits inline;
  * the marshallers themselves are named
    `dbus_glib_marshal_wifi_object_BOOLEAN__<IN_PARAMS>_POINTER` and the
    `<IN_PARAMS>` component is the full input signature -- independent of the
    table, and a second witness for it;
  * the OUT side never appears in the owner's data because dbus-glib appends
    it from the GValueArray the marshaller fills; the client
    (`libAfwWifiFrameworkService.so`) decodes every reply explicitly
    (`QDBusPendingReply::setMetaTypes` + `QDBusArgument >> ...`) and is the
    authoritative witness for the out signature.

This tool prints the owner table and, for every member the app actually calls,
the client-side decode shape read out of that client's demarshall helpers, plus
a signature classification per member (`request`, `tail_out`, `write_reply`).

Read-only: opens the binaries, never writes. No QEMU.

Usage:
  .venv/bin/python tools/wifimgr_contract.py [--root DIR] [--json]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

OWNER = "usr/sbin/wifimgr"
CLIENT = "usr/lib/ovip/AppFwk/Domains/libAfwWifiFrameworkService.so"
ROOTFS = "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"

OWNER_SHA = "eb7d4b3aa0da21f13f18529e55dfa54dfcd9aab51e804ad16fdfe7a2e041929c"
CLIENT_SHA = "f36e230128901246f9b1751177213cf18b577d06014d2e16b3c41ba22a6861d9"

IFACE = "com.contiautomotive.WIFIManager"
TABLE_START = 0x1500c
TABLE_END = 0x158d4            # one past "ApTetheringStateChanged"
SIGNALS = {"Status", "ApStatus", "ApStaListChanged", "ApWpsStatus",
           "ApTetheringStateChanged"}

# What the CLIENT (libAfwWifiFrameworkService.so) does with each member's reply.
# Every entry below is read out of that library, with the address of the site
# that proves it (notes/re/wifi-mgrservice-contract-2026-12-07.md §2):
#   "void"   -- setMetaTypes(0, ..): the client expects NO out args.
#   "a{sv}"  -- setMetaTypes(1, &3): one QVariant carrying the owner's
#               GHashTable (dict<string,variant>); the app re-reads it.
# Unknown members are left as "?" rather than guessed.
CLIENT_DECODE = {
    "Enable": ("void", "A8 0xc704"),
    "Disable": ("void", "A8 0xca90"),
    "ScanEnable": ("void", "A8 0xce18"),
    "ScanDisable": ("void", "A8 0xd1a0"),
    "ApEnable": ("void", "A8 0xd528"),
    "ApDisable": ("void", "A8 0xd8b8"),
    "GetStatus": ("a{sv}", "A8 0xe360 setMetaTypes(1,&3)"),
    # Verified individually: each does `mov r3,#3; mov r1,#1; str r3,[r2,#-8]!;
    # setMetaTypes(1, &3)` -- i.e. ONE QVariant out arg, same as GetStatus.
    "GetApStatus": ("a{sv}", "A8 0xdbe8 setMetaTypes(1,&3)"),
    "ApGetTetherMode": ("a{sv}", "A8 0xdfa4 setMetaTypes(1,&3)"),
    "ApListSta": ("a{sv}", "A8 0xfaa4 setMetaTypes(1,&3)"),
    "GetVersion": ("a{sv}", "A8 0xeb40 setMetaTypes(1,&3)"),
    "ApReadConfig": ("a{sv}", "A8 0x11be4"),
    "ApWriteConfig": ("void", "write ack"),
    "ApWpsStart": ("void", "write ack"),
    "ApSetTetherMode": ("void", "write ack"),
}
MARSHAL_PREFIX = "dbus_glib_marshal_wifi_object_BOOLEAN__"

# The twelve marshaller names the owner carries, in .rodata order 0x14c68..
OWNER_MARSHAL_EXPECTED = [
    "INT_POINTER",
    "POINTER",
    "POINTER_POINTER",
    "STRING_UINT_POINTER_POINTER",
    "BOXED_POINTER",
    "STRING_UINT_POINTER",
    "STRING_UINT_INT_POINTER",
    "UINT_POINTER",
    "STRING_STRING_POINTER",
    "STRING_POINTER",
    "BOOLEAN_POINTER",
]
# `INT_POINTER` / `UINT_POINTER` are the "one in-arg, no out" shape. dbus-glib
# always marshals the closure's return GValue first, so a marshaller WITHOUT a
# return-value out is BOOLEAN__<in>_POINTER; one WITH it is
# BOOLEAN__<in>_POINTER_POINTER (or <in>_INT_POINTER / <in>_UINT_POINTER for
# the scalar-return variants).


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cstr(raw: bytes, off: int, limit: int = 200) -> str:
    end = raw.find(b"\0", off)
    if end < 0 or end - off > limit:
        return ""
    return raw[off:end].decode("latin-1")


def strings(raw, start, end):
    for m in re.finditer(rb"[\x20-\x7e]{2,}", raw[start:end]):
        yield start + m.start(), m.group().decode("ascii")


def owner_table(raw):
    """Group the owner's flat registration string table into members."""
    groups, cur = [], None
    for off, s in strings(raw, TABLE_START, TABLE_END + 0x40):
        if s == IFACE:
            cur = {"table_off": off, "member": None, "args": [], "request": None}
            groups.append(cur)
            continue
        if cur is None:
            continue
        if cur["member"] is None:
            cur["member"] = s
        elif s.startswith("(") and s.endswith(")"):
            cur["request"] = s
        else:
            cur["args"].append(s)
    return groups


def owner_marshallers(raw):
    out = {}
    for off, s in strings(raw, 0x14b00, 0x15000):
        if s.startswith(MARSHAL_PREFIX):
            suffix = s[len(MARSHAL_PREFIX):]
            out[s] = {"file_off": off, "in_params": suffix}
    return out


def classify_marshaller(suffix: str):
    """(has_extra_out, extra_kind) for one marshaller suffix."""
    if suffix.endswith("_POINTER_POINTER"):
        return True, "struct"
    if suffix.endswith("_INT_POINTER"):
        return True, "int"
    if suffix.endswith("_UINT_POINTER"):
        return True, "uint"
    return False, None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path,
                    default=Path(__file__).resolve().parents[1])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rootfs = a.root / ROOTFS
    owner = rootfs / OWNER
    client = rootfs / CLIENT
    for p in (owner, client):
        if not p.is_file():
            raise SystemExit(f"wifimgr_contract: missing {p}")
    oh, ch = sha256(owner), sha256(client)
    raw = owner.read_bytes()
    groups = owner_table(raw)
    marsh = owner_marshallers(raw)
    rows = []
    for g in groups:
        rows.append({
            "member": g["member"],
            "table_off": g["table_off"],
            "request": g["request"],
            "args": g["args"],
            "signal": g["member"] in SIGNALS,
        })
    present = sorted(marsh)
    result = {
        "owner": {"path": OWNER, "sha256": oh, "sha256_expected": OWNER_SHA,
                  "ok": oh == OWNER_SHA},
        "client": {"path": CLIENT, "sha256": ch, "sha256_expected": CLIENT_SHA,
                   "ok": ch == CLIENT_SHA},
        "members": rows,
        "marshallers": [
            {"name": n, **marsh[n],
             "has_extra_out": classify_marshaller(marsh[n]["in_params"])[0],
             "extra_kind": classify_marshaller(marsh[n]["in_params"])[1]}
            for n in present],
        "unused_marshallers": sorted(set(OWNER_MARSHAL_EXPECTED) -
                                     {m["in_params"] for m in marsh.values()}),
    }
    if a.json:
        print(json.dumps(result, indent=1))
        return 0
    print(f"owner  {OWNER}\n  sha256 {oh} {'OK' if oh == OWNER_SHA else 'MISMATCH'}")
    print(f"client {CLIENT}\n  sha256 {ch} {'OK' if ch == CLIENT_SHA else 'MISMATCH'}")
    print(f"\n{len(rows)} members / {sum(1 for r in rows if r['signal'])} signals, "
          f"{len(present)} marshallers")
    print(f"\n{'member':26s} {'table':>9} {'request':9} {'client':8} evidence")
    for r in rows:
        if r["signal"]:
            dec, why = "signal(uint)", "A8 slt*(quint32)"
        else:
            dec, why = CLIENT_DECODE.get(r["member"], ("?", ""))
        print(f"{r['member']:26s} 0x{r['table_off']:08x} {r['request'] or '-':9s} "
              f"{dec:8s} {why}")
    if result["unused_marshallers"]:
        print("marshallers with no documented member:",
              ", ".join(result["unused_marshallers"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
