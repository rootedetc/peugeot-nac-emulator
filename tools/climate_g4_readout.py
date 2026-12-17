#!/usr/bin/env python3
"""Climate (G4) R1/R2/R3 readout: turn one gated run's console into the lines
that decide B4 / the G3-vs-G6 split, plus the two prep measurements.

OFFLINE. This module never starts QEMU, never contacts a guest and never
writes anything except the optional ``readout.json`` inside an evidence
directory the operator names. It reads the console text that
``tools/climate_witness.py`` already saved and answers, in order:

  R1  B4 / U3 — which gate stops ownership:
        G2  ``m_pServiceImpl is NULL``                    (guard 0x378d3b68)
        G3  ``m_pClimateAdaptorPlugin is NULL``           (QSF loadInterface/dlopen)
        G6  ``invoking method createAdaptor`` seen, but ``DBus service config OK``
            never printed => QDBusConnection::registerService (0x6d74) failed
        owned  the bus itself answers NameHasOwner=1 for
            ``com.ovip.hmi.ClimateService`` AND the app logged its success lines
      Addresses/pins: notes/re/climate-ownership-2026-12-07.md §1.3/§1.5.

  R1 adjunct (2026-12-10): the filtered DLT export. Since the witness bounds
  the DLT tail into ``app-logs/nac-dlt-receive.log`` with the run's own export
  manifest (``guest-artifacts.json``, declaring the exported bytes' SHA-256),
  the app's registration lines can exist only in that adjunct while the
  console carries only the bus answer - the readout then said
  ``contradiction`` solely because it sees only the console. For that exact
  case (owned=1, no console ``config OK``) the readout now also reads the
  adjunct, but only when the manifest is in the same evidence directory, the
  declared SHA-256 matches the exported bytes, and the lines used are
  climate-service records: DLT lines of the climate application (APID CLAP)
  whose payload names ``ClimateDataServiceRegister`` or
  ``ClimateHMIServiceStub::createAdaptor`` AND that name
  ``com.ovip.hmi.ClimateService`` for the registration itself. The generic
  framework adaptor (APID UIAP, ``InternalApplicationAdaptor``) prints the same
  ``DBus service config OK`` phrase and never satisfies R1. The adjunct
  resolves ownership only: the temperature surface (R2) and the id map /
  complete controls (R3) are never read from filtered records, and the
  ``ST_CLIM_*`` model records say nothing about control completeness.

  R2  U5 — the shipped ``frontLeftTemperature`` surface (min/max/step/
      temperatureType and the integer/decimal split). Static RE could not pin
      the numbers (§2.5 no-claim), so they are READ from the run and the
      readout says "unread" when the run did not carry them. It never falls
      back to 15.0-30.0/0.5.

  R3  U2 — the id -> signal map. With NAC_MOCK_VEHICLE_TAGIDS=1 the mock gives
      every id a client registers the value of its position in that call (see
      emulator-rt/guest-src/nac_mock_vehicle.c register_ids()). The app then
      logs ``Received signal / SIG_ID_X with value: N``. Inverting the
      registration line binds NAME -> id. The readout asserts only that
      arithmetic; which NAME means which quantity, and which unit the value is
      in, stay observations.

Honesty rules, each pinned by tests/test_climate_g4_readout.py:
  * absent line => ``None``/unknown, never ``False``;
  * a missing report never becomes a negative claim;
  * a likely-mangled note line (the guest note in
    notes/re/climate-ownership-2026-12-07.md:232) is reported as suspicious,
    never read as a real app line;
  * the second interface name (``com.ovip.hmi.ClimateHMIService``) is never an
    ownership expectation.

Usage:
  python3 tools/climate_g4_readout.py --evidence evidence/climate-2026-12-07/b4-run1
  python3 tools/climate_g4_readout.py --selftest
"""
import argparse
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SERVICE = 'com.ovip.hmi.ClimateService'
ALIAS = 'com.ovip.hmi.ClimateHMIService'
OBJECT_PATH = '/OClimateHMIService'
IFACE = 'com.ovip.hmi.ClimateHMIService'

# The app's own lines, in the order the shipped code prints them.
# libClimateHMILib.so.1.0.0 (ClimateDataServiceRegister) first, then
# libClimateHMIServiceAdaptor.so (ClimateHMIServiceStub::createAdaptor).
# Pins + addresses: notes/re/climate-ownership-2026-12-07.md §1.5/§1.7.
MARKS = {
    'iface_found': 'Interface found',
    'access_granted': 'accessGranted',
    'create_adaptor': 'invoking method createAdaptor',
    'service_registered': 'Service was registered over systemBus',
    'config_ok': 'DBus service config OK',
}
FAIL_MARKS = {
    'g2_service_impl_null': 'm_pServiceImpl is NULL',
    'g3_adaptor_plugin_null': 'm_pClimateAdaptorPlugin is NULL',
    'g1b_dbus_server_null': 'm_ServiceDbusServer is null',
}

