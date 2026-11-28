#!/usr/bin/env python3
"""Climate feature map: QML flag <- telecoding key <- candidate sensor id.

Offline only (no QEMU). Sources, all shipped or captured:

* the AC QML the app loads (`CLIMATE_0062SkinLogic.qml` and the group screens)
  for the `ClimateApi.featurePresence.*` flags the layout depends on;
* `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`
  (decrypted rootfs) for the telecoding keys, their byte size and the *shipped
  default* value - the factory documents do not carry climate keys at all;
* the app binary for the `ST_CLIM_*_CFG` names;
* `evidence/climate-2026-11-28/*/sensor-register-*.txt` for the ids the app
  actually registers with the SensorFramework.

Nothing here is a value claim: the mapping flag<->key is by name and marked
unproven until the app's own log shows it, and the key<->id mapping is
measured, not derived, by publishing a distinct value per id (see
`--signals`) and reading the app's "Received signal <NAME> with value: N"
lines in the DLT capture.

Usage:
  python3 tools/climate_signal_map.py            # table + measurement lines
  python3 tools/climate_signal_map.py --markdown  # table only
"""
import argparse
import csv
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOTFS = (REPO / 'firmware' / 'w4-44.07.33.32' / 'unpacked' /
          'rootfs-nand' / 'ubifs-root')
REGISTRY = ROOTFS / 'usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv'
APP = ROOTFS / 'usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication'
EVIDENCE = REPO / 'evidence' / 'climate-2026-11-28'

# QML flag -> (telecoding keys that plausibly code it, signal name)
# The key choice is by name only; that is why every row is marked unproven.
FLAGS = (
    ('airflowByLevelByIncDec',
     ('ERG_OVIP_DFZ_BTEL_AIRFLOW_BY_INC_000',
      'ERG_OVIP_DFQ_BTEL_AIRFLOW_BY_LEVEL_000'),
     'ST_CLIM_AIRFLOW_BY_INC_CFG'),
    ('airFlowLevel0', (), 'ST_CLIM_AIRFLOW_LEVEL'),
    ('autoMode', ('ERG_OVIP_DFY_BTEL_CLIM_AUTO_000',),
     'ST_CLIM_AUTO_CFG'),
    ('airConditioning', (), 'ST_CLIM_AIR_CONDITIONING'),
    ('cleanCabin', ('ERG_OVIP_E83_BTEL_CLIM_IONISOR_CFGS_000',),
     'INFO_AirQuality_CFG'),
    ('airRecycling', ('ERG_OVIP_D8Z_BTEL_ATT_DG_PRES_CLIM_AR_000',),
     'ST_CLIM_AIR_RECYCLING_CFG'),
    ('maxAirConditioning', (), 'ST_CLIM_AC_MAX_CFG'),
    ('typingMode', (), 'ST_CLIM_TYPING_CFG'),
    ('rearOnMode', (), 'ST_CLIM_REAR_ONOFF_CFG'),
    ('rearLock', (), 'ST_CLIM_REAR_LOCK_CFG'),
    ('monoMode', (), 'ST_CLIM_MONO_CFG'),
    ('energySaver', (), 'ST_CLIM_ENERGY_SAVER_CFG'),
    ('climateProgrammingEnabled', ('ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000',),
     'ST_CLIM_ACTIVATION_ENABLE'),
)
EXTRA_FLAGS = (
    ('heatedSeat', 'ERG_OVIP_EO5_BTEL_CLIM_HEATED_SEAT_CFG_000_1',
     'INFO_CLIM_HEATED_SEAT_CFG'),
    ('statusline', 'ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000',
     'INFO_CLIM_STATUSLINE_CFG'),
    ('offButton', 'ERG_OVIP_E8M_BTEL_CLIM_OFF_BUTTON_000',
     'INFO_CLIM_OFF_BUTTON_CFG_PRESENT'),
    ('airflowDirectionAdjust', 'ERG_OVIP_DFW_BTEL_AIRFLOW_DIR_ADJUST_000',
     'ST_CLIM_AIRFLOW_DIRECTION_ADJUST_CFG'),
    ('zoneType', 'ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001',
     'ST_CLIM_DIST_CFG'),
)


def registry():
    """key -> (size, default_hex) from the shipped registry CSV."""
    if not REGISTRY.exists():
        return {}
    out = {}
    with REGISTRY.open(encoding='latin-1', newline='') as fh:
        for row in csv.reader(fh, delimiter=';'):
            if len(row) < 19 or not row[1].startswith('ERG_'):
                continue
            key = row[1]
            try:
                size = int(row[3])
            except ValueError:
                continue
            m = re.search(r'"data":"([0-9a-fA-F]*)"', row[18])
            data = m.group(1) if m else ''
            if len(data) // 2 != size:
                # registry row and embedded default disagree; keep the size
                pass
            out[key] = (size, data)
    return out


def registered_ids():
    """ids the climate app registered, from the evidence captures."""
    ids = []
    for p in sorted(EVIDENCE.glob('run*/sensor-register-*.txt')):
        for line in p.read_text(errors='replace').splitlines():
            m = re.search(r'NAC_MOCK_VEHICLE_REGISTER .*n=11 .*ids=([0-9,]+)',
                          line)
            if not m:
                continue
            for i in m.group(1).split(','):
                if int(i) not in ids:
                    ids.append(int(i))
    return sorted(ids)


def binary_names():
    if not APP.exists():
        return ''
    return APP.read_bytes().decode('latin-1', 'replace')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--markdown', action='store_true')
    a = ap.parse_args()

    reg = registry()
    ids = registered_ids()
    blob = binary_names()

    rows = []
    for flag, keys, sig in FLAGS:
        key = keys[0] if keys else ''
        size, default = reg.get(key, (None, None))
        present = sig in blob
        rows.append((flag, key, size, default, sig, present))
    for flag, key, sig in EXTRA_FLAGS:
        size, default = reg.get(key, (None, None))
        rows.append((flag, key, size, default, sig, sig in blob))

    if not a.markdown:
        print('# climate feature map (offline; see notes C.6)')
        print('# id map is MEASURED with the value-tagged publish below')
        print('# registered ids:', ','.join(str(i) for i in ids))
    print('| QML flag | telecoding key (shipped) | size | shipped default | '
          'signal name | name in app | id |')
    print('|---|---|---|---|---|---|---|')
    for flag, key, size, default, sig, present in rows:
        print(f'| {flag} | {key or "-"} | {size if size else "-"} | '
              f'{default if default else "-"} | {sig} | '
              f'{"yes" if present else "NOT in binary"} | unproven |')

    if a.markdown:
        return 0
    print()
    print('# measurement: distinct value per registered id; the app logs')
    print('# "Received signal <NAME> with value: N" in its DLT stream, so the')
    print('# value identifies the id without guessing an enum.')
    if ids:
        print('NAC_MOCK_VEHICLE_SIGNALS=' +
              ','.join(f'{i}={n}' for n, i in enumerate(ids, start=1)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
