#!/usr/bin/env python3
"""Read the external-temperature data path out of a run's console.log.

The status-line clock and the outside-temperature group are separate chains:
this tool follows only sensor id 405 -> CSensorFwkProxy -> CExtTemperature ->
SettingsSharedMemory -> SettingsInterface -> TemperatureGroup. It never claims
pixels; a real shipped-UI frame still has to be captured by the frame witness.

Causal order (first occurrence of each marker):

    mock sensor value (id 405)
    PCL availability fixture (ERG_OVIP_AD4_BTEL_T_EXT_000, opt-in)
    master registers 405 -> CExtTemperature state machine
    master signal/slot -> SettingsImpl -> TemperatureGroup

The expected tenths value is derived with the shipped master's own conversion:
``(raw - 0x50) * 5`` (decomp/hmimaster-full.c,
CExtTemperature::SM::do_STATE_EXT_TEMP_CELSIUS). Raw 117 -> 185 tenths = 18.5 C.

Two mock marker generations are understood: the current
``NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185`` / ``EXTRA id=405
value=117`` markers, and the legacy ``ext_temp:18.5C(temp_id405)`` VALUES label,
which printed raw/10 as Celsius (18.5 means raw 185 = 52.5 C shipped, not
18.5 C).  The raw byte is never rendered as tenths: 117 is 18.5 C, not 11.7 C.
A direct SettingsSharedMemory write (``NAC_SETTINGS_SHM state=write``) is a
stand-in: it is reported as ``shm-standin`` and is never promoted to mock-sensor
attribution, however plausible the visible stock text is.

Usage:
    python3 tools/ext_temperature_readout.py <run-dir>
    python3 tools/ext_temperature_readout.py <run-dir> --check
    python3 tools/ext_temperature_readout.py <run-dir> --json

Read-only: opens console.log, prints markers, never writes into evidence/.
Exit status: 0 normally; with --check, 0 only when the complete data chain is
present and self-consistent, 2 otherwise.
"""
import argparse
import json
import re
import sys
from pathlib import Path

EXT_TEMP_KEY = 'ERG_OVIP_AD4_BTEL_T_EXT_000'
SENSOR_ID = 405
RAW_OFFSET = 0x50          # 80
TENTHS_PER_RAW_STEP = 5    # (raw - 80) * 5 = tenths degC
RAW_VALID_MAX = 0xfa       # get_DAT_LI_EXT_TEMP: > 250 -> INT_MAX

# (label, compiled needle, value group(s) or None)
CHAIN = [
    ('mock_ready',          r'NAC_MOCK_VEHICLE_READY', None),
    ('mock_extra_405',      r'NAC_MOCK_VEHICLE_EXTRA id=405 value=(\d+)', 1),
    # Legacy mock VALUES label: raw/10 printed as Celsius (18.5 = raw 185).
    ('mock_values_legacy',  r'ext_temp:(-?\d+(?:\.\d+)?)C\(temp_id405\)', 1),
    ('mock_temp_marker',    r'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=(\d+) '
                            r'tenths=(-?\d+)', (1, 2)),
    ('master_register_405', r'NAC_MOCK_VEHICLE_REGISTER[^\n]*\bids=[^\n]*\b405\b',
                            None),
    ('pcl_write',           r'NAC_PCL_SEED_WRITE[^\n]*key=' + EXT_TEMP_KEY +
                            r'[^\n]*rc=(-?\d+)', 1),
    ('pcl_read',            r'NAC_PCL_SEED_READ key=' + EXT_TEMP_KEY +
                            r' len=(\d+) hex=([0-9a-f]*)', (1, 2)),
    ('fixture_marker',      r'NAC_EXT_TEMP_AVAIL_SEED key=' + EXT_TEMP_KEY +
                            r' value=01', None),
    ('fixture_skip',        r'NAC_EXT_TEMP_AVAIL_SEED_SKIP', None),
    ('ctor',                r'\[CExtTemperature\] construct', None),
    ('start',               r'\[CExtTemperature\] startStateMachine', None),
    ('display_setting',     r'\[CExtTemperature::SM\] action: '
                            r'do_STATE_DISPLAY_SETTING', None),
    ('load_error',          r'\[CExtTemperature::SM\] DAT_DG_EXT_TEMP '
                            r'load error', None),
    ('pres',                r'\[CExtTemperature::SM\] action: '
                            r'do_STATE_EXT_TEMP_PRES', None),
    ('avail_state',         r'\[CExtTemperature::SM\] action: '
                            r'do_STATE_EXT_TEMP_AVAIL', None),
    ('cfg',                 r'\[CExtTemperature::SM\] '
                            r'set_INFO_SET_EXT_TEMP_CFG:\s*(-?\d+)', 1),
    ('temp',                r'\[CExtTemperature::SM\] '
                            r'set_INFO_SET_EXT_TEMP:\s*(-?\d+)', 1),
    ('master_cfg',          r'HMIMaster::sltExtTemperatureConfigChanged:\s*'
                            r'(-?\d+)', 1),
    ('master_temp',         r'HMIMaster::sltExtTemperatureChanged:\s*(-?\d+)', 1),
    ('settings_avail',      r'SettingsImpl::updateExtTemperatureAvailability\(\)'
                            r'.*mExtTemperatureAvailability:\s*(-?\d+)', 1),
    ('settings_temp',       r'SettingsImpl::updateExternalTemperature\(\)'
                            r'.*mExtTemperature:\s*(-?\d+)', 1),
    ('group_temp',          r'Temperature recieved was:\s*(-?\d+)', 1),
    ('group_avail',         r'Temperature availability is\s*:\s*(-?\d+)', 1),
    ('group_formatted',     r'Temperature formated is:\s*(-?\d+)', 1),
    # Confounder: libNacStatuslineShm's settings-write mode writes the settings
    # shared-memory value directly (avail=0, temp=185) and bypasses
    # CExtTemperature entirely. Such a run cannot prove this data path.
    ('shm_standin',         r'NAC_SETTINGS_SHM state=write .*avail=', None),
]


