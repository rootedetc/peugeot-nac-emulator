#!/usr/bin/env python3
"""Climate `ClimateApi.featurePresence` map: flag -> app slot -> adaptor getter -> signal name.

OFFLINE ONLY (no QEMU). This is the table the AC screen's controls are gated on:
the shipped QML reads `ClimateApi.featurePresence.<flag>`, and every flag is set
by `ClimateApiLowerLayerOvip` from a *business-logic adaptor getter*, which in
turn returns a member the adaptor last received from the vehicle plane.

What was established statically, and from where (all shipped bytes, read-only):

1. The flag set is the property list of `ClimatePresence` in
   `libclimateapi.so.1.0.0` (20 bool properties + change signals). It is NOT
   the smaller list the old `tools/climate_signal_map.py` carried.
2. `ClimateApiLowerLayerOvip::initClimateFunctions()` calls each CFG getter
   and passes the result to the matching `ClimatePresence::set*` - that is the
   whole "which getter fills which flag" map, with no guessing.
3. `ClimateApiLowerLayerOvip::sltClimateSecondaryPanelPresent()` ORs six
   getters into `setClimateOptions`.
4. Each CFG getter in `libClimateHMILib.so.1.0.0` builds one signal-name
   QString and returns a member (`ldr r, [r5, #imm]`). The signal names are
   listed in that library's rodata.
5. `libClimateHMILib.so.1.0.0` imports **no** `pcl*` symbol (checked: zero),
   and `ClimateApplication` imports no `pcl*` symbol either. **Telecoding is
   not an input to `featurePresence` in the shipped software.** The members are
   updated by the adaptor `slt*` slots fed from the vehicle plane (the shipped
   SensorFramework, id-based: `com::contiautomotive::sensor::TSignalList`).
   That is why the ten `01` bytes of the climate RCT fixture cannot turn a
   single flag on, and why "seed the PCL keys" is not a fix.

Consequence for the emulator: a flag can only be turned on by delivering the
signal value that the corresponding adaptor member stores. Signal names never
cross D-Bus (the plane carries ids), so the name->id binding is the one thing
that must be MEASURED at runtime; this tool prints the measurement plan.

Usage:
  python3 tools/climate_feature_presence.py             # full table + plan
  python3 tools/climate_feature_presence.py --markdown   # table only
  python3 tools/climate_feature_presence.py --plan       # run plan only
"""
import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOTFS = (REPO / 'firmware' / 'w4-44.07.33.32' / 'unpacked' /
          'rootfs-nand' / 'ubifs-root')
API = ROOTFS / 'usr/lib/libclimateapi.so.1.0.0'
HMILIB = ROOTFS / 'usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0'
APP = ROOTFS / 'usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication'

# --- EVIDENCE PINS -------------------------------------------------------
# Anchors into the shipped libraries. Each entry is
#     (library, address, 'va' | 'off')
# where 'va' is a disassembly label (use with objdump) and 'off' is a byte
# offset into the file (use with open().read()). They are different numbers -
# saying which is which once is cheaper than getting it wrong. The tests check
# that every pin still names the symbol/string the table claims.
PINS = {
    # ClimateApiLowerLayerOvip::initClimateFunctions() - first basic-block VMA
    'initClimateFunctions': (API, 0x3787621c, 'va'),
    # ... the getter/setter chain runs to here (one straight-line block)
    'setTypingMode_primary': (API, 0x378763dc, 'va'),
    # ClimateApiLowerLayerOvip::sltClimateSecondaryPanelPresent()
    'secondaryPanelPresent': (API, 0x3787006c, 'va'),
    # ClimatePresence property block (21 bools) in the meta-object strings
    'presence_props': (API, 0x4e579, 'off'),
    # CFG key vocabulary in libClimateHMILib rodata (file offsets)
    'name_TYPECFG': (HMILIB, 0x5bd88, 'off'),
    'name_TEMP_ADJUSTCFG': (HMILIB, 0x5bd5d, 'off'),
    'name_DISTCFG': (HMILIB, 0x5bd98, 'off'),
    'name_AQS_CFG_Presence': (HMILIB, 0x5b547, 'off'),
    'name_TYPING_CFG_PRESENCE': (HMILIB, 0x5b588, 'off'),
    'name_HEATEDSEAT_CFG': (HMILIB, 0x5be2a, 'off'),
    # getter entry points (VMAs)
    'getter_getClimTypeCfgValue': (HMILIB, 0x378e78f0, 'va'),
    'getter_getAqsCfg': (HMILIB, 0x378e9378, 'va'),
}

