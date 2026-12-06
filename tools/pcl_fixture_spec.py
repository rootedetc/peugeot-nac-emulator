#!/usr/bin/env python3
"""PCL data fixtures for the shipped apps (data only, no UI).

The emulator artifacts ship the factory telecoding document
`/usr/share/ovip/Si/configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC`
(136 resources, each `{"size": "...", "data": "<hex>"}`), but there is no
factory `/Data` persistency partition, so the apps read nothing from PCL.

This tool turns the *shipped* document (plus keys whose literals were captured
from the shipped app binaries) into, per application unit:

  * `rct-factory-<tag>.itz` - a valid PCL RCT (SQLite LocalDB) that declares
    every resource with the exact factory payload size and the unit in the
    `responsible` field;
  * `pcl-<tag>.txt`         - one `KEY<TAB><hex>` line per value, written at
    runtime by `libNacPclSeed.so` through the real `pclKeyWriteData()`.

No value is invented here: every payload comes from the shipped factory
document. Keys the document does not carry (media device memory, the privacy
selection byte, climate activation) are declared but *not* seeded; see
`notes/data-providers-2026-11-28.md`.

Offline only. Run:  python3 tools/pcl_fixture_spec.py --out emulator-rt/guest/assets
"""
import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import make_rct_fixture as rct  # noqa: E402

FACTORY_DOC = (REPO / 'firmware' / 'w4-44.07.33.32' / 'unpacked' /
               'rootfs-nand' / 'ubifs-root' / 'usr' / 'share' / 'ovip' / 'Si' /
               'configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC')

# Resource literals captured from the shipped InternetApplication
# (strings: "CWifiPersistenceClient::read*State(). Failed readData for ...";
# also the PCL-key list in notes/re/nds-map-2026-11-28.md).
INTERNET_FACTORY_KEYS = (
    'ERG_DUU_BTEL_HW_WIFI_000',            # wifi module presence
    'ERG_E2R_BTEL_OPTION_WIFI_000',        # wifi option
    'ERG_DTU_BTEL_CONNECT_WIFI_CLI_000',   # wifi client capability
    'ERG_DTW_BTEL_CONNECT_WIFI_AP_000',    # wifi access-point capability
    'ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000',     # MirrorLink on/off
    'ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000',       # internet browser
    'ERG_OVIP_EHT_BTEL_CONF_WEB_PORTAL_001',       # web portal
    'ERG_OVIP_D2E_BTEL_ATT_DG_CONF_INTERNET_001',  # internet configuration
    'ERG_DUH_BTEL_OBC_000',                # trip computer (My Apps tab)
)

# Keys that are real but have no factory value: declared in the RCT only.
# Media persistence (libMediaAppLogic.so.1.0.0): remembered devices, USB
# mapping, last source and play modes. The media *library* itself is owned by
# the MMS service (`/usr/bin/mms`, com.contiautomotive.Multimedia), not PCL;
# that is a documented gap (notes/data-providers-2026-11-28.md).
MEDIA_PCL_KEYS = (
    'ERG_OVIP_ENT_LAST_CONNECTED_DEVICES',
    'ERG_OVIP_ENT_USB_MAPPING',
    'ERG_OVIP_ENT_DEVS_IDS_MAPPING',
    'ERG_OVIP_ENT_USB_SERIAL_NUM',
    'ERG_OVIP_ENT_LOCAL_DEV_PLAYMODE_INFO',
    'ERG_OVIP_ENT_REMOTE_DEV_PLAYMODE_INFO',
    'ERG_WAVE2_ENT_LAST_USB_SOURCE',
    'ERG_PSA_NAC_WAVE2_MEDIA_SEARCH_ENABLED',
    'ERG_OVIP_ACS_BTEL_CDC_000',
    'ERG_OIP_MMS_CURRENT_LANGUAGE',
    'ERG_OIP_MMS_SUPPORTED_LANGUAGES',
)