def expected_tenths(raw):
    """Shipped CExtTemperature conversion, or None when the raw byte is invalid."""
    if raw is None:
        return None
    if raw > RAW_VALID_MAX:
        return None
    return (raw - RAW_OFFSET) * TENTHS_PER_RAW_STEP


def format_tenths(tenths):
    """TemperatureGroup::getTemperature(): /10, round up when remainder > 4."""
    if tenths is None:
        return None
    sign = -1 if tenths < 0 else 1
    value = abs(tenths)
    whole, rest = divmod(value, 10)
    if rest > 4:
        whole += 1
    return sign * whole


def _match_values(lines, pattern, groups):
    """Return (first_line_no, last_line_no, value) for a needle."""
    regex = re.compile(pattern)
    found = None
    first = last = None
    for number, line in enumerate(lines, 1):
        match = regex.search(line)
        if not match:
            continue
        if first is None:
            first = number
        last = number
        if groups is None:
            found = True
        elif isinstance(groups, tuple):
            found = tuple(match.group(g) for g in groups)
        else:
            found = match.group(groups)
    return first, last, found


def analyse(text):
    """Analyse console text. Pure function so the offline tests can call it."""
    lines = text.splitlines()
    hits = {}
    for label, pattern, groups in CHAIN:
        first, last, value = _match_values(lines, pattern, groups)
        hits[label] = {'first': first, 'last': last, 'value': value}

    def hit(label):
        return hits[label]['first'] is not None

    def value(label):
        return hits[label]['value']

    # Every present id-405 source must agree on the RAW byte. The legacy
    # VALUES label printed raw/10 as Celsius (18.5 = raw 185); the current
    # markers print the raw byte itself. A disagreement is a real conflict,
    # never a reason to pick the more convenient number.
    mock_sources = {}
    if hit('mock_temp_marker'):
        mock_sources['ext_temp_marker'] = int(value('mock_temp_marker')[0])
    if hit('mock_extra_405'):
        mock_sources['signals_extra'] = int(value('mock_extra_405'))
    if hit('mock_values_legacy'):
        mock_sources['legacy_values'] = int(
            round(float(value('mock_values_legacy')) * 10))
    mock_raw_conflict = len(set(mock_sources.values())) > 1
    mock_raw = None
    if hit('mock_temp_marker'):
        mock_raw = int(value('mock_temp_marker')[0])
    elif hit('mock_extra_405'):
        mock_raw = int(value('mock_extra_405'))
    elif hit('mock_values_legacy'):
        mock_raw = int(round(float(value('mock_values_legacy')) * 10))

    marker_tenths = None
    if hit('mock_temp_marker'):
        marker_tenths = int(value('mock_temp_marker')[1])

    pcl_hex = None
    pcl_write_rc = None
    if hit('pcl_read'):
        pcl_hex = value('pcl_read')[1]
    if hit('pcl_write'):
        pcl_write_rc = int(value('pcl_write'))

    fixture_seeded = bool(
        hit('fixture_marker')
        and pcl_write_rc is not None and pcl_write_rc > 0
        and pcl_hex is not None and pcl_hex.startswith('01'))

    availability = {}
    for label in ('cfg', 'master_cfg', 'settings_avail', 'group_avail'):
        if hit(label):
            availability[label] = int(value(label))
    availability_ok = bool(availability) and all(
        v == 2 for v in availability.values())
    group_available = availability.get('group_avail') == 2

    tenths = {}
    for label in ('temp', 'master_temp', 'settings_temp', 'group_temp'):
        if hit(label):
            tenths[label] = int(value(label))
    expected = expected_tenths(mock_raw)
    marker_encoding_ok = (None if marker_tenths is None or expected is None
                          else marker_tenths == expected)
    observed = tenths.get('temp')
    if observed is None:
        observed = tenths.get('group_temp')
    value_ok = expected is not None and observed == expected

    formatted = None
    if hit('group_formatted'):
        formatted = int(value('group_formatted'))
    display_ok = (formatted is not None and expected is not None
                  and formatted == format_tenths(expected))

    if hit('shm_standin'):
        # Direct shared-memory write: visible stock text may follow, but it is
        # not mock-sensor attribution and is never promoted to one.
        status = 'shm-standin'
    elif mock_raw_conflict:
        status = 'mock-raw-conflict'
    elif marker_encoding_ok is False:
        status = 'mock-encoding-conflict'
    elif not fixture_seeded:
        status = 'no-fixture'
    elif not availability_ok or not group_available:
        status = 'fixture-but-not-available'
    elif expected is None:
        status = 'sensor-unavailable'
    elif not value_ok:
        status = 'value-mismatch'
    elif hit('group_temp') and display_ok:
        status = 'data-path-ok'
    else:
        status = 'master-ok-group-unproven'

    return {
        'sensor_id': SENSOR_ID,
        'key': EXT_TEMP_KEY,
        'hits': hits,
        'mock_raw': mock_raw,
        'mock_raw_sources': mock_sources,
        'mock_raw_conflict': mock_raw_conflict,
        'mock_marker_tenths': marker_tenths,
        'mock_encoding_ok': marker_encoding_ok,
        'expected_tenths': expected,
        'expected_display_c': format_tenths(expected),
        'pcl_write_rc': pcl_write_rc,
        'pcl_read_hex': pcl_hex,
        'fixture_seeded': fixture_seeded,
        'availability': availability,
        'availability_ok': availability_ok,
        'group_available': group_available,
        'tenths': tenths,
        'observed_tenths': observed,
        'value_ok': value_ok,
        'formatted_c': formatted,
        'display_ok': display_ok,
        'status': status,
        # Explicit separation kept for the board: G3 proves visible stock
        # TEXT; only a full mock chain proves mock-SENSOR attribution, and a
        # direct shared-memory write is its own, never-promoted category.
        'attribution': ('shared-memory-standin' if hit('shm_standin')
                        else 'mock-sensor' if status == 'data-path-ok'
                        else 'none'),
        'accepted': status == 'data-path-ok',
    }


