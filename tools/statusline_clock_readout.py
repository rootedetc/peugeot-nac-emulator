#!/usr/bin/env python3
"""Read the layout26 clock/status ordering evidence out of a stock-lane run.

Answers the two questions the run exists for, from console.log alone, in the
order the plan asks for (evidence/statusline-b4-layout26-clockframe/COMMAND.md):

  1. ordering - was the DateTimeService client already alive when TimeGroup
     reconnected (`NAC_RT_TIMEGROUP_PROBE step=reconnect_entry`)?
  2. sender   - did the packed BSI clock frame make CarInfo emit
     DateTimeStatusUpdated, and did it reach TimeGroup?

Read-only: opens the files, prints markers, never writes into evidence/.
"""
import argparse
import re
import sys
from pathlib import Path

# (label, compiled needle) in causal order: sensor plane -> CarInfo -> QSF
# client -> group plugin -> QML visibility.
CHAIN = [
    ('mock_bsi_frame',   r'NAC_MOCK_BSI_CLOCK'),
    ('carinfo_register', r'NAC_MOCK_VEHICLE_REGISTER'),
    ('bsi_datetime',     r'CarInfo - setDateTime, BSI info:'),
    ('proc_bsi_dt',      r'SensorProxy: processBsiDateTime with values:'),
    ('proc_bsi_status',  r'SensorProxy: processBsiDateTimeStatus updates'),
    ('sig_valid',        r'-->SIG_ID_.*HORLOGE_REP value is valid'),
    ('dt_status_changed', r'-->DateTime status changed: old='),
    ('emit_status',      r'CarInfo: emit signal DateTimeStatusUpdated:'),
    ('emit_status_err',  r'CarInfo: error emit signal DateTimeStatusUpdated'),
    ('cari_complete',    r'CarInfo - completeDateTimeSettings with values:'),
    ('clock_set',        r'NAC_MOCK_STATUSLINE_CLOCK_SET'),
    ('qsf_sync',         r'DateTimeClient: start synchronizing with CARINFO'),
    ('qsf_display_type', r'DateTimeService: onDisplayTypeUpdated with value:'),
    ('qsf_status',       r'DateTimeService: onDateTimeStatusUpdated with value:'),
    ('tg_status_slot',   r'void TimeGroup::sltDateTimeStatusUpdated'),
    ('tg_system_time',   r'void TimeGroup::sltSystemTimeChanged'),
    ('tg_display_type',  r'void TimeGroup::sltDisplayTypeUpdated'),
]

PROBE = ('reconnect_entry', 'reconnect_exit', 'getinterface', 'availability_signal',
         'status_updated_entry', 'status_updated_exit')


def read_text(path: Path) -> str:
    try:
        return path.read_text(errors='replace')
    except OSError as exc:
        print(f'cannot read {path}: {exc}', file=sys.stderr)
        return ''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('run_dir', type=Path)
    args = ap.parse_args()
    console = args.run_dir / 'console.log'
    if not console.is_file():
        ap.error(f'{console} does not exist')
    text = read_text(console)
    lines = text.splitlines()

    print(f'== {console}  ({len(lines)} lines)')

    def first(needle):
        pat = re.compile(needle)
        for i, line in enumerate(lines, 1):
            if pat.search(line):
                return i, line.strip()
        return None, None

    print('\n-- chain (first occurrence each)')
    hits = {}
    for label, needle in CHAIN:
        n, line = first(needle)
        hits[label] = n
        if n:
            print(f'{n:>7}  {label:<18} {line[:110]}')
        else:
            print(f'{"-":>7}  {label:<18} (absent)')

    print('\n-- TimeGroup probe')
    seen = {}
    for i, line in enumerate(lines, 1):
        if 'NAC_RT_TIMEGROUP_PROBE' not in line:
            continue
        seen[i] = line.strip()
        print(f'{i:>7}  {line.strip()[:118]}')
    if not seen:
        print('(no probe lines: NAC_RT_TIMEGROUP_PROBE did not reach the HMI unit)')

    print('\n-- B3 sensor/push markers')
    for needle, label in (
            (r'NAC_MOCK_CLOCK_STATUS_PULSE', 'status_pulse'),
            (r'NAC_MOCK_VEHICLE_ECHO_FIRE', 'echo_fire'),
            (r'NAC_MOCK_VEHICLE_SEND .*id=73[4-9]', 'send_clock'),
            (r'NAC_MOCK_STATUSLINE_DATETIME_STATUS value=', 'carinfo_status')):
        hits2 = [(i, l.strip()) for i, l in enumerate(lines, 1) if re.search(needle, l)]
        if not hits2:
            print(f'miss {label}')
            continue
        print(f'hit  {label} (first {min(len(hits2), 4)} of {len(hits2)})')
        for i, l in hits2[:4]:
            print(f'{i:>7}  {l[:118]}')

    # Q1: ordering. Is any DateTimeService instance traffic before the first
    # reconnect entry?
    recon = first(r'NAC_RT_TIMEGROUP_PROBE step=reconnect_entry')[0]
    client = hits.get('qsf_display_type') or hits.get('qsf_sync')
    print('\n-- Q1 ordering')
    if recon and client:
        verdict = 'client-before-reconnect' if client < recon else 'client-AFTER-reconnect'
        print(f'reconnect_entry line {recon}, first DateTimeService client traffic line '
              f'{client} -> {verdict}')
    elif recon and not client:
        print(f'reconnect_entry line {recon}, but NO DateTimeService client traffic at all '
              '-> the client was never constructed in this run')
    else:
        print('cannot answer: reconnect entry never seen')

    # Q2: sender.
    print('\n-- Q2 sender')
    for label in ('bsi_datetime', 'proc_bsi_dt', 'proc_bsi_status', 'sig_valid',
                  'dt_status_changed', 'emit_status', 'emit_status_err',
                  'qsf_status', 'tg_status_slot'):
        n = hits.get(label)
        print(f'{"hit " if n else "miss"} {label:<18} {f"line {n}" if n else ""}')

    st = first(r'NAC_RT_TIMEGROUP_PROBE step=status_updated_entry')[0]
    print(f'\nstep=status_updated_entry          {"line %d" % st if st else "ABSENT (acceptance fails)"}')
    for m in re.finditer(r'NAC_RT_TIMEGROUP_PROBE step=(?:reconnect_exit|status_updated_exit) '
                         r'self=0x[0-9a-f]+ avail=(\d+) valid=(\d+)', text):
        print(f'  exit marker avail={m.group(1)} valid={m.group(2)}')

    print('\n-- status line groups')
    grp = [l.strip() for l in lines if 'NAC_RT_GROUP ' in l and 'side=RW' in l]
    for l in grp[:6]:
        print('  ' + l[:150])
    if not grp:
        print('  (no RW NAC_RT_GROUP lines)')

    cap = args.run_dir / 'statusbar-capture.json'
    if cap.is_file():
        print('\n-- capture verdict')
        print('  ' + read_text(cap).strip().replace('\n', ' ')[:400])
    frames = sorted(p.name for p in args.run_dir.glob('frame-*.png'))
    print(f'\nframes: {frames if frames else "(none)"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
