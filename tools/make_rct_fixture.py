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
import json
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
    # CExtTemperature::SM reads this key in do_STATE_DISPLAY_SETTING at master
    # start (decomp/hmimaster-full.c, CKey ctor "ERG_OVIP_AD4_BTEL_T_EXT_000").
    # The shipped registry
    # (usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv) declares it
    # with size 1 and shipped default 00 (absent); the emulator declares it so
    # the opt-in pre-master fixture may write 01 through PCL. Declaring the
    # row alone changes no value: without the fixture the key is still absent.
    "ERG_OVIP_AD4_BTEL_T_EXT_000": dict(type_=0),
    # HMIMaster::writeLastUserContext()'s Last-App-Id key.
    # NOTE 2026-11-28: declaring these storage=1 (shared) correlates with the
    # master never owning org.ovip.uifwk (apps-m3/m4, A/B run A: master pid
    # alive, owner=0 after 180 s), while storage=0 (this form) had the master
    # up in apps-m/m2. Keep local until the shared declaration is proven
    # correct; the CKey::save failure remains an open lead (B9).
    "ERG_OVIP_HMI_LAST_APP_ID": dict(type_=0),
    # HMIMaster::writeLastUserContext()'s validity flag (bool key). Missing
    # only logs a warning in the shipped code, but declare it for completeness.
    "ERG_OVIP_HMI_LAST_APP_ID_VALID": dict(type_=0),
    # Generated HMI LUC file written by writeLastUnitNameContext (pclFileCreatePath).
    "hmi-ovip-luc-application.txt": dict(type_=1),
    # NSM ApplicationMode persistence key (read at boot). The shipped NSM logs
    # "resource not in PRCT - not allowed to create shared resource" for this
    # key, i.e. it is a shared resource: declare it shared.
    "ERG_PKV_NSM_CURRENT_APPMODE": dict(type_=0),
}

# GenKit (unit `genkit.service`, owner of the org.genivi.navigationcore.*
# D-Bus names per /usr/share/dbus-1/system-services/*.service in the shipped
# rootfs) reads these persistence resources at init; without a declared RCT
# its persistence layer fails (the "error -32" in notes/STATUS-2026-11-27.md
# B3) and it never owns org.genivi.navigationcore.MapMatchedPosition, which
# is what aborts NavigationApp. Resource IDs recovered statically from the
# shipped /usr/bin/GenKit strings (SHA-256
# 3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790).
GENKIT_RESOURCES = (
    "ERG_OVIP_ADDRESS_INPUT_COUNTRY",
    "ERG_OVIP_EV_CONNECTOR_SELECTION_LIST",
    "ERG_OVIP_FEATURE_OTA_MAP_UPDATE_ENABLED",
    "ERG_OVIP_LAST_OTA_UPDATE_CHECK_TIME",
    "ERG_OVIP_MAP_REGION_NAME",
    "ERG_OVIP_NEXT_MAP_UPDATE_REMINDER_TIME",
    "ERG_OVIP_SECURE_DATE_AND_TIME",
    "ERG_OVIP_SSW_UIN",
    "ERG_OVIP_SUID",
    "ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000",
    "ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000",
    "ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002",
    "ERG_OVIP_TSM_CONFIG_PARAM_ATT_TT_URL",
    "ERG_OVIP_TSM_CONFIG_PARAM_ATT_TT_NUS_URL",
    "ERG_OVIP_TSM_CONFIG_PARAM_COUNTRY1",
    "ERG_OVIP_TSM_CONFIG_PARAM_COUNTRY2",
    "ERG_OVIP_TSM_CONFIG_PARAM_COUNTRY3",
)

# File-type resources GenKit's CPersistencePaths::CreatePath creates (RE
# 2026-11-27: the "error -32" is exactly these - the shipped GenKit builds
# paths for the dynamic-POI sqlite stores; without type=1 (file) RCT rows the
# create fails and CPersistence::CPersistence aborts with "unable to
# initialize persistence library"). Recovered from the shipped GenKit
# strings next to the CreatePath log contexts.
GENKIT_FILE_RESOURCES = (
    "Fuel/dynamic_poi.sqlite",
    "EMI/dynamic_poi.sqlite",
    "Parking/dynamic_poi.sqlite",
    "important-cities.dat",
    "navigation/dynamic_poi_chargingpark",
    "navigation/dynamic_poi_fuel",
    "navigation/dynamic_poi_parking",
)
ASA_LUC_RESOURCE = "FILE_OVIP_LUC_AUDIO_SRC"
FILE_TYPE_RESOURCES = frozenset((*GENKIT_FILE_RESOURCES, ASA_LUC_RESOURCE))
GENKIT_RESOURCES = GENKIT_RESOURCES + GENKIT_FILE_RESOURCES