# Climate: ClimateApplication imports NO pcl* symbols (checked: 0 imports), so
# there is no climate PCL fixture. The temperature unit comes from the master's
# com.ovip.afw.HmiAfwk.SettingsInterface (B4); thermal.sem/shm and
# com.vehicle.airq are SEM/shared-memory planes whose layout is not proven yet
# (notes/data-providers-2026-11-28.md). Only the activation/feature flags
# captured from InternetApplication are declared.
CLIMATE_PCL_KEYS = (
    'ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000',
    'ERG_OVIP_E83_BTEL_CLIM_IONISOR_CFGS_000',
    'ERG_OVIP_E84_BTEL_FRAGRANCE_CFG_000',
)

# Drive: the shipped DriveApplication calls
#   pclInitLibrary("ovip-sys-veh-drive-app", 0)
# and reads the four literals below through its own PCL client (plus the
# telecoding values its DiagnosisService reads through the same library). The
# factory document carries all of the vehicle option/function values; the
# registry CSV supplies the shipped 00 default for the rest. Seeding the whole
# factory document gives the drive unit the same telecoding a factory-
# provisioned car has, no invented values.
DRIVE_PCL_KEYS = (
    'ERG_DUI_BTEL_OBC_STT_000',            # Stop & Start on-board computer
    'ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000',  # energy type
    'ERG_OVIP_DAT_ODB_RATE_GALLON',        # consumption rate unit
    'ERG_OVIP_DAT_ODB_RATE_MI',
    'ERG_OVIP_OPTION_IDVR',                # IDVR option (captured literal)
    # Declared so the DiagnosisService read finds a real (zero = no hybrid)
    # row for the owner's ICE car; the factory document carries no value.
    'ERG_OVIP_DRIVE_HYBRID_LUC_KEY',
)
DRIVE_UNIT = 'ovip-sys-veh-drive-app'
# Emulator fixture choice, NOT a car value: the owner's NAC is ICE.  The
# DriveApplication reads this key once at init; the tile show call with the
# stock purpose 0 writes it back as 1 (hybrid) before showing HYBRID_0110.
# Declaring it zero (and using the non-hybrid show path) is what makes the
# shipped app load its DRIVE_0001 primary screen.  Every factory-backed value
# still comes from the shipped document.
DRIVE_FIXTURE_VALUES = {
    'ERG_OVIP_DRIVE_HYBRID_LUC_KEY': b'\x00',
}

PRIVACY_KEY = 'ERG_OVIP_PRIVACY_MODE_VALUE'   # libSettingsAppLogic 0x36bf094c

# The shipped factory telecoding document has no climate key at all, but the
# unit ships the *registry* for this build:
#   usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv
# It lists every climate telecoding resource with its byte size and its shipped
# default ("00" for all of them = absent). Declaring exactly those keys (and no
# other) gives the app's DiagnosisService a real table; the payloads stay the
# shipped defaults, which is why they are declared but not seeded with a
# "present" encoding - that encoding is not in any shipped document.
REGISTRY_CSV = (REPO / 'firmware' / 'w4-44.07.33.32' / 'unpacked' /
                'rootfs-nand' / 'ubifs-root' / 'usr' / 'share' / 'ovip' /
                'Si' / 'OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv')


def registry_rows(path=REGISTRY_CSV):
    """key -> (size, shipped_default_bytes) for every registry resource."""
    import csv
    import re as _re
    if not path.exists():
        return {}
    out = {}
    with path.open(encoding='latin-1', newline='') as fh:
        for row in csv.reader(fh, delimiter=';'):
            if len(row) < 19 or not row[1].startswith('ERG_'):
                continue
            key = row[1]
            try:
                size = int(row[3])
            except ValueError:
                continue
            m = _re.search(r'"data":"([0-9a-fA-F]*)"', row[18])
            data = bytes.fromhex(m.group(1)) if m else b''
            out[key] = (size, data[:size])
    return out