def read_text(path):
    try:
        return path.read_text(errors='replace')
    except OSError as exc:
        print(f'cannot read {path}: {exc}', file=sys.stderr)
        return ''


def print_report(console, result):
    lines = console.read_text(errors='replace').splitlines()
    print(f'== {console}  ({len(lines)} lines)')
    print('\n-- chain (first occurrence each)')
    for label, _pattern, _groups in CHAIN:
        entry = result['hits'][label]
        first = entry['first']
        if first:
            text = lines[first - 1].strip()
            print(f'{first:>7}  {label:<20} {text[:110]}')
        else:
            print(f'{"-":>7}  {label:<20} (absent)')

    print('\n-- verdict')
    fixture = 'seeded' if result['fixture_seeded'] else 'missing'
    print(f'fixture            {fixture} (key {result["key"]})')
    if result['fixture_seeded']:
        print(f'  PCL write rc={result["pcl_write_rc"]} '
              f'read hex={result["pcl_read_hex"]}')
    avail = result['availability']
    rendered = ' '.join(f'{k}={v}' for k, v in avail.items()) or '(none)'
    print(f'availability       {rendered} -> '
          f'{"2 (available)" if result["availability_ok"] and result["group_available"] else "NOT proven available"}')
    print(f'sensor             id={result["sensor_id"]} raw={result["mock_raw"]} '
          f'expected_tenths={result["expected_tenths"]} '
          f'expected_display={result["expected_display_c"]} C')
    tenths = result['tenths']
    rendered = ' '.join(f'{k}={v}' for k, v in tenths.items()) or '(none)'
    print(f'observed tenths    {rendered}')
    print(f'group formatting   {result["formatted_c"]} C '
          f'({"matches" if result["display_ok"] else "not proven"})')
    print(f'status             {result["status"]}')
    print(f'attribution        {result["attribution"]} '
          f'(a direct shared-memory write is never mock-sensor attribution)')


def main():
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('run_dir', type=Path)
    ap.add_argument('--check', action='store_true',
                    help='exit 0 only for the complete, self-consistent data path')
    ap.add_argument('--json', action='store_true', help='machine-readable result')
    args = ap.parse_args()
    console = args.run_dir / 'console.log'
    if not console.is_file():
        ap.error(f'{console} does not exist')
    result = analyse(read_text(console))
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print_report(console, result)
    if args.check:
        return 0 if result['accepted'] else 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