# --- THE TABLE -----------------------------------------------------------
# (flag, source, signal name as the shipped code spells it, truth value)
#
# source:
#   'startup'  - set in initClimateFunctions() at HMI start
#   'slot'     - re-evaluated in the named slt* slot when the plane notifies
#   'derived'  - computed from other flags/getters, not a plane value
# truth:
#   'CFG'      - the *_CFG configuration signal (availability of the control)
#   'STATE'    - the runtime state signal (e.g. A/C on/off), not availability
#   'derived'  - no plane value
COLUMNS = ('flag', 'qml', 'source', 'key', 'truth', 'evidence')

# The shipped `ClimatePresence` property list, in meta-object order, read from
# libclimateapi.so.1.0.0 (first property `tempAdjustment`, 21 bools). This is
# the ENTIRE surface of `ClimateApi.featurePresence`; nothing else exists.
PRESENCE_PROPERTIES = (
    'tempAdjustment', 'maxAirConditioning', 'headPosition', 'bodyPosition',
    'feetPosition', 'autoMode', 'airRecycling', 'rearLock', 'energySaver',
    'mono', 'rearOnMode', 'aqsMode', 'typingMode', 'airflowByLevelByIncDec',
    'airFlowLevel0', 'airConditioning', 'monoMode', 'cleanCabin',
    'climateOptions', 'climateProgrammingVisible', 'climateProgrammingEnabled',
)

# Names that look like they belong to featurePresence but do NOT: each is
# carried by a different object or mechanism. Recorded so nobody re-adds them
# to the table as if they were flags.
NOT_PRESENCE_FLAGS = {
    'heatedSeat': 'seat occupancy lives on ClimateApi (heatedSeatLeft/Right, '
                  'ClimateHeatedSeat) and on ClimateGroup; the seat buttons in '
                  'the owner photos come from the ClimateGroup screens, not '
                  'featurePresence',
    'statusline': 'the status line reads the CClimateDefinitions '
                  'StatuslineStruct (ST_CLIM_ACTIVATION, ST_CLIM_TEMP_VALUE_*, '
                  '...); there is no statusline presence property',
    'offButton': 'no offButton property; the OFF-button CFG getter feeds the '
                 'airFlowLevel0 property instead',
    'zoneType': 'zone type is not a presence bool; getClimTypeCfgValue only '
                'conditioned airConditioning (mono/bi-zone shown via mono)',
    'airflowDirectionAdjust': 'direction adjustment is expressed through the '
                              'headPosition/bodyPosition/feetPosition triad',
}