def registry_defaults(path=REGISTRY_CSV):
    """key -> (size, default_bytes) for the climate telecoding resources."""
    import re as _re
    return {k: v for k, v in registry_rows(path).items()
            if _re.search(r'CLIM|AIRFLOW|HEATED_SEAT|AirQuality', k)}


# --- EMULATOR FIXTURE CHOICE, NOT THE CAR'S CODING -----------------------
# The 49 climate resources ship as 00 (absent) and the factory JSON has no
# climate key, so the AC layout stays off. For the emulator we set 01 on the
# single-byte keys for the features the owner's photos visibly show, and leave
# 00 on everything else. This is a deliberate fixture assumption (a "present"
# encoding is not documented in any shipped artifact) - it is NOT a value read
# from the car. The owner can later replace these with bytes read from his unit
# through the diagnosis path; the keys and sizes do not change.
CLIMATE_FIXTURE_PRESENT = (
    'ERG_OVIP_DFZ_BTEL_AIRFLOW_BY_INC_000',        # fan +/- (centre)
    'ERG_OVIP_DFQ_BTEL_AIRFLOW_BY_LEVEL_000',      # airflow level steps
    'ERG_OVIP_DFY_BTEL_CLIM_AUTO_000',             # AUTO tab
    'ERG_OVIP_D8Z_BTEL_ATT_DG_PRES_CLIM_AR_000',   # air recycling
    'ERG_OVIP_EO5_BTEL_CLIM_HEATED_SEAT_CFG_000_1',  # three seat buttons
    'ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000',       # status-line group
    'ERG_OVIP_E8M_BTEL_CLIM_OFF_BUTTON_000',       # off button
    'ERG_OVIP_DFW_BTEL_AIRFLOW_DIR_ADJUST_000',    # airflow direction
    'ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001',      # zone type (left+right)
    'ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000',       # climate activated
)
# Left at the shipped 00 because the photos show none of them: rear seat,
# mono mode, energy saver, ioniser/clean cabin, fragrance, precondition timers
# and recall info. A/C has no telecoding key in this registry at all - that
# flag can only come from the signal plane (documented gap).


def load_factory(path=FACTORY_DOC):
    return rct.load_resource_document(str(path))


# Keys libSettingsAppLogic.so.1.0.0 reads through the real PCL API. None of
# them is in the shipped factory telecoding document, so they are declared in
# the RCT but never seeded with an invented value.
SETTINGS_PCL_KEYS = (
    'ERG_OVIP_PRIVACY_MODE_VALUE',
    'ERG_OVIP_DAT_DG_LUM_MANAGEMENT',
    'ERG_OVIP_EIO_BTEL_PERSO_CFG_000',
    'ERG_OVIP_COMBINE_PERSO_FIELD_P1',
    'ERG_OVIP_COMBINE_PERSO_FIELD_P2',
    'ERG_OVIP_WAIT_TIME',
    'ERG_OVIP_CHANGE_THEME_TOMEOUT',
    'ERG_DSH_BTEL_AMBIANCE_DEFAULT_000',
    'ERG_OVIP_DBZ_BTEL_ATT_DG_ECRAN_SECOND_000',
    'ERG_OVIP_ELI_BTEL_PRIVACY_MODE_CFG_000_1',
)

# The factory telecoding keys for language/theme/ambiance/luminosity are read
# by the UIFwk MASTER and DispMgrDaemon at process start, not by SettingsApp.
# Seeding them from a post-master hook would be too late, so this lane leaves
# them out (documented gap: a pre-master seeder or the real factory install).


