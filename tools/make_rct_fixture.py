#!/usr/bin/env python3
"""Build the missing factory RCT data for the persistence client (emulator data fixture).

Background (recovered 2026-11-26, see notes/RE-LUC-CHAIN-2026-11-26.md):
  * `libpersistence_client_library` opens a per-application SQLite RCT at
    `/Data/mnt-wt/<app>/resource-table-cfg.itz` (or mnt-rd) and refuses keys that
    are not declared there.
  * The upstream open-source persistence stack (Tizen IVI
    profile.ivi.persistence-common-object, MPL-2.0) defines the table and row
    format exactly:
        CREATE TABLE LocalDB (ResourceID TEXT PRIMARY KEY, DataSize INTEGER, Data BLOB)
        Data = struct PersistenceConfigurationKey_s (212 bytes):
            int policy;      /* 0 wc, 1 wt, 2 na       */
            int storage;     /* 0 local, 1 shared, 2 custom */
            int type;        /* 0 key, 1 file          */
            int permission;  /* 0 rw, 1 ro, 2 wo       */
            unsigned max_size;
            char responsible[64];
            char custom_name[64];
            char customID[64];
  * The factory `/Data` partition that ships these rows is not part of the
    emulator artifacts, so this script synthesises the *data* a real car has:
    none of the shipped binaries or bytes are modified.

This is a data fixture for emulator use only (vehicle_tested=false,
installable=false).
"""
import argparse
import sqlite3
import struct
import sys

PERS_MAX = 64


def cfg_blob(policy=1, storage=0, type_=0, permission=0, max_size=4096,
             responsible="", custom_name="", custom_id="A_CUSTOM_ID"):
    blob = struct.pack("<iiiii", policy, storage, type_, permission, max_size)
    for text in (responsible, custom_name, custom_id):
        raw = text.encode()[:PERS_MAX - 1]
        blob += raw + b"\x00" * (PERS_MAX - len(raw))
    assert len(blob) == 212, len(blob)
    return blob


DEFAULT_RESOURCES = {
    # HMIMaster::writeLastUserContext()'s Last-App-Id key.
    "ERG_OVIP_HMI_LAST_APP_ID": dict(type_=0),
    # HMIMaster::writeLastUserContext()'s validity flag (bool key). Missing
    # only logs a warning in the shipped code, but declare it for completeness.
    "ERG_OVIP_HMI_LAST_APP_ID_VALID": dict(type_=0),
    # Generated HMI LUC file written by writeLastUnitNameContext (pclFileCreatePath).
    "hmi-ovip-luc-application.txt": dict(type_=1),
    # NSM ApplicationMode persistence key (read at boot; local node key).
    "ERG_PKV_NSM_CURRENT_APPMODE": dict(type_=0),
}


def build(path, app, extra_rows=()):
    con = sqlite3.connect(path)
    con.execute("PRAGMA page_size=4096")
    con.execute("CREATE TABLE IF NOT EXISTS LocalDB ("
                "ResourceID TEXT PRIMARY KEY, DataSize INTEGER, Data BLOB)")
    rows = dict(DEFAULT_RESOURCES)
    for key in extra_rows:
        rows.setdefault(key, dict(type_=0))
    for key, opts in rows.items():
        blob = cfg_blob(responsible=app, **opts)
        con.execute("INSERT OR REPLACE INTO LocalDB "
                    "(ResourceID, DataSize, Data) VALUES (?, ?, ?)",
                    (key, len(blob), blob))
    con.commit()
    con.execute("PRAGMA journal_mode=DELETE")
    con.execute("PRAGMA user_version=0")
    con.commit()
    con.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--app", default="ovip-sys-hmi-uifwkmasterprocess")
    ap.add_argument("--resource", action="append", default=[])
    a = ap.parse_args()
    build(a.out, a.app, a.resource)
    with open(a.out, "rb") as fh:
        head = fh.read(16)
    print(f"RCT fixture: {a.out} app={a.app} magic={head!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
