#!/usr/bin/env python3
"""B9 / G7 Settings profile-name contract (offline, data only).

The shipped Settings app renders a profile name from three PCL keys,
``ERG_OVIP_PROFILE_NAME_1..3``, read in the *SettingsApp process* whose
persistence namespace is the unit name minus ``.service``
(``ovip-sys-hmi-settings``; see ``notes/settings-b9-run-2026-12-07.md`` §2).
Making a seeded name visible through the *real* persistence client and the
*real* shipped QML therefore needs three things to agree:

  identity   the fixture/RCT/seeder unit is ``ovip-sys-hmi-settings``;
  rows       the staged settings RCT declares the three name keys (a PCL key
             without a declared row is not readable: §5 of the note);
  value      a labelled emulator fixture payload ("Demo", ...), written with
             ``pclKeyWriteData`` and read back.

This module is the single source of truth for those three facts. It never
writes a shipped byte: ``declared_rows()`` describes rows for the guest hook,
and ``verify_staged_rct()`` reads a *copy* of an RCT (the one the guest hook
writes) to prove the rows are there.

Offline only: no QEMU, no guest, no network.
"""
from __future__ import annotations

import sqlite3
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# --- identity -------------------------------------------------------------
# The liquid literal in libSettingsHMILib.so.1.0.0 .rodata VA 0x3787e838,
# passed at 0x37848058; the shipped unit is ovip-sys-hmi-settings.service.
SETTINGS_UNIT = 'ovip-sys-hmi-settings'
# What the emulator used before this contract; kept only so the checkers can
# name the mismatch in a marker instead of silently accepting it.
LEGACY_SETTINGS_UNIT = 'ovip-sys-hmi-settings-app'
SETTINGS_TAG = 'settings'
SETTINGS_UNIT_SOURCE = ('usr/lib/ovip/Settings/SettingsHMILib/libSettingsHMILib.so.1.0.0'
                        ' cf3b110c00f07e956af88c9d95a1c7d4611f77f327bc7fc4eb6b3d7b9fad3a21 '
                        '.rodata 0x3787e838')

# --- keys (the table libSettingsHMILib registers, width 0 = RCT decides) ---
PROFILE_NAME_KEYS = (
    'ERG_OVIP_PROFILE_NAME_1',
    'ERG_OVIP_PROFILE_NAME_2',
    'ERG_OVIP_PROFILE_NAME_3',
)
PROFILE_KEY_TABLE = (  # (key, width) at .data.rel.ro file 0x716d0
    ('ERG_OVIP_PROFILE_NAME_1', 0),
    ('ERG_OVIP_PROFILE_NAME_2', 0),
    ('ERG_OVIP_PROFILE_NAME_3', 0),
    ('profilePicture1', 255),
    ('profilePicture2', 255),
    ('profilePicture3', 255),
    ('ERG_OVIP_PRIVACY_MODE_VALUE', 0),
    ('ERG_OVIP_PRIVACY_MODE_DISCLAIMER_DISPLAYED', 255),
)

# --- fixture values (labelled emulator fixture, never car data) -----------
# A car's names are user data: neither the shipped factory document (136
# resources) nor the emb registry (1233 rows) carries a PROFILE_NAME key.
PROFILE_NAME_FIXTURE = {
    'ERG_OVIP_PROFILE_NAME_1': 'Demo',
    'ERG_OVIP_PROFILE_NAME_2': 'Profile 2',
    'ERG_OVIP_PROFILE_NAME_3': 'Profile 3',
}
FIXTURE_NOTICE = 'EMULATOR FIXTURE, not car data'

# --- hooks / knobs --------------------------------------------------------
HOOK = REPO / 'emulator-rt' / 'guest' / 'services.d' / '17-pcl-fixture.sh'
START = REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh'
FIXTURE_SPEC = REPO / 'tools' / 'pcl_fixture_spec.py'
BASE_RCT = REPO / 'emulator-rt' / 'guest' / 'assets' / 'rct-factory-settings.itz'
# The declared variant, generated on the host by tools/settings_b9_rct_fixture.py
# (the shipped guest has no python3) and staged only under the opt-in knob.
B9_RCT = REPO / 'emulator-rt' / 'guest' / 'assets' / 'rct-factory-settings-b9.itz'
PROFILE_NAMES_ENV = 'NAC_RT_PCL_PROFILE_NAMES'