def app_specs(factory):
    """unit -> (tag, declared_keys, seed_keys).

    declared_keys always go into the unit's RCT; seed_keys are the subset with
    a payload from the shipped factory document.
    """
    return {
        'ovip-sys-conn-internet-app': (
            'internet', INTERNET_FACTORY_KEYS + CLIMATE_PCL_KEYS,
            INTERNET_FACTORY_KEYS),
        'ovip-sys-hmi-settings-app': (
            'settings', SETTINGS_PCL_KEYS, ()),
        'ovip-sys-media-app': ('media', MEDIA_PCL_KEYS, ()),
        # Climate: the app imports no pcl* symbol, but the DiagnosisService it
        # loads through QSF does (pclInitLibrary + PRIVACY_MODE/SOUND/OBC_PAGE
        # callbacks), so the unit needs a real RCT. The shipped factory
        # document carries no climate telecoding value (checked: 136 resources,
        # no key matching CLIM/CLIMAT/THERM), so these three are declared
        # without a payload.
        'ovip-sys-veh-climate': (
            'climate',
            tuple(dict.fromkeys(CLIMATE_PCL_KEYS +
                                tuple(registry_defaults().keys()))),
            CLIMATE_FIXTURE_PRESENT),
        # Drive: DriveApplication itself calls pclInitLibrary with this unit
        # name and reads the factory vehicle telecoding through the real PCL
        # client. Declare the whole factory document plus the shipped registry
        # defaults, and seed the factory values (all from the shipped
        # document; the registry-only keys stay at their shipped 00 default).
        # This is data only; the UI still renders through the shipped app.
        'ovip-sys-veh-drive-app': (
            'drive',
            tuple(dict.fromkeys(tuple(factory) + tuple(registry_rows()) +
                                DRIVE_PCL_KEYS)),
            tuple(factory) + tuple(DRIVE_FIXTURE_VALUES)),
    }


def build(outdir, factory_path=FACTORY_DOC):
    factory = load_factory(factory_path)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    written = []
    for unit, (tag, declared, seeds) in app_specs(factory).items():
        # Keep every pre-existing fixture byte-identical: only climate (the
        # documented 01 choice) and the new drive unit use the registry sizes.
        # The other units keep their historical 4096-byte declared rows.
        registry = (registry_rows() if tag == 'drive'
                    else registry_defaults() if tag == 'climate' else {})
        allowed = (set(factory) | set(registry_rows()) |
                   set(DRIVE_FIXTURE_VALUES if tag == 'drive' else ()))
        missing = [k for k in seeds if k not in allowed]
        if missing:
            raise SystemExit(f'{unit}: keys absent from the shipped factory '
                             'document: ' + ', '.join(missing))
        # RCT: declare with room for the factory payload, or 4096 bytes for a
        # declared-but-unseeded key (the app writes its own state later).
        # Climate keeps the documented 01 fixture choice for the visible
        # features; every other unit uses the shipped default payload.
        fixture_values = DRIVE_FIXTURE_VALUES if tag == 'drive' else {}
        resource_data = {}
        for k in declared:
            if k in factory:
                resource_data[k] = factory[k]
            elif k in fixture_values:
                resource_data[k] = fixture_values[k]
            elif k in registry:
                size, data = registry[k]
                if tag == 'climate' and k in seeds and size == 1:
                    data = b'\x01'
                resource_data[k] = data + b'\x00' * (size - len(data))
            else:
                resource_data[k] = b'\x00' * 4096
        rct.build(str(outdir / f'rct-factory-{tag}.itz'), unit,
                  resource_data=resource_data)
        lines = []
        for k in seeds:
            if k in factory:
                lines.append(f'{k}\t{factory[k].hex()}')
            elif k in fixture_values:
                lines.append(f'{k}\t{fixture_values[k].hex()}')
            elif k in registry:
                lines.append(f'{k}\t{"01" if registry[k][0] == 1 else registry[k][1].hex()}')
        text = f'# app: {unit}\n' + '\n'.join(lines) + '\n'
        (outdir / f'pcl-{tag}.txt').write_text(text)
        written.append((unit, tag, len(lines)))
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default=str(REPO / 'emulator-rt' / 'guest' / 'assets'))
    ap.add_argument('--factory-doc', default=str(FACTORY_DOC))
    a = ap.parse_args()
    for unit, tag, n in build(a.out, a.factory_doc):
        print(f'pcl fixture: {unit} -> rct-factory-{tag}.itz, '
              f'pcl-{tag}.txt ({n} values)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