FLAG_ROWS = (
    # flag, source, key, truth, evidence. `source` is the call site that SETS
    # the flag; `key` is the plane name the source's getter consumes.
    # Every VM address below was read out of the shipped library, not inferred.
    # -- configuration flags: the AC layout's own controls ---------------
    ('airflowByLevelByIncDec', 'startup', 'ST_CLIM_AIRFLOW_BY_INC_CFG',
     'CFG', '0x378763ec getClimAirFlowIncCfg, and 0x37876540 '
            'getClimAirFlowLevelCfg - BOTH must be non-zero '
            '(0x37876558 set=1, else 0x37876404 set=0)'),
    ('airFlowLevel0', 'startup', 'ST_CLIM_AIRFLOW_LEVEL',
     'STATE', '0x37876418 getClimateOffbuttonCfg -> setAirFlowLevel0. The '
              'OFF-BUTTON getter feeds the level-0 flag: the shipped code '
              'wires name OFF_BUTTON_CFG to property airFlowLevel0'),
    ('autoMode', 'startup', 'ST_CLIM_AUTO_CFG',
     'CFG', '0x378762b4 getClimAutoCfg -> 0x378762cc setAutoMode'),
    ('airConditioning', 'startup', 'ST_CLIM_AIR_CONDITIONING',
     'STATE', '0x37876438 getAirConditioningDisplay; value 0..2 AND '
              '(getClimTypeCfgValue-1) in 0..2 -> 0x37876468 setAirConditioning'),
    ('cleanCabin', 'slot', 'INFO_AirQuality_CFG',
     'CFG', 'sltAirQualityCfgForHmiChanged (0x37875ff8) -> setCleanCabin; the '
            'same slot is connected at start, so init-time too'),
    ('airRecycling', 'startup', 'ST_CLIM_AIR_RECYCLING_CFG',
     'CFG', '0x378762dc getAirRecyclingCfg -> 0x378762f4 setAirRecycling'),
    ('maxAirConditioning', 'startup', 'ST_CLIM_AC_MAX_CFG',
     'CFG', '0x37876244 getClimAcMaxCfgValue -> 0x3787625c '
            'setMaxAirConditioning'),
    ('typingMode', 'startup', 'ST_CLIM_TYPING_CFG',
     'CFG', '0x378763c4 getTypingModeCfg -> 0x378763dc setTypingMode'),
    ('rearOnMode', 'startup', 'ST_CLIM_REAR_ONOFF_CFG',
     'CFG', '0x37876374 getRearOnModeCfg -> 0x3787638c setRearOnMode'),
    ('rearLock', 'startup', 'ST_CLIM_REAR_LOCK_CFG',
     'CFG', '0x37876304 getRearLockCfg -> 0x3787631c setRearLock'),
    ('mono', 'startup', 'ST_CLIM_MONO_CFG',
     'CFG', '0x37876354 getClimMonoCfg; `== 2` -> 0x3787663c setMono(1), '
            'else 0x3787636c setMono(0)'),
    ('energySaver', 'startup', 'ST_CLIM_ENERGY_SAVER_CFG',
     'CFG', '0x3787632c getEnergySaverCfg -> 0x37876344 setEnergySaver'),
    ('aqsMode', 'startup', 'ST_CLIM_AQS_CFG',
     'CFG', '0x3787639c getAqsCfg -> 0x378763b4 setAqsMode'),
    ('climateOptions', 'slot', 'derived: OR of 6 CFG flags',
     'derived', 'sltClimateSecondaryPanelPresent 0x3787006c -> '
                '0x3787014c setClimateOptions'),
    # -- set by the direction-adjust getter, one flag per body zone ------
    ('headPosition', 'startup', 'ST_CLIM_AIRFLOW_DIRECTION_ADJUST_CFG',
     'CFG', '0x3787626c getClimAirFlowDirAdjustCfg -> 0x37876284 setHeadPosition'),
    ('bodyPosition', 'startup', 'ST_CLIM_AIRFLOW_DIRECTION_ADJUST_CFG',
     'CFG', 'same getter -> 0x37876294 setBodyPosition'),
    ('feetPosition', 'startup', 'ST_CLIM_AIRFLOW_DIRECTION_ADJUST_CFG',
     'CFG', 'same getter -> 0x378762a4 setFeetPosition'),
    # -- NOT set from the plane in this library --------------------------
    ('monoMode', 'slot', 'ST_CLIM_MONO_CFG',
     'STATE', 'sltMonoModeStateChanged -> ClimateApi::setMonoModeEnabled; it '
              'reads getClimMonoZoneMode (current zone mode), NOT the *_CFG '
              'value. monoMode is a state, not an availability'),
    ('tempAdjustment', 'test-only', 'ST_CLIM_TEMP_ADJUST_CFG',
     'CFG', 'only caller is ClimatePresenceTest::setTempAdjustment '
            '(0x378661ec) - a test hook; no production setter call found'),
    ('climateProgrammingEnabled', 'elsewhere', '-',
     'derived', 'ClimateProgrammingAdaptor (a different library) - not in '
                'libclimateapi'),
    ('climateProgrammingVisible', 'elsewhere', '-',
     'derived', 'same, programming page'),
)