# Phrases that only appear in notes written ABOUT a run, never in a run's
# console (the guest report never prints them).
NOTE_PHRASES = ('or stopped earlier', 'stopped earlier',
                'see notes/', 'no-claim', 'NO-CLAIM')


def _report_lines(lines):
    return [l for l in lines if 'NAC_TILE_CLIMATE_REPORT' in l]


# ------------------------------------------------- DLT adjunct (R1) ------
# The witness's bounded filtered-DLT export, as laid down inside one evidence
# directory. "Same-run" means: the manifest and the DLT file are the artifacts
# of that directory itself - the manifest that this run's exporter wrote next
# to the console the readout already reads.
DLT_LOG_REL = Path('app-logs') / 'nac-dlt-receive.log'
MANIFEST_REL = 'guest-artifacts.json'

# A climate-service record is a DLT line of the climate application (APID
# CLAP) whose payload names the climate service registration itself. The
# generic framework adaptor (APID UIAP, InternalApplicationAdaptor::createAdaptor)
# prints the same "DBus service config OK" phrase - it registers
# com.ovip.uifwk.internalApplicationService, never com.ovip.hmi.ClimateService,
# so it must never satisfy R1. CLAP records that only carry model/config
# traffic (ST_CLIM_* via CTID 0X0C) are climate records but not
# climate-service registration records; the payload subject below keeps them
# out of the R1 decision too.
_DLT_CLAP = re.compile(r'\bECU1\s+CLAP\s+\S+\s+log\s')
_PAYLOAD = re.compile(r'\[(.*)\]')
_CLIMATE_SERVICE_SUBJECTS = ('ClimateDataServiceRegister',
                             'ClimateHMIServiceStub::createAdaptor')


def climate_service_records(lines):
    """The climate-service registration records in a DLT text, and only those."""
    recs = []
    for line in lines:
        if not _DLT_CLAP.search(line):
            continue
        m = _PAYLOAD.search(line)
        payload = m.group(1) if m else line
        if any(s in payload for s in _CLIMATE_SERVICE_SUBJECTS):
            recs.append(line.strip())
    return recs


def load_dlt_adjunct(path):
    """The hash-verified filtered DLT adjunct of one evidence directory.

    OFFLINE. Returns a dict with ``state`` in {'absent','sha-mismatch',
    'unverified','verified'}, the declared vs actual SHA-256, and
    ``records``: the climate-service records of the verified file (empty
    unless verified). Any doubt is fail-closed: the adjunct is then unused
    and the R1 decision stays exactly the console-only decision.
    """
    path = Path(path)
    out = {'state': 'absent', 'reason': '', 'file': '',
           'sha256_declared': None, 'sha256_actual': None,
           'truncated': None, 'status': None, 'records': []}
    manifest_path = path / MANIFEST_REL
    log_path = path / DLT_LOG_REL
    if not manifest_path.exists():
        out['reason'] = ('no guest-artifacts.json in this evidence directory: '
                         'no same-run export manifest, adjunct not read')
        return out
    if not log_path.exists():
        out['reason'] = ('no app-logs/nac-dlt-receive.log in this evidence '
                         'directory: the run exported no DLT adjunct')
        return out
    try:
        manifest = json.loads(manifest_path.read_text())
        entry = manifest['app_logs']['files']['nac-dlt-receive.log']
        declared = entry['sha256']
        if entry.get('source') != '/tmp/nac-dlt-receive.log':
            raise ValueError('unexpected guest DLT source')
        raw = log_path.read_bytes()
        status = entry.get('status')
        truncated = entry.get('truncated')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        out['state'] = 'unverified'
        out['file'] = str(log_path)
        out['reason'] = (f'guest-artifacts.json does not carry a readable '
                         f'nac-dlt-receive.log entry: {exc}')
        return out
    out.update({'file': str(log_path), 'sha256_declared': declared,
                'truncated': truncated, 'status': status})
    actual = hashlib.sha256(raw).hexdigest()
    out['sha256_actual'] = actual
    if not declared:
        out['state'] = 'unverified'
        out['reason'] = 'the manifest entry declares no sha256'
        return out
    if status != 'exported':
        out['state'] = 'unverified'
        out['reason'] = f'the manifest entry status is {status!r}, not exported'
        return out
    if actual != declared:
        out['state'] = 'sha-mismatch'
        out['reason'] = (f'sha256 mismatch: manifest declares {declared}, '
                         f'the exported bytes hash to {actual}')
        return out
    out['state'] = 'verified'
    out['reason'] = ('sha256 matches the same-run export manifest '
                     f'({MANIFEST_REL})')
    text_lines = raw.decode(errors='replace').splitlines()
    out['records'] = climate_service_records(text_lines)
    # The full verified line list, for the CFG readout (ST_CLIM_* values).
    # Private: readout() strips it from the JSON summary like `records`.
    out['_lines'] = text_lines
    return out


