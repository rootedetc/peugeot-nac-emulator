#!/usr/bin/env python3
"""Climate CFG gates (G4): declare the two Wave 4 keys in the staged Climate RCT.

Runs on the HOST, before the guest boots. Wave 17 (d61d2b10) seeded
`ERG_OVIP_D9Y_BTEL_ATT_DG_PRES_TYPAGE_000` and
`ERG_OVIP_DBI_BTEL_ATT_DG_PRES_AC_MAX_000` (01) through pcl-climate.txt, but
Slot 3's climate_witness run left `ST_CLIM_TYPING_CFG=255` and
`ST_CLIM_AC_MAX_CFG=255`: both keys are Wave 4-only (notes/re/
climate-cfg-values-2026-12-11.md), absent from the Wave 2 registry CSV
(OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv) that generated
`rct-factory-climate.itz` and from the factory document, so
`pclKeyWriteData` rejected the writes ("resource not in PRCT").

The shipped guest rootfs has no `python3`, so the declared variant is produced
here, like the B9 settings RCT (tools/settings_b9_rct_fixture.py):

  1. copy `emulator-rt/guest/assets/rct-factory-climate.itz`
     to `emulator-rt/guest/assets/rct-factory-climate-cfg.itz`;
  2. declare the two keys with the exact row shape of
     `ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001` (the ST_CLIM_TYPE_CFG feeder):
     policy=1 (write-through), storage=0 (local), type=0 (key),
     permission=0 (rw), max_size=1, responsible=ovip-sys-veh-climate;
  3. verify them by reading the file back.

Declaration only, no payload: the 01 values keep coming from pcl-climate.txt
written at runtime by libNacPclSeed.so through the real PCL client
(services.d/17-pcl-fixture.sh). The guest starter stages the -cfg file for
`ovip-sys-veh-climate` whenever it exists; without it the staged RCT is
byte-identical to today's. Nothing here touches shipped bytes.

Offline only:  python3 tools/climate_cfg_rct_fixture.py
"""
from __future__ import annotations

import sqlite3
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import pcl_fixture_spec as spec  # noqa: E402

BASE = REPO / 'emulator-rt' / 'guest' / 'assets' / 'rct-factory-climate.itz'
OUT = REPO / 'emulator-rt' / 'guest' / 'assets' / 'rct-factory-climate-cfg.itz'

CLIMATE_UNIT = 'ovip-sys-veh-climate'
# ST_CLIM_TYPING_CFG / ST_CLIM_AC_MAX_CFG feeders (see module docstring).
CFG_GATE_KEYS = tuple(spec.CLIMATE_WAVE4_KEYS)

PERS_MAX = 64
CFG_SIZE = 212   # PersistenceConfigurationKey_s, as make_rct_fixture.cfg_blob


def cfg_blob(responsible=CLIMATE_UNIT):
    """One PersistenceConfigurationKey_s row: the TYPE_CLIM shape, max_size=1."""
    blob = struct.pack('<iiiii', 1, 0, 0, 0, 1)   # policy,storage,type,perm,max
    for text in (responsible, '', 'A_CUSTOM_ID'):
        raw = text.encode()[:PERS_MAX - 1]
        blob += raw + b'\x00' * (PERS_MAX - len(raw))
    assert len(blob) == CFG_SIZE, len(blob)
    return blob


def declare_in_rct(path, responsible=CLIMATE_UNIT):
    """Add the two CFG-gate rows to an RCT copy; returns the keys added."""
    added = []
    con = sqlite3.connect(str(path))
    try:
        for key in CFG_GATE_KEYS:
            blob = cfg_blob(responsible)
            con.execute('INSERT OR REPLACE INTO LocalDB '
                        '(ResourceID, DataSize, Data) VALUES (?, ?, ?)',
                        (key, len(blob), blob))
            added.append(key)
        con.commit()
    finally:
        con.close()
    return added


def read_rows(path):
    """{ResourceID: (DataSize, blob)} from an RCT (read-only)."""
    con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    try:
        return dict((rid, (size, bytes(blob or b'')))
                    for rid, size, blob in con.execute(
                        'SELECT ResourceID, DataSize, Data FROM LocalDB'))
    finally:
        con.close()


def verify_rct(path, responsible=CLIMATE_UNIT):
    """Check an RCT declares both CFG-gate rows for `responsible`.

    Returns (ok, problems). Every problem names the observed value so a
    failing run's marker is self-explaining.
    """
    path = Path(path)
    problems = []
    if not path.is_file():
        return False, [f'missing RCT {path}']
    rows = read_rows(path)
    # The base rows must survive untouched: the -cfg file is a superset.
    base = read_rows(BASE) if Path(BASE).is_file() else {}
    for rid, row in base.items():
        if rows.get(rid) != row:
            problems.append(f'{rid}: base row changed or missing')
    for key in CFG_GATE_KEYS:
        row = rows.get(key)
        if row is None:
            problems.append(f'{key}: not declared')
            continue
        size, blob = row
        if size != CFG_SIZE or len(blob) != CFG_SIZE:
            problems.append(f'{key}: row is {size}/{len(blob)} bytes, '
                            f'expected {CFG_SIZE}')
            continue
        policy, storage, rtype, perm, max_size = struct.unpack_from(
            '<iiiii', blob, 0)
        resp = blob[20:20 + PERS_MAX].split(b'\x00', 1)[0].decode('latin-1')
        if (policy, storage, rtype, perm, max_size) != (1, 0, 0, 0, 1):
            problems.append(f'{key}: policy={policy} storage={storage} '
                            f'type={rtype} perm={perm} max_size={max_size}, '
                            'expected the TYPE_CLIM shape (1,0,0,0,1)')
        if resp != responsible:
            problems.append(f"{key}: responsible={resp!r}, "
                            f"expected {responsible!r}")
    return (not problems), problems


def build(out=OUT, base=BASE):
    """Write the Climate CFG RCT and return (out, problems)."""
    out = Path(out)
    base = Path(base)
    if not base.is_file():
        return out, [f'missing base RCT {base}']
    out.write_bytes(base.read_bytes())
    added = declare_in_rct(out)
    if tuple(added) != tuple(CFG_GATE_KEYS):
        return out, [f'declared {added}, expected {list(CFG_GATE_KEYS)}']
    ok, problems = verify_rct(out)
    if not ok:
        return out, problems
    return out, []


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.
                                 RawDescriptionHelpFormatter)
    ap.add_argument('--check', metavar='RCT',
                    help='verify an existing Climate CFG RCT instead of '
                         'regenerating it')
    args = ap.parse_args(argv)
    if args.check:
        ok, problems = verify_rct(args.check)
        for problem in problems:
            print(f'NAC_CLIMATE_CFG_RCT_BAD {problem}')
        print(f'NAC_CLIMATE_CFG_RCT_VERIFY unit={CLIMATE_UNIT} '
              f'ok={int(ok)}')
        return 0 if ok else 1
    out, problems = build()
    for problem in problems:
        print(f'NAC_CLIMATE_CFG_RCT_BAD {problem}')
    if problems:
        return 1
    print(f'NAC_CLIMATE_CFG_RCT_FIXTURE file={out.relative_to(REPO)} '
          f'unit={CLIMATE_UNIT} keys={len(CFG_GATE_KEYS)} '
          '(declared: TYPAGE + AC_MAX, no payload)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