# The six getters sltClimateSecondaryPanelPresent() ORs together, in call
# order. mono is `== 2`; airQuality is `!= 1`; the rest are `!= 0`.
SECONDARY_PANEL = (
    ('getTypingModeCfg', 'ST_CLIM_TYPING_CFG', '!= 0'),
    ('getAqsCfg', 'ST_CLIM_AQS_CFG', '!= 0'),
    ('getClimMonoCfg', 'ST_CLIM_MONO_CFG', '== 2'),
    ('getRearLockCfg', 'ST_CLIM_REAR_LOCK_CFG', '!= 0'),
    ('getRearOnModeCfg', 'ST_CLIM_REAR_ONOFF_CFG', '!= 0'),
    ('getAirQualityCfg', 'INFO_AirQuality_CFG', '!= 1'),
)


def rows(qml_dirs=None):
    """Flag rows enriched with whether the shipped AC QML reads the flag."""
    used = qml_flags(qml_dirs or ([find_qml_dir()] if find_qml_dir() else []))
    out = []
    for flag, source, key, truth, ev in FLAG_ROWS:
        qml = ('yes' if flag in used else
               'NOT READ' if used else 'qml missing')
        out.append(dict(zip(COLUMNS, (flag, qml, source, key, truth, ev))))
    return out


# The shipped AC QML tree. It ships inside ui-app-data-resource.tar.gz, so it is
# often extracted to a scratch dir rather than the rootfs. `qml_flags()` takes
# any directory, and `find_qml_dir()` searches the usual scratch locations, so
# the column is real when a tree exists and says `qml missing` when it does not
# - never a failure, and never a substitute for the binary evidence above.
QML_DIRS = (
    ROOTFS / 'media/datastore/ui/HMIApplications/Vehicle/ClimateHMILib/qml',
)


def find_qml_dir():
    """First extracted ClimateHMILib/qml tree we can find, else None."""
    for d in QML_DIRS:
        if d.is_dir():
            return d
    import glob
    import os
    roots = [os.environ.get('TMPDIR', ''), '/tmp', '/private/tmp']
    for root in roots:
        if not root:
            continue
        for pat in ('*/media/datastore/ui/HMIApplications/Vehicle/'
                    'ClimateHMILib/qml',
                    '*/ClimateHMILib/qml'):
            hits = sorted(glob.glob(os.path.join(root, pat)))
            if hits:
                return Path(hits[0])
    return None


def qml_flags(dirs=None):
    """featurePresence.<flag> names the shipped climate QML reads.

    `dirs` defaults to QML_DIRS; callers that have extracted
    ui-app-data-resource.tar.gz pass their own root. Returns an empty set when
    no QML tree is available, and the table then says `qml missing` rather
    than implying the flag is unused.
    """
    import re
    found = set()
    for d in (dirs or QML_DIRS):
        d = Path(d)
        if not d.is_dir():
            continue
        for p in d.rglob('*.qml'):
            try:
                txt = p.read_text(encoding='latin-1', errors='replace')
            except OSError:
                continue
            found.update(re.findall(r'featurePresence\.([A-Za-z0-9_]+)', txt))
    return found


def registry_keys_with_no_consumer(path=None):
    """Climate telecoding keys that NO shipped climate binary reads.

    `featurePresence` never reads telecoding, so a key is a red herring for it.
    """
    csv_path = path or (ROOTFS / 'usr/share/ovip/Si/'
                        'OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv')
    if not csv_path.exists():
        return []
    import csv as _csv
    keys = []
    with csv_path.open(encoding='latin-1', newline='') as fh:
        for row in _csv.reader(fh, delimiter=';'):
            if len(row) > 3 and row[1].startswith('ERG_'):
                keys.append(row[1])
    blob = b''
    for p in (API, HMILIB, APP):
        if p.exists():
            blob += p.read_bytes()
    return [k for k in keys if k.encode() not in blob]