def _dlt_decision(dlt):
    """(used, note) - can a verified adjunct resolve this R1 outcome?

    The adjunct is allowed to resolve exactly one case: the bus says the
    climate service name is owned while the console never printed the app's
    ``DBus service config OK``. It then needs BOTH the
    ``Service was registered over systemBus com.ovip.hmi.ClimateService``
    record and the ``DBus service config OK`` record, from climate-service
    records only. Everything else (owned=0 cases, any fail-mark case) keeps
    the console-only decision.
    """
    if not dlt or dlt.get('state') != 'verified':
        return False, ''
    records = dlt.get('records', [])
    marks = _dlt_marks(records)
    service_named = any(SERVICE in l for l in records)
    if (marks['service_registered'] and marks['config_ok'] and service_named):
        note = ('the verified DLT adjunct carries the climate app\'s own '
                '"Service was registered over systemBus '
                'com.ovip.hmi.ClimateService" and "DBus service config OK" '
                'records; ownership only - the temperature surface (R2) and '
                'complete controls (R3) are never read from filtered records')
        return True, note
    return False, ('the verified DLT adjunct carries no climate-service '
                   '"Service was registered over systemBus '
                   f'{SERVICE}" + "DBus service config OK" record pair; the '
                   'contradiction stands')


def _dlt_marks(records):
    return {k: any(s in l for l in records) for k, s in MARKS.items()}


def _owner_answer(lines):
    """(owned, alias_owned) from the guest's own NameHasOwner report."""
    owned = alias_owned = None
    for line in lines:
        if 'NAC_TILE_CLIMATE_OWNER' not in line:
            continue
        fields = {}
        for tok in line.split():
            if '=' in tok:
                k, v = tok.split('=', 1)
                fields[k] = v
        # The OWNER_PID line matches the substring above and carries name=,
        # but no owned=: it is not an ownership answer and must never
        # overwrite one (B21, same artifact as climate_witness's verdict).
        if 'owned' not in fields:
            continue
        if fields.get('name') == SERVICE:
            owned = fields.get('owned') == '1'
        elif fields.get('name') == ALIAS:
            alias_owned = fields.get('owned') == '1'
    return owned, alias_owned


def _suspicious(lines):
    """Console lines that look like note text rather than app output."""
    out = []
    for line in lines:
        if 'NAC_TILE_CLIMATE_REPORT' not in line and not any(
                m in line for m in MARKS.values()):
            continue
        for phrase in NOTE_PHRASES:
            if phrase in line:
                out.append(line.strip())
                break
    return out


