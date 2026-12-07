#!/usr/bin/env python3
"""Read-only diagnosis of an ext-temp run console: was the R-a knob armed, did it
fire, and where did master ownership stop?

This exists because run7/run8 (2026-12-07) answered a question nobody asked: the
console showed `NAC_MASTER_START_FAILED` and the run was read as "the knobs did
not help", when in fact the knob never reached the mock helper at all (no
`NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED` line, which the shim prints in its
constructor *before* every guard). The three questions are separable and this
tool keeps them separate:

  0. plumbing  -- did the knob reach the helper?  (ARMED / *_INVALID)
  A. ownership -- exactly one NAC_MASTER_START attempt=1 then owned=1?
  D. flap      -- did the flap fire, and is its line AFTER the owned=1 verdict?
  C. register  -- a registerFor-bearing post-start connection with 405?

Verdicts are a fixed vocabulary; `inert` is deliberately first-class. Nothing
here can claim a pass: this tool reads logs, it does not produce them.

Usage:
  python3 tools/exttemp_run_diagnosis.py /tmp/exttemp-run8
  python3 tools/exttemp_run_diagnosis.py /tmp/exttemp-run8 --json
  python3 tools/exttemp_run_diagnosis.py /tmp/exttemp-run8 --check   # exit 0 only
                                                                   # on a decision
No QEMU, no firmware access, no writes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Console names the witness lane writes, richest first.
CONSOLE_CANDIDATES = (
    'console-final-end.log',
    'console.log',
    'console-final.log',
    'console-no-master-end.log',
    'console-no-master.log',
)

KNOB_ARMED = 'NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED'
KNOB_INVALID = 'NAC_MOCK_VEHICLE_SENSOR_RENAME_INVALID'
RELISTEN_ARMED = 'NAC_MOCK_VEHICLE_PEER_RELISTEN_ARMED'
RELISTEN_INVALID = 'NAC_MOCK_VEHICLE_PEER_RELISTEN_INVALID'

MASTER_START = 'NAC_MASTER_START attempt=1'
MASTER_OWNED = 'NAC_MASTER_WAIT owned=1'
MASTER_OWNED_ZERO = 'NAC_MASTER_WAIT owned=0'
MASTER_FAILED = 'NAC_MASTER_START_FAILED'

RENAME_BEGIN = 'NAC_MOCK_VEHICLE_RENAME_BEGIN'
RENAME_OK = re.compile(r'NAC_MOCK_VEHICLE_RENAME rc=1\b.*once=1.*after_master=1')

FIXTURE_MARKERS = (
    'NAC_PCL_SEED_INIT',
    'NAC_PCL_SEED_READ',
    'NAC_EXT_TEMP_AVAIL_SEED',
)

# What the shipped master's registration line looks like behind a peer conn.
REGISTER_TOTAL = re.compile(r'NAC_MOCK_VEHICLE_REGISTER\b.*\btotal=\d+\b.*\bids=([\d,]+)')
PEER_CONNECT = 'NAC_MOCK_VEHICLE_PEER_CONNECT'
PEER_CALL = re.compile(r'NAC_MOCK_VEHICLE_CALL conn=peer\b.*member=(\w+)')
PEER_LISTEN_FAIL = 'NAC_MOCK_VEHICLE_PEER_LISTEN_FAIL'
PEER_RELISTEN = 'NAC_MOCK_VEHICLE_PEER_RELISTEN'


def find_console(run_dir: Path) -> Path:
    for name in CONSOLE_CANDIDATES:
        p = run_dir / name
        if p.is_file():
            return p
    raise SystemExit(f'no console found in {run_dir} (looked for {", ".join(CONSOLE_CANDIDATES)})')


def read_lines(path: Path) -> list[str]:
    """Console lines, NUL-stripped. The guest UART interleaves NULs and CRs."""
    data = path.read_bytes().replace(b'\x00', b'')
    return [ln.rstrip('\r') for ln in data.decode('utf8', 'replace').splitlines()]


def first_line_no(lines: list[str], needle: str) -> int | None:
    for i, ln in enumerate(lines, 1):
        if needle in ln:
            return i
    return None


def any_line_no(lines: list[str], pattern: re.Pattern) -> int | None:
    for i, ln in enumerate(lines, 1):
        if pattern.search(ln):
            return i
    return None


def analyse(lines: list[str], knob_requested: bool = False) -> dict:
    """Return the decision record. Pure function of the console lines.

    `knob_requested` = the run *intended* to arm the R-a knob (the caller passed
    NAC_MOCK_VEHICLE_SENSOR_RENAME=1). It cannot be inferred from the console
    alone: the guest boot line shows the value, but that line is exactly what
    run7/8 proved does not reach the helper. Callers who know the intended
    config should say so.
    """
    armed_at = first_line_no(lines, KNOB_ARMED)
    invalid_at = first_line_no(lines, KNOB_INVALID)
    relisten_armed_at = first_line_no(lines, RELISTEN_ARMED)
    relisten_invalid_at = first_line_no(lines, RELISTEN_INVALID)

    start_at = first_line_no(lines, MASTER_START)
    owned_at = first_line_no(lines, MASTER_OWNED)
    owned_zero_at = first_line_no(lines, MASTER_OWNED_ZERO)
    failed_at = first_line_no(lines, MASTER_FAILED)

    rename_begin_at = first_line_no(lines, RENAME_BEGIN)
    rename_ok_at = any_line_no(lines, RENAME_OK)

    fixture = {m: first_line_no(lines, m) for m in FIXTURE_MARKERS}

    # Registration: a registerFor-bearing peer connection after the master start
    # whose cumulative ids= contains 405. Scan only lines after the start.
    register_at = None
    register_ids: list[int] = []
    peer_calls_after_start: list[str] = []
    if start_at is not None:
        seen_peer_conn = False
        for ln in lines[start_at:]:
            if PEER_CONNECT in ln:
                seen_peer_conn = True
            m = PEER_CALL.search(ln)
            if m and seen_peer_conn:
                peer_calls_after_start.append(m.group(1))
            r = REGISTER_TOTAL.search(ln)
            if r and seen_peer_conn and register_at is None:
                ids = [int(x) for x in r.group(1).split(',') if x.strip().isdigit()]
                if 405 in ids:
                    register_at = first_line_no(lines, ln)
                    register_ids = ids

    list_fail_at = first_line_no(lines, PEER_LISTEN_FAIL)
    relisten_at = first_line_no(lines, PEER_RELISTEN)
    if relisten_at is not None and RELISTEN_ARMED not in lines[relisten_at - 1]:
        relisten_at = None  # ARMED is a different marker; keep only real events

    # ---- question 0: plumbing ------------------------------------------------
    if armed_at is not None:
        plumbing = 'armed'
    elif invalid_at is not None:
        plumbing = 'invalid_value'
    else:
        plumbing = 'never_reached_helper'

    # ---- question A: ownership ----------------------------------------------
    if owned_at is not None and failed_at is None:
        ownership = 'owned'
    elif failed_at is not None or owned_zero_at is not None:
        ownership = 'stalled'
    else:
        ownership = 'unknown'

    # ---- question D: did the flap fire, and after the master? ----------------
    if rename_ok_at is None:
        if rename_begin_at is not None:
            flap = 'attempted'
        elif plumbing != 'armed':
            flap = 'not_armed'
        else:
            flap = 'no_flap_logged'
    elif owned_at is not None and rename_ok_at > owned_at:
        flap = 'fired_after_master'
    elif owned_at is not None:
        flap = 'fired_before_master'
    else:
        flap = 'fired_without_owned'

    # ---- question C: registration -------------------------------------------
    if register_at is not None and 405 in register_ids:
        registration = 'registered_405'
    elif 'registerFor' in peer_calls_after_start:
        registration = 'registerfor_without_405'
    elif peer_calls_after_start:
        registration = 'handshake_only'   # e.g. getDrivingState only -> rejected
    else:
        registration = 'none'

    verdict = decide(plumbing=plumbing, ownership=ownership, flap=flap,
                     registration=registration, list_fail=list_fail_at is not None,
                     relisten=relisten_at, knob_requested=knob_requested)

    return {
        'plumbing': plumbing,
        'knob_requested': knob_requested,
        'master_ownership': ownership,
        'flap': flap,
        'registration': registration,
        'verdict': verdict,
        'lines': {
            'armed': armed_at,
            'knob_invalid': invalid_at,
            'relisten_armed': relisten_armed_at,
            'relisten_invalid': relisten_invalid_at,
            'master_start_attempt1': start_at,
            'master_owned': owned_at,
            'master_owned_zero': owned_zero_at,
            'master_start_failed': failed_at,
            'rename_begin': rename_begin_at,
            'rename_ok': rename_ok_at,
            'register_405': register_at,
            'peer_listen_fail': list_fail_at,
            'peer_relisten': relisten_at,
        },
        'fixture_lines': fixture,
        'fixture_before_master': (
            None if start_at is None
            else all(v is not None and v < start_at for v in fixture.values())
        ),
        'peer_calls_after_start': sorted(set(peer_calls_after_start)),
        'register_ids_405': register_ids,
    }


def decide(*, plumbing: str, ownership: str, flap: str, registration: str,
           list_fail: bool, relisten: int | None,
           knob_requested: bool = False) -> str:
    """The verdict table of notes/exttemp-run9-2026-12-07.md §7, as code.

    `inert` is the load-bearing outcome: a run whose knob never reached the
    helper says nothing about R-a or R-b, however it ended. `knob_requested`
    separates the two readings of "no ARMED line": the intended control (no knob
    passed, run6 / variant A) versus a run that meant to arm it and lost the
    variable in the helper launch (run7/run8 -- a plumbing bug, not a result).
    """
    if plumbing == 'invalid_value':
        return 'inert_invalid_value'
    # A stall is the primary reading: the knobs are provably downstream of
    # ownership (notes/exttemp-run9-2026-12-07.md §2.2), so a stalled lane is a
    # B8 no-claim whatever the plumbing says. The plumbing field still reports
    # the inert-ness separately.
    if ownership == 'stalled':
        return 'b8_master_stall'
    if ownership != 'owned':
        return 'inconclusive_no_master_verdict'
    # Only meaningful once the master is known to own the name.
    armed_run = plumbing == 'armed'
    if armed_run and flap in ('not_armed', 'attempted', 'no_flap_logged'):
        return 'ra_not_tested'            # armed, owned, but the flap did not run
    if flap == 'fired_after_master' and armed_run:
        if registration == 'registered_405':
            return 'ra_confirmed'
        if registration == 'registerfor_without_405':
            return 'registered_but_wrong_ids'
        return 'rb_live' if not list_fail else 'rb_live_listen_fail'
    # A run that never armed the knob is the control: it can still tell us about
    # the sensor plane, but nothing about R-a/R-b.
    if not armed_run and flap == 'not_armed':
        if registration == 'registerfor_without_405':
            return 'registered_but_wrong_ids'
        if knob_requested:
            return 'inert_knob_lost_plumbing'
        return 'control_no_knob'
    if flap == 'fired_before_master':
        return 'flap_ordering_anomaly'
    if relisten is not None and registration != 'registered_405':
        return 'relisten_no_register'
    return 'inconclusive'


def render(rec: dict, console: Path) -> str:
    out = [f'console: {console}', '']
    out.append('question 0 (plumbing):      ' + rec['plumbing'])
    out.append('question A (ownership):     ' + rec['master_ownership'])
    out.append('question D (R-a flap):      ' + rec['flap'])
    out.append('question C (registration):  ' + rec['registration'])
    out.append('')
    out.append('VERDICT: ' + rec['verdict'])
    out.append('')
    for k, v in rec['lines'].items():
        out.append(f'  {k:26s} line={v if v is not None else "-"}')
    fx = rec['fixture_lines']
    out.append('  fixture_before_master      ' + str(rec['fixture_before_master']))
    for k, v in fx.items():
        out.append(f'    {k:26s} line={v if v is not None else "-"}')
    if rec['peer_calls_after_start']:
        out.append('  peer calls after start:    ' + ', '.join(rec['peer_calls_after_start']))
    return '\n'.join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('run_dir', type=Path, help='run directory (or a console file)')
    ap.add_argument('--console', type=Path, default=None, help='explicit console path')
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    ap.add_argument('--check', action='store_true',
                    help='exit 0 only on a decided (non-inconclusive) verdict')
    ap.add_argument('--knob-requested', action='store_true',
                    help='the run meant to arm NAC_MOCK_VEHICLE_SENSOR_RENAME=1 '
                         '(turns a missing ARMED line into a plumbing bug, not a control)')
    args = ap.parse_args(argv)

    run_dir = args.run_dir
    if run_dir.is_file():
        console = run_dir
    else:
        console = args.console or find_console(run_dir)

    rec = analyse(read_lines(console), knob_requested=args.knob_requested)
    rec['console'] = str(console)

    if args.json:
        print(json.dumps(rec, indent=2, sort_keys=True))
    else:
        print(render(rec, console))

    if not args.check:
        return 0
    undecided = {'inconclusive', 'inconclusive_no_master_verdict'}
    return 0 if rec['verdict'] not in undecided else 1


if __name__ == '__main__':
    sys.exit(main())