def measurement_lines(ids):
    """Guest-side publish: a distinct value per registered sensor id."""
    ids = list(ids)
    if not ids:
        return []
    return ['NAC_MOCK_VEHICLE_SIGNALS=' +
            ','.join(f'{i}={n}' for n, i in enumerate(ids, start=1))]


# The one telecoding path into climate that DOES exist, found while checking
# the "featurePresence never reads PCL" claim. It does not touch
# featurePresence, but it decides whether the climate unit runs at all, so it
# is the only place where a PCL value is a legitimate lever.
TELECODING_GATE = {
    'library': 'usr/lib/libplf_coding_climatefunction.so.1.0.0',
    'keys': ('ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000',
             'ERG_OVIP_DUR_BTEL_CLIM_PRECOND_000',
             'ERG_OVIP_CLIM_PRECOND_PHEV'),
    'marker': '/opt/ovip/climate',
    'shipped_messages': (
        'Climate telecoded ON; creating /opt/ovip/climate file...',
        'Climate telecoded OFF; removing /opt/ovip/climate file...',
    ),
    # In this build the only consumer of the marker is a COMMENTED-OUT
    # systemd condition, so the marker gates nothing here. Recorded so nobody
    # "fixes" climate by writing the activation key expecting a screen change.
    'unit': 'etc/systemd/system/ovip-sys-veh-climate.service',
    'unit_condition': '#ConditionPathExists=/opt/ovip/climate',
}