def ownership(lines, dlt=None):
    """R1. Returns a dict; ``split`` in
    {'owned','G2','G3','G6','G1b','contradiction','unknown','no_app_trace'}.

    The G3-vs-G6 split is one line: G3 stops at the QSF lookup (no adaptor
    plugin), so ``invoking method createAdaptor`` never prints; G6 reaches
    createAdaptor and fails in ``registerService``, so the "config OK" line
    never prints.

    ``dlt`` is the verified DLT adjunct from :func:`load_dlt_adjunct` (or
    None). It can resolve only the owned=1-without-console-config-OK case;
    every other outcome and every unverified adjunct keeps the console-only
    decision, and ``dlt_used`` records whether the adjunct was actually
    consulted.
    """
    marks = {k: any(s in l for l in lines) for k, s in MARKS.items()}
    fails = {k: any(s in l for l in lines) for k, s in FAIL_MARKS.items()}
    owned, alias_owned = _owner_answer(lines)
    report = _report_lines(lines)
    dlt_state = (dlt or {}).get('state', 'absent')
    dlt_records = (dlt or {}).get('records', [])
    res = {
        'marks': marks,
        'fail_marks': fails,
        'owned': owned,
        'alias_owned': alias_owned,
        'has_report': bool(report),
        'suspicious_lines': _suspicious(lines),
        'dlt_state': dlt_state,
        'dlt_records_n': len(dlt_records),
        'dlt_marks': _dlt_marks(dlt_records) if dlt_state == 'verified' else {},
        'dlt_used': False,
        'dlt_note': '',
        'split': 'unknown',
        'reason': '',
        'decided_by': 'console',
    }
    if owned is True and marks['config_ok']:
        res['split'] = 'owned'
        res['reason'] = (f'the bus answers NameHasOwner=1 for {SERVICE} and the app '
                         'printed "DBus service config OK"')
    elif owned is True and not marks['config_ok']:
        # Decided BEFORE the G6 rule: a name that the bus says is owned while
        # the app never finished createAdaptor means something else holds it -
        # that is a stolen name (fatal for G4), not a registerService failure.
        # The one exception is the verified DLT adjunct: the app's success
        # lines can live only in the filtered DLT export while the console
        # carries just the bus answer.
        used, note = _dlt_decision(dlt)
        if used:
            res['split'] = 'owned'
            res['decided_by'] = 'dlt-adjunct'
            res['dlt_used'] = True
            res['dlt_note'] = note
            res['reason'] = (f'the bus answers NameHasOwner=1 for {SERVICE}, the '
                             'console has no "DBus service config OK", and the '
                             'hash-verified DLT adjunct carries the climate '
                             'app\'s own registration + config OK records')
        else:
            res['split'] = 'contradiction'
            res['reason'] = (f'the bus answers owned=1 for {SERVICE} but the app never '
                             'logged "DBus service config OK" - check '
                             'NAC_TILE_CLIMATE_OWNER_PID before believing the app owns it')
            if dlt_state == 'verified':
                res['dlt_note'] = note
    elif fails['g2_service_impl_null']:
        res['split'] = 'G2'
        res['reason'] = ('registerService returned at 0x378d3b68: the in-process '
                         'DBus server (m_pServiceImpl) is NULL - no bus call at all')
    elif fails['g3_adaptor_plugin_null']:
        res['split'] = 'G3'
        res['reason'] = ('the QSF lookup/loadInterface of libClimateHMIServiceAdaptor.so '
                         'returned NULL inside the app (0x378d3bd8): dlopen/plugin, '
                         'not registerService')
    elif marks['create_adaptor'] and not marks['config_ok']:
        res['split'] = 'G6'
        res['reason'] = ('createAdaptor ran but "DBus service config OK" never printed: '
                         'QDBusConnection::registerService(' + SERVICE + ') at 0x6d74 '
                         'failed; the app then destroys the connection and returns NULL')
    elif fails['g1b_dbus_server_null']:
        res['split'] = 'G1b'
        res['reason'] = ('m_ServiceDbusServer is null (logged, not fatal) - read the '
                         'next CLHM line for the real gate')
    elif owned is False and marks['config_ok']:
        res['split'] = 'contradiction'
        res['reason'] = (f'the app logged "DBus service config OK" but NameHasOwner=0 '
                         f'for {SERVICE}: record both, do not pick a side')
    elif not report and not any(marks.values()) and not any(fails.values()):
        res['split'] = 'no_app_trace'
        res['reason'] = ('no NAC_TILE_CLIMATE_REPORT and no CLHM line: the app never '
                         'reached ClimateDataServiceRegister (G0 class) or the '
                         'launcher never ran - read the NAC_TILE_START_* markers')
    return res


# ------------------------------------------------------------------ R2 ----
# ClimateTemperature (libclimateapi.so.1.0.0) and ClimateLevel surface, as the
# panel QML reads it (notes/re/climate-ownership-2026-12-07.md §2.2/§2.5).
# The dump that carries them is libZoneManagement's WindowManager::dumpQmlTree,
# whose own format strings are "class:" / "obj:" / "y:" / "w:" / "h:" - so the
# property values arrive as `<name>: <number>` or `<name> = <number>` lines
# under the object. No pinned sample exists yet, hence the format is recorded
# when it matches and "unread" otherwise.
TEMP_PROPS = ('min', 'max', 'step', 'temperatureType', 'temperature',
              'temperatureInteger', 'temperatureDecimal', 'floatPrefered')
LEVEL_PROPS = ('min', 'max', 'stepSize', 'value')

_NUM = r'-?[0-9]+(?:\.[0-9]+)?'
# Accepts "name: 15", "name = 15", "frontLeftTemperature.min: 15" and
# "frontLeftTemperature(min=15" - the separator may be ':', '=' or '('.
_KV = re.compile(r'(?<![\w.])([A-Za-z_][A-Za-z0-9_.]*)\s*[:=(]\s*(' + _NUM + r')\b')
_OBJ = re.compile(r'(?:ClimateTemperature|ClimateLevel|TemperatureSeatsApi)\b')


OBJECTS = ('frontLeftTemperature', 'frontRightTemperature', 'temperatureLevel')


def _object_blocks(lines):
    """name -> list of lines that carry that object's properties.

    The dump format is not pinned offline, so both shapes the QML-tree printer
    can produce are accepted and the matched shape is recorded on the result:
      A. the property line names the object (``frontLeftTemperature.min: 15``,
         ``frontLeftTemperature(min=15``);
      B. a header names the object and the properties follow on later lines
         (``frontLeftTemperature:`` then ``min: 15``), until a blank line or a
         line that names a different object ends the block.
    """
    blocks = {name: [] for name in OBJECTS}
    current = None
    for line in lines:
        here = next((n for n in OBJECTS if n in line), None)
        if here is not None:
            current = here
            blocks[here].append(line)
            continue
        if not line.strip():
            current = None
            continue
        if current is not None and _KV.search(line) and len(line.strip()) < 200:
            blocks[current].append(line)
    return blocks