def profile_names_enabled(env=None):
    import os
    env = os.environ if env is None else env
    return str(env.get(PROFILE_NAMES_ENV, '0')).strip() == '1'

# --- RCT row shape (make_rct_fixture.cfg_blob) ----------------------------
PERS_MAX = 64
CFG_SIZE = 212


def fixture_bytes(key):
    """The exact payload written for one name key (plain ASCII bytes)."""
    return PROFILE_NAME_FIXTURE[key].encode('ascii')


def declared_rows():
    """key -> (payload, max_size) for the rows the staged RCT must declare.

    ``max_size`` is the *read length* of a width-0 key (``CKey::load`` does
    ``pclKeyGetSize`` then ``pclKeyReadData``). Declaring exactly the payload
    length removes the NUL-padding ambiguity of a wider declaration, which the
    loader's ``QString`` conversion does not promise to trim (note §6.2).
    """
    return {key: (fixture_bytes(key), len(fixture_bytes(key)))
            for key in PROFILE_NAME_KEYS}


def cfg_blob(responsible=SETTINGS_UNIT, *, policy=1, storage=0, type_=0,
             permission=0, max_size=32, custom_name='', custom_id='A_CUSTOM_ID'):
    """One ``PersistenceConfigurationKey_s`` row (212 bytes), as make_rct_fixture."""
    blob = struct.pack('<iiiii', policy, storage, type_, permission, int(max_size))
    for text in (responsible, custom_name, custom_id):
        raw = text.encode()[:PERS_MAX - 1]
        blob += raw + b'\x00' * (PERS_MAX - len(raw))
    assert len(blob) == CFG_SIZE, len(blob)
    return blob


def declare_in_rct(path, responsible=SETTINGS_UNIT):
    """Add the three name rows to a *copy* of the settings RCT (guest hook).

    Returns the list of keys that were added. ``BaseException`` on a missing
    file: a fixture that silently declares nothing must fail loudly here.
    """
    added = []
    con = sqlite3.connect(str(path))
    try:
        con.execute('CREATE TABLE IF NOT EXISTS LocalDB ('
                    'ResourceID TEXT PRIMARY KEY, DataSize INTEGER, Data BLOB)')
        for key, (_payload, max_size) in declared_rows().items():
            blob = cfg_blob(responsible, max_size=max_size)
            con.execute('INSERT OR REPLACE INTO LocalDB '
                        '(ResourceID, DataSize, Data) VALUES (?, ?, ?)',
                        (key, len(blob), blob))
            added.append(key)
        con.commit()
    finally:
        con.close()
    return added


def read_rows(path):
    """{ResourceID: (DataSize, blob)} from a staged RCT copy (read-only)."""
    uri = f'file:{path}?mode=ro'
    con = sqlite3.connect(uri, uri=True)
    try:
        rows = dict((rid, (size, bytes(blob or b'')))
                    for rid, size, blob in con.execute(
                        'SELECT ResourceID, DataSize, Data FROM LocalDB'))
    finally:
        con.close()
    return rows


def parse_cfg(blob):
    """Decode a 212-byte PersistenceConfigurationKey_s (fields the note uses)."""
    if len(blob) != CFG_SIZE:
        raise ValueError(f'blob is {len(blob)} bytes, expected {CFG_SIZE}')
    policy, storage, type_, permission, max_size = struct.unpack_from('<iiiii', blob, 0)
    responsible = blob[20:20 + PERS_MAX].split(b'\x00', 1)[0].decode('latin-1')
    return {'policy': policy, 'storage': storage, 'type': type_,
            'permission': permission, 'max_size': max_size,
            'responsible': responsible}


def verify_staged_rct(path, responsible=SETTINGS_UNIT):
    """Check a staged RCT copy declares the name keys for ``responsible``.

    Returns ``(ok, problems, rows)`` — every problem is a sentence that names
    the observed value, so a failing run's marker is self-explaining.
    """
    path = Path(path)
    problems = []
    if not path.is_file():
        return False, [f'missing RCT {path}'], {}
    rows = read_rows(path)
    marks = {}
    for key, (payload, max_size) in declared_rows().items():
        row = rows.get(key)
        if row is None:
            problems.append(f'{key}: not declared')
            continue
        size, blob = row
        marks[key] = {'DataSize': size, 'max_size': max_size}
        if size != CFG_SIZE:
            problems.append(f'{key}: row is {size} bytes, expected {CFG_SIZE}')
            continue
        cfg = parse_cfg(blob)
        marks[key].update(cfg)
        if cfg['responsible'] != responsible:
            problems.append(f"{key}: responsible={cfg['responsible']!r}, "
                            f"expected {responsible!r}")
        if cfg['type'] != 0:
            problems.append(f"{key}: type={cfg['type']}, expected 0 (key)")
        if cfg['permission'] != 0:
            problems.append(f"{key}: permission={cfg['permission']}, expected 0 (rw)")
        if cfg['max_size'] != max_size:
            problems.append(f"{key}: max_size={cfg['max_size']}, expected {max_size}")
    return (not problems), problems, marks


