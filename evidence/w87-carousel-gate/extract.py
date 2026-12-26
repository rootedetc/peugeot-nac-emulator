#!/usr/bin/env python3
"""Sanitized extraction of W84 factorial retained DLT rows (W87 analysis).

Reads local raw run dirs (witness/console.log) and emits timeline.csv +
summary.json next to this script. Raw dirs are not committed; paths are the
ones recorded in evidence/w84-factorial-2026-12-15/summary.json. Tids and
client-id counters are normalized; messages truncated to 150 chars.
"""
import csv
import json
import os
import re
import sys

ARMS = {
    'a0': '/tmp/w84fact-a0.tkZNOq',
    'a1': '/tmp/w84fact-a1.RwXk8R',
    'a2': '/tmp/w84fact-a2.FCpb4L',
    'a3': '/tmp/w84fact-a3.PuZHdJ',
    'a0b': '/tmp/w84fact-a0b.u20HrO',
}
PAT = re.compile(r'NAC_HOME_DLT (input|state|panel|screen|show) (\d+) .*? (\d{6}) '
                 r'\d+ ECU1 (\w+) (\w+) log \w+ V 1 \[ (.*)')
SEARCHED = ['applicationStarted', 'applicationPaused', 'onEnterUserOnState',
            'onEnterVisualOffState', 'UserOn', 'triggerCachedKey',
            'processInputEvent', 'loadingPanelWasHidden', 'closeLoadingPanel',
            'sgnInputCommand', 'notifyShowMainScreen', 'fallbackLUC',
            'sltLucTimedOut', 'unsuported hmi command', 'requestShow',
            'HMI_2115', 'MenuPopup_GeneralMenuLogic']


def sanitize(msg):
    msg = re.sub(r'tid: 0x[0-9a-f]+', 'tid:0x…', msg)
    msg = re.sub(r'/media/datastore/ui/HMIApplications/[^ ]*?/([^/ ]+\.qml)',
                 r'<qml>/\1', msg)
    msg = re.sub(r'HMI InternalApp-\d+-\d+', 'HMI InternalApp-#-#', msg)
    msg = re.sub(r'\[\s*-\d+-\d+\s*', '[#-#', msg)
    return re.sub(r'\s+', ' ', msg).strip()[:150]


def main():
    out = os.path.dirname(os.path.abspath(__file__))
    rows, summary = [], {'arms': {}, 'vehicle_tested': False,
                         'installable': False, 'installability_verified': False,
                         'source': 'Local raw W84 factorial run dirs '
                                   '(evidence/w84-factorial-2026-12-15/'
                                   'summary.json); sanitized extraction.'}
    for name, root in ARMS.items():
        with open(os.path.join(root, 'witness/console.log'),
                  errors='ignore') as fh:
            lines = fh.read().splitlines()
        txt = '\n'.join(lines)
        clock = re.search(r'NAC_HOME_DLT_CLOCK mode=(\w+) before=([\d.]+) '
                          r'after=([\d.]+)', txt)
        end = re.search(r'NAC_HOME_DLT_END decoder_rc=0 matches=(\d+) '
                        r'shown=(\d+) overflow=(\d+)', txt)
        win = (int(float(clock.group(2)) * 10000),
               int(float(clock.group(3)) * 10000) + 100000) if clock else (0, 0)
        kinds = {}
        for line in lines:
            m = PAT.match(line)
            if not m:
                continue
            kind, _rec, tick, app, ctx, msg = m.groups()
            tick = int(tick)
            kinds.setdefault(kind, []).append(tick)
            rows.append({'arm': name, 'tick': tick, 'kind': kind, 'app': app,
                         'ctx': ctx, 'in_window': int(win[0] <= tick <= win[1]),
                         'msg': sanitize(msg)})
        seqs = re.findall(r"body=\(<\('-\d+-\d+',\)>, <\(32, 0, uint32 178\)>, "
                          r"<\(uint32 5, true, uint32 (\d+)\)>\)", txt)
        summary['arms'][name] = {
            'window_ticks': list(win),
            'clock_mode': clock.group(1) if clock else None,
            'matches_shown_overflow': [int(end.group(i)) for i in (1, 2, 3)]
            if end else None,
            'retained_by_kind': {k: {'total': len(v), 'in_window': sum(
                1 for t in v if win[0] <= t <= win[1])}
                for k, v in kinds.items()},
            'bus_signal_seqs': [int(s) for s in seqs],
            'full_console_counts': {s: txt.count(s) for s in SEARCHED},
        }
    rows.sort(key=lambda r: (r['arm'], r['tick']))
    with open(os.path.join(out, 'timeline.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['arm', 'tick', 'kind', 'app', 'ctx', 'in_window', 'msg'])
        for r in rows:
            w.writerow([r['arm'], r['tick'], r['kind'], r['app'], r['ctx'],
                        r['in_window'], r['msg']])
    with open(os.path.join(out, 'summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=1)
    print(f'wrote {len(rows)} rows to {out}')


if __name__ == '__main__':
    sys.exit(main())