def _props(lines, names):
    out = {k: None for k in names}
    saw = False
    for line in lines:
        for m in _KV.finditer(line):
            key, val = m.group(1).rsplit('.', 1)[-1], m.group(2)
            if key in out:
                saw = True
                if out[key] is None:
                    out[key] = val
    return out, saw


def temperature_surface(lines):
    """R2: the values the run carries for the two objects, or None."""
    blocks = _object_blocks(lines)
    fl, fl_seen = _props(blocks['frontLeftTemperature'], TEMP_PROPS)
    fr, fr_seen = _props(blocks['frontRightTemperature'], TEMP_PROPS)
    lv, lv_seen = _props(blocks['temperatureLevel'], LEVEL_PROPS)
    return {
        'frontLeftTemperature': fl,
        'frontRightTemperature': fr,
        'temperatureLevel': lv,
        'seen': {'frontLeftTemperature': fl_seen,
                 'frontRightTemperature': fr_seen,
                 'temperatureLevel': lv_seen},
        'source': ('OVIP_UIFWK_DUMP_QML_TREE=1 dump (libZoneManagement '
                   'WindowManager::dumpQmlTree), when it reached this console'),
    }


# ------------------------------------------------------------------ R3 ----
REGISTER_RE = re.compile(r'NAC_MOCK_VEHICLE_REGISTER peer=(\d+) on=(\d+) '
                         r'n=(\d+) total=\d+ ids=(\d+(?:,\d+)*)')
# The mock prints a trailing ",..." when it caps the id list at 32; such a line
# is never inverted (the missing ids would shift the value -> id arithmetic).
REGISTER_TRUNCATED = re.compile(r'NAC_MOCK_VEHICLE_REGISTER .*ids=[0-9,]+,\.\.\.')
# The app's two spellings in this build, both from ClimateApplication:
#   "Received signal SIG_ID_X with value: 5"      (FunctionLogic / AcFunctionLogic)
#   "Received SIG_ID_X with value: 3"             (TemperatureFunctionLogic)
RECEIVED_RE = re.compile(r'Received (?:signal )?(SIG_ID_[A-Z0-9_]+)?'
                         r'[^:]*:\s*(' + _NUM + r')?')
CLIMATE_SET = (407, 482, 634, 641, 642, 643, 644, 645, 646, 647, 648, 649, 650,
               651, 652, 653, 654, 655, 656, 659, 718, 719, 720, 741)


def registers(lines):
    out = []
    for i, line in enumerate(lines):
        m = REGISTER_RE.search(line)
        if not m:
            continue
        ids = [int(x) for x in m.group(4).split(',')]
        # A truncated line may itself end with ",..." (swallowed by the
        # trailing group), or the next line may carry the marker.
        truncated = (',...' in line or
                     (i + 1 < len(lines) and lines[i + 1].strip() == ',...'))
        out.append({'peer': int(m.group(1)), 'on': m.group(2) == '1',
                    'n': int(m.group(3)), 'ids': ids,
                    'truncated': truncated or len(ids) != int(m.group(3))})
    return out


def received(lines):
    """(name, value) per line; name '' and value None survive as such."""
    out = []
    for line in lines:
        if 'Received signal' not in line and 'Received SIG_ID_' not in line:
            continue
        if 'NAC_MOCK_VEHICLE' in line:
            continue
        m = RECEIVED_RE.search(line)
        if not m:
            continue
        name = m.group(1) or ''
        val = m.group(2)
        out.append((name, int(float(val)) if val is not None else None))
    return out


def id_map(lines):
    """R3: invert the registration line for every received value.

    The climate registration (24 ids) is used when present; otherwise the
    largest complete (non-truncated) registration is used and the choice is
    recorded, because a different client's registration would make the
    arithmetic meaningless.
    """
    regs = [r for r in registers(lines) if r['on'] and not r['truncated']]
    chosen, why = None, ''
    for r in regs:
        if tuple(r['ids']) == CLIMATE_SET:
            chosen, why = r, 'climate set (24 ids, matches the kept run5/run6 call)'
            break
    if chosen is None and regs:
        biggest = max(regs, key=lambda r: r['n'])
        if biggest['n'] >= 8:
            chosen, why = biggest, f'largest registration in the console (n={biggest["n"]})'
    seen = received(lines)
    res = {'registration': None, 'chosen_because': why, 'bound': [],
           'unbound': [], 'received_lines': len(seen), 'note': ''}
    if chosen is None:
        res['note'] = ('no usable NAC_MOCK_VEHICLE_REGISTER line: either the climate '
                       'app never registered its 24 ids here, or the mock was not '
                       'loaded - the id map is unmeasured, not "absent"')
    else:
        ids = chosen['ids']
        res['registration'] = {'n': chosen['n'], 'ids': ids}
        for name, val in seen:
            if val is not None and name and 1 <= val <= len(ids):
                res['bound'].append({'name': name, 'value': val,
                                     'id': ids[val - 1]})
            else:
                res['unbound'].append({'name': name, 'value': val})
        if not seen:
            res['note'] = ('no "Received signal" line: NAC_RT_DLT may not have '
                           'reached this console, so the map is unmeasured')
        elif res['unbound']:
            res['note'] = (f'{len(res["unbound"])} line(s) could not be inverted '
                           '(bare "Received signal:" without a value, or a value '
                           'outside 1..n) - recorded as unbound, never fitted')
    # A duplicated value means two names claim one id: visible, not "resolved".
    by_value = {}
    for row in res['bound']:
        by_value.setdefault(row['value'], []).append(row['name'])
    res['duplicate_values'] = {k: v for k, v in by_value.items() if len(v) > 1}
    return res


