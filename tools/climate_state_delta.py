#!/usr/bin/env python3
"""Climate control state-delta observation (offline parser, no QEMU).

The G4 interactive-control question has two halves: does a real click reach
the shipped ClimateApplication (delivery, attested by the app's own log in
tools/climate_witness.py) and does the click move real state through the real
service path. For the second half the only host-visible record is the mock
sensor server's own marker: every `setSignals` write a client makes through
com.contiautomotive.sensor.ISensorServer is stored by libNacMockVehicle.so
(emulator-rt/guest-src/nac_mock_vehicle.c, store_signal_list) and logged as

    NAC_MOCK_VEHICLE_SET call=<n> n=<written> total=<stored ids>

`total` is the mock's stored-write table size (g_nset), monotonic within a
run, so the delta of `total` across a control click window measures whether
NEW state writes went through the real sensor interface while the click was
delivered. The climate app is one of several clients, so a positive delta is
an OBSERVATION of writes in the window, never proof the click caused them,
and never a control-state claim (the witness verdict keeps state=no-claim).

Fail-closed rules:
  * the marker is rate-limited in the helper (first 5 calls, then every
    50th, or every call in verbose mode), so an absent marker means
    UNOBSERVED, never "no writes";
  * the guest console is cumulative, so the window's markers are the ones
    the after-text adds to the before-text prefix; a window that adds no
    marker is `no_post_click_marker`;
  * an after-text whose marker list does not extend the before-text list
    means the console was truncated/rotated: `console_rotated`, void;
  * `total` going DOWN is impossible within one helper lifetime (the table
    only grows); a negative delta is reported as `table_reset`, which means
    the helper restarted mid-run and the comparison is void.

Usage (offline):
  python3 tools/climate_state_delta.py --before a.log --after b.log
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SET_RE = re.compile(
    r'^NAC_MOCK_VEHICLE_SET call=(?P<call>\d+) n=(?P<n>\d+) '
    r'total=(?P<total>\d+)\s*$', re.M)


def set_markers(text):
    """All NAC_MOCK_VEHICLE_SET markers in order: [(call, written, total)]."""
    out = []
    for m in SET_RE.finditer(text or ''):
        out.append((int(m.group('call')), int(m.group('n')),
                    int(m.group('total'))))
    return out


def snapshot(text):
    """One console text -> the newest marker facts, or Nones when unobserved.

    `call` is the helper's own setSignals call counter (monotonic, but the
    console only carries the rate-limited subset), `total` is the stored-id
    table size at the newest logged call.
    """
    marks = set_markers(text)
    if not marks:
        return {'markers': 0, 'call': None, 'written': None, 'total': None}
    call, written, total = marks[-1]
    return {'markers': len(marks), 'call': call, 'written': written,
            'total': total}


def observe_delta(before_text, after_text):
    """Compare the setSignals write table across a control-click window.

    `before_text` is the console up to (not including) the click, `after_text`
    the console after the click window closed. The guest console is cumulative
    (it only grows), so the after-text marker list normally STARTS WITH the
    before-text list; the markers after that prefix are the ones logged inside
    the click window. The result is an observation record; `status` is one of:
      unobserved            no SET marker on either side
      no_pre_click_baseline only post-click markers exist
      no_post_click_marker  markers exist but none was logged inside the window
      console_rotated       the after list does not extend the before list
                            (truncated/rotated console; comparison is void)
      table_reset           total decreased (helper restarted; void comparison)
      no_new_stores         new markers in the window, total unchanged
      write_delta_observed  new markers in the window, total grew
    """
    b_marks = set_markers(before_text)
    a_marks = set_markers(after_text)
    b = snapshot(before_text)
    a = snapshot(after_text)
    out = {'status': 'unobserved',
           'markers_before': len(b_marks), 'markers_after': len(a_marks),
           'call_before': b['call'], 'call_after': a['call'],
           'total_before': b['total'], 'total_after': a['total'],
           'stores_delta': None, 'calls_delta': None}
    if not b_marks and not a_marks:
        return out
    if not b_marks:
        out['status'] = 'no_pre_click_baseline'
        return out
    if a_marks == b_marks:
        out['status'] = 'no_post_click_marker'
        return out
    if a_marks[:len(b_marks)] != b_marks:
        out['status'] = 'console_rotated'
        return out
    out['stores_delta'] = a['total'] - b['total']
    if b['call'] is not None and a['call'] is not None:
        out['calls_delta'] = a['call'] - b['call']
    if out['stores_delta'] < 0:
        out['status'] = 'table_reset'
    elif out['stores_delta'] > 0:
        out['status'] = 'write_delta_observed'
    else:
        out['status'] = 'no_new_stores'
    return out


VALUE_RE = re.compile(
    r'^NAC_MOCK_VALUE_CHANGE pid=(\d+) call=(\d+) id=(\d+) '
    r'old=(-?\d+) new=(-?\d+)\r?$', re.M)
OWNER_RE = re.compile(
    r'^NAC_TILE_CLIMATE_OWNER_PID name=com\.ovip\.hmi\.ClimateService'
    r'[ \t]+uint32[ \t]+(\d+)\r?$', re.M)


def climate_value_changes(before, after):
    """Report scalar changes from the known peer only, never infer causality."""
    owners = set(OWNER_RE.findall(before))
    if (not before or not after.startswith(before) or not before.endswith('\n')
            or len(owners) != 1 or owners != set(OWNER_RE.findall(after))):
        return []
    pid = int(owners.pop())
    baseline = snapshot(before)['call']
    if (not pid or not baseline or
            observe_delta(before, after)['status'] in ('table_reset', 'console_rotated')):
        return []
    tail = after[len(before):]
    calls = [call for call, _, _ in set_markers(tail)]
    if any(b <= a for a, b in zip([baseline] + calls, calls)):
        return []
    result = []
    last = baseline
    for match in VALUE_RE.finditer(tail):
        peer, call, signal, old, new = map(int, match.groups())
        if call <= baseline or call < last:
            return []
        last = call
        if peer == pid and old != new:
            result.append((peer, call, signal, old, new))
    return result


def value_lines(before, after, tag):
    return [f'CLIMATE CONTROL_VALUE_CHANGE tag={tag} pid={pid} call={call} '
            f'id={signal} old={old} new={new} claim=none'
            for pid, call, signal, old, new in climate_value_changes(before, after)]


def format_lines(obs, tag='control'):
    """The evidence-file/console lines for one observation record."""
    def v(key):
        value = obs.get(key)
        return '-' if value is None else str(value)
    return [
        'CLIMATE CONTROL_STATE_DELTA tag=%s status=%s '
        'markers_before=%s markers_after=%s call_before=%s call_after=%s '
        'total_before=%s total_after=%s stores_delta=%s calls_delta=%s' % (
            tag, obs.get('status') or 'unobserved',
            v('markers_before'), v('markers_after'),
            v('call_before'), v('call_after'),
            v('total_before'), v('total_after'),
            v('stores_delta'), v('calls_delta')),
        'CLIMATE CONTROL_STATE_DELTA_NOTE tag=%s '
        'observation=setSignals-writes-through-com.contiautomotive.sensor '
        'claim=none state=no-claim '
        'rate_limit=first-5-then-every-50th-unless-verbose' % tag,
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--before', required=True, help='pre-click console log')
    ap.add_argument('--after', required=True, help='post-click console log')
    ap.add_argument('--tag', default='control')
    a = ap.parse_args(argv)
    before = Path(a.before).read_text(errors='replace')
    after = Path(a.after).read_text(errors='replace')
    obs = observe_delta(before, after)
    for line in format_lines(obs, a.tag) + value_lines(before, after, a.tag):
        print(line)
    # Void comparisons (helper restart / rotated console) exit non-zero; every
    # other status is a recorded observation, not a pass/fail verdict.
    return 1 if obs['status'] in ('table_reset', 'console_rotated') else 0


if __name__ == '__main__':
    sys.exit(main())