# NavKitApp (unit `navkit.service`) persistence resource IDs from the
# shipped /usr/bin/NavKitApp strings (SHA-256
# aed78b5b212e0f084f2bd6cfdc63bb46a0bfff378cedc2c225e1ac32887573df).
NAVKIT_RESOURCES = (
    "ERG_OVIP_SECURE_DATE_AND_TIME",
    "ERG_OVIP_SSW_UIN",
    "ERG_OVIP_SUID",
    "ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000",
    "ERG_OVIP_TSM_CONFIG_PARAM_ATT_TT_NUS_URL",
)

PRESETS = {
    "audio-adapter": ("ovip-core-audio-system-adapter",
                      (ASA_LUC_RESOURCE, "ERG_OVIP_ENT_AM_AUDIO_SOURCE")),
    "master": ("ovip-sys-hmi-uifwkmasterprocess", ()),
    "genkit": ("genkit", GENKIT_RESOURCES),
    "navkit": ("navkit", NAVKIT_RESOURCES),
    "navapp": ("navapp", ()),
}


def load_resource_document(path):
    """Read a shipped `configurableDefaultData-*` document.

    Layout (notes/re/rct-resource-install-schema.md):
        {"config_appl": "shared", "version": "0.1.0",
         "resources": {"<ResourceID>": {"size": "<n>", "data": "<hex>"}}}

    Returns {resource_id: raw_bytes}. Values are the factory/dealer telecoding
    bytes the car has on its persistency partition; the emulator ships the
    document but never installs it (no factory /Data partition).
    """
    with open(path, 'r', encoding='utf-8') as fh:
        doc = json.load(fh)
    resources = doc.get('resources')
    if not isinstance(resources, dict):
        raise SystemExit(f'{path}: not a resource-installation document '
                         '(no "resources" object)')
    out = {}
    for rid, val in resources.items():
        if not isinstance(val, dict):
            raise SystemExit(f'{path}: {rid}: value is not an object')
        try:
            size = int(val['size'])
            raw = bytes.fromhex(val['data'])
        except (KeyError, TypeError, ValueError) as exc:
            raise SystemExit(f'{path}: {rid}: bad size/data ({exc})')
        if len(raw) != size:
            raise SystemExit(f'{path}: {rid}: size {size} != len(data) {len(raw)}')
        out[rid] = raw
    return out


def build(path, app, extra_rows=(), resource_data=None):
    """Create a valid RCT (LocalDB) sqlite file.

    `resource_data` maps a resource ID to its payload size; the row only
    declares the resource (PersistenceConfigurationKey_s). The payload itself
    is written at runtime through the real PCL API, never stored here.
    """
    con = sqlite3.connect(path)
    con.execute("PRAGMA page_size=4096")
    con.execute("CREATE TABLE IF NOT EXISTS LocalDB ("
                "ResourceID TEXT PRIMARY KEY, DataSize INTEGER, Data BLOB)")
    rows = dict(DEFAULT_RESOURCES)
    if app != "ovip-sys-hmi-uifwkmasterprocess":
        # per-app presets do not inherit the master's HMI LUC rows
        rows = {}
    for key in extra_rows:
        if key in FILE_TYPE_RESOURCES:
            rows.setdefault(key, dict(type_=1))
        else:
            rows.setdefault(key, dict(type_=0))
    for key, raw in (resource_data or {}).items():
        # Declared resource with room for the exact factory payload. The 212-byte
        # blob is the resource definition; the value is written later via PCL.
        rows[key] = dict(type_=0, max_size=max(len(raw), 1))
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
    ap.add_argument("--preset", choices=sorted(PRESETS),
                    help="per-unit resource preset (overrides --app)")
    ap.add_argument("--resource", action="append", default=[])
    ap.add_argument("--from-json", action="append", default=[],
                    metavar="DOC",
                    help="import every resource of a shipped "
                         "configurableDefaultData-* document as a declared RCT "
                         "row (payload still written through PCL)")
    ap.add_argument("--data", action="append", default=[],
                    metavar="KEY=HEX",
                    help="declare KEY with room for the HEX payload")
    a = ap.parse_args()
    app, preset_rows = PRESETS[a.preset] if a.preset else (a.app, ())
    resource_data = {}
    for doc in a.from_json:
        resource_data.update(load_resource_document(doc))
    for item in a.data:
        key, sep, hexdata = item.partition('=')
        if not sep or not key:
            ap.error(f'--data expects KEY=HEX, got {item!r}')
        try:
            resource_data[key] = bytes.fromhex(hexdata)
        except ValueError:
            ap.error(f'--data {key}: not valid hex')
    build(a.out, app, list(preset_rows) + list(a.resource), resource_data)
    with open(a.out, "rb") as fh:
        head = fh.read(16)
    print(f"RCT fixture: {a.out} app={app} magic={head!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