# --------------------------------------------------------- frame rule -----
def frame_rule(climate_pixels, hmi_pixels, min_nonblack=4000):
    """The G4 accept rule as a pure function.

    A climate frame byte-identical to the HMI/carousel frame is the app bridge
    mirroring the master, not the AC screen - the rule restated in
    notes/re/climate-ownership-2026-12-07.md §5 and proven by the 2026-11-29
    run1/run2 captures. Returns (ok, reason).
    """
    if climate_pixels is None:
        return False, 'no climate stream frame was captured'
    if hmi_pixels is None:
        return False, ('no HMI frame in this run, so distinctness from the '
                       'carousel mirror is unproven')
    if climate_pixels == hmi_pixels:
        return False, 'climate frame is byte-identical to the HMI/carousel frame'
    if len(climate_pixels) != len(hmi_pixels):
        return False, ('climate and HMI frames have different sizes; a size '
                       'mismatch is not evidence of a different screen')
    nb = sum(1 for i in range(0, len(climate_pixels), 3)
             if climate_pixels[i:i + 3] != b'\x00\x00\x00')
    if nb < min_nonblack:
        return False, f'climate frame has only {nb} non-black pixels'
    return True, (f'climate frame differs from the HMI frame and has {nb} '
                  'non-black pixels - still only pixels: the marker lines and '
                  'the owner answer decide G4')


# ------------------------------------------------------------- R4/CFG ----
# The RCT/PCL telecoding values the shipped app actually read. In the DLT
# capture they arrive as model getter/setter lines whose payload names the
# key in parentheses and the value after it, e.g. (2026-12-11 Slot 3):
#   quint32 CClimateAcFunctionModel::getHmiParameter(CGlobal::EClimAcStateHmiVar)
#       hmiVar: CGlobal::EClimAcStateHmiVar(ST_CLIM_TYPE_CFG) value: 1
#   void CTemperatureFunctionModel::set(...) hmiVar: ... (ST_CLIM_TEMP_MIX_CFG) val: 1
# The console can also carry a plain ``ST_CLIM_X=1`` echo. Both shapes are
# read; the LAST observed value wins (the app's final belief, not the first
# seed). A key never seen is absent - never defaulted to 255 or 1.
G4_CFG_KEYS = ('ST_CLIM_TYPE_CFG', 'ST_CLIM_TYPING_CFG', 'ST_CLIM_AC_MAX_CFG')

_CFG_CALL_RE = re.compile(r'\((ST_CLIM_[A-Z0-9_]+)\)\s*(?:value|val):\s*(-?\d+)')
_CFG_KV_RE = re.compile(r'\b(ST_CLIM_[A-Z0-9_]+)\s*=\s*(-?\d+)\b')


def cfg_values(lines):
    """ST_CLIM_* CFG key -> the last value observed on these lines."""
    out = {}
    for line in lines or []:
        for m in _CFG_CALL_RE.finditer(line):
            out[m.group(1)] = int(m.group(2))
        for m in _CFG_KV_RE.finditer(line):
            out[m.group(1)] = int(m.group(2))
    return out


def cfg_readout(lines, dlt=None):
    """R4: the ST_CLIM_* telecoding values this run carries.

    Read from the hash-verified DLT adjunct when it exists (the app's own
    model log - the console does not carry DLT payloads), else from any
    console echo. Per key: the value, where it was read from, and - for the
    three G4 keys - whether it reads exactly 1. An unverified/absent adjunct
    keeps the console-only view; a key nobody logged stays absent, never a
    default.
    """
    values, sources = {}, {}
    dlt = dlt or {}
    if dlt.get('state') == 'verified' and dlt.get('_lines'):
        for key, val in cfg_values(dlt['_lines']).items():
            values[key] = val
            sources[key] = 'dlt-verified'
    for key, val in cfg_values(lines).items():
        if key not in values:
            values[key] = val
            sources[key] = 'console'
    return {
        'values': values,
        'sources': sources,
        'g4_keys': {key: {'value': values.get(key),
                          'source': sources.get(key),
                          'one': values.get(key) == 1}
                    for key in G4_CFG_KEYS},
    }


