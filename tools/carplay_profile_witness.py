#!/usr/bin/env python3
"""Read a stock-lane console.log and give the CarPlay display-profile verdict.

Lane T-CARPLAY-7/8. Pure host-side parser: no QEMU, no guest, no phone.

Why this exists: the emulated UART wraps at ~80 columns, so the shim's own
`NAC_CARPLAY_PROFILE_APPLIED ...` line (which carries the geometry plus the
original stock values) is unreadable when it appears in `console.log`. The
stock lane therefore prints short, one-per-line markers after the CarPlay
block (emulator-rt/guest/stock-overlay/report.sh):

    NAC_FULLOS_CARPLAY_PROFILE profile=full preload=...
    NAC_FULLOS_CARPLAY_SETTLE    waited=Ns budget=Ns
    NAC_FULLOS_CARPLAY_DIRECT    state=alive|exited rc=N
    NAC_FULLOS_CARPLAY_LOADED_COUNT n=N
    NAC_FULLOS_CARPLAY_APPLIED_COUNT n=N
    NAC_FULLOS_CARPLAY_INVALID_COUNT n=N
    NAC_FULLOS_CARPLAY_ERROR_COUNT n=N
    NAC_FULLOS_CARPLAY_GEOM      width=W height=H physW=PW physH=PH

This tool reads those, cross-checks the raw shim lines (wrapped or not) and
returns one of

    PASS       the shim applied a profile to the shipped app and the app is alive
    NO_CLAIM   anything else - explicitly NOT a failure of the shim

Exit codes: 0 PASS, 1 NO_CLAIM, 2 no usable console.

Honesty: a PASS says only "the shipped binary declared these numbers in this
emulator". It says nothing about a phone or a vehicle
(vehicle_tested=false, installable=false).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')
COUNT_KEYS = ('LOADED', 'APPLIED', 'INVALID', 'ERROR')


def read_console(path: Path) -> str:
    """De-CR + strip ANSI. The UART ends lines with \\r\\n and systemd colours."""
    text = path.read_text(errors='replace')
    return ANSI.sub('', text.replace('\r\n', '\n').replace('\r', '\n'))


def fields(line: str) -> dict:
    out = {}
    for token in line.split():
        if '=' in token:
            key, value = token.split('=', 1)
            out[key] = value
    return out


def parse(text: str) -> dict:
    found = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith('NAC_FULLOS_CARPLAY_'):
            continue
        marker, _, rest = stripped.partition(' ')
        found.setdefault(marker, []).append(fields(rest))
    # Raw shim markers are wrapped by the UART; count occurrences only.
    raw = {key: text.count(f'NAC_CARPLAY_PROFILE_{key}') for key in COUNT_KEYS}
    return {'markers': found, 'raw_counts': raw}


def first(parsed: dict, marker: str, default=None):
    values = parsed['markers'].get(marker)
    return values[0] if values else default


def verdict(parsed: dict) -> dict:
    reasons = []
    profile = first(parsed, 'NAC_FULLOS_CARPLAY_PROFILE', {})
    direct = first(parsed, 'NAC_FULLOS_CARPLAY_DIRECT', {})
    geom = first(parsed, 'NAC_FULLOS_CARPLAY_GEOM', {})
    counts = {
        key: int(first(parsed, f'NAC_FULLOS_CARPLAY_{key}_COUNT', {}).get('n', -1))
        for key in COUNT_KEYS
    }
    applied = max(counts['APPLIED'], parsed['raw_counts']['APPLIED'])
    errors = max(counts['ERROR'], parsed['raw_counts']['ERROR'])

    if not parsed['markers'] and not any(parsed['raw_counts'].values()):
        reasons.append('no NAC_FULLOS_CARPLAY_* markers: the profile branch did '
                       'not run (no NAC_CARPLAY_* env, or an older image)')
    if profile and profile.get('preload', '').endswith('libNacCarPlayProfile.so'):
        pass
    elif profile:
        reasons.append(f'preload={profile.get("preload")!r} (shim not staged)')
    if applied < 1:
        reasons.append('NAC_CARPLAY_PROFILE_APPLIED never appeared: the shipped '
                       'AL did not reach setClientProperties')
    if not geom:
        reasons.append('no GEOM marker (geometry unreadable)')
    if direct.get('state') != 'alive':
        reasons.append(f'shipped app: state={direct.get("state", "absent")} '
                       f'rc={direct.get("rc", "-")}')
    if errors:
        reasons.append(f'{errors} shim NAC_CARPLAY_PROFILE_ERROR line(s): the '
                       'real symbol was not found, calls were dropped')

    return {
        'verdict': 'PASS' if not reasons else 'NO_CLAIM',
        'reasons': reasons,
        'profile': profile.get('profile'),
        'preload': profile.get('preload'),
        'wait': first(parsed, 'NAC_FULLOS_CARPLAY_SETTLE', {}),
        'app': direct,
        'counts': counts,
        'raw_counts': parsed['raw_counts'],
        'geometry': {k: int(v) for k, v in geom.items() if v.isdigit()},
        'honesty': {'vehicle_tested': False, 'installable': False},
    }


def resolve(path: Path) -> Path:
    if path.is_dir():
        console = path / 'console.log'
        if not console.is_file():
            raise SystemExit(f'{console} is missing')
        return console
    if not path.is_file():
        raise SystemExit(f'{path} is missing')
    return path


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    path = resolve(Path(argv[0]))
    text = read_console(path)
    result = verdict(parse(text))
    result['console'] = str(path)
    print(json.dumps(result, indent=2))
    return 0 if result['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