RUN_PLAN = """\
RUN PLAN (follows fleet-climate run7; QEMU only after the lead says GO)
================================================================================

WHAT RUN7 CANNOT SHOW
  `featurePresence` is initialised ONCE, in
  ClimateApiLowerLayerOvip::initClimateFunctions(), from adaptor members that
  the vehicle plane filled before init. A run that only *opens* the AC surface
  therefore reports whatever happened to be on the plane at startup. It cannot
  tell us which flag a given plane value controls. That needs the two-pass
  comparison below.

THE ONE MEASUREMENT THAT DECIDES EVERY ROW
  Signal names never cross D-Bus: the plane is id-based
  (com::contiautomotive::sensor::TSignalList). So the ONLY thing that can bind
  a table row's `key` to a real sensor `id` is the app's own log line:
      Received signal <NAME> with value: N
  when N is the value we published for that id (NAC_MOCK_VEHICLE_SIGNALS /
  NAC_MOCK_VEHICLE_TAGIDS=1). Use it as a dictionary lookup, in this order:

  1. take every `Received signal <NAME> with value: N` line from the guest
     climate_report (it greps DLT for us - no extra.cmd needed);
  2. for each table row, look up <row.key> among those NAMEs;
  3. that id is the row's sensor id - PROMOTED from "static inference" to
     "measured" for key <-> id only;
  4. the row's FLAG is proven only by a second observation (below), because
     the key->id binding says nothing about what the flag then holds.

PASS A - absence baseline (this is the honest default state)
  NAC_MOCK_VEHICLE_DEFAULT=0 so ONLY published ids carry a value; everything
  else reports zero/absent. Expect: every CFG row's flag 0, and
  `climateOptions` 0.

PASS B - published plane
  Publish the SAME ids with a distinct non-zero value each. Expect: the flags
  whose keys were bound in step 2 flip 0 -> 1, and nothing else flips.

DECISION RULES (what makes this a proof rather than a guess)
  positive: flag X is 1 in pass B and 0 in pass A, and X's key appears in the
            app log with the published value;
  negative: what is logged is only ever `Received signal`, never a flag value
            -> that row stays `no-claim`, with the key->id binding recorded;
  contradiction: a flag is 1 but its key never appeared (or is 1 in pass A)
            -> record as a contradiction against the table, do not explain it
            away;
  derived rows: `climateOptions` must in both passes equal the OR of the six
            getters in sltClimateSecondaryPanelPresent (typingMode, aqsMode,
            mono==2, rearLock, rearOnMode, airQuality!=1). This one line is a
            free cross-check of six rows at once.

ROWS THIS RUN CANNOT SETTLE (declare up front, do not book them as failures)
  airFlowLevel0 and airConditioning carry STATE-flavoured signals
    (the OFF-button getter, `display 0..2` plus zone type) - a non-zero plane
    value turns them on, but that does not prove the control is *available*.
  monoMode is a state (current zone mode), not an availability.
  tempAdjustment has no production setter in libclimateapi - only the
    ClimatePresenceTest hook - so no plane value can be claimed to drive it.
  climateProgrammingEnabled / climateProgrammingVisible are set by
    ClimateProgrammingBLAdaptor from Wave4::ClimateProgrammingBusinessApp (a
    different object, in the app binary), not from this library.
  Any row whose key never appears in the log.

BEFORE THE RUN (offline, no slot, no QEMU)
  python3 tools/climate_feature_presence.py            # table + this plan
  python3 tools/climate_feature_presence.py --signals  # ids from old evidence
  python3 -m unittest tests.test_climate_feature_presence -v

RUN (needs the gate + lead GO; NAC_QEMU_SLOT assigned to this worktree;
     all 55xx ports shift by 100*(slot-1) - never start without it)
  cd <worktree> && NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT=<n> \\
    NAC_RT_DLT=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_SEED_RCT_FACTORY=1 \\
    NAC_MOCK_VEHICLE_DEFAULT=0 NAC_MOCK_VEHICLE_TAGIDS=1 \\
    sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \\
      --out evidence/climate-2026-11-29/run8-featurepresence --secs 900 \\
      --luc-unit ovip-sys-veh-climate

READ, in order:
  NAC_TILE_CLIMATE_REPORT begin/end blocks (they carry the DLT tail), then the
  `Received signal` lines, then the frame verdict. A frame that differs from
  the carousel mirror is a *different* question from this table.

NOTE ON TELECODING (settled offline, do not re-litigate at runtime)
  featurePresence does not read telecoding: ClimateApplication and
  libClimateHMILib import no pcl* symbol and reference no ERG_* key. The one
  real telecoding path is libplf_coding_climatefunction.so, which reads
  ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000 etc. and writes /opt/ovip/climate -
  and in this build its only consumer (the climate unit's
  ConditionPathExists) is COMMENTED OUT, so the key gates nothing. Seeding it
  cannot turn a control on.
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--markdown', action='store_true')
    ap.add_argument('--plan', action='store_true')
    ap.add_argument('--signals', action='store_true')
    ap.add_argument('--qml-dir', action='append', default=None,
                    help='extracted ClimateHMILib/qml tree (repeatable)')
    a = ap.parse_args(argv)

    if a.plan:
        sys.stdout.write(RUN_PLAN)
        return 0

    if not a.markdown:
        print('# climate featurePresence map - offline, from shipped bytes')
        print('# featurePresence reads the VEHICLE PLANE, never PCL '
              '(0 pcl* imports in ClimateApplication and libClimateHMILib).')

    flags = rows(a.qml_dir)
    print('| flag | read by AC QML | set at | key (shipped spelling) | truth |'
          ' evidence |')
    print('|---|---|---|---|---|---|')
    for r in flags:
        print(f"| {r['flag']} | {r['qml']} | {r['source']} | {r['key']} | "
              f"{r['truth']} | {r['evidence']} |")

    if a.markdown:
        return 0

    print()
    print('# sltClimateSecondaryPanelPresent() ORs these six -> climateOptions')
    print('| getter | key | truth test |')
    print('|---|---|---|')
    for g, k, t in SECONDARY_PANEL:
        print(f'| {g} | {k} | `{t}` |')

    unused = registry_keys_with_no_consumer()
    print()
    print(f'# telecoding keys no shipped climate binary reads: {len(unused)}')
    if unused:
        print('# (a key here cannot be a featurePresence input - not a bug)')
        for k in unused[:12]:
            print(f'#   {k}')

    if a.signals:
        print()
        print('# published-plane line (see --plan):')
        sys.path.insert(0, str(REPO / 'tools'))
        import climate_signal_map as csm  # noqa: E402
        for line in measurement_lines(csm.registered_ids()):
            print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