# --------------------------------------------------- frame rule (offline) --
def _png_rgb(path):
    """Raw RGB bytes of a PNG through the statusline reader (stdlib only)."""
    try:
        import statusline_acceptance as SA  # noqa: PLC0415
        r = SA.read_png(Path(path))
    except Exception:  # noqa: BLE001 - any decode failure is no pixels
        return None
    return r.rgb


def frame_evidence(path):
    """The G4 frame rule for one witness evidence dir, re-derived offline.

    ``tools/climate_witness.py`` saves both raw stream frames of the captured
    snapshot (``climate-frame-<tag>.png`` + ``hmi-frame-<tag>.png``) and the
    rule's own live answer (``frame-rule-<tag>.json``). The PNG pair is
    re-derived here with the same :func:`frame_rule` the witness used; the
    saved JSON is only the fallback and is labelled as witness-reported, so a
    stale or edited JSON can never outrank the pixels. No artifacts at all ->
    ``state='no-frame-artifacts'`` (a no-claim, never a pass).
    """
    path = Path(path)
    climates = sorted(path.glob('climate-frame-*.png'))
    if climates:
        climate_png = climates[-1]
        hmi_png = path / ('hmi-frame-' + climate_png.name[len('climate-frame-'):])
        climate_rgb = _png_rgb(climate_png)
        hmi_rgb = _png_rgb(hmi_png) if hmi_png.is_file() else None
        ok, why = frame_rule(climate_rgb, hmi_rgb)
        return {'state': 'rederived-from-png', 'ok': bool(ok), 'reason': why,
                'climate_png': climate_png.name,
                'hmi_png': hmi_png.name if hmi_png.is_file() else None,
                'climate_decoded': climate_rgb is not None,
                'hmi_decoded': hmi_rgb is not None}
    rules = sorted(path.glob('frame-rule-*.json'))
    if rules:
        try:
            rec = json.loads(rules[-1].read_text())
        except (OSError, ValueError):
            return {'state': 'witness-record-unreadable', 'ok': False,
                    'reason': 'frame-rule JSON is not readable JSON',
                    'record': rules[-1].name}
        return {'state': 'witness-reported', 'ok': bool(rec.get('accepted')),
                'reason': str(rec.get('reason') or ''),
                'record': rules[-1].name}
    return {'state': 'no-frame-artifacts', 'ok': False,
            'reason': ('no climate-frame-*.png / hmi-frame-*.png pair and no '
                       'frame-rule-*.json record in this evidence directory')}


# ------------------------------------------------------------ driver -----
def _read_console_file(path):
    """One console file's lines (plain or gzip), or None when unreadable."""
    path = Path(path)
    try:
        if path.suffix == '.gz':
            with gzip.open(path, 'rt', errors='replace') as fh:
                return fh.read().splitlines()
        return path.read_text(errors='replace').splitlines()
    except OSError:
        return None


def read_console(path):
    """All console text of one evidence directory, in a stable order.

    Both shapes the fleet keeps are read: plain ``console-*.log`` and the
    gzipped ``console-*.log.gz`` copies committed to keep the repo small
    (the same selector ``tools/internet_verdict.py`` uses). When a stem
    exists in both shapes the plain file wins - the gz copy is its
    compressed twin, and reading both would double every line.
    """
    path = Path(path)
    plain = {}
    for p in sorted(path.glob('console-*.log')):
        plain[p.name[:-len('.log')]] = p
    gz = {}
    for p in sorted(path.glob('console-*.log.gz')):
        gz[p.name[:-len('.log.gz')]] = p
    order = sorted(set(plain) | set(gz))
    files, lines = [], []
    for stem in order:
        # Plain wins when both exist (same bytes, one shape read once).
        chosen = plain.get(stem) or gz.get(stem)
        if chosen is None:
            continue
        text = _read_console_file(chosen)
        if text is None:
            continue
        files.append(str(chosen))
        lines.extend(text)
    return lines, files


def readout(path):
    lines, files = read_console(path)
    if not lines:
        return {'evidence': str(path), 'error': 'no console-*.log found',
                'files': files}
    dlt = load_dlt_adjunct(path)
    return {
        'evidence': str(path),
        'files': files,
        'lines': len(lines),
        'R1_ownership': ownership(lines, dlt),
        'R2_temperature': temperature_surface(lines),
        'R3_id_map': id_map(lines),
        'R4_cfg': cfg_readout(lines, dlt),
        'frame': frame_evidence(path),
        'dlt_adjunct': {k: v for k, v in dlt.items()
                        if k not in ('records', '_lines')}
                       | {'records_n': len(dlt.get('records', []))},
    }


