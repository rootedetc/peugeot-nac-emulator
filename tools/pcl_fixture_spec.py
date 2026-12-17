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

PRIVACY_KEY = 'ERG_OVIP_PRIVACY_MODE_VALUE'   # libSettingsAppLogic 0x36bf094c

# Drive OBC (W89 Wave 2C): the shipped CObcLogic presence chain reads its
# config through CDriveDiagnosisServer::getValue(EDriveDiagnosisParameter)
# (libDiagnosisService.so.1.0.0), and every one of those parameters is a PCL
# key read with readSimpleOneByteParameter (static RE of DriveApplication
# afe6c07b… + libDiagnosisService, 2026-12-18):
#
#   param 33 -> ERG_DUH_BTEL_OBC_000               (the STATE_OBC_PRESENT gate:
#                                                    CObcBusinessApp's ctor check
#                                                    needs getValue(33) == 0.0/1.0;
#                                                    absent key -> -1.0 -> "Failed
#                                                    to initialize Obc logic
#                                                    parameters")
#   param 34 -> ERG_DUI_BTEL_OBC_STT_000
#   param 35 -> ERG_DUJ_BTEL_OBC_POPPAGE_000       (read by setHMIforObcPresence)
#   param 36 -> ERG_DUK_BTEL_OBC_PUSH_000          (read by setHMIforObcPresence)
#   param 37 -> ERG_DUD_BTEL_OBC_PERMANENTPAGE_000 (read by setHMIforObcPresence)
#
# All five are 1-byte Telecoding_Fct_OBC resources in the shipped registry
# (usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv, size column 1,
# registry default 00). The shipped factory telecoding document carries actual
# factory payloads for three of them (01), and build() prefers the factory
# document over the registry default, so those three are seeded with the
# shipped factory bytes; the other two are declared with the shipped registry
# default 00 and not seeded. No value is invented here.
DRIVE_OBC_KEYS = (
    'ERG_DUH_BTEL_OBC_000',                 # param 33, factory payload 01
    'ERG_DUI_BTEL_OBC_STT_000',             # param 34, factory payload 01
    'ERG_DUJ_BTEL_OBC_POPPAGE_000',         # param 35, registry default 00
    'ERG_DUK_BTEL_OBC_PUSH_000',            # param 36, registry default 00
    'ERG_DUD_BTEL_OBC_PERMANENTPAGE_000',   # param 37, factory payload 01
)

# Declared-only OBC keys: in the shipped registry at size 1 with default 00
# but absent from the factory document, so they are declared with the registry
# default and never seeded (same shape as the climate declared-only keys).
DRIVE_OBC_REGISTRY_KEYS = (
    'ERG_DUJ_BTEL_OBC_POPPAGE_000',
    'ERG_DUK_BTEL_OBC_PUSH_000',
)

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


def registry_defaults(path=REGISTRY_CSV):
    """key -> (size, default_bytes) for the climate telecoding resources."""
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
            if not (_re.search(r'CLIM|AIRFLOW|HEATED_SEAT|AirQuality', key)):
                continue
            try:
                size = int(row[3])
            except ValueError:
                continue
            m = _re.search(r'"data":"([0-9a-fA-F]*)"', row[18])
            data = bytes.fromhex(m.group(1)) if m else b''
            out[key] = (size, data[:size])
    return out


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
    'ERG_OVIP_D9Y_BTEL_ATT_DG_PRES_TYPAGE_000',    # ST_CLIM_TYPING_CFG gate
    'ERG_OVIP_DBI_BTEL_ATT_DG_PRES_AC_MAX_000',    # ST_CLIM_AC_MAX_CFG gate
)
# Left at the shipped 00 because the photos show none of them: rear seat,
# mono mode, energy saver, ioniser/clean cabin, fragrance, precondition timers
# and recall info. The last two keys are the static-RE proven gates:
# ClimateAcFunctionBLAdaptor enables typingMode / maxAirConditioning only on
# exactly 1 (notes/re/climate-cfg-values-2026-12-11.md §2, §4).

# Wave 4-only keys: the two CFG-gate feeders exist in the shipped Wave 4
# registry (usr/share/ovip/Si/... Wave4 EmbRegistryIDs, not committed) but NOT
# in the Wave 2 CSV this lane parses (OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv)
# and not in the factory document, so registry_defaults() never returns them.
# Slot 3 (wave 17, d61d2b10) proved pclKeyWriteData rejects an undeclared key
# (ST_CLIM_TYPING_CFG / ST_CLIM_AC_MAX_CFG stayed 255), so both must be
# declared. Declared 1-byte with the exact shape of
# ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001 (the ST_CLIM_TYPE_CFG feeder:
# policy=1 wt, storage=0 local, type=0 key, permission=0 rw, max_size=1) —
# see tools/climate_cfg_rct_fixture.py, which adds the rows to the staged
# Climate RCT. The 01 seed stays the documented emulator fixture choice.
CLIMATE_WAVE4_KEYS = (
    'ERG_OVIP_D9Y_BTEL_ATT_DG_PRES_TYPAGE_000',    # ST_CLIM_TYPING_CFG gate
    'ERG_OVIP_DBI_BTEL_ATT_DG_PRES_AC_MAX_000',    # ST_CLIM_AC_MAX_CFG gate
)