def hook_carries_contract():
    """Static check of the guest hook/starter: id, gate and fixture are wired.

    Kept text-based on purpose: the hook is a POSIX shell script and importing
    it would execute guest code on the host. The shipped guest has no python3,
    so the declared RCT must be a packed fixture (B9_RCT) staged by
    hmi-start.sh and only read back in the guest.
    """
    problems = []
    if not HOOK.is_file():
        return [f'missing {HOOK}']
    text = HOOK.read_text()
    start = START.read_text() if START.is_file() else ''
    if PROFILE_NAMES_ENV not in text:
        problems.append(f'hook does not read {PROFILE_NAMES_ENV}')
    if 'NAC_PCL_FIXTURE_RCT_UNIT' not in text:
        problems.append('hook does not report the staged RCT unit')
    if 'sha256sum' not in text or 'reason=sha256-mismatch' not in text:
        problems.append('hook cannot verify the staged RCT unit without '
                        'sqlite3 (no sha256 fallback)')
    if FIXTURE_NOTICE not in text:
        problems.append('hook does not label the fixture values')
    if PROFILE_NAMES_ENV not in start:
        problems.append(f'hmi-start.sh does not gate on {PROFILE_NAMES_ENV}')
    if B9_RCT.name not in start:
        problems.append(f'hmi-start.sh does not stage {B9_RCT.name}')
    if 'python3' in text:
        problems.append('hook calls python3 (the shipped guest has none)')
    return problems


def marker_contract():
    """The console markers a passing run must show (read by the witness)."""
    unit = SETTINGS_UNIT
    return {
        'init': f'NAC_PCL_SEED_INIT app={unit} rc=0',
        'done': f'NAC_PCL_SEED_DONE app={unit} ok=3 fail=0',
        'read1': f'NAC_PCL_SEED_READ key={PROFILE_NAME_KEYS[0]} len='
                 f'{len(fixture_bytes(PROFILE_NAME_KEYS[0]))} hex='
                 f'{fixture_bytes(PROFILE_NAME_KEYS[0]).hex()}',
        'rct': f'NAC_PCL_FIXTURE_RCT_UNIT unit={unit}',
        'app_id': f'pclInitLibrary => Application: {unit}',
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--declare', metavar='RCT', help='declare the rows in this RCT copy')
    ap.add_argument('--verify', metavar='RCT', help='verify a staged RCT copy')
    ap.add_argument('--check-hook', action='store_true')
    a = ap.parse_args(argv)
    rc = 0
    if a.declare:
        added = declare_in_rct(a.declare)
        print(f'NAC_PCL_FIXTURE_RCT_UNIT unit={SETTINGS_UNIT} rows={len(added)}')
        for key in added:
            print(f'NAC_PCL_FIXTURE_RCT_ROW key={key} '
                  f'len={len(fixture_bytes(key))} responsible={SETTINGS_UNIT}')
    if a.verify:
        ok, problems, _marks = verify_staged_rct(a.verify)
        for problem in problems:
            print(f'NAC_PCL_FIXTURE_RCT_BAD {problem}')
        print(f'NAC_PCL_FIXTURE_RCT_VERIFY unit={SETTINGS_UNIT} ok={int(ok)}')
        rc = rc or (0 if ok else 1)
    if a.check_hook:
        problems = hook_carries_contract()
        for problem in problems:
            print(f'NAC_PCL_FIXTURE_HOOK_BAD {problem}')
        print(f'NAC_PCL_FIXTURE_HOOK ok={int(not problems)}')
        rc = rc or (0 if not problems else 1)
    if not (a.declare or a.verify or a.check_hook):
        ap.print_help()
        return 2
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