def format_lines(own, temps, idmap, tag='', cfg=None):
    """The R1/R2/R3 console lines for one snapshot (shared by witness + CLI).

    ``cfg`` (the R4 dict from :func:`cfg_readout`) is optional: the witness's
    per-snapshot calls leave it out (the DLT adjunct only exists at finish),
    the CLI passes it.
    """
    pre = f'CLIMATE R1 tag={tag}' if tag else 'CLIMATE_G4_R1'
    out = [f"{pre} split={own['split']} owned={own['owned']} "
           f"alias_owned={own['alias_owned']}"]
    if own['reason']:
        out.append(f"{pre}_REASON {own['reason']}")
    for line in own['suspicious_lines']:
        out.append(f'{pre}_SUSPICIOUS {line}')
    for key, seen in list(own['marks'].items()) + list(own['fail_marks'].items()):
        out.append(f'{pre}_MARK {key} seen={int(bool(seen))}')
    out.append(f"{pre}_DLT adjunct={own.get('dlt_state', 'absent')} "
               f"records={own.get('dlt_records_n', 0)} "
               f"used={int(bool(own.get('dlt_used')))}")
    if own.get('dlt_note'):
        out.append(f"{pre}_DLT_NOTE {own['dlt_note']}")
    tpre = f'CLIMATE R2 tag={tag}' if tag else 'CLIMATE_G4_R2'
    for obj in OBJECTS:
        shown = _fmt_props(temps[obj])
        out.append(f'{tpre} {obj} ' + (shown or 'unread'))
    if not temps['seen']['frontLeftTemperature']:
        out.append(f'{tpre}_NOTE frontLeftTemperature not in this console: '
                   'min/max/step/temperatureType unmeasured')
    mpre = f'CLIMATE R3 tag={tag}' if tag else 'CLIMATE_G4_R3'
    if idmap['registration']:
        bound = ' '.join(f"{r['name']}={r['id']}" for r in idmap['bound'])
        out.append(f"{mpre} registration_n={idmap['registration']['n']} "
                   f"bound={bound or 'none'}")
    for row in idmap['unbound']:
        val = '-' if row['value'] is None else row['value']
        out.append(f"{mpre}_UNBOUND name={row['name'] or '-'} value={val}")
    if idmap['note']:
        out.append(f'{mpre}_NOTE {idmap["note"]}')
    if cfg is not None:
        cpre = f'CLIMATE R4 tag={tag}' if tag else 'CLIMATE_G4_CFG'
        for key in G4_CFG_KEYS:
            rec = cfg['g4_keys'].get(key) or {}
            out.append(f'{cpre} {key} value={rec.get("value")} '
                       f'source={rec.get("source")} one={int(bool(rec.get("one")))}')
        others = sorted(k for k in cfg['values'] if k not in G4_CFG_KEYS)
        out.append(f'{cpre}_OTHER keys={len(others)} '
                   f'values={" ".join(f"{k}={cfg['values'][k]}" for k in others) or "-"}')
    return out


def _fmt_props(props):
    return ' '.join(f'{k}={v}' for k, v in props.items() if v is not None)


def print_readout(res):
    if 'error' in res:
        print('CLIMATE_G4_READOUT error=' + res['error'])
        return 2
    own = res['R1_ownership']
    cfg = res.get('R4_cfg')
    for line in format_lines(own, res['R2_temperature'], res['R3_id_map'],
                             cfg=cfg):
        print(line)
    frame = res.get('frame') or {}
    print('CLIMATE_G4_READOUT done '
          f'split={own["split"]} '
          f'temp_read={int(res["R2_temperature"]["seen"]["frontLeftTemperature"])} '
          f'map_bound={len(res["R3_id_map"]["bound"])} '
          f'frame_ok={int(bool(frame.get("ok")))} frame_state={frame.get("state")}')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--evidence', help='one evidence directory (console-*.log)')
    ap.add_argument('--json', action='store_true',
                    help='also write readout.json into that directory')
    ap.add_argument('--selftest', action='store_true',
                    help='run tests/test_climate_g4_readout.py (offline)')
    a = ap.parse_args(argv)
    if a.selftest:
        import os  # noqa: PLC0415
        import unittest  # noqa: PLC0415
        if os.environ.get('NAC_G4_SELFTEST_CHILD') == '1':
            # Spawned by tests/test_climate_g4_readout.py's cwd test: that test
            # only proves the module reloads and runs from another directory, so
            # report the marker instead of recursing into the whole suite.
            print('CLIMATE_G4_SELFTEST child_ok')
            return 0
        # The repo root must be on sys.path for `tests` to be importable, and
        # this script is often run from inside tools/ or from another cwd.
        for p in (str(ROOT), str(ROOT / 'tools')):
            if p not in sys.path:
                sys.path.insert(0, p)
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromName('tests.test_climate_g4_readout')
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    if not a.evidence:
        ap.error('--evidence or --selftest is required')
    res = readout(a.evidence)
    rc = print_readout(res)
    if a.json and 'error' not in res:
        (Path(a.evidence) / 'readout.json').write_text(
            json.dumps(res, indent=2) + '\n')
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