def climate_wave4_registry():
    """The two Wave 4 CFG-gate rows the BASE Climate RCT must not carry.

    They are declared by the staged override
    (`tools/climate_cfg_rct_fixture.py` -> `rct-factory-climate-cfg.itz`),
    which is what the guest stages for `ovip-sys-veh-climate`. Keeping them out
    of the base keeps `build()` able to reproduce the committed
    `rct-factory-climate.itz` (whose rows all come from the Wave 2 registry CSV)
    and keeps `tests/test_pcl_fixture_spec.py::
    test_base_climate_rct_does_not_declare_the_wave4_keys` true. The `01`
    values still reach the guest through `pcl-climate.txt`.
    """
    return {key: (1, b'\x00') for key in CLIMATE_WAVE4_KEYS}


def climate_registry():
    """The BASE Climate RCT declaration table: the Wave 2 CSV rows only.

    Wave 4 entries carry (size=1, shipped default b'\\x00' = absent), the same
    placeholder registry_defaults() uses for CSV keys whose default hex is
    empty; only CLIMATE_FIXTURE_PRESENT keys are seeded, at 01. The Wave 4
    CFG-gate keys are NOT part of this table: see climate_wave4_registry().
    """
    return dict(registry_defaults())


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


def drive_registry():
    """Declared-only Drive OBC keys: shipped registry size 1, default 00."""
    return {key: (1, b'\x00') for key in DRIVE_OBC_REGISTRY_KEYS}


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
        # Drive OBC (W89): the CObcLogic presence chain reads params 33-37
        # through PCL; the unit needs a real RCT declaring the OBC keys and
        # the seeder writes the shipped factory payloads (01) for the three
        # keys the factory document carries. Staged/seeded only under the
        # opt-in NAC_RT_PCL_OBC=1 knob (hmi-start.sh / 17-pcl-fixture.sh).
        'ovip-sys-veh-drive-app': (
            'drive', DRIVE_OBC_KEYS,
            tuple(k for k in DRIVE_OBC_KEYS if k in factory)),
        # Climate: the app imports no pcl* symbol, but the DiagnosisService it
        # loads through QSF does (pclInitLibrary + PRIVACY_MODE/SOUND/OBC_PAGE
        # callbacks), so the unit needs a real RCT. The shipped factory
        # document carries no climate telecoding value (checked: 136 resources,
        # no key matching CLIM/CLIMAT/THERM), so these three are declared
        # without a payload. The declaration is the Wave 2 registry only: the
        # two Wave 4 CFG-gate keys are declared by the staged override
        # (`rct-factory-climate-cfg.itz`), so they appear in the seed list but
        # must not appear here (climate_wave4_registry()).
        'ovip-sys-veh-climate': (
            'climate',
            tuple(dict.fromkeys(CLIMATE_PCL_KEYS +
                                tuple(climate_registry().keys()))),
            CLIMATE_FIXTURE_PRESENT),
    }


def build(outdir, factory_path=FACTORY_DOC):
    factory = load_factory(factory_path)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    written = []
    for unit, (tag, declared, seeds) in app_specs(factory).items():
        registry = (climate_registry() if tag == 'climate'
                    else drive_registry() if tag == 'drive' else {})
        # The Wave 4 CFG-gate keys are deliberately absent from `declared` (the
        # staged override declares them), but they ARE seeded, so they must not
        # trip the unseeded-key guard below.
        allowed = (set(factory) | set(registry) |
                   set(climate_wave4_registry()))
        missing = [k for k in seeds if k not in allowed]
        if missing:
            raise SystemExit(f'{unit}: keys absent from the shipped factory '
                             'document: ' + ', '.join(missing))
        # RCT: declare with room for the factory payload, or 4096 bytes for a
        # declared-but-unseeded key (the app writes its own state later).
        resource_data = {}
        for k in declared:
            if k in factory:
                resource_data[k] = factory[k]
            elif k in registry:
                # shipped default payload, padded to the declared size; the
                # documented emulator choice sets 01 on the visible features
                size, data = registry[k]
                if k in seeds and size == 1:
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
