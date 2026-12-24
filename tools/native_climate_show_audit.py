#!/usr/bin/env python3
"""Offline audit of a native Climate witness console log.

Answers, from the guest console only (no QEMU): was the Climate screen
requested and shown, did it gain foreground focus, were PCL/RCT reads for
ovip-sys-veh-climate denied, and which units failed.  It proves log facts only;
it never claims a rendered frame (see summary.json / PNG for that). Repeated
DLT snapshots can duplicate events; matches are not correlated to a tap and
counts are occurrences in the log, not distinct requests or reads.
"""
import json
import re
import sys

SHOW = re.compile(r'requestShow\(\s*(CLIMATE_\w+\.qml)\s+opaqueRegions.*?bottomRight: QPoint\( x: (-?\d+) , y: (-?\d+)')
RESULT = re.compile(r'requestShow\(result= (\w+) \)\] for screen:\s+(CLIMATE_\w+\.qml)')
FOCUS = re.compile(r'sgnFocusChanged\(context= (\w+) , focus= (TRUE|FALSE) \)\] Found Screen:\s+(CLIMATE_\w+\.qml)')
FG = re.compile(r'\b(CLIMATE_\w+\.qml) TRUE FALSE FG\b')
RCT = re.compile(r'Not RCT available for application ovip-sys-veh-climate')
FAILED = re.compile(r'NAC_FULLOS_FAILED unit=(\S+)')
CRASH = re.compile(r'Exception: Crash in (\w+)<(\d+)>.*signal (\d+)')
OWNER = re.compile(r'NAC_HOME_OWNER .*name=(com\.ovip\.hmi\.Climate\w*) rc=\d+\s+boolean (true|false)')


def audit(text):
    shows, results, focus, fg = [], [], [], set()
    rct = 0
    failed, crashes, owners = [], [], {}
    for line in text.splitlines():
        if m := SHOW.search(line):
            shows.append({'screen': m.group(1), 'region_br': [int(m.group(2)), int(m.group(3))]})
        if m := RESULT.search(line):
            results.append({'screen': m.group(2), 'result': m.group(1)})
        if m := FOCUS.search(line):
            focus.append({'context': m.group(1), 'focus': m.group(2) == 'TRUE', 'screen': m.group(3)})
        if m := FG.search(line):
            fg.add(m.group(1))
        if RCT.search(line):
            rct += 1
        if m := FAILED.search(line):
            if m.group(1) not in failed:
                failed.append(m.group(1))
        if m := CRASH.search(line):
            crashes.append({'process': m.group(1), 'pid': int(m.group(2)), 'signal': int(m.group(3))})
        if m := OWNER.search(line):
            owners[m.group(1)] = m.group(2) == 'true'
    return {
        'climate_show_requested': bool(shows),
        'climate_shows': shows,
        'climate_show_results': results,
        'climate_focus_events': focus,
        'climate_fg_screens': sorted(fg),
        'climate_rct_denied_reads': rct,
        'failed_units': failed,
        'crashes': crashes,
        'climate_bus_owners': owners,
        'proves_rendered_frame': False,
    }


def main(argv):
    if len(argv) != 2:
        print('usage: native_climate_show_audit.py console.log', file=sys.stderr)
        return 2
    with open(argv[1], errors='replace') as fh:
        print(json.dumps(audit(fh.read()), indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
